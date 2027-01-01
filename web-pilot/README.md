# España Outdoor Web – piloto privado
Portal exclusivamente web, independiente de la aplicación móvil. Piloto Córdoba/Málaga.
Build reproducible: Python 3 (biblioteca estándar); no dependencias externas.
 
```sh
python3 build.py
python3 -m unittest discover -s tests -v
```
 
`dist/` contiene salida estática. Toda página y robots.txt llevan noindex. No hay pago, cuentas, afiliación activa, analítica remota ni recogida de datos. El almacenamiento local solo guarda checks del equipo. Las ilustraciones SVG originales son editoriales y no representan trazados reales.
 
Datos en src/catalog.json. Enlaces de fuente oficial por guía, páginas públicas de operadores; no se presenta a ninguno como socio, verificado por registro o patrocinado. Antes de publicación pública: revisión legal/titular, alta comercial y de afiliación, contactos, registro y permisos, dominio existente, QA, modificación explícita de noindex y política de lanzamiento. No desplegar al dominio hasta que estos requisitos estén resueltos.
 
El proyecto web no toca ramas, código ni compilación de la aplicación. La web actual del repositorio GitHub queda preservada; su eventual sustitución debe cambiar exclusivamente la salida web y su workflow.
