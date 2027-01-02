#!/usr/bin/env python3
"""Create the public web release from validated pilot files.

The private build stays unchanged. Production requires the owner's approved
legal identity and a verified public contact channel supplied at deployment.
No private identity values are committed or printed to logs.
"""
import argparse
import html
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile
from urllib.parse import quote
from xml.etree import ElementTree as ET
import build
import legacy_catalog

ROOT = Path(__file__).resolve().parent
ORIGIN = "https://espanaoutdoor.es"
REQUIRED = {
    "name": "EO_LEGAL_NAME",
    "tax_id": "EO_LEGAL_TAX_ID",
    "address": "EO_LEGAL_ADDRESS",
    "email": "EO_CONTACT_EMAIL",
}
def load_config(env=None):
    env = os.environ if env is None else env
    missing = [k for k in REQUIRED.values() if not env.get(k, "").strip()]
    if env.get("EO_LEGAL_APPROVED") != "yes":
        missing.append("EO_LEGAL_APPROVED=yes")
    if env.get("EO_CONTACT_VERIFIED") != "yes":
        missing.append("EO_CONTACT_VERIFIED=yes")
    if missing:
        raise ValueError("Public release blocked; configure: " + ", ".join(missing))
    cfg = {key: env[var].strip() for key, var in REQUIRED.items()}
    for key in ("name", "tax_id", "address"):
        v = cfg[key]
        if len(v) < 3 or len(v) > 400 or any(ord(c)<32 for c in v):
            raise ValueError("Invalid legal field: " + key)
        if re.search(r"(?i)\b(pendiente|placeholder|rellenar|sin confirmar)\b", v):
            raise ValueError("Unconfirmed legal field: " + key)
    if not re.fullmatch(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}", cfg["email"]):
        raise ValueError("Invalid verified contact address")
    cfg["registration"] = env.get("EO_LEGAL_REGISTRATION", "").strip()
    cfg["hosting"] = env.get("EO_HOST_PROVIDER", "github").strip()
    if cfg["hosting"] not in {"github", "cloudflare"}:
        raise ValueError("Unknown web hosting provider")
    return cfg

def replace_once(s, old, new):
    if old not in s:
        raise RuntimeError("Expected preview template changed")
    return s.replace(old, new, 1)

def page(title, desc, content):
    return build.page(title, desc, f'<article class="article"><a href="/" class="crumb">Inicio</a>{content}</article>')

def mail_link(email, subject):
    return f'mailto:{html.escape(email, quote=True)}?subject={quote(subject, safe="")}'

def render_legal(cfg):
    name, tax, addr, email = (html.escape(cfg[k], quote=True) for k in ("name","tax_id","address","email"))
    registration = f'<p>Datos registrales: {html.escape(cfg["registration"])}</p>' if cfg["registration"] else ""
    identity = f'<h2>Identificación del titular</h2><p><strong>{name}</strong><br>Identificación fiscal: {tax}<br>Domicilio de contacto: {addr}<br>Correo: <a href="mailto:{email}">{email}</a></p>{registration}'
    legal = page("Aviso legal","Identificación y condiciones de uso del portal.",f'<h1>Aviso legal</h1>{identity}<h2>Objeto del portal</h2><p>España Outdoor es un portal informativo de turismo de naturaleza, turismo rural, rutas y recursos locales. No organiza las actividades ni intermedia en el cobro de las reservas. Antes de contratar o desplazarse, consulte las condiciones, permisos, disponibilidad y limitaciones del operador o autoridad competente.</p><h2>Promoción y contratación</h2><p>La información editorial no equivale a patrocinio, asociación, certificación de seguridad ni convenio institucional. Las fichas promocionales se identificarán de forma diferenciada cuando existan acuerdos comerciales. Los planes se presentan a título informativo; no se formalizan contratos ni pagos en la web. Las propuestas deberán confirmarse con el titular.</p><h2>Derechos y fuentes</h2><p>Los textos originales y elementos de diseño están sujetos a sus derechos correspondientes; las fotografías se ofrecen bajo las licencias indicadas en <a href="/creditos.html">créditos fotográficos</a>, y los catálogos se reutilizan con atribución a sus fuentes públicas. Los titulares pueden comunicar errores, solicitudes de retirada o consultas usando el correo indicado.</p><h2>Protección de datos</h2><p>Consulte nuestra <a href="/privacidad.html">política de privacidad</a>.</p>')
    hosting_notice = {
        "github": "El alojamiento actual es GitHub Pages, que registra las direcciones IP de los visitantes por motivos de seguridad. Consulte la <a href=\"https://docs.github.com/es/site-policy/privacy-policies/github-general-privacy-statement\" rel=\"noopener noreferrer\">información de privacidad de GitHub</a>.",
        "cloudflare": "El alojamiento actual es Cloudflare Pages, que puede tratar direcciones IP y datos técnicos de conexión para prestar y proteger el servicio. Consulte la <a href=\"https://www.cloudflare.com/privacypolicy/\" rel=\"noopener noreferrer\">política de privacidad de Cloudflare</a>.",
    }[cfg["hosting"]]
    privacy = page("Privacidad","Información sobre privacidad, consultas y almacenamiento local.",f'<h1>Privacidad</h1>{identity}<h2>Qué datos utilizamos</h2><p>Esta web estática no solicita cuentas, no registra pagos y no incorpora publicidad ni herramientas propias de analítica. Los botones de favoritos y lista de equipo utilizan almacenamiento local en el navegador; pueden restablecerse. Los borradores de solicitud descargados se generan en el dispositivo y no se transmiten al titular.</p><h2>Consultas por correo electrónico</h2><p>Si decide escribir al correo indicado, trataremos los datos que nos facilite para atender su consulta o las gestiones precontractuales que solicite. Las comunicaciones comerciales adicionales requieren una base jurídica válida; puede oponerse o retirar el consentimiento en cualquier momento. Conservaremos las consultas durante el tiempo necesario para responder y, cuando corresponda, durante los plazos exigidos por obligaciones legales. {hosting_notice} Los proveedores de correo y soporte técnico pueden intervenir para prestar sus servicios.</p><h2>Sus derechos</h2><p>Puede solicitar acceso, rectificación, supresión, limitación, oposición o portabilidad cuando proceda mediante el correo indicado. También puede reclamar ante la <a href="https://www.aepd.es/" rel="noopener noreferrer">Agencia Española de Protección de Datos</a>.</p><h2>Enlaces y fuentes</h2><p>Al visitar páginas de terceros, se aplican sus propias condiciones y políticas. Los registros de establecimientos se presentan como información pública, sin conservar en el catálogo direcciones particulares, teléfonos, emails o identificadores de titulares. Puede comunicarnos errores o solicitar la revisión de una ficha.</p>')
    contact = page("Contacto","Consultas, fichas de empresas y colaboración territorial.",f'<h1>Contacto</h1><p class="reading">¿Tienes una empresa turística, quieres corregir una ficha o colaborar desde un municipio? Escríbenos.</p><p><a class="btn" href="{mail_link(cfg["email"], "Consulta España Outdoor")}">Contactar por correo</a></p><p>Correo: <a href="mailto:{email}">{email}</a></p><div class="split"><div class="planbox"><h2>Empresas</h2><p>Consulta las opciones del directorio y solicita información.</p><a class="btn ghost" href="/profesionales.html">Planes profesionales</a></div><div class="planbox"><h2>Municipios</h2><p>Colaboración y promoción de destinos.</p><a class="btn ghost" href="/municipios.html">Propuesta institucional</a></div></div><p>El envío se realiza desde su cliente de correo y no constituye una contratación ni suscripción.</p>')
    return {"aviso-legal.html":legal, "privacidad.html":privacy, "contacto.html":contact}

LEGACY = {
    "rutas.html":("Rutas de naturaleza","Explora las nuevas guías de España Outdoor.","/#explorar"),
    "naturaleza.html":("Naturaleza","Consulta las guías de paisajes y espacios naturales.","/?actividad=Naturaleza#explorar"),
    "flora-fauna.html":("Flora y fauna","Encuentra espacios naturales y consulta fuentes oficiales.","/?actividad=Naturaleza#explorar"),
    "mapa.html":("Explorar destinos","El piloto ofrece guías territoriales y fuentes oficiales, no navegación GPS.","/#destinos"),
    "ruta.html":("Guías de rutas","Selecciona tu itinerario en el nuevo catálogo.","/#explorar"),
    "blog.html":("Guías y escapadas","Encuentra contenido editorial actualizado en el nuevo portal.","/#explorar"),
    "seguridad.html":("Prepara tu salida","Consulta el equipamiento y las recomendaciones de preparación.","/equipamiento.html"),
    "tienda.html":("Equipamiento","No se realizan compras en el portal actualmente. Prepara tu salida con la lista de equipo.","/equipamiento.html"),
    "carrito.html":("Tienda no disponible","En esta versión no hay carrito ni sistema de pago.","/equipamiento.html"),
    "app.html":("España Outdoor Web","El nuevo portal web se puede utilizar sin instalar la aplicación móvil.","/"),
}
def release(output, env=None, *, legacy_catalog_path=None, min_legacy_routes=legacy_catalog.MIN_LIVE_ROUTES, expected_legacy_sha256=legacy_catalog.LEGACY_SHA256):
    cfg = load_config(env)
    if legacy_catalog_path is None:
        raise ValueError("Previous public route catalog is required")
    legacy_catalog.read_index(legacy_catalog_path, min_legacy_routes, expected_sha256=expected_legacy_sha256)
    out = Path(output).resolve()
    if out.exists():
        raise ValueError("Output directory already exists; choose an empty new location")
    out.parent.mkdir(parents=True, exist_ok=True)
    old_argv = sys.argv
    try:
        sys.argv = [str(ROOT/"build.py")]
        build.main()  # Regenerate private dist, retaining its noindex protection.
    finally:
        sys.argv = old_argv
    with tempfile.TemporaryDirectory(prefix="eo-release-",dir=out.parent) as tmp:
        target = Path(tmp)/"candidate"
        shutil.copytree(build.D, target)
        for file, s in render_legal(cfg).items():
            (target/file).write_text(s, encoding="utf-8")
        for file,(title,desc,href) in LEGACY.items():
            body=f'<h1>{html.escape(title)}</h1><p class="reading">{html.escape(desc)}</p><a class="btn" href="{html.escape(href, quote=True)}">Abrir el nuevo portal</a>'
            (target/file).write_text(page(title,desc,body),encoding="utf-8")
        # Retain exact old bookmark IDs; no GPS or checkout functionality.
        data_dir = target/"data"
        data_dir.mkdir(exist_ok=True)
        shutil.copyfile(legacy_catalog_path, data_dir/"routes-catalog.json")
        shutil.copyfile(ROOT/"legacy-route.js", target/"legacy-route.js")
        route_body = '<h1>Ficha de ruta</h1><p id="route-status" role="status">Cargando la ficha de referencia…</p><section id="legacy-route"></section><p><a class="btn" href="/#explorar">Explorar las nuevas guías</a></p><script src="/legacy-route.js" defer></script>'
        (target/"ruta.html").write_text(page("Ficha de ruta", "Consulta del catálogo anterior y sus fuentes oficiales.", route_body), encoding="utf-8")
        professional = target/"profesionales.html"
        s=professional.read_text(encoding="utf-8")
        s=replace_once(s, "el canal de recepción está pendiente de verificación.", "puedes solicitar información también por correo.")
        s=replace_once(s, '<a class="btn ghost" href="/empresas.html">Ver el directorio editorial</a>',f'<div class="heroactions"><a class="btn" href="{mail_link(cfg["email"], "Información sobre el pack profesional")}">Solicitar información</a><a class="btn ghost" href="/empresas.html">Ver el directorio editorial</a></div>')
        draft_button='<button class="btn" type="button" id="downloadRequest">'
        mail_button=f'<div class="request-actions"><button class="btn" type="button" id="mailRequest" data-contact="{html.escape(cfg["email"],quote=True)}">Abrir consulta por correo</button><button class="btn ghost" type="button" id="downloadRequest">'
        s=replace_once(s,draft_button,mail_button)
        s=replace_once(s,'Descargar borrador de solicitud</button>','Descargar borrador de solicitud</button></div>')
        professional.write_text(s,encoding="utf-8")
        municipal=target/"municipios.html"
        s=municipal.read_text(encoding="utf-8").replace("En esta vista privada no se transmite ni almacena información fuera de este dispositivo.","El borrador no transmite ni almacena información fuera de este dispositivo.")
        s=replace_once(s,'<h2>Fuentes para una cobertura rigurosa</h2>',f'<p><a class="btn" href="{mail_link(cfg["email"], "Colaboración institucional")}">Contactar para colaborar</a></p><h2>Fuentes para una cobertura rigurosa</h2>')
        draft_button='<button class="btn" id="downloadRequest" type="button">'
        mail_button=f'<div class="request-actions"><button class="btn" type="button" id="mailRequest" data-contact="{html.escape(cfg["email"],quote=True)}">Abrir consulta por correo</button><button class="btn ghost" id="downloadRequest" type="button">'
        s=replace_once(s,draft_button,mail_button)
        s=replace_once(s,'Descargar borrador de propuesta</button>','Descargar borrador de propuesta</button></div>')
        municipal.write_text(s,encoding="utf-8")
        business=target/"empresas.html"
        s=business.read_text(encoding="utf-8").replace("No se cobran comisiones ni se procesan reservas en esta vista privada.","No se cobran comisiones ni se procesan reservas en el portal.")
        business.write_text(s,encoding="utf-8")
        index_pages=[]
        for f in sorted(target.rglob("*.html")):
            rel=f.relative_to(target).as_posix()
            is_legal=rel in {"aviso-legal.html", "privacidad.html"}
            is_index=rel not in LEGACY and rel!="404.html" and not is_legal
            canonical_path = "/" if rel=="index.html" else "/"+rel
            if cfg["hosting"] == "cloudflare" and canonical_path.endswith(".html"):
                canonical_path = canonical_path[:-5]  # Pages canonicalizes .html to the clean URL.
            canonical=ORIGIN+canonical_path
            s=f.read_text(encoding="utf-8")
            if is_legal:
                # Preserve public access and allow crawlers to discover the noindex directive.
                s=replace_once(s,'<meta name="robots" content="noindex,nofollow">',f'<meta name="robots" content="noindex,follow"><link rel="canonical" href="{canonical}">')
            if is_index:
                s=replace_once(s,'<meta name="robots" content="noindex,nofollow">',f'<meta name="robots" content="index,follow"><link rel="canonical" href="{canonical}">')
                index_pages.append(canonical)
                title_match=re.search(r'<title>(.*?)</title>',s)
                desc_match=re.search(r'<meta name="description" content="([^"]*)">',s)
                title=title_match.group(1) if title_match else "España Outdoor"
                desc=desc_match.group(1) if desc_match else "Descubre Andalucía"
                image="zuheros" if rel=="index.html" else None
                if rel.startswith("guias/"):
                    slug=Path(rel).stem
                    if build.PHOTO_KEYS.get(slug) in build.PHOTOS:
                        image=build.PHOTO_KEYS[slug]
                image_tags=(f'<meta property="og:image" content="{ORIGIN}/assets/photos/{image}.jpg"><meta name="twitter:image" content="{ORIGIN}/assets/photos/{image}.jpg">' if image else "")
                card="summary_large_image" if image else "summary"
                social=f'<meta property="og:type" content="{"article" if rel.startswith("guias/") else "website"}"><meta property="og:locale" content="es_ES"><meta property="og:site_name" content="España Outdoor"><meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:url" content="{canonical}"><meta name="twitter:card" content="{card}"><meta name="twitter:title" content="{title}"><meta name="twitter:description" content="{desc}">{image_tags}'
                s=replace_once(s,"</head>",social+"</head>")
            s=replace_once(s,'<a href="/privacidad.html">Privacidad y condiciones de la vista piloto</a>', '<a href="/contacto.html">Contacto</a><br><a href="/aviso-legal.html">Aviso legal</a><br><a href="/privacidad.html">Privacidad</a>')
            if cfg["hosting"]=="cloudflare":
                s=re.sub(r'href="(/[^"#?]+)\.html(?=[?#"])',r'href="\1',s)
            f.write_text(s,encoding="utf-8")
        (target/"CNAME").write_text("espanaoutdoor.es\n",encoding="utf-8")
        (target/"robots.txt").write_text("User-agent: *\nAllow: /\nSitemap: "+ORIGIN+"/sitemap.xml\n",encoding="utf-8")
        root=ET.Element("urlset",xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
        for url in index_pages:
            ET.SubElement(ET.SubElement(root,"url"),"loc").text=url
        ET.ElementTree(root).write(target/"sitemap.xml",encoding="utf-8",xml_declaration=True)
        headers=target/"_headers"
        if headers.exists():
            headers.write_text(headers.read_text(encoding="utf-8").replace("  X-Robots-Tag: noindex, nofollow\n",""),encoding="utf-8")
        target.rename(out)
    print("Public candidate generated: ", len(index_pages), "indexable pages; no payment or automated commercial sending")
    return out

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--output",default=str(ROOT/"public-dist"))
    parser.add_argument("--legacy-catalog", required=True)
    args=parser.parse_args()
    try:
        release(args.output, legacy_catalog_path=args.legacy_catalog)
    except ValueError as exc:
        raise SystemExit(str(exc))
if __name__=="__main__":
    main()
