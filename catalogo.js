'use strict';
/* Repertorio locale dello sportello. Nessun dato di esempio o richiesta di rete. */
const GV_CATALOGO=(()=>{
  const KEY='gv_luoghi';
  const CATEGORIE={luogo:'Luoghi',parcheggio:'Parcheggi',bagno:'Bagni',servizio:'Servizi'};
  let ricerca='',categoria='',modifica=null,messaggio='';
  const scelti=new Set();
  const campo=(id,label,val='',type='text')=>'<label for="'+id+'">'+label+'</label><input id="'+id+'" type="'+type+'" value="'+esc(val)+'">';
  const isObject=x=>x!==null&&typeof x==='object'&&!Array.isArray(x);
  function valida(v){
    if(!Array.isArray(v))throw new Error('Repertorio non valido');
    const ids=new Set();
    for(const x of v){
      if(!isObject(x)||typeof x.id!=='string'||!x.id.trim()||ids.has(x.id)||
        !Object.hasOwn(CATEGORIE,x.categoria)||typeof x.nome!=='string'||!x.nome.trim()||
        !['comune','indirizzo','descrizione','url','fonte','verificato'].every(k=>x[k]===undefined||typeof x[k]==='string')||
        (x.url&&!/^https?:\/\/[^\s]+$/i.test(x.url))||
        (x.verificato&&(!/^\d{4}-\d{2}-\d{2}$/.test(x.verificato)||iso(daIso(x.verificato))!==x.verificato))){throw new Error('Scheda del repertorio non valida');}
      ids.add(x.id);
    }
  }
  function leggi(){const raw=localStorage.getItem(KEY);const v=raw===null?[]:JSON.parse(raw);valida(v);return v;}
  function elenco(){try{return leggi();}catch(e){messaggio='Archivio luoghi non leggibile. Esporta una copia prima di correggerlo.';return [];}}
  function salva(v){valida(v);localStorage.setItem(KEY,JSON.stringify(v));}
  function risultati(){return elenco().filter(x=>(!categoria||x.categoria===categoria)&&
    (!ricerca||norm([x.nome,x.comune,x.indirizzo,x.descrizione,x.fonte].join(' ')).includes(norm(ricerca))))
    .sort((a,b)=>a.nome.localeCompare(b.nome,'it'));}
  function riga(x){
    return '<li class="gv-catalogo-riga"><div><strong>'+esc(x.nome)+'</strong> <span class="tag">'+CATEGORIE[x.categoria]+'</span></div>'+
      '<div class="gv-sub">'+esc([x.comune,x.indirizzo].filter(Boolean).join(' · '))+'</div>'+
      (x.descrizione?'<p>'+esc(x.descrizione)+'</p>':'')+
      (x.url?'<div>'+gvLink(x.url,'Sito o scheda')+'</div>':'')+
      (x.fonte||x.verificato?'<div class="gv-sub">'+(x.fonte?'Fonte: '+esc(x.fonte):'')+(x.verificato?' · Verificato il '+esc(x.verificato):'')+'</div>':'')+
      '<div class="gv-actions"><button type="button" class="b sec pic" data-gvc="scegli" data-id="'+esc(x.id)+'">'+(scelti.has(x.id)?'Togli dalla scheda':'Aggiungi alla scheda')+'</button>'+
      '<button type="button" class="b sec pic" data-gvc="invia" data-id="'+esc(x.id)+'">Invia</button><button type="button" class="b sec pic" data-gvc="modifica" data-id="'+esc(x.id)+'">Modifica</button></div></li>';
  }
  function form(){const x=modifica||{};
    return '<div class="gv-catalogo-form"><h4>'+(x.id?'Modifica scheda':'Nuova scheda')+'</h4>'+
      '<label for="gvc-categoria">Categoria *</label><select id="gvc-categoria">'+Object.entries(CATEGORIE).map(([k,v])=>'<option value="'+k+'"'+((x.categoria||'luogo')===k?' selected':'')+'>'+v+'</option>').join('')+'</select>'+
      campo('gvc-nome','Nome *',x.nome)+campo('gvc-comune','Comune',x.comune)+campo('gvc-indirizzo','Indirizzo o punto di riferimento',x.indirizzo)+
      '<label for="gvc-descrizione">Informazioni per il visitatore</label><textarea id="gvc-descrizione">'+esc(x.descrizione)+'</textarea>'+
      campo('gvc-url','Pagina informativa (https://...)',x.url,'url')+campo('gvc-fonte','Fonte',x.fonte)+campo('gvc-verificato','Data di verifica',x.verificato,'date')+
      '<div class="gv-actions"><button type="button" class="b arancio" data-gvc="salva">Salva scheda</button><button type="button" class="b sec" data-gvc="annulla">Annulla</button>'+
      (x.id?'<button type="button" class="b rosso" data-gvc="elimina">Elimina</button>':'')+'</div></div>';
  }
  function html(){
    return '<article class="gv-card" id="gv-catalogo"><h3>Repertorio dello sportello</h3><p class="gv-sub">Luoghi, parcheggi, bagni e servizi salvati su questo dispositivo. Cerca anche senza internet, poi aggiungi le schede utili alla visita. Verifica le informazioni prima di consegnarle.</p>'+
      '<div class="riga2"><div><label for="gvc-ricerca">Cerca nel repertorio</label><input id="gvc-ricerca" type="search" value="'+esc(ricerca)+'" placeholder="Nome, Comune, indirizzo"></div><div><label for="gvc-filtro">Categoria</label><select id="gvc-filtro"><option value="">Tutte</option>'+Object.entries(CATEGORIE).map(([k,v])=>'<option value="'+k+'"'+(categoria===k?' selected':'')+'>'+v+'</option>').join('')+'</select></div></div>'+
      '<div id="gvc-risultati">'+lista()+'</div><div class="gv-actions"><button type="button" class="b arancio" data-gvc="nuovo">+ Aggiungi scheda</button></div>'+
      '<div id="gvc-form">'+(modifica?form():'')+'</div><div id="gvc-msg" class="gv-sub" role="status">'+esc(messaggio)+'</div></article>';
  }
  function lista(){const a=risultati();return '<div class="gv-sub">'+a.length+' schede trovate.</div>'+(a.length?'<ul class="gv-catalogo-list">'+a.map(riga).join('')+'</ul>':'<p class="gv-sub">Nessuna scheda trovata. Aggiungine una o cambia la ricerca.</p>');}
  function refresh(){const r=document.getElementById('gvc-risultati');if(r)r.innerHTML=lista();const f=document.getElementById('gvc-form');if(f)f.innerHTML=modifica?form():'';const m=document.getElementById('gvc-msg');if(m)m.textContent=messaggio;gvPreview();}
  function testo(){return elenco().filter(x=>scelti.has(x.id)).map(x=>x.nome+' ('+CATEGORIE[x.categoria]+')\n'+[x.comune,x.indirizzo,x.descrizione,x.url].filter(Boolean).join('\n')).join('\n\n');}
  function selezionati(){return elenco().filter(x=>scelti.has(x.id)).length;}
  document.addEventListener('input',e=>{if(e.target.id==='gvc-ricerca'){ricerca=e.target.value;const r=document.getElementById('gvc-risultati');if(r)r.innerHTML=lista();}});
  document.addEventListener('change',e=>{if(e.target.id==='gvc-filtro'){categoria=e.target.value;refresh();}});
  document.addEventListener('click',e=>{
    const b=e.target.closest('[data-gvc]');if(!b)return;
    const a=b.dataset.gvc,id=b.dataset.id;
    if(a==='nuovo'){modifica={categoria:'luogo'};messaggio='';refresh();return;}
    if(a==='annulla'){modifica=null;messaggio='';refresh();return;}
    if(a==='modifica'){modifica=elenco().find(x=>x.id===id)||null;messaggio='';refresh();return;}
    if(a==='scegli'){if(scelti.has(id))scelti.delete(id);else scelti.add(id);refresh();return;}
    if(a==='invia'){const x=elenco().find(y=>y.id===id);if(x)apriInvia(x.nome,x.nome+' ('+CATEGORIE[x.categoria]+')\n'+[x.comune,x.indirizzo,x.descrizione,x.url].filter(Boolean).join('\n'));return;}
    if(a==='elimina'){if(!modifica||!confirm('Eliminare questa scheda del repertorio?'))return;
      try{salva(leggi().filter(x=>x.id!==modifica.id));scelti.delete(modifica.id);modifica=null;messaggio='Scheda eliminata.';}catch(err){messaggio='Salvataggio non riuscito: '+err.message;}refresh();return;}
    if(a==='salva'){
      const get=id=>document.getElementById('gvc-'+id).value.trim();
      const x={id:modifica.id||nuovoId(),categoria:get('categoria'),nome:get('nome'),comune:get('comune'),indirizzo:get('indirizzo'),descrizione:get('descrizione'),url:get('url'),fonte:get('fonte'),verificato:get('verificato')};
      if(!x.nome){messaggio='Inserisci il nome della scheda.';document.getElementById('gvc-msg').textContent=messaggio;return;}
      try{const a=leggi().filter(y=>y.id!==x.id);a.push(x);salva(a);modifica=null;messaggio='Scheda salvata.';refresh();}
      catch(err){messaggio='Salvataggio non riuscito: '+err.message;document.getElementById('gvc-msg').textContent=messaggio;}
    }
  });
  return {html,testo,selezionati,elenco,leggi,valida,refresh};
})();
