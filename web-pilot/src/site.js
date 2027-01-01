"use strict";
const menu=document.querySelector('[data-menu]');
if(menu){menu.addEventListener('click',()=>{const nav=document.querySelector('#navlinks');const open=nav.classList.toggle('open');menu.setAttribute('aria-expanded',String(open));});}
const normalize=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').trim().toLowerCase();
const search=document.querySelector('#guideSearch');
if(search){
 const province=document.querySelector('#province'),kind=document.querySelector('#kind'),cards=[...document.querySelectorAll('[data-guide]')],result=document.querySelector('#resultCount'),empty=document.querySelector('#empty');
 function filter(){const q=normalize(search.value),p=province.value,k=kind.value;let count=0;for(const card of cards){const ok=(!q||normalize(card.dataset.guide).includes(q))&&(!p||card.dataset.province===p)&&(!k||card.dataset.kind===k);card.hidden=!ok;if(ok)count++;}result.textContent=count===1?'1 guía encontrada':count+' guías encontradas';empty.hidden=count!==0;}
 const initial=new URLSearchParams(location.search); if([...province.options].some(o=>o.value===initial.get('provincia')))province.value=initial.get('provincia');if([...kind.options].some(o=>o.value===initial.get('actividad')))kind.value=initial.get('actividad');
 for(const el of [search,province,kind])el.addEventListener(el===search?'input':'change',filter);
 document.querySelector('#resetFilter').addEventListener('click',()=>{search.value='';province.value='';kind.value='';filter();search.focus();}); filter();
}
const checklist=document.querySelector('.checklist');
if(checklist){
 const checks=[...checklist.querySelectorAll('input[type=checkbox]')],count=document.querySelector('#checkCount');const key='eo-checklist-v1';
 function update(){count.textContent=checks.filter(i=>i.checked).length+' de '+checks.length+' preparados';try{localStorage.setItem(key,JSON.stringify(checks.map(i=>i.checked)))}catch{}}
 try{const saved=JSON.parse(localStorage.getItem(key)||'[]');checks.forEach((i,n)=>i.checked=saved[n]===true)}catch{}
 checks.forEach(i=>i.addEventListener('change',update));document.querySelector('#resetChecklist').addEventListener('click',()=>{checks.forEach(i=>i.checked=false);update()});update();
}
