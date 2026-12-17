// Prova locale nel browser Edge/Chrome headless, senza toccare i dati dell'utente.
const fs=require('node:fs');
const os=require('node:os');
const path=require('node:path');
const http=require('node:http');
const {spawn}=require('node:child_process');
const assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..');
const browser=[
  'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
  'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe'
].find(fs.existsSync);
if(!browser)throw new Error('Edge/Chrome non trovato');
const mime={'.html':'text/html','.js':'text/javascript','.css':'text/css','.json':'application/json','.webmanifest':'application/manifest+json','.png':'image/png','.webp':'image/webp','.pdf':'application/pdf'};
const server=http.createServer((req,res)=>{
  const pathname=decodeURIComponent(new URL(req.url,'http://localhost').pathname);
  const file=path.resolve(root,'.'+(pathname==='/'?'/index.html':pathname));
  if(!file.startsWith(root+path.sep)&&file!==root){res.writeHead(403).end();return;}
  fs.readFile(file,(err,data)=>{if(err){res.writeHead(404).end();return;}res.writeHead(200,{'Content-Type':mime[path.extname(file)]||'application/octet-stream'}).end(data);});
});
const pause=ms=>new Promise(r=>setTimeout(r,ms));
async function main(){
  await new Promise(r=>server.listen(0,'127.0.0.1',r));
  const userDir=fs.mkdtempSync(path.join(os.tmpdir(),'giaveno-ui-'));
  const proc=spawn(browser,['--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check','--remote-debugging-port=0','--user-data-dir='+userDir,'about:blank'],{stdio:'ignore',windowsHide:true});
  let ws;
  try{
    const portFile=path.join(userDir,'DevToolsActivePort');
    for(let i=0;i<100&&!fs.existsSync(portFile);i++)await pause(100);
    if(!fs.existsSync(portFile))throw new Error('Browser non avviato');
    const port=Number(fs.readFileSync(portFile,'utf8').split(/\r?\n/)[0]);
    const tabs=await (await fetch('http://127.0.0.1:'+port+'/json/list')).json();
    const tab=tabs.find(x=>x.type==='page');
    ws=new WebSocket(tab.webSocketDebuggerUrl);
    await new Promise((ok,fail)=>{ws.addEventListener('open',ok,{once:true});ws.addEventListener('error',fail,{once:true});});
    let id=0;const pending=new Map(),errors=[];
    ws.addEventListener('message',e=>{const x=JSON.parse(e.data);if(x.id&&pending.has(x.id)){const p=pending.get(x.id);pending.delete(x.id);x.error?p.reject(Error(x.error.message)):p.resolve(x.result);}if(x.method==='Runtime.exceptionThrown')errors.push(x.params.exceptionDetails.text);});
    const send=(method,params={})=>new Promise((resolve,reject)=>{const n=++id;pending.set(n,{resolve,reject});ws.send(JSON.stringify({id:n,method,params}));});
    const evalJs=async expression=>{const r=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text);return r.result.value;};
    await send('Runtime.enable');await send('Page.enable');
    await send('Page.navigate',{url:'http://127.0.0.1:'+server.address().port+'/index.html'});
    for(let i=0;i<100;i++){if(await evalJs('Boolean(document.querySelector("#gv-catalogo"))'))break;await pause(100);}
    assert.equal(await evalJs('Boolean(document.querySelector("#gv-catalogo"))'),true);
    assert.equal(await evalJs('document.querySelectorAll(".gv-meteo-giorni a").length'),7);
    assert.equal(await evalJs('document.querySelector(".gv-meteo-cover").href'),'https://www.3bmeteo.com/meteo/giaveno');
    assert.equal(await evalJs('document.querySelectorAll(".gv-meteo-giorni a")[1].href'),'https://www.3bmeteo.com/meteo/giaveno/1');
    assert.equal(await evalJs('document.querySelectorAll(".gv-meteo-giorni a")[6].href'),'https://www.3bmeteo.com/meteo/giaveno/6');
    assert.equal(await evalJs('getComputedStyle(document.querySelector(".gv-meteo-preview iframe")).pointerEvents'),'none');
    assert.equal(await evalJs('GV_PERCORSO253.tracce.length'),2);
    assert.equal(await evalJs('GV_PERCORSO253.tracce.reduce((n,t)=>n+t.punti.length,0)'),3109);
    await evalJs('document.querySelector("[data-gv-line=\'1511\']").click()');
    assert.equal(await evalJs('document.querySelectorAll("path.gv-stop-1511").length'),130);
    assert.equal(await evalJs('document.querySelectorAll("path.gv-route-253").length'),0);
    assert.match(await evalJs('document.querySelector("#gv-gtt-count").textContent'),/130 fermate/);
    await evalJs('document.querySelector("#gv-gtt-search").value="Einaudi";document.querySelector("#gv-gtt-search").dispatchEvent(new Event("input",{bubbles:true}))');
    assert.match(await evalJs('document.querySelector("#gv-gtt-list").textContent'),/Einaudi/);
    await evalJs('document.querySelector("[data-gv-line=\'1086\']").click()');
    assert.equal(await evalJs('document.querySelectorAll("path.gv-stop-1086").length'),79);
    assert.equal(await evalJs('document.querySelectorAll("path.gv-stop-1511").length'),0);
    assert.match(await evalJs('document.querySelector("#gv-gtt-count").textContent'),/79 fermate/);
    await evalJs('document.querySelector("[data-gv-line=\'253\']").click()');
    assert.equal(await evalJs('document.querySelectorAll("path.gv-route-253-provisional").length'),2);
    assert.equal(await evalJs('document.querySelectorAll("path.gv-stop-253").length'),77);
    assert.match(await evalJs('document.querySelector("#gv-fermate253").textContent'),/provvisorio/);
    await evalJs('document.querySelector("[data-gv-poi=\'museo\']").click()');
    assert.match(await evalJs('gvTesto()'),/Museo comunale Alessandri\nUna visita dedicata.*Via XX Settembre 29/);
    assert.equal(await evalJs('gvTesto().includes("Via Francesco Marchini 1")'),false);
    await evalJs('document.querySelector("[data-gv=\'invia\']").click()');
    assert.match(await evalJs('document.querySelector("#testoinvia").value'),/Via XX Settembre 29/);
    await evalJs('document.querySelector("#invia [data-i=\'x\']").click()');
    assert.equal(await evalJs('GV_MATERIALI.brochure.length'),3);
    await evalJs('document.querySelector("[data-gv-brochure]").click()');
    assert.match(await evalJs('document.querySelector("#testoinvia").value'),/Brochure:/);
    await evalJs('document.querySelector("#invia [data-i=\'x\']").click()');
    await evalJs('document.querySelector("[data-tab=\'eventi\']").click()');
    assert.equal(await evalJs('document.querySelectorAll("[data-gv-event]").length'),12);
    assert.equal(await evalJs('document.querySelectorAll("#gv-eventi-pubblici section[aria-label^=\'Eventi di\']").length'),2);
    await evalJs('document.querySelector("[data-gv-event]").click()');
    assert.match(await evalJs('document.querySelector("#testoinvia").value'),/Fonte:/);
    await evalJs('document.querySelector("#invia [data-i=\'x\']").click();document.querySelector("[data-tab=\'oggi\']").click()');
    await evalJs('document.querySelector("[data-gv=\'testolibero\']").click()');
    assert.equal(await evalJs('document.querySelector("#testoinvia").value'),'');
    await evalJs('document.querySelector("#invia [data-i=\'x\']").click()');
    await evalJs('document.querySelector("[data-gvc=nuovo]").click()');
    assert.equal(await evalJs('Boolean(document.querySelector("#gvc-nome"))'),true);
    await evalJs('document.querySelector("#gvc-categoria").value="parcheggio";document.querySelector("#gvc-nome").value="Parcheggio prova";document.querySelector("#gvc-comune").value="Giaveno";document.querySelector("#gvc-descrizione").value="Posti disponibili da verificare";document.querySelector("[data-gvc=salva]").click()');
    assert.equal(await evalJs('JSON.parse(localStorage.getItem("gv_luoghi")).length'),1);
    await evalJs('document.querySelector("[data-gvc=modifica]").click();document.querySelector("#gvc-nome").value="Parcheggio prova aggiornato";document.querySelector("[data-gvc=salva]").click()');
    assert.equal(await evalJs('JSON.parse(localStorage.getItem("gv_luoghi"))[0].nome'),'Parcheggio prova aggiornato');
    await evalJs('document.querySelector("[data-gvc=scegli]").click()');
    assert.match(await evalJs('gvTesto()'),/Parcheggio prova aggiornato/);
    await evalJs('document.querySelector("#gvc-ricerca").value="inesistente";document.querySelector("#gvc-ricerca").dispatchEvent(new Event("input",{bubbles:true}))');
    assert.match(await evalJs('document.querySelector("#gvc-risultati").textContent'),/0 schede/);
    await evalJs('document.querySelector("#gvc-ricerca").value="giaveno";document.querySelector("#gvc-ricerca").dispatchEvent(new Event("input",{bubbles:true}))');
    assert.match(await evalJs('document.querySelector("#gvc-risultati").textContent'),/Parcheggio prova/);
    await send('Emulation.setDeviceMetricsOverride',{width:320,height:740,deviceScaleFactor:1,mobile:true});
    assert.equal(await evalJs('document.documentElement.scrollWidth<=document.documentElement.clientWidth'),true);
    assert.equal(await evalJs('Promise.race([navigator.serviceWorker.ready.then(()=>true),new Promise(r=>setTimeout(()=>r(false),10000))])'),true);
    await send('Network.enable');
    await send('Network.emulateNetworkConditions',{offline:true,latency:0,downloadThroughput:0,uploadThroughput:0});
    await send('Page.reload',{ignoreCache:true});
    for(let i=0;i<100;i++){if(await evalJs('Boolean(document.querySelector("#gv-catalogo"))'))break;await pause(100);}
    assert.equal(await evalJs('Boolean(document.querySelector("#gv-catalogo"))'),true);
    assert.equal(await evalJs('GV_PERCORSO253.tracce.length'),2);
    assert.equal(await evalJs('JSON.parse(localStorage.getItem("gv_luoghi")).length'),1);
    assert.equal(await evalJs('Promise.all(GV_MATERIALI.brochure.map(b=>fetch(b.file).then(r=>r.ok))).then(a=>a.every(Boolean))'),true);
    await evalJs('document.querySelector("#gvc-ricerca").value="aggiornato";document.querySelector("#gvc-ricerca").dispatchEvent(new Event("input",{bubbles:true}))');
    assert.match(await evalJs('document.querySelector("#gvc-risultati").textContent'),/Parcheggio prova aggiornato/);
    assert.deepEqual(errors,[]);
    console.log('OK: meteo per giorno, tre linee e fermate, invio, PDF offline, backup, 320 px; nessuna eccezione JavaScript.');
  }finally{if(ws)ws.close();proc.kill();server.close();await pause(300);try{fs.rmSync(userDir,{recursive:true,force:true});}catch{}}
}
main().catch(e=>{console.error(e);process.exitCode=1;server.close();});
