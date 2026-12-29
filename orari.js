/* Orari ufficiali, avvisi e calendario scolastico. by Lollo ®2026
   Si modifica a mano: dopo la riga «window.ORARI =» c'è solo JSON. */
window.ORARI = {
 "controllato": "2026-12-28",
 "elenco_cavourese": "https://cavourese.it/en/local-public-transport/tpl-timetables-and-lines",
 "uffici": {
  "Cavourese": "Uffici di Giaveno, via Coazze 23 · tel. 011 397 0000 · info@cavourese.it",
  "GTT": "Orari e avvisi su gtt.to.it"
 },
 "superato": {
  "253": "2026-12-09"
 },
 "avvisi": [
  {
   "dal": "2026-12-22",
   "al": "2026-12-31",
   "testo": "Linea 1511: il 24 e il 31 dicembre sono sospese le corse serali (da Torino 20:15 e 22:00, da Orbassano 23:45, da Giaveno 20:10 e 22:10)."
  },
  {
   "dal": "2026-12-22",
   "al": "2027-01-01",
   "testo": "Cavourese: il 25/12 e il 01/01 il servizio festivo delle linee 252 e 220 è soppresso."
  },
  {
   "dal": "2026-12-09",
   "al": "2027-06-10",
   "testo": "Linea 253: nei PDF Cavourese in uso non ci sono corse la domenica e nei festivi, e da/per Coazze ci sono solo due corse scolastiche. Per questi casi chiedi conferma al vettore (011 397 0000)."
  }
 ],
 "sospese": [
  {
   "date": [
    "2026-12-24",
    "2026-12-31"
   ],
   "linea": "1511",
   "ora": 1215,
   "da": "Torino"
  },
  {
   "date": [
    "2026-12-24",
    "2026-12-31"
   ],
   "linea": "1511",
   "ora": 1320,
   "da": "Torino"
  },
  {
   "date": [
    "2026-12-24",
    "2026-12-31"
   ],
   "linea": "1511",
   "ora": 1425,
   "da": "Orbassano"
  },
  {
   "date": [
    "2026-12-24",
    "2026-12-31"
   ],
   "linea": "1511",
   "ora": 1210,
   "da": "Giaveno"
  },
  {
   "date": [
    "2026-12-24",
    "2026-12-31"
   ],
   "linea": "1511",
   "ora": 1330,
   "da": "Giaveno"
  }
 ],
 "vacanze_scuola": [
  [
   "2026-12-07",
   "2026-12-08"
  ],
  [
   "2026-12-23",
   "2027-01-06"
  ],
  [
   "2027-02-06",
   "2027-02-10"
  ],
  [
   "2027-03-25",
   "2027-03-30"
  ],
  [
   "2027-05-01",
   "2027-05-01"
  ],
  [
   "2027-06-02",
   "2027-06-02"
  ],
  [
   "2027-06-11",
   "2027-09-12"
  ]
 ],
 "linee": [
  {
   "linea": "1511",
   "titolo": "Giaveno – Trana – Orbassano – Torino",
   "vettore": "GTT",
   "validita": "orario del feed GTT",
   "inapp": true,
   "nota": "",
   "link": [
    [
     "Scarica PDF",
     "https://www.gtt.to.it/cms/risorse/intercomunale/oraripdf/1511.pdf"
    ],
    [
     "Tabella Torino → Giaveno",
     "https://www.gtt.to.it/cms/risorse/tabelle_orarie/timetables/1511E_As.html"
    ],
    [
     "Tabella Giaveno → Torino",
     "https://www.gtt.to.it/cms/risorse/tabelle_orarie/timetables/1511E_Di.html"
    ],
    [
     "Pagina e avvisi GTT",
     "https://www.gtt.to.it/cms/percorari/urbano?view=percorsi&bacino=E&linea=1511&Regol=OR"
    ]
   ]
  },
  {
   "linea": "1086",
   "titolo": "Giaveno – Trana – Rivoli",
   "vettore": "GTT",
   "validita": "orario del feed GTT",
   "inapp": true,
   "nota": "",
   "link": [
    [
     "Scarica PDF",
     "https://www.gtt.to.it/cms/risorse/intercomunale/oraripdf/1086.pdf"
    ],
    [
     "Tabella Giaveno → Rivoli",
     "https://www.gtt.to.it/cms/risorse/tabelle_orarie/timetables/1086E_As.html"
    ],
    [
     "Tabella Rivoli → Giaveno",
     "https://www.gtt.to.it/cms/risorse/tabelle_orarie/timetables/1086E_Di.html"
    ],
    [
     "Pagina e avvisi GTT",
     "https://www.gtt.to.it/cms/percorari/urbano?view=percorsi&bacino=E&linea=1086&Regol=OR"
    ]
   ]
  },
  {
   "linea": "253",
   "titolo": "Giaveno – Avigliana · diramazione Rivoli / Ferriera",
   "vettore": "Cavourese",
   "validita": "dal 09/12/2026",
   "inapp": true,
   "nota": "",
   "link": [
    [
     "Scarica PDF",
     "https://cavourese.it/files/orari/giaveno-val-sangone/253/Orario%20linea%20253%20-%20Tratta%20Giaveno-Avigliana%20con%20diramazione%20RIVOLI-FERRIERA-In%20vigore%20dal%2009-12-2026.pdf"
    ],
    [
     "PDF tratta Giaveno – Avigliana (dal 26/10/2026)",
     "https://cavourese.it/files/orari/giaveno-val-sangone/253/Orario%20253%20-%20In%20vigore%20dal%2026-10-2026%20-%20Tratta%20Giaveno-Avigliana.pdf"
    ]
   ]
  },
  {
   "linea": "253 navetta",
   "titolo": "Avigliana – Sacra di San Michele (stagionale)",
   "vettore": "Cavourese",
   "validita": "stagione 2026 finita il 1/11",
   "inapp": false,
   "nota": "Sabato, domenica e festivi da aprile a novembre.",
   "link": [
    [
     "Scarica PDF",
     "https://cavourese.it/files/orari/giaveno-val-sangone/253/Orario%20253%20-%20In%20vigore%20dal%2026-10-2026%20-%20Servizio%20stagionale%20Sacra%20di%20San%20Michele.pdf"
    ]
   ]
  },
  {
   "linea": "252",
   "titolo": "Coazze – Giaveno – Orbassano – Torino",
   "vettore": "Cavourese",
   "validita": "dal 09/12/2026",
   "inapp": false,
   "nota": "",
   "link": [
    [
     "Scarica PDF",
     "https://cavourese.it/files/orari/giaveno-val-sangone/252/Linea%20252%20-%20Orario%20in%20vigore%20dal%2009-12-2026.pdf"
    ]
   ]
  },
  {
   "linea": "254",
   "titolo": "Giaveno – Colle Braida",
   "vettore": "Cavourese",
   "validita": "dal 26/10/2026",
   "inapp": false,
   "nota": "",
   "link": [
    [
     "Scarica PDF",
     "https://cavourese.it/files/orari/giaveno-val-sangone/254/Orario%20254%20in%20vigore%20dal%2026-10-2026.pdf"
    ]
   ]
  },
  {
   "linea": "386",
   "titolo": "Ponte Pietra – Coazze – Giaveno",
   "vettore": "Cavourese",
   "validita": "dal 23/11/2026",
   "inapp": false,
   "nota": "",
   "link": [
    [
     "Scarica PDF",
     "https://cavourese.it/files/orari/giaveno-val-sangone/386/Orarrio%20386%20in%20vigore%20dal%2023-11-2026.pdf"
    ],
    [
     "Scolastico Piossasco – Giaveno",
     "https://cavourese.it/files/orari/giaveno-val-sangone/386B/38601Scol.PDF"
    ]
   ]
  },
  {
   "linea": "801 / 803",
   "titolo": "Urbano Giaveno: Maddalena – Chiarmetta",
   "vettore": "Cavourese",
   "validita": "dal 26/10/2026",
   "inapp": false,
   "nota": "",
   "link": [
    [
     "Scarica PDF",
     "https://cavourese.it/files/orari/Urbano%20Giaveno/Orario%20801%20in%20vigore%20dal%2026-10-2026.pdf"
    ]
   ]
  },
  {
   "linea": "802",
   "titolo": "Urbano Giaveno: Provonda",
   "vettore": "Cavourese",
   "validita": "orario al pubblico",
   "inapp": false,
   "nota": "",
   "link": [
    [
     "Scarica PDF",
     "https://cavourese.it/files/orari/Urbano%20Giaveno/802.pdf"
    ]
   ]
  },
  {
   "linea": "344",
   "titolo": "Bruino – Avigliana",
   "vettore": "Cavourese",
   "validita": "dal 26/10/2026",
   "inapp": false,
   "nota": "",
   "link": [
    [
     "Scarica PDF",
     "https://cavourese.it/files/orari/giaveno-val-sangone/344/Orario%20344%20in%20vigore%20dal%2026-10-2026.pdf"
    ]
   ]
  },
  {
   "linea": "353",
   "titolo": "Caselette – Alpignano – Avigliana",
   "vettore": "Cavourese",
   "validita": "dal 26/10/2026",
   "inapp": false,
   "nota": "",
   "link": [
    [
     "Scarica PDF",
     "https://cavourese.it/files/orari/giaveno-val-sangone/353/Orario%20353%20in%20vigore%20dal%2026-10-2026.pdf"
    ]
   ]
  }
 ]
};
