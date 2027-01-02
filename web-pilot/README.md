# España Outdoor Web – piloto privado
Portal exclusivamente web, independiente de la aplicación móvil. Portal editorial y comercial en las ocho provincias de Andalucía, con inventario municipal nacional para expansión.

Construcción reproducible en Windows y Linux, Python 3 (biblioteca estándar):
```sh
python build.py
python -m unittest discover -s tests -v
node --check src/site.js
python -m http.server 8765 --bind 127.0.0.1 --directory dist
```

Salida estática en dist/. La versión privada contiene 36 páginas HTML, 27 guías, 11 fotografías reales con licencia Creative Commons y créditos, 12 guías nuevas con ilustraciones editoriales identificadas (pendientes de fotografías verificadas), directorios buscables y almacenamiento local de favoritos y equipo. La preparación de solicitudes descarga un borrador local; no transmite datos ni envía email. La versión privada tiene noindex, no pagos ni afiliación activa.

## Datos
- src/catalog.json: guías y selección editorial de operadores con sus fuentes.
- src/photos.json y src/photos/: fuentes, autoría, licencias y miniaturas de Wikimedia Commons. Si se modifican las imágenes, respetar las condiciones de la licencia. Las fotografías del entorno no son mapas ni trazados.
- src/rta-directory.json: OpenRTA, Junta de Andalucía (CC BY 4.0), extracción pública de 13 categorías y ocho provincias (18.326 registros; 104 combinaciones provincia/categoría verificadas el 2 de enero de 2027). Se conservan solo nombre comercial, municipio, provincia, categoría y código de registro marcado para publicación. No se guarda ningún dato de titular, dirección postal, correo, teléfono o identificación. La inscripción no acredita una relación con España Outdoor ni disponibilidad. Actualización explícita: python import_rta.py; rechaza reemplazar una extracción previa si algún subconjunto no se valida.
- src/municipalities.json: inventario nacional de municipios de España, Generalitat de Catalunya (datos.gob.es). Excluye dos filas no municipales «No consta» y «Altres/Diversos». Código, nombre y provincia. 785 municipios andaluces de los 8.132 del inventario nacional. No es una lista de ayuntamientos contactados ni acuerdos.
- Los listados son informativos, no equivalen a permiso para correos comerciales.

## Publicación
La web actual permanece en site/ y su CNAME. El piloto utiliza únicamente web/pilot-2027. No abrir PR a main ni fusionar: CI genérica y seguridad activarían pruebas de la app móvil. Ver DEPLOYMENT.md. La publicación está bloqueada hasta revisión legal y confirmación de los canales de contacto, alta comercial y autorización de despliegue. No simular formularios, ventas ni afiliaciones.

