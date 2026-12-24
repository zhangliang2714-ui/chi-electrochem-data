
const collection=JSON.parse(document.getElementById('collection').textContent);
let collectionIndex=0;
const picker=document.getElementById('chart-select');
function collectionLabel(q){return q.name;}
collection.forEach((q,i)=>picker.add(new Option(collectionLabel(q),i)));
picker.onchange=()=>{collection[collectionIndex]=structuredClone(p);collectionIndex=Number(picker.value);p=structuredClone(collection[collectionIndex]);past.length=0;future.length=0;refresh();};
function saveCollection(){
 collection[collectionIndex]=structuredClone(p);
 const doc=document.documentElement.cloneNode(true);
 doc.querySelector('#collection').textContent=JSON.stringify(collection).replaceAll('<','\\u003c');
 doc.querySelector('#project').textContent=JSON.stringify(collection[0]).replaceAll('<','\\u003c');
 doc.querySelector('#chart-select').innerHTML='';
 doc.querySelector('#plot').innerHTML='';
 for(const id of ['props','colors','table'])doc.querySelector('#'+id).innerHTML='';
 const blob=new Blob(['<!doctype html>',doc.outerHTML],{type:'text/html;charset=utf-8'});
 const a=document.createElement('a');a.download='CHI_Figures_edited.html';a.href=URL.createObjectURL(blob);a.click();setTimeout(()=>URL.revokeObjectURL(a.href),30000);saved();
}
document.getElementById('save-collection').onclick=saveCollection;
document.getElementById('portable').textContent='保存全部可编辑网页';
document.getElementById('portable').onclick=saveCollection;
