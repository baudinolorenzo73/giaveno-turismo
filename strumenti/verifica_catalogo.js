// Verifica locale del formato backup e della conservazione degli archivi.
const fs=require('node:fs');
const vm=require('node:vm');
const assert=require('node:assert/strict');
const path=require('node:path');
const root=path.resolve(__dirname,'..');
const html=fs.readFileSync(path.join(root,'index.html'),'utf8');
const inline=[...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(x=>x[1]);
for(const js of inline)new vm.Script(js,{filename:'index.html inline'});
class Storage{
  constructor(){this.data=new Map();this.failKey='';}
  getItem(k){return this.data.has(k)?this.data.get(k):null;}
  setItem(k,v){if(k===this.failKey)throw new Error('QuotaExceededError');this.data.set(k,String(v));}
  removeItem(k){this.data.delete(k);}
}
const storage=new Storage();
const ctx=vm.createContext({localStorage:storage,document:{addEventListener(){}},window:{},
  esc:x=>String(x??''),norm:x=>String(x).toLowerCase(),gvLink:()=>'',gvPreview:()=>{},
  iso:d=>d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0'),
  daIso:s=>{const [y,m,d]=s.split('-').map(Number);return new Date(y,m-1,d);}});
vm.runInContext(fs.readFileSync(path.join(root,'catalogo.js'),'utf8'),ctx);
const source=html.slice(html.indexOf('function verificaBackup('),html.indexOf('function importa('));
vm.runInContext(source,ctx);
const call=(name,arg)=>vm.runInContext(name+'('+JSON.stringify(arg)+')',ctx);
const old={app:'giaveno-turismo',versione:1,eventi:[{id:'e1',titolo:'Evento',data:'2026-12-20'}],
  manuali:[{id:'m1',linea:'X',dir:'da',luogo:'Trana',giorni:[1,1,1,1,1,0,0],orari:[480]}],
  posizioni:{'fermata-1':[45.04,7.35]}};
assert.match(call('ripristinaBackup',old),/1 eventi/);
assert.equal(storage.getItem('gv_luoghi'),null);
assert.equal(JSON.parse(storage.getItem('gv_manuali')).length,1);
assert.deepEqual(JSON.parse(storage.getItem('gv_pos'))['fermata-1'],[45.04,7.35]);
assert.match(call('ripristinaBackup',{app:'giaveno-turismo',eventi:old.eventi,manuali:old.manuali}),/già presenti saltate/);
const place={id:'p1',categoria:'parcheggio',nome:'P1',comune:'Giaveno',indirizzo:'Centro',descrizione:'',url:'',fonte:'sportello',verificato:'2026-12-17'};
const updated={...place,nome:'Nome da backup'};
storage.setItem('gv_luoghi',JSON.stringify([place]));
const next={...old,eventi:[old.eventi[0],{id:'e2',titolo:'Altro',data:'2026-12-21'}],luoghi:[updated,{...place,id:'p2',nome:'P2'}]};
assert.match(call('ripristinaBackup',next),/1 schede del repertorio/);
assert.equal(JSON.parse(storage.getItem('gv_luoghi')).find(x=>x.id==='p1').nome,'P1');
assert.equal(JSON.parse(storage.getItem('gv_luoghi')).length,2);
const before=new Map(storage.data);
assert.throws(()=>call('ripristinaBackup',{...next,luoghi:[{...place,id:'bad',url:'javascript:alert(1)'}]}),/non valida/);
assert.deepEqual(storage.data,before);
storage.failKey='gv_luoghi';
assert.throws(()=>call('ripristinaBackup',{...next,eventi:[...next.eventi,{id:'e3',titolo:'Terzo',data:'2026-12-22'}],luoghi:[...next.luoghi,{...place,id:'p3',nome:'P3'}]}),/ripristinato/);
storage.failKey='';
assert.deepEqual(storage.data,before);
console.log('OK: sintassi inline, backup precedente, importazione, conflitti, validazione e rollback.');
