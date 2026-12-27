const fs=require('fs'),assert=require('assert'),vm=require('vm');
const html=fs.readFileSync('dist-html/Reiatsu Atelie.html','utf8');
for(const m of html.matchAll(/<script>(.*?)<\/script>/gs))new vm.Script(m[1]);
const db=require('../app/guias.json');
assert(db.profissoes.every(x=>x[0]&&x[1]>=1&&x[2]>=0&&x[3]));
assert(db.areas.every(([a,b,c,d])=>a<=b&&c&&d));
async function smoke(){
 const $=id=>document.getElementById('gu'+id);
 const check=(v,msg)=>{if(!v)throw Error(msg)};
 try{
 setMode('items');
 document.querySelector('[data-guidebook="craft"]').click();
 check($('').open&&$('List').children.length===20,'craft');
 $('Next').click();check($('Count').textContent.startsWith('21'),'page');
 $('Prof').value='Pesca';$('Level').value='1';$('Q').value='farinha';$('Q').oninput();
 check($('List').textContent.includes('Isca de Minhoca'),'search');
 const box=$('List').querySelector('.batch'), qty=box.querySelector('input');
 box.open=true;qty.value='9';qty.dispatchEvent(new Event('input',{bubbles:true}));
 check(box.textContent.includes('3 lotes · 6 XP')&&box.textContent.includes('12× Isca')&&box.textContent.includes('3× Farinha'),'batch');
 box.querySelector('[data-material]').click();
 check(document.getElementById('infoBox').textContent.includes('Farinha de Osso'),'material');
 document.getElementById('infoX').click();await new Promise(r=>setTimeout(r,60));
 check($('').open&&qty.value==='9'&&box.open,'return');
 for(const bad of ['0','1.5','1000000','']){
   qty.value=bad;qty.dispatchEvent(new Event('input',{bubbles:true}));
   check(box.textContent.includes('Informe um inteiro'),'invalid '+bad);
 }
 $('Prof').value='Fogo';$('Level').value='';$('Q').value='cinza espiritual';$('Q').oninput();
 const multi=[...$('List').querySelectorAll('.batch')].filter(b=>b.querySelector('select').options.length>1);
 check(multi.length===4,'multiple');
 for(const b of multi){
   b.open=true;const choice=b.querySelector('select');choice.value='1';
   b.querySelector('input').value='7';choice.dispatchEvent(new Event('input',{bubbles:true}));
   check(b.querySelector('output').textContent.includes('7× Cinza Espiritual'),'ash');
 }
 $('Route').click();
 for(const opt of [...$('Prof').options].slice(1)){
   $('Prof').value=opt.value;$('Level').value='15';$('Level').oninput();
   check($('List').textContent.includes('Etapa atual')&&$('List').textContent.includes(opt.value),opt.value);
 }
 $('Route').click();
 $('Close').click();setMode('level');
 document.querySelector('[data-guidebook="areas"]').click();
 check($('').open&&$('Prof').hidden,'areas');
 $('Level').value='';$('Q').value='demi-hollow';$('Q').oninput();
 check($('List').textContent.includes('Demi-Hollow'),'foe');
 $('Close').click();document.body.textContent='GUIAS_OK';
 }catch(e){document.body.textContent='GUIAS_ERROR '+e.message}
}
fs.writeFileSync('dist-html/auditoria/test.html',html.replace('</body>','<script>window.addEventListener("load",'+smoke.toString()+')</script></body>'));
