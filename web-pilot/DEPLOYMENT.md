# Deployment and migration

The existing website remains in `site/` on main. Existing GitHub Pages deployment uses `.github/workflows/web-pages.yml` and the domain is preserved in `site/CNAME` and root `CNAME`. This pilot does not alter that site or the mobile project.

The pilot is built with `python3 web-pilot/build.py` and outputs `web-pilot/dist/`. Branch-only CI checks the source, internal links, publication protections and JavaScript syntax; its artifact is a private-validation build only, not a website deployment.

## Production change checklist

- Complete and review the actual controller/operator identification, contact channel, privacy, terms, cookie posture, affiliation agreements and disclosure. Confirm business listings against the register where applicable; no paid promotion without actual commercial arrangements.
- Prepare a production configuration, remove the noindex lock as an explicit launch decision, and generate real canonical URLs, sitemap and robots.txt. Ensure no private preview URL or test content is exposed.
- Preserve the current `site/` as the legacy web source. Switch only the web Pages workflow build/output to the validated pilot; preserve custom domain and Pages configuration, retain rollback commit. Do not edit the mobile code or trigger app workflows. Existing generic CI/security launch mobile work for pull requests to main, so do not open a PR or merge to main while mobile work is paused without a web-only deployment strategy approved by the owner.
- Verify the live HTTPS domain, representative guide links, mobile layout, accessibility, search, data handling, no unwanted tracking and indexability. Roll back to the existing legacy deployment on material failure.

The pilot has no checkout and no actual affiliate tracking. Direct external links only. No public deployment has occurred.

## Estrategia de publicación exclusivamente web (preparación)

La acción existente Deploy España Outdoor Web ya tiene workflow_dispatch en main y despliegue en el entorno github-pages. Una vez aprobada y completada la versión pública se puede preparar una variante del mismo workflow en web/pilot-2027 que solo construya la salida web, copie el CNAME actual, ejecute las pruebas y despliegue mediante actions/deploy-pages. Despachar manualmente esa variante desde la rama web solo si GitHub Pages y la protección del entorno autorizan esa rama; no modificar protecciones ni la configuración de main sin aprobación. Si la protección solo admite main, estudiar una estrategia independiente de despliegue que conserve DNS y evite CI móvil, o solicitar autorización para una excepción específica. No ejecutar el despliegue hasta comprobar identificación/titular, correo y condiciones, consentimiento, canonical, sitemap y robots, y verificar rollback a la versión anterior. Los datos personales de configuración no deben guardarse en el repositorio público.

La rama de pruebas debe seguir siendo solo web y seguir bloqueando --public hasta que se complete la configuración de producción. No cambiar main, la app, servicios ni workflows móviles.

