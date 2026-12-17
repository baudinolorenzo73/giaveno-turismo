'use strict';
let gvMap = null, gvGroup = null, gvLinea = '', gvDate = '', gvDir = 'da';
let gvScheda = new Set(['centro']);
const gv253Dati=window.GV_MAPPA253||{fermate:[],tratti:[]};
const gv253Percorso=window.GV_PERCORSO253||{tracce:[]};
const gv253Fermate=new Map(gv253Dati.fermate.map(x=>[x.id,x]));
let gv253Marcatori=new Map(),gv253Ricerca='';
let gvGttMarcatori=new Map(),gvGttRicerca='';
const GV_OSM = 'https://tile.openstreetmap.org/{z}/{x}/{y}.png';
const GV_PIEMONTE = 'https://geomap.reteunitaria.piemonte.it/mapproxy/service';
const GV_METEO = 'https://www.3bmeteo.com/moduli_esterni/localita_7_giorni_compatto/3130/ffffff/14213d/364152/ffffff/it/0/1';
const GV_METEO_SITO = 'https://www.3bmeteo.com/meteo/giaveno';
const GV_INFO = 'https://turismotorino.org/it/visita/pianifica-la-tua-visita/uffici-del-turismo/giaveno-ufficio-del-turismo';
const GV_VISITA = 'https://www.comune.giaveno.to.it/it-it/vivere-il-comune';
const GV_NEWS = 'https://www.comune.giaveno.to.it/it-it/novita';
const GV_LUOGHI = [
 {id:'centro',titolo:'Centro di Giaveno',dettaglio:'Un giro a piedi nel centro, con partenza da Piazza San Lorenzo. Per informazioni: Ufficio del Turismo, Piazza San Lorenzo 34.',url:GV_INFO},
 {id:'fontane',titolo:'Percorso delle Fontane',dettaglio:'Dal Mascherone in Piazza Papa Giovanni XXIII al centro storico, passando per Piazza Molines.',url:'https://www.visitgiaveno.it/percorso-fontane/'},
 {id:'museo',titolo:'Museo comunale Alessandri',dettaglio:'Una visita dedicata all’artista Lorenzo Alessandri. Via XX Settembre 29; verifica apertura e prenotazione prima di partire.',url:'https://www.visitgiaveno.it/museo-alessandri/'},
 {id:'natura',titolo:'Passeggiate in Val Sangone',dettaglio:'Spunti per camminare, tra cui il Sentiero dei Semplici. Verifica condizioni, segnaletica e indicazioni aggiornate.',url:'https://www.valsangonebikeadventure.it/attivita-2026/esperienze-walk/'},
 {id:'eventi',titolo:'Eventi e luoghi del Comune',dettaglio:'Consulta le date del calendario comunale e gli avvisi prima di organizzare la visita.',url:GV_VISITA}
];
const GV_COLOR = {'1511':'#0756b8','1086':'#087b45','253':'#d4480b'};
const GV_LABEL = {'1511':'GTT','1086':'GTT','253':'Cavourese'};
const gvLink=(url,label)=>'<a href="'+esc(url)+'" target="_blank" rel="noopener noreferrer">'+esc(label)+'</a>';
const gvToday=()=>new Intl.DateTimeFormat('sv-SE',{timeZone:'Europe/Rome',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date());
function gvMeteoGiorni(){
  const oggi=new Date(gvToday()+'T12:00:00Z');
  const formato=new Intl.DateTimeFormat('it-IT',{weekday:'short',day:'numeric',month:'short',timeZone:'UTC'});
  return '<div class="gv-meteo-giorni" aria-label="Previsioni meteo per giorno">'+Array.from({length:7},(_,i)=>{
    const d=new Date(oggi);d.setUTCDate(d.getUTCDate()+i);
    const label=(i===0?'Oggi':i===1?'Domani':formato.format(d))+' · '+d.toLocaleDateString('it-IT',{day:'numeric',month:'numeric',timeZone:'UTC'});
    const url=GV_METEO_SITO+(i?'/'+i:'');
    return '<a href="'+url+'" target="_blank" rel="noopener noreferrer" aria-label="Previsioni meteo Giaveno '+esc(label)+' su 3Bmeteo">'+esc(label)+'</a>';
  }).join('')+'</div>';
}
const gvMateriali=window.GV_MATERIALI||{data:'',eventi:[],calendari:[],brochure:[]};
const gvEventiAttivi=()=>gvMateriali.eventi.filter(e=>e.a>=gvToday()).sort((a,b)=>a.da.localeCompare(b.da));
const gvAmbitoEvento=e=>e.luogo.includes('Giaveno')?'Giaveno':'Val Sangone';
const gvTestoEvento=e=>e.titolo+'\n'+e.da+(e.a!==e.da?' – '+e.a:'')+'\n'+e.luogo+'\nFonte: '+e.fonte+'\n'+e.url;
const gvTestoBrochure=b=>b.titolo+'\nBrochure: '+b.url+'\nFonte: '+b.fonte;
function gvEventiPubblici(){
  const a=gvEventiAttivi();
  const gruppo=ambito=>'<section aria-label="Eventi di '+ambito+'"><h3>'+ambito+(ambito==='Val Sangone'?' · altri comuni':'')+'</h3>'+
    (a.filter(e=>gvAmbitoEvento(e)===ambito).map(e=>{const i=gvMateriali.eventi.indexOf(e);return '<div class="ev"><h3>'+esc(e.titolo)+'</h3><div class="sub">'+esc(e.da)+(e.a!==e.da?' – '+esc(e.a):'')+' · '+esc(e.luogo)+' · '+esc(e.fonte)+'</div><div class="gv-actions">'+gvLink(e.url,'Fonte e programma')+'<button type="button" class="b sec pic" data-gv-event="'+i+'">Invia</button></div></div>';}).join('')||'<p class="gv-sub">Nessun evento dell’istantanea ancora in corso.</p>')+'</section>';
  return '<section class="gv-card" id="gv-eventi-pubblici"><h2>Eventi pubblicati</h2><p class="gv-sub">Istantanea del '+esc(gvMateriali.data)+'. Gli eventi possono cambiare: controlla la fonte prima di inviarli. Gli eventi aggiunti da te restano nel calendario e nel backup.</p>'+gruppo('Giaveno')+gruppo('Val Sangone')+
    '<h3>Calendari completi da consultare online</h3><h4>Giaveno</h4><div class="gv-links">'+gvMateriali.calendari.slice(0,2).map(c=>gvLink(c.url,c.nome)).join('')+'</div><h4>Val Sangone · altri comuni</h4><div class="gv-links">'+gvMateriali.calendari.slice(2).map(c=>gvLink(c.url,c.nome)).join('')+'</div><p class="gv-sub">I siti dei Comuni possono pubblicare iniziative anche fuori dalla sezione Eventi. Questo elenco locale non garantisce la copertura di ogni appuntamento.</p></section>';
}
function gvBrochure(){
  const gruppo=(ambito,lista)=>'<section aria-label="Brochure '+ambito+'"><h4>'+ambito+'</h4>'+lista.map(b=>{const i=gvMateriali.brochure.indexOf(b);return '<div class="gv-brochure-item"><strong>'+esc(b.titolo)+'</strong><div class="gv-sub">Fonte: '+esc(b.fonte)+'</div><div class="gv-actions"><a class="b sec pic" href="'+esc(b.file)+'" download>Scarica PDF</a><a class="b sec pic" href="'+esc(b.file)+'" target="_blank" rel="noopener noreferrer">Apri</a><button type="button" class="b sec pic" data-gv-brochure="'+i+'">Invia link</button>'+gvLink(b.url,'Fonte originale')+'</div></div>';}).join('')+'</section>';
  return '<article class="gv-card" id="gv-brochure"><h3>Brochure e cartine</h3><p class="gv-sub">Copie PDF locali disponibili offline. Controlla la fonte per eventuali nuove edizioni; le informazioni sui sentieri e sui servizi possono cambiare.</p>'+
    gruppo('Giaveno',gvMateriali.brochure.slice(0,1))+gruppo('Val Sangone',gvMateriali.brochure.slice(1))+'</article>';
}
function gvSportello(){
  const today=gvToday();
  const next=eventi().filter(e=>(e.fine||e.data)>=today).slice(0,4);
  const added=window.GV_NOTIZIE||{data:'',voci:[]};
  const evPub=ambito=>gvEventiAttivi().filter(x=>gvAmbitoEvento(x)===ambito).map(x=>'<li>'+gvLink(x.url,x.titolo)+' · '+esc(dataBreve(x.da))+' – '+esc(dataBreve(x.a))+' · '+esc(x.luogo)+'</li>').join('');
  const items=added.voci.map(x=>'<li>'+gvLink(x.url,x.titolo)+' <small>'+esc(x.data?dataBreve(x.data):'')+'</small></li>').join('');
  return '<div class="gv-hero"><h2>Sportello turistico · Giaveno</h2><p>Cosa vedere, come arrivarci e cosa succede oggi.</p></div>'+
  '<div class="gv-actions noprint"><button type="button" class="b arancio" data-gv="visita">Prepara una scheda visita</button><button type="button" class="b sec" data-gv="eventi">Apri il calendario</button><button type="button" class="b sec" data-gv="testolibero">Invia testo libero</button>'+gvLink(GV_INFO,'Contatti dell’ufficio turistico')+'</div>'+
  '<div class="gv-grid"><section aria-label="Mappa e mobilità"><article class="gv-card"><h3>Linee bus e fermate</h3><div class="gv-sub">Seleziona 1511, 1086 o 253 per vedere una linea e le sue fermate. Zoom e livelli: carta stradale OpenStreetMap o carta tecnica regionale.</div>'+
  '<div class="gv-lines" id="gv-lines"></div><div id="gv-map" class="gv-map" aria-label="Mappa interattiva delle linee bus"></div>'+
  '<div class="gv-actions"><button type="button" class="b sec pic" data-gv="centra">Centra Giaveno</button></div>'+
  '<p class="gv-sub">GTT: tracciato dal feed. 253 Cavourese: percorso stradale ricostruito e provvisorio, in attesa di conferma del vettore; non copre necessariamente tutte le varianti.</p><div id="gv-map-status" class="gv-sub" role="status"></div><div id="gv-fermate253"></div><div id="gv-orari" aria-live="polite"></div></article>'+
  '<article class="gv-card gv-sheet" id="gv-visita"><h3>Cosa vedere · scheda per il visitatore</h3><p class="gv-sub">Spunta le proposte da consegnare. Puoi copiarle o stampare un foglio separato.</p>'+
  GV_LUOGHI.map(x=>'<div><label><input type="checkbox" data-gv-poi="'+x.id+'"'+(gvScheda.has(x.id)?' checked':'')+'><strong>'+esc(x.titolo)+'</strong></label><p class="gv-sub">'+esc(x.dettaglio)+' '+gvLink(x.url,'Fonte e informazioni')+'</p></div>').join('')+
  '<div class="gv-actions"><button type="button" class="b sec" data-gv="copia">Copia scheda</button><button type="button" class="b sec" data-gv="invia">Invia scheda</button><button type="button" class="b arancio" data-gv="stampa">Stampa scheda</button></div><div id="gv-sheet-status" class="gv-sub" role="status"></div><div id="gv-sheet-preview" class="gv-sheet-preview"></div></article>'+GV_CATALOGO.html()+gvBrochure()+'</section>'+ 
  '<aside class="gv-side"><article class="gv-card"><h3>Meteo Giaveno</h3><p class="gv-sub">Tocca il riquadro o scegli un giorno per la previsione dettagliata su 3Bmeteo.</p><div class="gv-meteo-preview"><iframe title="Anteprima meteo 3Bmeteo per Giaveno" loading="lazy" src="'+GV_METEO+'" tabindex="-1" aria-hidden="true"></iframe><a class="gv-meteo-cover" href="'+GV_METEO_SITO+'" target="_blank" rel="noopener noreferrer" aria-label="Apri la previsione meteo di oggi per Giaveno su 3Bmeteo"></a></div>'+gvMeteoGiorni()+gvLink(GV_METEO_SITO,'Apri tutte le previsioni su 3Bmeteo')+'</article>'+
  '<article class="gv-card" id="gv-upcoming"><h3>Calendario dello sportello</h3>'+(next.length?'<ul class="lista">'+next.map(e=>'<li>'+esc(dataBreve(e.data))+' · '+esc(e.titolo)+(e.ora?' · '+esc(e.ora):'')+'</li>').join('')+'</ul>':'<p class="gv-sub">Nessun prossimo evento inserito in questo dispositivo.</p>')+
  '<div class="gv-actions"><button type="button" class="b sec pic" data-gv="eventi">Calendario e inserimento</button></div><p class="gv-sub">Eventi pubblicati · copia del '+esc(dataBreve(gvMateriali.data))+'</p><h4>Giaveno</h4><ul>'+evPub('Giaveno')+'</ul><h4>Val Sangone · altri comuni</h4><ul>'+evPub('Val Sangone')+'</ul>'+gvLink(GV_VISITA,'Eventi del Comune')+'</article>'+
  '<article class="gv-card"><h3>Notizie e avvisi locali</h3>'+(items?'<p class="gv-sub">Ultime notizie salvate · '+esc(dataBreve(added.data))+'</p><ul>'+items+'</ul>':'')+gvLink(GV_NEWS,'Tutte le novità aggiornate del Comune')+'</article>'+
  '<article class="gv-card"><h3>Scadenze e strumenti</h3><p class="gv-sub">Per lo sportello: consulta le fonti pubbliche, senza mostrare dati fiscali personali.</p><div class="gv-links">'+
  gvLink('https://www1.agenziaentrate.gov.it/servizi/scadenzario/main.php','Scadenzario fiscale nazionale')+gvLink('https://www.comune.giaveno.to.it/it-it/servizi/tributi-finanze-e-contravvenzioni','Tributi comunali')+
  gvLink('https://www.gtt.to.it/','Avvisi GTT')+gvLink(URL_253,'Orari e avvisi Cavourese')+gvLink('https://www.trenitalia.com/it.html','Treni')+'</div></article></aside></div>';
}
function gvInit(){
  if(gvMap){gvMap.remove();gvMap=null;}
  const map=document.getElementById('gv-map');if(!map)return;
  gvDate=gvDate||gvToday();
  gvDrawLegend(); gvSchedule(); gvPreview();
  if(!window.L){map.textContent='Mappa non disponibile. Gli orari sono accessibili dai pulsanti di linea.';return;}
  gvMap=L.map(map,{scrollWheelZoom:false,zoomAnimation:false,minZoom:9,maxZoom:21}).setView([45.0398,7.3524],15);
  const osm=L.tileLayer(GV_OSM,{maxNativeZoom:19,maxZoom:21,attribution:'© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'});
  const bd=L.tileLayer.wms(GV_PIEMONTE,{layers:'regp_sfondo_bdtre',format:'image/png',version:'1.1.1',maxZoom:21,attribution:'<a href="https://www.geoportale.piemonte.it/">BDTRE · Regione Piemonte</a>'});
  (location.protocol==='file:'?bd:osm).addTo(gvMap);
  const msg=document.getElementById('gv-map-status');
  for(const l of [osm,bd]){
    l.on('tileerror',()=>{if(msg&&msg.isConnected)msg.textContent='Alcune tessere non disponibili: prova l’altro sfondo. Linee e orari restano consultabili.';});
    l.on('loading',()=>{if(msg&&msg.isConnected)msg.textContent='';});
  }
  L.control.layers({'Strade e luoghi · OSM':osm,'Carta tecnica · BDTRE':bd},null,{position:'topright'}).addTo(gvMap);
  L.control.scale({imperial:false}).addTo(gvMap);
  gvGroup=L.layerGroup().addTo(gvMap);
  gvDrawMap();
}
function gvDrawLegend(){
  const el=document.getElementById('gv-lines');if(!el)return;
  el.innerHTML=Object.keys(GV_COLOR).map(n=>'<button type="button" class="b sec gv-line-card" style="--line-color:'+GV_COLOR[n]+'" data-gv-line="'+n+'" aria-pressed="'+(gvLinea===n)+'"><span class="gv-dot" style="background:'+GV_COLOR[n]+'"></span><strong>Linea '+n+'</strong><small>'+GV_LABEL[n]+' · fermate e orari</small></button>').join('');
}
function gvFermateGtt(n){
  const ids=new Set();for(const c of CORSE)if(c.l===n)for(const f of c.f)ids.add(f[0]);
  const personal=leggiPos();
  return [...ids].map(id=>({id,nome:nomeF(id),pos:personal[id]||(D.coord&&D.coord[id])})).filter(x=>x.pos).sort((a,b)=>a.nome.localeCompare(b.nome,'it'));
}
function gvDrawMap(){
  if(!gvMap||!gvGroup)return;
  gvGroup.clearLayers();
  gv253Marcatori.clear();gvGttMarcatori.clear();
  const visti=new Set();
  for(const c of CORSE){
    if(!GV_COLOR[c.l]||(gvLinea&&c.l!==gvLinea))continue;
    if(c.l==='253'&&gv253Dati.tratti.length)continue;
    const ufficiale=!!(c.sh&&D.forme[c.sh]);
    const pts=ufficiale?decodificaForma(D.forme[c.sh]):c.f.map(([id])=>posF(id)).filter(Boolean);
    if(pts.length<2)continue;
    const k=c.l+':'+(ufficiale?c.sh:JSON.stringify(pts));if(visti.has(k))continue;visti.add(k);
    const on=!gvLinea||gvLinea===c.l;
    L.polyline(pts,{color:GV_COLOR[c.l],weight:on?6:3,opacity:on?.88:.2,dashArray:ufficiale?null:'8 7',className:'gv-route gv-route-'+c.l})
      .bindTooltip('Linea '+c.l+(ufficiale?'':' · indicativa'),{sticky:true}).on('click',()=>gvChoose(c.l)).addTo(gvGroup);
  }
  gv253Mappa();
  if(gvLinea==='1511'||gvLinea==='1086')for(const x of gvFermateGtt(gvLinea)){
    const label=document.createElement('span');label.textContent=x.nome;
    const marker=L.circleMarker(x.pos,{radius:5,color:GV_COLOR[gvLinea],fillColor:'#fff',fillOpacity:1,weight:2,className:'gv-stop-gtt gv-stop-'+gvLinea})
      .bindTooltip(label).addTo(gvGroup);
    gvGttMarcatori.set(x.id,marker);
  }
}
function gvChoose(n){
  gvLinea=n;gvGttRicerca='';gvDrawLegend();gvDrawMap();gvSchedule();
  if(n==='253')gv253Inquadra();
  else if(gvMap){const a=gvFermateGtt(n);if(a.length)gvMap.fitBounds(L.latLngBounds(a.map(x=>x.pos)),{padding:[18,18],maxZoom:13,animate:false});}
}
function gvSchedule(){
  const el=document.getElementById('gv-orari');if(!el)return;
  if(gvLinea==='253')gv253Pannello();else gvGttPannello();
  if(!gvLinea){el.innerHTML='<p class="gv-sub">Seleziona un numero per vedere orari, direzione e fermate.</p>';return;}
  const d=daIso(gvDate);
  const corse=cerca(d,0,'',gvDir,'').filter(r=>r.linea===gvLinea&&!r.manuale);
  el.innerHTML='<h3>Linea '+gvLinea+' · '+GV_LABEL[gvLinea]+'</h3>'+
  '<div class="riga2"><div><label for="gv-date">Data orari</label><input id="gv-date" type="date" value="'+esc(gvDate)+'"></div><div><label for="gv-dir">Direzione</label><select id="gv-dir"><option value="da"'+(gvDir==='da'?' selected':'')+'>Da Giaveno</option><option value="verso"'+(gvDir==='verso'?' selected':'')+'>Verso Giaveno</option></select></div></div>'+
  '<div class="gv-sub">Orari programmati · tocca una corsa per tutte le fermate. '+gvLink(gvLinea==='253'?URL_253:'https://www.gtt.to.it/','Verifica dal vettore')+'</div>'+
  '<div id="gv-schedule">'+(corse.length?'<ul class="lista">'+corse.map(r=>riga(r,null)).join('')+'</ul>':'<p class="gv-sub">Nessuna corsa in archivio per questa data e direzione.</p>')+'</div>';
}
function gv253Mappa(){
  if(gvLinea&&gvLinea!=='253')return;
  const selected=gvLinea==='253',on=!gvLinea||selected,visti=new Set();
  if(gv253Percorso.tracce.length){
    for(const t of gv253Percorso.tracce){
      L.polyline(t.punti,{color:GV_COLOR['253'],weight:on?5:3,opacity:on?.85:.22,dashArray:'12 5',className:'gv-route gv-route-253 gv-route-253-provisional'})
        .bindTooltip(t.nome+' · ricostruzione stradale provvisoria, da confermare',{sticky:true})
        .on('click',()=>gvChoose('253')).addTo(gvGroup);
    }
  }else for(const t of gv253Dati.tratti){
    for(let i=1;i<t.fermate.length;i++){
      const a=gv253Fermate.get(t.fermate[i-1]),b=gv253Fermate.get(t.fermate[i]);if(!a||!b)continue;
      const key=[a.id,b.id].sort().join(':');if(visti.has(key))continue;visti.add(key);
      L.polyline([a.pos,b.pos],{color:GV_COLOR['253'],weight:on?4:2,opacity:on?.8:.2,dashArray:'8 7',className:'gv-route gv-route-253'})
        .bindTooltip('253 · collegamento schematico, non stradale',{sticky:true}).on('click',()=>gvChoose('253')).addTo(gvGroup);
    }
  }
  if(!selected)return;
  for(const x of gv253Dati.fermate){
    const box=document.createElement('div'),title=document.createElement('strong'),info=document.createElement('p'),a=document.createElement('a');
    title.textContent=x.nome;
    info.textContent='Linea 253 · posizione dal pianificatore. Verifica il senso di marcia e la fermata della corsa scelta. Fonte: '+gv253Dati.fonte+' · consultata il '+gv253Dati.verificato_il+'.';
    a.href=gv253Dati.url;a.target='_blank';a.rel='noopener noreferrer';a.textContent='Apri la fonte regionale';
    box.append(title,info,a);
    const label=document.createElement('span');label.textContent=x.nome;
    const marker=L.circleMarker(x.pos,{radius:6,color:GV_COLOR['253'],fillColor:'#fff',fillOpacity:1,weight:2,className:'gv-stop-253'})
      .bindTooltip(label).bindPopup(box,{maxWidth:250,maxHeight:150,autoPanPaddingTopLeft:[10,70],autoPanPaddingBottomRight:[10,20]}).addTo(gvGroup);
    gv253Marcatori.set(x.id,marker);
  }
}
function gv253Inquadra(){
  if(gvMap&&gv253Dati.fermate.length){
    gvMap.closePopup();gvMap.stop();gvMap.invalidateSize({pan:false});
    gvMap.fitBounds(L.latLngBounds(gv253Dati.fermate.map(x=>x.pos)),{padding:[18,18],maxZoom:14,animate:false});
  }
}
function gv253Pannello(){
  const el=document.getElementById('gv-fermate253');if(!el)return;
  if(gvLinea!=='253'||!gv253Dati.fermate.length){el.innerHTML='';return;}
  el.innerHTML='<section class="gv-253" aria-label="Fermate della linea 253"><h3>Fermate della 253 sulla mappa</h3>'+
    '<div class="avviso">Percorso 253 provvisorio: due tracce stradali ricostruite con OSRM dal GPX locale. Cavourese non lo ha ancora confermato. Le tracce non sono indicazioni stradali né il percorso garantito della corsa selezionata.</div>'+
    '<p class="gv-sub">'+gv253Dati.fermate.length+' punti dal pianificatore '+esc(gv253Dati.fonte)+' · consultato il '+esc(gv253Dati.verificato_il)+'. Le posizioni nei due sensi di marcia possono essere diverse. Copertura parziale: non tutte le fermate di ogni corsa sono incluse.</p>'+
    '<div class="gv-actions"><button type="button" class="b sec pic" data-gv="linea253">Inquadra la 253</button>'+gvLink(gv253Dati.url,'Pianificatore regionale')+' '+gvLink(URL_253,'Fermate e orari Cavourese')+'</div>'+
    '<label for="gv-253-search">Cerca una fermata sulla mappa</label><input id="gv-253-search" type="search" value="'+esc(gv253Ricerca)+'" placeholder="Es. Benna Bianca, Rosta, Coazze">'+
    '<div id="gv-253-count" class="gv-sub" role="status"></div><ul id="gv-253-list" class="gv-253-list"></ul>'+
    '<p class="gv-sub">Questa mappa non aggiunge orari. Per fermate e orari della singola corsa usa l’elenco qui sotto. I dati del pianificatore e le tabelle possono avere nomi diversi.</p></section>';
  gv253Elenco();
}
function gv253Elenco(){
  const el=document.getElementById('gv-253-list');if(!el)return;
  const items=gv253Dati.fermate.filter(x=>norm(x.nome).includes(norm(gv253Ricerca)));
  document.getElementById('gv-253-count').textContent=items.length+' punti trovati. I nomi uguali possono indicare posizioni diverse.';
  el.innerHTML=items.map(x=>'<li><button type="button" class="b sec pic" data-gv253-stop="'+x.id+'">'+esc(x.nome)+'<small>'+x.pos.map(n=>n.toFixed(5)).join(', ')+'</small></button></li>').join('')||'<li>Nessuna fermata trovata. Prova il Comune o una parte del nome.</li>';
}
function gvGttPannello(){
  const el=document.getElementById('gv-fermate253');if(!el)return;
  if(!['1511','1086'].includes(gvLinea)){el.innerHTML='';return;}
  const n=gvFermateGtt(gvLinea).length;
  el.innerHTML='<section class="gv-253" aria-label="Fermate della linea '+gvLinea+'"><h3>Fermate della linea '+gvLinea+'</h3>'+
    '<p class="gv-sub">'+n+' fermate con coordinate dal feed GTT. Tocca una fermata per inquadrarla. L’elenco mostra le fermate archiviate per la linea, non quelle di una singola corsa.</p>'+
    '<label for="gv-gtt-search">Cerca una fermata</label><input id="gv-gtt-search" type="search" value="'+esc(gvGttRicerca)+'" placeholder="Nome o Comune">'+
    '<div id="gv-gtt-count" class="gv-sub" role="status"></div><ul id="gv-gtt-list" class="gv-253-list"></ul></section>';
  gvGttElenco();
}
function gvGttElenco(){
  const el=document.getElementById('gv-gtt-list');if(!el)return;
  const a=gvFermateGtt(gvLinea).filter(x=>norm(x.nome).includes(norm(gvGttRicerca)));
  document.getElementById('gv-gtt-count').textContent=a.length+' fermate trovate.';
  el.innerHTML=a.map(x=>'<li><button type="button" class="b sec pic" data-gv-gtt-stop="'+esc(x.id)+'">'+esc(x.nome)+'</button></li>').join('')||'<li>Nessuna fermata trovata.</li>';
}
document.addEventListener('input',e=>{
  if(e.target.id==='gv-253-search'){gv253Ricerca=e.target.value;gv253Elenco();}
  if(e.target.id==='gv-gtt-search'){gvGttRicerca=e.target.value;gvGttElenco();}
});
function gvTesto(){
  const fissi=GV_LUOGHI.filter(x=>gvScheda.has(x.id)).map(x=>x.titolo+'\n'+x.dettaglio+'\n'+x.url).join('\n\n');
  return 'Giaveno · Scheda visita\n\n'+[fissi,GV_CATALOGO.testo()].filter(Boolean).join('\n\n');
}
function gvPreview(){
  const p=document.getElementById('gv-sheet-preview');if(p)p.textContent=gvScheda.size||GV_CATALOGO.selezionati()?gvTesto():'Seleziona almeno una proposta.';
}
document.addEventListener('change',e=>{
  if(e.target.id==='gv-date'&&e.target.value){gvDate=e.target.value;gvSchedule();}
  if(e.target.id==='gv-dir'){gvDir=e.target.value;gvSchedule();}
  if(e.target.dataset.gvPoi){if(e.target.checked)gvScheda.add(e.target.dataset.gvPoi);else gvScheda.delete(e.target.dataset.gvPoi);gvPreview();}
});
document.addEventListener('click',async e=>{
  const gttStop=e.target.closest('[data-gv-gtt-stop]');if(gttStop){const marker=gvGttMarcatori.get(gttStop.dataset.gvGttStop);if(marker&&gvMap){gvMap.setView(marker.getLatLng(),17,{animate:false});marker.openTooltip();document.getElementById('gv-map').scrollIntoView({block:'center'});}return;}
  const evento=e.target.closest('[data-gv-event]');if(evento){const x=gvMateriali.eventi[Number(evento.dataset.gvEvent)];if(x)apriInvia(x.titolo,gvTestoEvento(x));return;}
  const brochure=e.target.closest('[data-gv-brochure]');if(brochure){const x=gvMateriali.brochure[Number(brochure.dataset.gvBrochure)];if(x)apriInvia(x.titolo,gvTestoBrochure(x));return;}
  const stop=e.target.closest('[data-gv253-stop]');
  if(stop){
    const x=gv253Fermate.get(stop.dataset.gv253Stop),marker=gv253Marcatori.get(stop.dataset.gv253Stop);
    if(gvMap&&x&&marker){gvMap.stop();gvMap.setView(x.pos,17,{animate:false});marker.openPopup();document.getElementById('gv-map').scrollIntoView({block:'center'});}
    else{const msg=document.getElementById('gv-map-status');if(msg)msg.textContent='Mappa non disponibile. Consulta i riferimenti della fermata nell’elenco.';}
    return;
  }
  const l=e.target.closest('[data-gv-line]');if(l){gvChoose(l.dataset.gvLine);return;}
  const b=e.target.closest('[data-gv]');if(!b)return;
  const x=b.dataset.gv;
  if(x==='visita')document.getElementById('gv-visita').scrollIntoView({block:'start'});
  if(x==='eventi')document.querySelector('[data-tab="eventi"]').click();
  if(x==='testolibero')apriInvia('Informazioni turistiche','');
  if(x==='invia'){
    const status=document.getElementById('gv-sheet-status');
    if(!gvScheda.size&&!GV_CATALOGO.selezionati()){status.textContent='Seleziona almeno una proposta.';return;}
    apriInvia('Scheda visita · Giaveno',gvTesto());return;
  }
  if(x==='centra'&&gvMap)gvMap.setView([45.0398,7.3524],15,{animate:false});
  if(x==='linea253')gv253Inquadra();
  if(x==='copia'||x==='stampa'){
    const status=document.getElementById('gv-sheet-status');
    if(!gvScheda.size&&!GV_CATALOGO.selezionati()){status.textContent='Seleziona almeno una proposta.';return;}
    if(x==='copia'){
      try{await navigator.clipboard.writeText(gvTesto());status.textContent='Scheda copiata.';}
      catch{status.textContent='Copia manualmente il testo qui sotto.';}return;
    }
    const w=window.open('','_blank');if(!w){status.textContent='Consenti le finestre popup per stampare.';return;}
    w.opener=null;w.document.title='Giaveno · Scheda visita';
    const pre=w.document.createElement('div');pre.style.cssText='white-space:pre-wrap;overflow-wrap:anywhere;font:15px/1.5 system-ui;margin:32px';pre.textContent=gvTesto();
    w.document.body.append(pre);w.focus();w.print();
  }
});
