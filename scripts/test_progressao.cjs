const fs=require('fs'),vm=require('vm'),assert=require('assert');
const page=fs.readFileSync('dist-html/Reiatsu Atelie.html','utf8');
const guide=Buffer.from(page.match(/const BUILDS_B64='([^']+)'/)[1],'base64').toString();
const code=guide.match(/<script>(.*?)<\/script>/s)[1];
new vm.Script(code);
assert(code.includes('updatePlan(true)'));
const forms=JSON.parse(code.match(/^const D=(.*?);?\r?$/m)[1]);
const trees=JSON.parse(code.match(/^const TV=(.*?);?\r?$/m)[1]);
for(const f of forms){
 assert(f.stl && f.sk && trees[f.id]);
 for(const v of Object.values(trees[f.id])){
   assert(v.nodes.length && v.nodes.every(x=>Number.isFinite(x.cost)&&Number.isFinite(x.at)));
 }
}
function exercise(){
 try{
 let count=0;
 for(const f of TD){
   tvf=f.id;
   for(const k of Object.keys(TV[tvf])){
     tva=k;$('planMode').value='all';updatePlan(true);
     if($('planRows').children.length!==TV[tvf][k].nodes.length)throw Error(tvf+k);
     count++;
   }
   $('planMode').value='kit';updatePlan();
   if($('planRows').children.length!==Object.keys(f.sk).length)throw Error(f.id);
 }
 tva='boss';showTrees('lobos');
 $('planMode').value='now';$('planSearch').value='cero';$('planSearch').dispatchEvent(new Event('input'));
 if(!$('planRows').textContent.includes('Cero'))throw Error('busca');
 $('planMode').value='next';$('planLevel').value=100;updatePlan();
 if($('planRows').children.length)throw Error('limite');
 document.body.textContent='TREE_OK '+count;
 }catch(e){document.body.textContent='TREE_ERROR '+e.message}
}
fs.writeFileSync('dist-html/auditoria/tree.html',guide.replace(/}\s*<\/script>/,';('+exercise.toString()+')()}</script>'));
