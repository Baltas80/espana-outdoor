#!/usr/bin/env python3
"""Build a private, truly noncommercial editorial alternative for review.

No personal identity, email service, inquiries, paid placements, advertising,
tracking or payments. This is NOT a public release or a legal approval.
"""
import argparse
from pathlib import Path
import re
import shutil
import sys
import build

ROOT = Path(__file__).resolve().parent

def required_replace(content, old, new):
    if old not in content:
        raise ValueError(f"Editorial template changed: {old[:60]}")
    return content.replace(old, new, 1)

def write(path, content):
    path.write_text(content, encoding="utf-8")

def editorial(output):
    out = Path(output).resolve()
    if out.exists():
        raise ValueError("Choose a new directory for the private preview")
    old_argv = sys.argv
    try:
        sys.argv = [str(ROOT/"build.py")]
        build.main()
    finally:
        sys.argv = old_argv
    shutil.copytree(build.D, out)
    home = out/"index.html"
    s = home.read_text(encoding="utf-8")
    start = s.index('<section class="section"><div class="wrap"><div class="eyebrow">Construimos destinos juntos</div>')
    end = s.index('</section>', start)+len('</section>')
    s = s[:start]+s[end:]
    s = re.sub(r'<section class="partner-strip" data-commercial="true">.*?</section>', "", s, count=1, flags=re.S)
    write(home, s)
    rural = out/"turismo-rural.html"
    write(rural, required_replace(rural.read_text(encoding="utf-8"), '<p><a class="btn ghost" href="/profesionales.html">Incorporar o destacar mi alojamiento</a></p>', ""))
    muni = out/"municipios.html"
    s = muni.read_text(encoding="utf-8")
    start = s.index('<h1>España Outdoor para municipios rurales</h1>')
    stop = s.index('<section class="planbox" id="inventario-municipal"><h2>Cobertura municipal nacional</h2>', start)
    # This alternative cannot receive sponsorship or municipal business.
    s = s[:start]+'<h1>Pueblos y municipios de España</h1><p class="reading">Inventario de municipios y fuentes públicas para descubrir el patrimonio, los paisajes y las actividades de cada territorio.</p>'+s[stop:]
    s = s.replace("Municipios y colaboración territorial","Pueblos y municipios")
    s = s.replace("Propuesta para ayuntamientos, oficinas de turismo y asociaciones rurales.","Inventario de municipios y recursos turísticos públicos.")
    s = s.replace("Las demás provincias figuran como planificación de expansión, no como convenios activos.","El inventario territorial se irá completando con guías verificables.")
    write(muni,s)
    # Retain this path only as a transparent bridge, without offers or lead forms.
    write(out/"profesionales.html", build.page("Directorio informativo", "Consulta los recursos editoriales y las fuentes de turismo.", '<article class="article"><a class="crumb" href="/">Inicio</a><h1>Directorio informativo</h1><p class="reading">Esta alternativa editorial no ofrece planes comerciales, patrocinios, publicidad ni servicios de contratación.</p><a class="btn" href="/empresas.html">Consultar experiencias</a></article>'))
    write(out/"privacidad.html",build.page("Privacidad de la vista editorial","Información sobre esta vista local de revisión.",'<article class="article"><a class="crumb" href="/">Inicio</a><h1>Vista editorial de revisión</h1><p>Esta alternativa privada no realiza actividad comercial, ni solicita datos de contacto, ni incorpora cuentas, pagos, anuncios, analítica o afiliación. Favoritos y lista de equipo utilizan exclusivamente el almacenamiento local de este navegador.</p><p>Los enlaces externos remiten a sus propios responsables. El despliegue público requiere revisar las obligaciones de privacidad y del titular aplicables a la actividad y el alojamiento real. Esta vista no constituye una autorización de publicación.</p></article>'))
    b = out/"empresas.html"
    write(b,b.read_text(encoding="utf-8").replace("en esta vista privada","en esta vista editorial"))
    # Remove sales paths from every navigation/footer; no request panel is rendered.
    for f in out.rglob("*.html"):
        s = f.read_text(encoding="utf-8")
        s = s.replace('<a class="btn nav-cta" href="/profesionales.html">Para profesionales</a>','<a class="btn nav-cta" href="/equipamiento.html">Prepara tu salida</a>')
        s = s.replace('<a href="/profesionales.html">Profesionales</a><br>', '')
        s = s.replace("Ayuntamientos y entidades","Pueblos y municipios")
        s = s.replace("Privacidad y condiciones de la vista piloto","Privacidad de la vista editorial")
        write(f,s)
    # No public index or deploy artifact; leave all existing noindex safeguards.
    for f in out.rglob("*.html"):
        s=f.read_text(encoding="utf-8")
        if "noindex,nofollow" not in s:
            raise ValueError(f"Private preview lost noindex: {f.name}")
        if re.search(r'data-request=|id="downloadRequest"|19 €/mes|href="mailto:|Ver planes de empresa|Incorporar o destacar mi alojamiento|Ver propuesta institucional',s,re.I):
            raise ValueError(f"Commercial control remained: {f.name}")
    print("Noncommercial private editorial preview ready; publication NOT enabled.")
    return out

if __name__ == "__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--output",required=True)
    editorial(p.parse_args().output)
