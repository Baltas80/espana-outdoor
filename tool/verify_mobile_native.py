#!/usr/bin/env python3
"""Verify Android/iOS native configuration before mobile builds."""

from __future__ import annotations

import argparse
import os
import plistlib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ANDROID_BASE_APPLICATION_ID = "com.espanaoutdoors.espana_outdoors"
EXPECTED_ANDROID_APPLICATION_ID = os.environ.get(
    "ANDROID_APPLICATION_ID", "com.espanaoutdoors.espana_outdoors"
).strip()

ANDROID_PERMISSIONS = {
    "android.permission.ACCESS_COARSE_LOCATION",
    "android.permission.ACCESS_FINE_LOCATION",
    "android.permission.ACCESS_BACKGROUND_LOCATION",
    "android.permission.FOREGROUND_SERVICE",
    "android.permission.FOREGROUND_SERVICE_LOCATION",
}


def verify_android() -> None:
    manifest = ROOT / "android" / "app" / "src" / "main" / "AndroidManifest.xml"
    if not manifest.exists():
        raise SystemExit(f"Missing Android manifest: {manifest}")

    text = manifest.read_text(encoding="utf-8")
    missing = [
        permission
        for permission in sorted(ANDROID_PERMISSIONS)
        if f'android:name="{permission}"' not in text
    ]
    if missing:
        raise SystemExit(
            "Android manifest is missing required permissions: "
            + ", ".join(missing)
        )

    legacy_callback = "io.concerti.openidconnect_android.OpenIdConnectCallbackReceiverActivity"
    if legacy_callback in text:
        raise SystemExit(
            "Legacy OpenIdConnect callback activity is present after migration "
            "to flutter_appauth."
        )

    gradle_candidates = (
        ROOT / "android" / "app" / "build.gradle.kts",
        ROOT / "android" / "app" / "build.gradle",
    )
    gradle = next((path for path in gradle_candidates if path.exists()), None)
    if gradle is None:
        raise SystemExit("Missing Android app Gradle file.")

    content = gradle.read_text(encoding="utf-8")
    application_id_match = re.search(
        r'''(?m)^\s*applicationId(?:\s*=\s*|\s+)["']([^"']+)["']''',
        content,
    )
    actual = application_id_match.group(1) if application_id_match else "<missing>"
    if actual != ANDROID_BASE_APPLICATION_ID:
        raise SystemExit(f"Android base applicationId must be {ANDROID_BASE_APPLICATION_ID}; got {actual}.")
    if 'create("production")' not in content or 'create("staging")' not in content:
        raise SystemExit("Committed Android production/staging flavors are required.")
    suffix_match = re.search(r'(?m)^\s*applicationIdSuffix\s*=\s*"([^"]+)"', content)
    if not suffix_match or suffix_match.group(1) != ".iconspreview":
        raise SystemExit("Android staging must have an isolated applicationIdSuffix.")
    actual += suffix_match.group(1) if os.environ.get("APP_ENV") == "staging" else ""
    if actual != EXPECTED_ANDROID_APPLICATION_ID:
        raise SystemExit(f"Android applicationId must be {EXPECTED_ANDROID_APPLICATION_ID}; got {actual}.")

    gradle_properties = ROOT / "android" / "gradle.properties"
    if not gradle_properties.exists():
        raise SystemExit("Missing generated Android gradle.properties.")
    properties = gradle_properties.read_text(encoding="utf-8")
    if not re.search(r"(?m)^android\.builtInKotlin=true\s*$", properties):
        raise SystemExit("Android built-in Kotlin must be enabled for Mapbox Gradle compatibility on AGP 9.")
    if gradle.suffix == ".kts" and re.search(
        r"""(?m)^\s*id\(["'](?:org\.jetbrains\.kotlin\.android|kotlin-android)["']\)""",
        content,
    ):
        raise SystemExit("Legacy Kotlin Android plugin must be removed when AGP 9 built-in Kotlin is enabled.")
    if not re.search(r"minSdk(?:Version\s+|\s*=\s*)24\b", content):
        raise SystemExit("Android minSdk 24 was not enforced by native configuration.")

    kotlin_placeholder = re.search(
        r'manifestPlaceholders\s*\[\s*"appAuthRedirectScheme"\s*\]\s*='
        r'\s*"com\.espanaoutdoors"',
        content,
    )
    groovy_placeholder = re.search(
        r'manifestPlaceholders\s*=\s*\['
        r'[^]]*appAuthRedirectScheme\s*:\s*"com\.espanaoutdoors"',
        content,
    )
    if not (kotlin_placeholder or groovy_placeholder):
        raise SystemExit(
            "Android appAuthRedirectScheme manifest placeholder was not "
            "configured as com.espanaoutdoors."
        )

    release_signing_markers = (
        "ANDROID_RELEASE_STORE_FILE",
        "ANDROID_RELEASE_STORE_PASSWORD",
        "ANDROID_RELEASE_KEY_ALIAS",
        "ANDROID_RELEASE_KEY_PASSWORD",
        "releaseSigningConfigured",
        'System.getenv("APP_ENV") == "production"'
        if gradle.suffix == ".kts"
        else "System.getenv('APP_ENV') == 'production'",
    )
    missing_release_signing = [
        marker for marker in release_signing_markers if marker not in content
    ]
    expected_release_selector = (
        "signingConfig = if (releaseSigningConfigured)"
        if gradle.suffix == ".kts"
        else "signingConfig releaseSigningConfigured ?"
    )
    if missing_release_signing or expected_release_selector not in content:
        raise SystemExit(
            "Android Gradle must configure a dedicated release keystore and "
            "fail closed for APP_ENV=production. Missing markers: "
            + ", ".join(missing_release_signing or [expected_release_selector])
        )

    for artifact in ("com.mapbox.maps:android-ndk27", "com.mapbox.navigationcore:android-ndk27", "com.mapbox.common:common-ndk27"):
        if artifact not in content:
            raise SystemExit(f"Missing native dependency: {artifact}")
    print("android_native_dependencies=verified")
    print("android_manifest=verified")
    print("android_permissions=verified")
    print(f"android_application_id={EXPECTED_ANDROID_APPLICATION_ID}")
    print("android_min_sdk=24")
    print("android_auth_redirect_scheme=verified")
    print("android_no_legacy_oidc_callback=verified")


def verify_ios() -> None:
    plist_path = ROOT / "ios" / "Runner" / "Info.plist"
    if not plist_path.exists():
        raise SystemExit(f"Missing iOS Info.plist: {plist_path}")

    with plist_path.open("rb") as handle:
        plist = plistlib.load(handle)

    required = {
        "NSLocationWhenInUseUsageDescription",
        "NSLocationAlwaysAndWhenInUseUsageDescription",
    }
    missing = sorted(required - plist.keys())
    if missing:
        raise SystemExit(
            "iOS Info.plist is missing location usage descriptions: "
            + ", ".join(missing)
        )

    if "location" not in plist.get("UIBackgroundModes", []):
        raise SystemExit("iOS background location mode is missing.")

    print("ios_info_plist=verified")
    print("ios_location_usage_descriptions=verified")
    print("ios_background_location=verified")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--platform", choices=("android", "ios"), required=True)
    args = parser.parse_args()

    if args.platform == "android":
        verify_android()
    else:
        verify_ios()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
