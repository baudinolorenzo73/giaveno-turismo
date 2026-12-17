# Giaveno · Ufficio Turistico

Programma gratuito e open source per un ufficio turistico: schede visita, eventi del territorio e orari dei bus da/per Giaveno. Funziona nel browser, anche **senza internet**. Versione di prova 1.19 · by Lollo ®2026

## Come si usa
1. Estrai lo ZIP in una cartella.
2. Apri `index.html` con Chrome o Edge (doppio clic). Per installarlo come app e usarlo offline dopo la prima apertura usa HTTP su localhost o HTTPS (es. GitHub Pages).
3. Schede: **Sportello** (mappa, scheda visita, meteo, prossime partenze ed eventi), **Bus** (cerca per destinazione/provenienza, giorno e ora, con stampa), **Eventi** (calendario mensile), **Altro** (linee inserite a mano, copia di sicurezza, informazioni).

Eventi e linee manuali sono salvati nel browser del dispositivo: usa «Altro → Esporta file» per le copie.

## Repertorio dello sportello · 1.14

In **Sportello → Repertorio dello sportello** aggiungi e modifica schede di luoghi, parcheggi, bagni e servizi. Ogni scheda può contenere Comune, indirizzo, informazioni per il visitatore, pagina informativa, fonte e data di verifica. Cerca per nome, Comune, indirizzo, descrizione o fonte e filtra per categoria. La ricerca funziona offline. Da ogni risultato puoi aggiungere o togliere la scheda dalla **scheda visita**, poi copiarla o stamparla insieme alle proposte già presenti.

Le schede nuove sono salvate solo nel browser (`gv_luoghi`). L'archivio iniziale è vuoto: non sono state inventate posizioni o informazioni di servizio. La selezione per la stampa dura durante l'uso della pagina; le schede restano salvate. Prima di cancellare i dati del browser o cambiare computer, esporta un file da **Altro → Esporta file**. Il backup resta in formato versione 1 e include ora anche `luoghi`. I backup delle versioni precedenti, privi di `luoghi`, sono ancora accettati. L'importazione aggiunge soltanto gli ID assenti, mantiene le schede locali in conflitto e valida tutto prima di scrivere.

La struttura delle schede prende spunto dal repertorio classificato di [Apidae Tourisme](https://dev.apidae-tourisme.com/documentation-technique/formats-des-objets/types-dobjet-touristique/) e dall'uso di una base informativa nello sportello descritto per [Tourinsoft](https://pro.hautegaronnetourisme.com/accompagnement-tourinsoft/). Non c'è sincronizzazione o importazione automatica da questi servizi.

## Aggiornamento automatico degli orari GTT
**Stato della copia locale:** questa cartella non contiene `.github/workflows/aggiorna-orari.yml` né un repository Git. L'automazione descritta qui sotto funziona solo in un repository pubblicato che contiene quel workflow; non è attiva nella presente copia locale.

Il file `.github/workflows/aggiorna-orari.yml` fa lavorare GitHub al posto tuo (anche a ufficio chiuso): **ogni giorno** scarica il feed GTT, rigenera `dati.js` e, **solo se ci sono novità valide**, pubblica una versione nuova (es. `1.1.20261214`): sull'app compare «⬆ Aggiorna». Si può lanciare anche subito da GitHub → **Actions → Aggiorna orari → Run workflow**.

Controlli di sicurezza: se il feed è incompleto (meno della metà delle corse), scaduto o senza Giaveno, **non** pubblica nulla e il lavoro risulta fallito (GitHub ti scrive). Per la linea 253 controlla solo se il PDF è cambiato e in quel caso apre una segnalazione («PDF linea 253 cambiato»): la lettura del PDF va rifatta e verificata a mano. Un nuovo orario pubblicato con un altro nome di file non viene riconosciuto: guarda cavourese.it a ogni cambio stagione.

**Se qualcosa va storto lo vedi nell'app:** in alto compare un avviso giallo se l'ultimo controllo automatico è fallito (es. sito GTT lento) o se non ce ne sono da più di 4 giorni, con il pulsante «Riprova ora su GitHub» (si apre la pagina dell'automazione: premi **Run workflow**). Un errore si ripara comunque da solo il giorno dopo. Nota: GitHub **sospende le automazioni programmate dopo 60 giorni senza attività** nel repository; in quel caso l'app te lo segnala e basta premere «Enable workflow» nella stessa pagina.

**Quando pubblichi un nuovo ZIP non devi fare nulla di speciale:** l'automazione parte anche a ogni pubblicazione e, se lo ZIP ha rimesso orari più vecchi, li riporta da sola all'ultimo feed GTT (in 1–2 minuti, con una versione nuova «Aggiorna»). Usa solo una versione maggiore dell'ultima (es. 1.2 è più alta di 1.1.20261214).

## Aggiornare gli orari a mano
Serve Python 3.

**GTT (a ogni cambio orario).** Scarica il feed `https://www.gtt.to.it/open_data/gtt_gtfs.zip` ed estrailo in una cartella.

**Linea 253 (Cavourese).** I due PDF correnti sono elencati nella [pagina orari del vettore](https://cavourese.it/it/tpl/orari-e-linee-tpl). Verifica a mano ogni nuova colonna, mantenendo codice, direzione, frequenza, fermate, tabella e data di decorrenza YYYYMMDD in `dati-253/linea253.json`. Il vecchio estrattore `pdf253_a_json.py` è illustrativo e non sostituisce questa verifica. Per combinare un nuovo feed GTT con la tabella 253 verificata:

```bash
python strumenti/gtfs_a_dati.py <cartella_gtfs_estratta> dati.js dati-253/linea253.json
```

Infine crea lo ZIP da pubblicare con una versione **più alta** della precedente (serve `pip install pillow`):

```
python strumenti/crea_pwa_zip.py --nome "Giaveno Turismo" --versione 1.1 --slug giaveno-turismo --colore "#14213d" --src <cartella_pulita> --out <cartella_uscita>
```

La cartella pulita contiene `index.html`, `dati.js`, `logo/`, `strumenti/`, `README.md`, `LICENSE` (non i file scaricati del feed). Lo script scrive da solo `sw.js`, `manifest.webmanifest`, `versione.js` e le icone. Sul telefono compare «Aggiorna» solo se la versione è aumentata.

## Cosa copre e cosa no
- **GTT**: corse che toccano Giaveno (linee 1511 e 1086).
- **Cavourese 253:** 68 colonne da due tabelle (26/10/2026 Giaveno–Avigliana e 09/12/2026 Ferriera/Rivoli). Le corse scolastiche rispettano il calendario Cavourese 2026–27; i feriali dei periodi non scolastici rimangono distinti. Ad agosto i servizi con sospensione di quattro settimane vanno verificati col vettore.
- **Percorso e mappa**: cliccando una corsa si apre l'elenco completo delle fermate con gli orari e la mappa (OpenStreetMap, serve internet per le tessere della mappa; l'elenco funziona anche offline). Per le corse GTT il tracciato è quello ufficiale del feed. Per la 253 il feed non c'è: le fermate con posizione certa sono in `dati-253/fermate253.json`, le altre si segnano a mano dalla mappa («Segna sulla mappa»: salvate nel dispositivo e incluse nella copia di sicurezza).
- **Mappe e rete**: il download preventivo delle tessere è rimosso. Sfondo cartografico e meteo richiedono internet; linee, fermate, orari e scheda visita restano consultabili offline dopo la prima apertura online via HTTP/HTTPS. L’apertura diretta come file non installa il service worker.
- **Invia**: dai risultati Bus e dal percorso di una corsa si prepara un testo (modificabile) da mandare con WhatsApp, e-mail, SMS o copiare. Si può scrivere il numero del cliente (non viene salvato): WhatsApp e SMS partono direttamente verso quel numero.
- **Treni**: collegamento a Trenitalia, senza orario ferroviario integrato. Altri servizi possono essere inseriti a mano da «Altro».
- Gli orari possono cambiare (scioperi, lavori, festività): verifica sempre con il vettore.

## Licenza e dati
Codice: licenza MIT (vedi `LICENSE`). Dati orari: © GTT S.p.A., usati secondo la [licenza GTT](https://www.gtt.to.it/gtt_gtfs_license.html): citare la fonte, niente uso commerciale senza autorizzazione.




## ZIP di prova 1.10

Nessuna pubblicazione. Controllare il [sito Cavourese](https://cavourese.it/it/tpl/orari-e-linee-tpl) per eventuali variazioni. Orari e fermate offline; il download preventivo delle mappe è rimosso. I dati personali restano nel browser: per un test separato usare un’altra origine, oppure esportare prima da Altro. 

## 1.11 · Dashboard sportello (prova)

All’avvio: mappa ingrandibile e cliccabile con livelli OSM e BDTRE, orari programmati per data e direzione, scheda visita copiabile e stampabile, agenda locale, notizie del Comune, meteo Giaveno (widget 3Bmeteo), fonti per tributi e mobilità. Le linee GTT usano il tracciato del feed; per Cavourese 253 i segmenti tratteggiati collegano le fermate note e non rappresentano le strade effettivamente percorse. Gli orari e la scheda visita restano disponibili offline dopo la prima apertura online; gli sfondi, il meteo e i siti ufficiali richiedono rete. Le notizie incluse sono un’istantanea datata, non un feed in diretta. Non vengono collegati calendari, dati fiscali o account personali. Gli eventi già inseriti usano lo stesso archivio locale: per provarlo su un indirizzo distinto, esportali prima da Altro. Per aggiornare le notizie, consultare il feed RSS ufficiale del Comune e aggiornare notizie-sportello.js mantenendo la data dell’istantanea.

## 1.12 · Correzioni (prova)

- Layout adattato fino a 320 px: mappa con linea selezionata, risultati bus, finestre delle corse e moduli senza scorrimento orizzontale.
- Home: ripristinati minuti di attesa ed etichetta «Domani», mantenendo la data corretta quando si apre una corsa.
- Importazione: aggiunge solo gli ID e le posizioni mancanti. Eventi, orari manuali e posizioni già presenti rimangono invariati; il messaggio finale indica nuove voci e voci saltate. Per confrontare un conflitto, conserva il file originale del backup.
- Backup verificato interamente prima del salvataggio: file incompleti o dati non validi non causano scritture parziali. In caso di errore durante una scrittura, l’app tenta di ripristinare i valori precedenti e segnala l’esito. Rimangono compatibili i backup precedenti senza versione o senza posizioni.
- Versione PWA aumentata a 1.12; nessun dato di esempio incluso nell’archivio distribuito.

Collaudo automatico su Chromium: 60 controlli di larghezza su 320, 360, 390, 768 e 1366 px; calendario della 253; selezione e preparazione stampa della scheda; inserimento evento; backup, conflitti, duplicati, file non validi ed errore di memoria simulato; apertura offline; aggiornamento 1.11 → 1.12 sulla stessa origine con conservazione dei dati locali. Non verificati su telefono fisico, stampante, Safari o Firefox. Durante il collaudo le richieste esterne erano bloccate: sfondi cartografici, widget meteo e contenuti dei vettori non sono stati convalidati dal vivo.

## 1.13 · Fermate della 253 sulla mappa (prova)

In **Sportello → Linea 253** la mappa inquadra la linea e mostra 77 punti geolocalizzati restituiti dal pianificatore pubblico [Muoversi in Piemonte · 5T](https://www.muoversinpiemonte.it/), consultato il 17/12/2026. Posizioni distinte, anche con lo stesso nome, restano separate. La ricerca trova fermate per Comune o parte del nome; un clic inquadra il punto e apre la fonte. «Inquadra la 253» ripristina la vista completa.

I dati sono un’istantanea locale, non un collegamento in tempo reale. La copertura è parziale: le ricerche campione comprendono Coazze/Selvaggio, Giaveno/Avigliana e le diramazioni Ferriera/Rivoli e Buttigliera/Rosta. Le 13 sequenze rilevate sono disegnate **tratteggiate**: collegano fermate e non rappresentano le strade percorse. Non devono essere usate come indicazioni stradali o come elenco di fermate valido per qualsiasi corsa. La mappa geografica non è filtrata dal calendario degli orari.

Orari, corse, calendario scolastico e posizioni associate ai dettagli delle singole corse rimangono quelli della base precedente. I nomi del pianificatore possono differire dalle righe sintetiche delle tabelle Cavourese: non sono stati associati automaticamente, per evitare corrispondenze errate. Eventi, orari manuali e posizioni personalizzate non sono modificati.

La ricerca e i punti della 253 funzionano offline dopo la prima apertura online; gli sfondi e le fonti esterne richiedono rete. Non viene scaricata preventivamente alcuna tessera.

Dati modificabili di origine: `dati-253/mappa253.json`. Copia per l’avvio anche come file: `mappa-253.js`. Entrambe possono essere rigenerate da risposte JSON pubbliche del pianificatore, selezionando esclusivamente tratte Cavourese 253:

```bash
python strumenti/prepara_mappa253.py <cartella_risposte_plan> <cartella_app>
```

Ogni risposta deve essere salvata con nome `plan-*.json`. Lo script conserva nomi, coordinate e sequenze; scarta gli orari e gli ID temporanei delle risposte. Dopo modifiche manuali al JSON, aggiornare anche la copia JavaScript ed aumentare la versione PWA.

## 1.15 · Percorso 253 provvisorio

In **Sportello → Linea 253** sono visibili le due tracce stradali (Coazze–Rivoli e ritorno) del file locale `dati-253/percorso-253-cavourese.gpx`. Sono state ricostruite agganciando alle strade le fermate note con OSRM: **non sono ancora confermate da Cavourese**. L'avviso compare accanto alla mappa e i tracciati restano tratteggiati. Non usare questa geometria come indicazione stradale o come percorso garantito di una specifica corsa. La copertura delle varianti rimane parziale.

La mappa dello Sportello carica la copia offline `percorso-253.js`; il GPX originale resta nella cartella dati per confrontarlo con la risposta del vettore. I 77 punti delle fermate, gli orari, il calendario e le posizioni personalizzate non cambiano. Il dettaglio di una singola corsa continua a basarsi sulle proprie fermate e posizioni, senza attribuirgli automaticamente la nuova traccia.

## 1.16 · Indirizzo Museo Alessandri

La scheda visita riporta **Via XX Settembre 29**, ingresso indicato dal [Museo Alessandri](https://www.museoalessandri.it/chi-siamo/). Il testo corretto è usato anche nella scheda da copiare e stampare.

## 1.17 · Invio, eventi e brochure

L'app riusa la finestra degli orari bus per inviare tramite WhatsApp, SMS, e-mail o copia manuale: scheda visita, singola scheda del repertorio, evento locale, evento pubblicato e link di una brochure. Il pulsante **Invia testo libero** permette di scrivere qualunque informazione. Il numero del cliente resta facoltativo e non viene salvato. WhatsApp e SMS aprono l'app del dispositivo: l'invio effettivo è confermato dall'utente.

La scheda **Eventi** mostra ora un'istantanea del 17/12/2026 di appuntamenti verificati su Comune di Giaveno, VisitGiaveno e Comune di Trana, separata dagli eventi personali salvati nel browser. Sono inclusi i collegamenti ai calendari di Giaveno, Coazze, Trana, Valgioie, Reano e Sangano per controllare nuove pubblicazioni. **L'istantanea non è un censimento completo né un aggiornamento automatico**: consultare le fonti prima di comunicare date e orari. I dati della ricerca sono in `materiali-sportello.js` e si possono aggiornare senza toccare i backup personali.

Tre PDF turistici di VisitGiaveno sono nella cartella `brochure/`: percorso urbano tra arte e storia, cartina della Val Sangone e guida dei Sentieri della Resistenza. Si aprono e si scaricano dal sito locale, anche offline dopo la prima apertura online. **Invia link** condivide l'URL pubblico originale, così il destinatario può scaricare la brochure senza accedere a questo computer. Le fonti e le impronte SHA-256 sono in `brochure/LEGGIMI.txt`. Le edizioni possono diventare obsolete; verificare la pagina originale prima dell'uso.

## 1.18 · Territori e linee bus separati

Gli eventi pubblicati sono divisi in **Giaveno** e **Val Sangone · altri comuni**; la stessa distinzione compare nel riepilogo dello Sportello e nei collegamenti ai calendari. Anche brochure e cartine sono raggruppate per ambito. Gli eventi personali restano nel loro calendario e nel backup.

Nella mappa dello Sportello tre pulsanti distinti selezionano una linea alla volta: **1511 blu**, **1086 verde**, **253 arancione**. Alla selezione, la mappa inquadra la linea e mostra le fermate disponibili; l'elenco sotto la mappa permette di cercarle e inquadrarle. Le linee 1511 e 1086 usano tutte le coordinate archiviate nel feed GTT (rispettivamente 130 e 79 fermate). La 253 usa i 77 punti del pianificatore, con copertura parziale e percorso GPX ancora provvisorio. L'elenco per linea non sostituisce le fermate e gli orari del dettaglio di una singola corsa.

## 1.19 · Meteo cliccabile

In **Sportello → Meteo Giaveno**, un clic sull'anteprima apre la pagina generale di Giaveno su 3Bmeteo. Sotto l'anteprima ci sono sette link con giorno e data: ciascuno apre la pagina della previsione dettagliata per quel giorno. Le date sono calcolate nel fuso Europe/Rome. Il widget rimane una vista online; la previsione dettagliata richiede internet.
