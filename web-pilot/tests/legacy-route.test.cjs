const test=require('node:test');
const assert=require('node:assert/strict');
const {findRoute,safeLink}=require('../legacy-route.js');
test('preserves exact existing route bookmark',()=>{
 const route={id:'pr-mu-57',name:'Sendero del Valle de Leiva'};
 assert.equal(findRoute({routes:[route]},'pr-mu-57'),route);
 assert.equal(findRoute({routes:[route]},'PR-MU-57'),null);
});
test('links allow HTTPS without embedded credentials only',()=>{
 assert.equal(safeLink('https://centrodedescargas.cnig.es/CentroDescargas/senderos-fedme'),'https://centrodedescargas.cnig.es/CentroDescargas/senderos-fedme');
 for (const raw of ['javascript:alert(1)','http://example.invalid','https://user:pass@example.invalid','//example.invalid','']) assert.equal(safeLink(raw),null);
});
