#!/usr/bin/env python3
"""Guard committed Android sources and lockfile, plus staging artifact provenance."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github" / "workflows" / "staging-android.yml"
source = WORKFLOW.read_text(encoding="utf-8")

for file in ("staging-android.yml", "ci.yml", "release-candidate.yml"):
    text = (ROOT / ".github" / "workflows" / file).read_text(encoding="utf-8")
    if "--platforms=android" in text or "configure_mobile_native.py --platform android" in text:
        raise SystemExit(f"{file} must not regenerate or rewrite committed Android sources.")
dependencies = source.split("- name: Resolve dependencies from committed lockfile", 1)[1].split(
    "- name: Analyze and test", 1
)[0]
if "flutter build apk --flavor staging --release" not in source:
    raise SystemExit("Staging must build its own isolated flavor.")
if 'test "$application_id" = "$ANDROID_APPLICATION_ID"' not in source:
    raise SystemExit("Staging must verify the expected APK package ID.")
if "app-staging-release.apk" not in source:
    raise SystemExit("Staging must use its flavor-specific artifact.")
if "flutter pub get --enforce-lockfile" not in dependencies:
    raise SystemExit("Staging must resolve dependencies strictly from the committed lockfile.")
if "git diff --exit-code -- pubspec.lock" not in dependencies:
    raise SystemExit("Staging must fail if dependency resolution changes pubspec.lock.")
if "flutter pub get\n" in dependencies:
    raise SystemExit("Staging must not perform an unconstrained dependency refresh.")

manifest = source.split("- name: Build Android staging APK", 1)[1].split(
    "- name: Verify APK", 1
)[0]
for marker in (
    'echo "application_id=$application_id"',
    'echo "version_code=$version_code"',
    'echo "apk_sha256=$apk_sha256"',
    'echo "source_commit=$source_commit"',
    'echo "workflow_commit=$GITHUB_SHA"',
):
    if marker not in manifest:
        raise SystemExit(f"Staging APK manifest is missing provenance field: {marker}")

verify = source.split("- name: Verify APK", 1)[1].split(
    "- name: Upload Android staging APK", 1
)[0]
if 'test "$expected_sha" = "$actual_sha"' not in verify:
    raise SystemExit("Staging APK verification must compare the manifest SHA-256 with the actual APK.")
upload = source.split("- name: Upload Android staging APK", 1)[1].split(
    "- name: Enable KVM for Android emulator", 1
)[0]
if "if: success() && steps.build_apk.outputs.built == 'true'" not in upload:
    raise SystemExit("An APK must not be uploaded when its verification step fails.")

if "refresh-pub-lockfile:" in source:
    raise SystemExit("The temporary lockfile-writing job must remain removed.")
if "permissions:\n  contents: write" in source:
    raise SystemExit("Android staging must not request repository write permission.")

print("android_native_project_not_regenerated=true")
print("staging_dependencies_use_enforced_lockfile=true")
print("staging_lockfile_immutability_checked=true")
print("staging_apk_manifest_has_hash_and_source_commit=true")
print("staging_apk_upload_requires_verification=true")
print("staging_lockfile_write_job_removed=true")
