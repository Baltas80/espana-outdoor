# Auditoría web de producción · 2 de enero de 2027

## Resultado y cambios
- Navegación móvil y tableta: el acceso a profesionales desaparecía en 320, 390, 768 y 1024 px. Ahora está dentro del menú desplegable, con cierre por Escape, foco visible y objetivos táctiles de al menos 44 px.
- La portada mostraba 27 tarjetas antes de los destinos. Se ordenó el flujo para las ocho provincias, se hizo visible la propuesta para empresas/municipios y se paginaron las guías (ocho iniciales, acceso al catálogo completo).
- Turismo activo: se integraron los 92 registros de la categoría OpenRTA en las ocho provincias con buscador propio, sin confundirlos con las ocho fichas editoriales. El inventario rural conserva los 18.326 registros; los 785 municipios andaluces enlazan con servicios del municipio.
- Rendimiento: 11 JPEG existentes optimizados; dos fotografías adicionales licenciadas (Almería y Cádiz). Se mantienen las ilustraciones identificadas en otras provincias por restricciones de Wikimedia. Sin fuentes remotas, publicidad, analítica externa ni dependencias de ejecución.
- Conversiones: planes explicados con transparencia; botón de correo que solo abre un borrador local tras una acción explícita. No se envían formularios ni se procesan cobros.
- SEO: rutas internas limpias coinciden con la URL canónica Cloudflare; etiquetas Open Graph y Twitter para páginas indexables.
- Seguridad: CSP estricta, HSTS, sin código inline, sin transmisión automática de datos. Se preserva el flujo legal cifrado y catálogo de rutas.
- Enlaces externos: 55 destinos únicos revisados inicialmente. El cliente Python no pudo verificar varios por problemas TLS/DNS o espera; no se confunde con un enlace roto. La comprobación HTTPS con Windows logró 6/8 webs editoriales; las dos con fallo DNS se contrastaron con fuentes oficiales y conservan enlace alternativo institucional.
- Pruebas: 16 unittest y 2 Node; navegador local con 5 anchos (320, 390, 768, 1024, 1440), sin desbordamientos ni imágenes rotas observadas. Menú móvil, Escape, 8 guías iniciales, mostrar más, Cádiz, favoritos, filtro Sevilla del registro, municipio Zuheros y validación de consulta. La versión de prueba usa identidad sintética.
- No se tocó la app ni la rama principal. No se afirma una certificación WCAG completa ni un resultado de velocidad de laboratorio no medido.

## Operación
La rama autorizada web/pilot-2027 despliega solamente la web en Cloudflare Pages tras las pruebas. No es necesario alterar DNS, correo ni secretos. Cualquier futuro envío comercial requiere permiso y canal verificable.
