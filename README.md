# Giaveno · Ufficio Turistico

Programma gratuito e open source per un ufficio turistico: orari dei bus da/per Giaveno ed eventi del territorio. Funziona nel browser, anche **senza internet**. Versione 0.1 · by Lollo ®2026

## Come si usa
1. Estrai lo ZIP in una cartella.
2. Apri `index.html` con Chrome o Edge (doppio clic). Per installarlo come app serve pubblicarlo su un sito web (es. GitHub Pages).
3. Schede: **Oggi** (prossime partenze ed eventi del giorno), **Bus** (cerca per destinazione/provenienza, giorno e ora, con stampa), **Eventi** (calendario mensile), **Altro** (linee inserite a mano, copia di sicurezza, informazioni).

Eventi e linee manuali sono salvati nel browser del dispositivo: usa «Altro → Esporta file» per le copie.

## Aggiornamento automatico degli orari GTT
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
- **Scarica mappa**: nella finestra del percorso salva nel dispositivo le tessere della mappa lungo quel tragitto (circa 100, zoom 9–13), così si vedono anche senza internet. Le tessere guardate vengono ricordate da sole. Uso leggero del servizio gratuito di OpenStreetMap: non scaricare intere regioni. Dal sito pubblicato la mappa è quella di OpenStreetMap; se si apre il file `index.html` direttamente dal computer (file://) OpenStreetMap la blocca perché manca l'indirizzo del sito, e l'app usa in automatico le tessere Esri World Street Map (CARTO ora richiede una chiave).
- **Invia**: dai risultati Bus e dal percorso di una corsa si prepara un testo (modificabile) da mandare con WhatsApp, e-mail, SMS o copiare. Si può scrivere il numero del cliente (non viene salvato): WhatsApp e SMS partono direttamente verso quel numero.
- **Non** coperti: treni e altri vettori; inseriscili a mano da «Altro».
- Gli orari possono cambiare (scioperi, lavori, festività): verifica sempre con il vettore.

## Licenza e dati
Codice: licenza MIT (vedi `LICENSE`). Dati orari: © GTT S.p.A., usati secondo la [licenza GTT](https://www.gtt.to.it/gtt_gtfs_license.html): citare la fonte, niente uso commerciale senza autorizzazione.




## ZIP di prova 1.10

Nessuna pubblicazione. Controllare il [sito Cavourese](https://cavourese.it/it/tpl/orari-e-linee-tpl) per eventuali variazioni. Orari e fermate offline; il download preventivo delle mappe è rimosso. I dati personali restano nel browser: per un test separato usare un’altra origine, oppure esportare prima da Altro. 

## 1.11 · Dashboard sportello (prova)

All’avvio: mappa ingrandibile e cliccabile con livelli OSM e BDTRE, orari programmati per data e direzione, scheda visita copiabile e stampabile, agenda locale, notizie del Comune, meteo Giaveno (widget 3Bmeteo), fonti per tributi e mobilità. Le linee GTT usano il tracciato del feed; per Cavourese 253 i segmenti tratteggiati collegano le fermate note e non rappresentano le strade effettivamente percorse. Gli orari e la scheda visita restano disponibili offline dopo la prima apertura online; gli sfondi, il meteo e i siti ufficiali richiedono rete. Le notizie incluse sono un’istantanea datata, non un feed in diretta. Non vengono collegati calendari, dati fiscali o account personali. Gli eventi già inseriti usano lo stesso archivio locale: per provarlo su un indirizzo distinto, esportali prima da Altro. Per aggiornare le notizie, consultare il feed RSS ufficiale del Comune e aggiornare notizie-sportello.js mantenendo la data dell’istantanea.
