"use strict";
document.documentElement.classList.add("js");
const menu=document.querySelector('[data-menu]'),nav=document.querySelector('#navlinks');
if(menu&&nav){
 const close=()=>{nav.classList.remove('open');menu.setAttribute('aria-expanded','false');};
 menu.addEventListener('click',()=>{const open=nav.classList.toggle('open');menu.setAttribute('aria-expanded',String(open));});
 nav.addEventListener('click',e=>{if(e.target.closest('a'))close();});
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&nav.classList.contains('open')){close();menu.focus();}});
 document.addEventListener('click',e=>{if(nav.classList.contains('open')&&!e.target.closest('.nav'))close();});
 matchMedia('(max-width:1080px)').addEventListener('change',close);
 const current=location.pathname.replace(/\.html$/,'').replace(/\/$/,'')||'/';
 for(const a of nav.querySelectorAll('a')){const u=new URL(a.href,location.href);if(!u.hash&&(u.pathname.replace(/\.html$/,'').replace(/\/$/,'')||'/')===current)a.setAttribute('aria-current','page');}
}
const normalize=s=>String(s??'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').trim().toLowerCase();
const search=document.querySelector('#guideSearch');
if(search){
 const province=document.querySelector('#province'),kind=document.querySelector('#kind'),cards=[...document.querySelectorAll('[data-guide]')],result=document.querySelector('#resultCount'),empty=document.querySelector('#empty'),more=document.querySelector('#showMoreGuides');
 const batch=8;let shown=batch;
 function filter(){const q=normalize(search.value),p=province.value,k=kind.value,only=document.querySelector('#savedFilter')?.getAttribute('aria-pressed')==='true';
  const matches=cards.filter(card=>(!q||normalize(card.dataset.guide).includes(q))&&(!p||card.dataset.province===p)&&(!k||card.dataset.kind===k)&&(!only||(typeof saved!=='undefined'&&saved.has(card.querySelector('[data-save]')?.dataset.save))));
  const visible=new Set(matches.slice(0,shown));for(const card of cards)card.hidden=!visible.has(card);
  result.textContent=matches.length>visible.size?'Mostrando '+visible.size+' de '+matches.length+' guías':matches.length+(matches.length===1?' guía encontrada':' guías encontradas');empty.hidden=matches.length!==0;
  if(more){more.hidden=matches.length<=shown;more.textContent='Mostrar más guías ('+(matches.length-visible.size)+')';}
 }
 function reset(){shown=batch;filter();}
 const initial=new URLSearchParams(location.search);if([...province.options].some(o=>o.value===initial.get('provincia')))province.value=initial.get('provincia');if([...kind.options].some(o=>o.value===initial.get('actividad')))kind.value=initial.get('actividad');
 for(const el of [search,province,kind])el.addEventListener(el===search?'input':'change',reset);
 document.querySelector('#resetFilter').addEventListener('click',()=>{search.value='';province.value='';kind.value='';document.querySelector('#savedFilter')?.setAttribute('aria-pressed','false');reset();search.focus();});
 more?.addEventListener('click',()=>{const previous=new Set(cards.filter(c=>!c.hidden));shown+=batch;filter();if(more.hidden)cards.find(c=>!c.hidden&&!previous.has(c))?.querySelector('h3 a')?.focus();});
 filter();
}
const checklist=document.querySelector('.checklist');
if(checklist){
 const checks=[...checklist.querySelectorAll('input[type=checkbox]')],count=document.querySelector('#checkCount');const key='eo-checklist-v1';
 function update(){count.textContent=checks.filter(i=>i.checked).length+' de '+checks.length+' preparados';try{localStorage.setItem(key,JSON.stringify(checks.map(i=>i.checked)))}catch{}}
 try{const saved=JSON.parse(localStorage.getItem(key)||'[]');checks.forEach((i,n)=>i.checked=saved[n]===true)}catch{}
 checks.forEach(i=>i.addEventListener('change',update));document.querySelector('#resetChecklist').addEventListener('click',()=>{checks.forEach(i=>i.checked=false);update()});update();
}

/* Saved guides and local-only request drafting */
const SAVE_KEY='eo-saved-guides-v1';
let saved=new Set();
try{saved=new Set(JSON.parse(localStorage.getItem(SAVE_KEY)||'[]').filter(x=>typeof x==='string'))}catch{}
const savedOnly=document.querySelector('#savedFilter');
function syncSaved(){
 for(const button of document.querySelectorAll('[data-save]')){
  const yes=saved.has(button.dataset.save);
  button.setAttribute('aria-pressed',String(yes));button.textContent=yes?'♥ Guardada':'♡ Guardar';
 }
 if(savedOnly)savedOnly.textContent='♡ Mis guías guardadas ('+saved.size+')';
}
for(const button of document.querySelectorAll('[data-save]'))button.addEventListener('click',()=>{
 const key=button.dataset.save;if(saved.has(key))saved.delete(key);else saved.add(key);
 try{localStorage.setItem(SAVE_KEY,JSON.stringify([...saved]))}catch{}
 syncSaved();if(savedOnly&&savedOnly.getAttribute('aria-pressed')==='true')search?.dispatchEvent(new Event('input'));
});
if(savedOnly)savedOnly.addEventListener('click',()=>{savedOnly.setAttribute('aria-pressed',String(savedOnly.getAttribute('aria-pressed')!=='true'));search?.dispatchEvent(new Event('input'));});
syncSaved();
const opSearch=document.querySelector('#opSearch');
if(opSearch){const opProvince=document.querySelector('#opProvince');const operators=[...document.querySelectorAll('[data-operator]')];function opFilter(){let n=0;operators.forEach(el=>{const ok=(!opProvince.value||el.dataset.opProvince===opProvince.value)&&normalize(el.dataset.operator).includes(normalize(opSearch.value));el.hidden=!ok;if(ok)n++;});document.querySelector('#opCount').textContent=n+(n===1?' empresa encontrada':' empresas encontradas');document.querySelector('#opEmpty').hidden=n!==0;}opSearch.addEventListener('input',opFilter);opProvince.addEventListener('change',opFilter);document.querySelector('#opReset').addEventListener('click',()=>{opSearch.value='';opProvince.value='';opFilter();opSearch.focus()});opFilter();}
const requestBtn=document.querySelector('#downloadRequest'),mailBtn=document.querySelector('#mailRequest');
function draftRequest(){
 const name=document.querySelector('#requestName').value.trim(),web=document.querySelector('#requestWeb').value.trim(),town=document.querySelector('#requestTown').value.trim(),plan=document.querySelector('#requestPlan').value,st=document.querySelector('#requestStatus');
 if(!name||!town){st.textContent='Introduce el nombre y el municipio para preparar el borrador.';(name?document.querySelector('#requestTown'):document.querySelector('#requestName')).focus();return;}
 if(web){try{const u=new URL(web);if(u.protocol!=='https:'||u.username||u.password)throw new Error()}catch{st.textContent='Introduce una web válida que comience por https://.';document.querySelector('#requestWeb').focus();return;}}
 const content=['Solicitud de información · España Outdoor','', 'Nombre: '+name,'Web: '+(web||'No facilitada'),'Municipio/provincia: '+town,'Interés: '+plan,'','Borrador local. No constituye contratación ni consentimiento enviado a España Outdoor.'].join('\n');
  return content;
}
if(requestBtn)requestBtn.addEventListener('click',()=>{const content=draftRequest();if(!content)return;const st=document.querySelector('#requestStatus');const url=URL.createObjectURL(new Blob([content],{type:'text/plain;charset=utf-8'}));const a=document.createElement('a');a.href=url;a.download='solicitud-espana-outdoor.txt';document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),2000);st.textContent='Borrador descargado. No se ha remitido ningún dato.';
});
if(mailBtn)mailBtn.addEventListener('click',()=>{const content=draftRequest(),email=mailBtn.dataset.contact;if(!content)return;if(!/^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$/.test(email||''))return;const a=document.createElement('a');a.href='mailto:'+email+'?subject='+encodeURIComponent('Solicitud de información España Outdoor')+'&body='+encodeURIComponent(content);document.body.appendChild(a);a.click();a.remove();document.querySelector('#requestStatus').textContent='Se ha solicitado abrir tu cliente de correo. Revisa y envía el borrador tú mismo; esta web no ha transmitido datos.';});
const rtaSearch=document.querySelector('#rtaSearch');
if(rtaSearch){
 const rp=document.querySelector('#rtaProvince'),rc=document.querySelector('#rtaCategory'),list=document.querySelector('#rtaList'),count=document.querySelector('#rtaCount'),prev=document.querySelector('#rtaPrev'),next=document.querySelector('#rtaNext'),pageText=document.querySelector('#rtaPage');let records=[],pageNo=0;const limit=12;let ready=false;
 function node(tag,cls,value){const el=document.createElement(tag);if(cls)el.className=cls;if(value)el.textContent=value;return el;}
 function render(){if(!ready)return;const q=normalize(rtaSearch.value), matches=records.filter(r=>(!rp.value||r.province===rp.value)&&(!rc.value||r.category===rc.value)&&r.searchIndex.includes(q));
 const totalPages=Math.max(1,Math.ceil(matches.length/limit));pageNo=Math.min(pageNo,totalPages-1);count.textContent=matches.length.toLocaleString('es-ES')+(matches.length===1?' registro encontrado':' registros encontrados');list.replaceChildren();
 for(const r of matches.slice(pageNo*limit,(pageNo+1)*limit)){const card=node('article','rta-record');card.append(node('span','tag',r.category),node('h3','',r.name),node('p','',r.municipality+' · '+r.province),node('p','','Registro público: '+r.registration));const a=node('a','cardlink','Consultar registro oficial');a.href='https://www.juntadeandalucia.es/organismos/turismojusticiadesregulacionyadministracionlocal/areas/turismo/registro-turismo/open-rta.html';a.rel='noopener noreferrer';card.append(a);list.append(card);}
 if(!matches.length)list.append(node('p','small','No hay coincidencias. Cambia los filtros.'));
 pageText.textContent='Página '+(pageNo+1)+' de '+totalPages;prev.disabled=pageNo===0;next.disabled=pageNo>=totalPages-1;}
 function resetPage(){pageNo=0;render()}
 let rtaTimer;rtaSearch.addEventListener('input',()=>{clearTimeout(rtaTimer);rtaTimer=setTimeout(resetPage,120)});for(const el of [rp,rc])el.addEventListener('change',resetPage);document.querySelector('#rtaReset').addEventListener('click',()=>{rtaSearch.value='';rp.value='';rc.value='';resetPage();rtaSearch.focus()});prev.addEventListener('click',()=>{pageNo--;render()});next.addEventListener('click',()=>{pageNo++;render()});
 const source=rtaSearch.dataset.source==='active-directory.json'?'active-directory.json':'rta-directory.json';const params=new URLSearchParams(location.search);if(params.get('q'))rtaSearch.value=params.get('q');
 fetch('/assets/'+source,{credentials:'same-origin'}).then(r=>{if(!r.ok)throw Error('Registro no disponible');return r.json()}).then(data=>{records=data.records.map(r=>({...r,searchIndex:normalize([r.name,r.municipality,r.registration].join(' '))}));for(const c of [...new Set(data.coverage.filter(c=>c.status==='complete').map(c=>c.category))].sort((a,b)=>a.localeCompare(b,'es'))) {const option=node('option','',c);option.value=c;rc.append(option)}const initial=new URLSearchParams(location.search);for(const [el,key] of [[rp,'provincia'],[rc,'categoria']])if([...el.options].some(o=>o.value===initial.get(key)))el.value=initial.get(key);ready=true;render()}).catch(()=>{count.textContent='El registro no está disponible en este momento. Consulta la fuente oficial.'});
}


const munSearch=document.querySelector('#munSearch');
if(munSearch){
 const province=document.querySelector('#munProvince'),count=document.querySelector('#munCount'),list=document.querySelector('#munList'),prev=document.querySelector('#munPrev'),next=document.querySelector('#munNext'),pageText=document.querySelector('#munPage');
 const names=['','Álava','Albacete','Alicante','Almería','Ávila','Badajoz','Illes Balears','Barcelona','Burgos','Cáceres','Cádiz','Castellón','Ciudad Real','Córdoba','A Coruña','Cuenca','Girona','Granada','Guadalajara','Gipuzkoa','Huelva','Huesca','Jaén','León','Lleida','La Rioja','Lugo','Madrid','Málaga','Murcia','Navarra','Ourense','Asturias','Palencia','Las Palmas','Pontevedra','Salamanca','Santa Cruz de Tenerife','Cantabria','Segovia','Sevilla','Soria','Tarragona','Teruel','Toledo','Valencia','Valladolid','Bizkaia','Zamora','Zaragoza','Ceuta','Melilla'];
 let records=[],offset=0,ready=false;const perPage=12;
 function render(){if(!ready)return;const q=normalize(munSearch.value),selected=province.value,matching=records.filter(r=>(selected==='andalucia'?['04','11','14','18','21','23','29','41'].includes(r.province):!selected||r.province===selected)&&normalize(r.name+' '+r.code+' '+names[Number(r.province)]).includes(q));const pages=Math.max(1,Math.ceil(matching.length/perPage));offset=Math.min(offset,pages-1);count.textContent=matching.length.toLocaleString('es-ES')+(matching.length===1?' municipio':' municipios');list.replaceChildren();for(const r of matching.slice(offset*perPage,(offset+1)*perPage)){const card=document.createElement('article');card.className='mun-record';const h=document.createElement('h3');h.textContent=r.name;const p=document.createElement('p');p.textContent=names[Number(r.province)]+' · Código '+r.code;const label=document.createElement('span');label.className='tag';label.textContent=['04','11','14','18','21','23','29','41'].includes(r.province)?'Andalucía':'Inventario nacional';card.append(h,p,label);if(['04','11','14','18','21','23','29','41'].includes(r.province)){const a=document.createElement('a');a.className='cardlink';a.textContent='Servicios turísticos del municipio';a.href='/turismo-rural.html?provincia='+encodeURIComponent(names[Number(r.province)])+'&q='+encodeURIComponent(r.name)+'#registro-rural';card.append(a);}list.append(card)}if(!matching.length){const p=document.createElement('p');p.className='small';p.textContent='No hay municipios con estos filtros.';list.append(p);}pageText.textContent='Página '+(offset+1)+' de '+pages;prev.disabled=offset===0;next.disabled=offset>=pages-1;}
 function reset(){offset=0;render()}munSearch.addEventListener('input',reset);province.addEventListener('change',reset);document.querySelector('#munReset')?.addEventListener('click',()=>{munSearch.value='';province.value='andalucia';reset();munSearch.focus()});prev.addEventListener('click',()=>{offset--;render()});next.addEventListener('click',()=>{offset++;render()});
 fetch('/assets/municipalities.json').then(r=>{if(!r.ok)throw Error();return r.json()}).then(data=>{records=data.records;for(const code of [...new Set(records.map(r=>r.province))].sort((a,b)=>names[Number(a)].localeCompare(names[Number(b)],'es'))){const o=document.createElement('option');o.value=code;o.textContent=names[Number(code)];province.append(o)}ready=true;render()}).catch(()=>{count.textContent='No se ha podido cargar el inventario; consulta la fuente oficial.'});
}

