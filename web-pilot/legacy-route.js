/* Read-only compatibility for public /ruta.html?id= bookmarks. */
(function () {
  'use strict';
  function findRoute(payload, id) {
    return Array.isArray(payload.routes) ? payload.routes.find(item => item.id === id) || null : null;
  }
  function safeLink(raw) {
    try {
      const url = new URL(raw);
      return url.protocol === 'https:' && !url.username && !url.password ? url.href : null;
    } catch { return null; }
  }
  if (typeof module !== 'undefined') module.exports = { findRoute, safeLink };
  if (typeof document === 'undefined') return;
  const container = document.getElementById('legacy-route');
  if (!container) return;
  const id = new URLSearchParams(location.search).get('id');
  const status = document.getElementById('route-status');
  const add = (tag, text, target=container) => {
    const el = document.createElement(tag);
    el.textContent = text;
    target.appendChild(el);
    return el;
  };
  if (!id) { status.textContent = 'No se ha especificado una ruta.'; return; }
  fetch('/data/routes-catalog.json')
    .then(r => { if (!r.ok) throw Error('catalog unavailable'); return r.json(); })
    .then(payload => {
      const route = findRoute(payload, id);
      if (!route) { status.textContent = 'No se ha encontrado esa ficha histórica.'; return; }
      status.textContent = 'Ficha de referencia del catálogo anterior. Confirma la vigencia en la fuente oficial antes de salir.';
      add('h2', route.name || route.code);
      add('p', [route.code, route.locality, route.province, route.community].filter(Boolean).join(' · '));
      const metrics = add('ul', '');
      [['Distancia', route.distance_km == null ? null : route.distance_km + ' km'],
       ['Desnivel positivo', route.ascent_m == null ? null : route.ascent_m + ' m'],
       ['Desnivel negativo', route.descent_m == null ? null : route.descent_m + ' m'],
       ['Duración', route.duration]].forEach(([name, value]) => { if (value != null) add('li', name + ': ' + value, metrics); });
      add('p', 'Fuente: ' + (route.source_name || 'Catálogo anterior') + ' · Fecha del índice: ' + (payload.generated_at || payload.last_verified || 'sin fecha'));
      [[route.source_url, 'Consultar ficha de origen'], [route.catalog_url, 'Consultar catálogo oficial'], [route.download_url, 'Descargar desde la fuente oficial']].forEach(([raw,label]) => {
        const href = safeLink(raw);
        if (!href) return;
        const p = add('p','');
        const a = add('a',label,p);
        a.href=href; a.rel='noopener noreferrer';
      });
      const attribution = add('details','');
      add('summary','Fuentes y licencias',attribution);
      (payload.sources || []).forEach(source => {
        const p = add('p', [source.name,source.license].filter(Boolean).join(' · '), attribution);
        const href = safeLink(source.catalog_url || source.listing_url || source.url);
        if (href) { const a=add('a',' Consultar fuente',p); a.href=href; a.rel='noopener noreferrer'; }
      });
    })
    .catch(() => { status.textContent = 'No se ha podido cargar el catálogo anterior. Consulta las guías nuevas y vuelve a intentarlo.'; });
})();
