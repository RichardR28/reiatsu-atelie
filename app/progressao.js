function updatePlan(rebuild=false){
 const form=TD.find(f=>f.id===tvf), nodes=TV[tvf][tva].nodes.slice().sort((a,b)=>a.at-b.at);
 const mode=$('planMode').value, kit=mode==='kit', school=$('planSchool');
 const level=Math.min(100,Math.max(1,Math.floor(+$('planLevel').value||1)));
 const norm=x=>String(x).normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
 const terms=norm($('planSearch').value.trim()).split(/\s+/);
 const matches=parts=>terms.every(t=>norm(parts.join(' ')).includes(t));
 school.hidden=kit;
 if(rebuild){
   const old=school.value;
   school.replaceChildren(new Option('Todas as escolas',''));
   for(const s of [...new Set(nodes.map(n=>n.tl))].sort())school.add(new Option(s,s));
   if([...school.options].some(o=>o.value===old))school.value=old;
 }
 const card=(title,label,lines)=>`<details><summary>${esc(title)}<small>${esc(label)}</small></summary>${lines.filter(Boolean).map(x=>'<p>'+esc(x)+'</p>').join('')}</details>`;
 let cards, summary;
 if(kit){
   cards=Object.values(form.sk).filter(s=>matches([s.n,s.en,s.o,s.y,s.full,form.stl[s.st]])).map(s=>
     card(s.n,[form.stl[s.st],s.cost!==''?'Custo '+s.cost:'',s.cd!==''?'Recarga '+s.cd+' s':''].filter(Boolean).join(' · '),[s.full||s.o,s.y]));
   summary=form.nome+' · Habilidades da forma';
 }else{
   const pts=nodes.filter(n=>n.at<=level).reduce((sum,n)=>sum+n.cost,0);
   const next=nodes.find(n=>n.at>level);
   summary=`Nível ${level} · ${pts} pontos na rota`+(pts>level?' · '+(pts-level)+' pontos além dos níveis':'')+(next?' · Próxima escolha no nível '+next.at+': '+next.n:' · Fim da rota');
   cards=nodes.filter(n=>(mode==='all'||(mode==='now'?n.at<=level:n.at>level))&&(!school.value||school.value===n.tl)&&matches([n.n,n.kind,n.tl,n.d,n.why,unl(n.id)])).map(n=>
     card('Nv '+n.at+' · '+n.n,[n.tl,n.kind,n.cost+' pt',n.extra?'Extra':'Principal'].join(' · '),[unl(n.id),n.why,n.d,CB[n.id]?.d]));
 }
 $('planStats').textContent=summary+' · '+cards.length+' resultado(s)';
 $('planRows').innerHTML=cards.join('')||'Nenhum resultado. Ajuste o nível, a busca ou a escola.';
 $('planRows').scrollTop=0;
}
for(const id of ['planMode','planLevel','planSchool','planSearch'])$(id).addEventListener('input',()=>updatePlan());
$('planLevel').addEventListener('change',e=>{e.target.value=Math.max(1,Math.min(100,Math.floor(+e.target.value||1)));updatePlan()});
