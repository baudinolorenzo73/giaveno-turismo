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

**Linea 253 (Cavourese).** Scarica il PDF ufficiale da cavourese.it e convertilo (serve `pip install pypdf`):

```
python strumenti/pdf253_a_json.py orario-253.pdf linea253.json
```

Controlla che non compaiano avvisi (a parte «Nuovo orario»), poi genera i dati:

```
python strumenti/gtfs_a_dati.py <cartella_gtfs_estratta> dati.js linea253.json
```

Infine crea lo ZIP da pubblicare con una versione **più alta** della precedente (serve `pip install pillow`):

```
python strumenti/crea_pwa_zip.py --nome "Giaveno Turismo" --versione 1.1 --slug giaveno-turismo --colore "#14213d" --src <cartella_pulita> --out <cartella_uscita>
```

La cartella pulita contiene `index.html`, `dati.js`, `logo/`, `strumenti/`, `README.md`, `LICENSE` (non i file scaricati del feed). Lo script scrive da solo `sw.js`, `manifest.webmanifest`, `versione.js` e le icone. Sul telefono compare «Aggiorna» solo se la versione è aumentata.

## Cosa copre e cosa no
- **GTT**: corse che toccano Giaveno (linee 1511 e 1086).
- **Cavourese**: linea 253 Coazze–Giaveno–Avigliana–Ferriera/Rivoli, orario in vigore dal 29/09/2025 (47 corse).
- Sulle corse 253 compare la sigla di frequenza del PDF (es. «scolastica», «non ad agosto»). I periodi di scuola e le 4 settimane di agosto **non** sono nel calendario dell'app. Nei festivi nazionali si applicano le corse «festive» (ipotesi da confermare col vettore).
- **Ricerca «da… a…»**: tra le fermate delle corse che passano da Giaveno, anche con un cambio (attesa da 5 a 90 minuti, fermate entro 250 m). Elenco, percorso e viaggio si stampano e si inviano.
- **Orario completo**: nella scheda Orari, tabella di un giorno per una linea o per tutte, da stampare, inviare o scaricare.
- **Cassaforte account** (scheda Altro): account cifrati con AES-GCM; la chiave è protetta dalla password e, se impostate, da tre domande di reset (PBKDF2). Né password né risposte sono salvate. Il file cifrato può stare in una cartella di Google Drive per desktop (Chrome/Edge): senza internet resta sul computer e Drive lo carica dopo. Chi ha il file può tentare di indovinare le risposte: sceglierle difficili. Le app sullo stesso `github.io` condividono la memoria del browser.
- **Aspetto** (scheda Altro): sei temi, due colori personalizzabili (salvati sul dispositivo); icone SVG incorporate, senza librerie.
- **Allega PDF** (finestra «Invia»): l'app crea il PDF di viaggio, elenco o orario e lo condivide come file (o lo scarica). I PDF ufficiali GTT e Cavourese sono incorporati in `pdf-ufficiali.js`; quando cambiano gli orari si rifà con `python strumenti/scarica_pdf_ufficiali.py` (serve `pip install pypdf`). Per gli orari scritti troppo piccoli (252, 253, 386, 1086, 1511) crea anche la versione «stampa grande», ritagliando e ingrandendo il PDF originale senza ricopiare gli orari.
- **Scheda Orari**: orari ufficiali (PDF e tabelle dei vettori) di tutte le linee di Giaveno e dintorni, da aprire, salvare o inviare (anche più linee insieme). I collegamenti, gli avvisi, le corse sospese, le vacanze scolastiche e le linee con orario superato sono in `orari.js`: si modifica a mano.
- **Controllo collegamenti**: l'automazione GitHub esegue `strumenti/controlla_orari_ufficiali.py` e apre una segnalazione se un orario non risponde più o ne compare uno nuovo.
- **Linea 253**: orari dei PDF Cavourese del 26/10/2026 e del 09/12/2026. Per rifarli: `python strumenti/pdf253_a_json.py dati-253/linea253.json <pdf> <pdf>`; i dati entrano in `dati.js` al successivo aggiornamento dal feed GTT.
- **Percorso e mappa**: cliccando una corsa si apre l'elenco completo delle fermate con gli orari e la mappa (OpenStreetMap, serve internet per le tessere della mappa; l'elenco funziona anche offline). Per le corse GTT il tracciato è quello ufficiale del feed. Per la 253 il feed non c'è: le fermate con posizione certa sono in `dati-253/fermate253.json`, le altre si segnano a mano dalla mappa («Segna sulla mappa»: salvate nel dispositivo e incluse nella copia di sicurezza).
- **Scarica mappa**: nella finestra del percorso salva nel dispositivo le tessere della mappa lungo quel tragitto (circa 100, zoom 9–13), così si vedono anche senza internet. Le tessere guardate vengono ricordate da sole. Uso leggero del servizio gratuito di OpenStreetMap: non scaricare intere regioni. Dal sito pubblicato la mappa è quella di OpenStreetMap; se si apre il file `index.html` direttamente dal computer (file://) OpenStreetMap la blocca perché manca l'indirizzo del sito, e l'app usa in automatico le tessere Esri World Street Map (CARTO ora richiede una chiave).
- **Invia**: dai risultati Bus e dal percorso di una corsa si prepara un testo (modificabile) da mandare con WhatsApp, e-mail, SMS o copiare. Si può scrivere il numero del cliente (non viene salvato): WhatsApp e SMS partono direttamente verso quel numero.
- **Non** coperti: treni e altri vettori; inseriscili a mano da «Altro».
- Gli orari possono cambiare (scioperi, lavori, festività): verifica sempre con il vettore.

## Licenza e dati
Codice: licenza MIT (vedi `LICENSE`). Dati orari: © GTT S.p.A., usati secondo la [licenza GTT](https://www.gtt.to.it/gtt_gtfs_license.html): citare la fonte, niente uso commerciale senza autorizzazione.

Il messaggio di «Invia» contiene il collegamento diretto al PDF leggibile (cartella `pdf/` del sito). WhatsApp non permette a una pagina web di allegare un file a un numero: con la casella spuntata il PDF viene anche salvato in Download, da trascinare nella chat.

**Scrivi l'orario nel messaggio** mette nel testo le partenze del giorno scelto, per le linee che hanno le corse nell'app (1511, 1086, 252, 253).

Linea 252: `python -E strumenti/pdf252_a_json.py` rilegge le corse dal PDF Cavourese in `dati-253/linea252.json` (poi vanno rigenerati i dati).
