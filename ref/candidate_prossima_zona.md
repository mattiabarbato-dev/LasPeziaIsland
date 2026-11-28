# Prossima zona a teletrasporto: confronto delle candidate

Autore: geo-scout, 2026-11-28. Solo ricerca: nessun lavoro in Blender o UEFN, nessun file Google salvato.
Scopo: scegliere la terza zona della città (dopo Passeggiata Morin e Piazza Garibaldi) in base a **quanti dati aperti** abbiamo per
costruirla fedelmente, poi all'interesse per il gioco.

**Legenda:** **[V]** verificato da fonte citata (query o documento) · **[S]** stima o giudizio da confermare.
**Criterio escluso su richiesta dell'utente (2026-11-28):** le foto già presenti in `ref/foto/` non entrano nel punteggio (riguardano
solo Morin e Garibaldi). In fondo a ogni candidata c'è l'elenco delle foto che servirebbero dall'utente.

---

## 1. Fonti interrogate e metodo

| Fonte | Cosa ho misurato | Accesso e data | Licenza |
|---|---|---|---|
| **OpenStreetMap** (Overpass API) | Estratto completo del centro, bbox lat 44.099-44.114, lon 9.806-9.833 (5,7 MB, 2186 edifici). Per ogni candidata: edifici con almeno un vertice entro 12 m dal poligono della piazza (40 m per Piazza Europa, 25 m per Chiodo e Castello), quanti hanno `building:levels`/`height`/`roof:shape`; alberi, fontane, monumenti, opere d'arte, arredi entro 3 m dal poligono; `surface` delle vie | overpass-api.de, timestamp dati 2026-11-28T05:37Z [V] | ODbL, "© OpenStreetMap contributors" (già in `docs/CREDITS.md`) |
| **Regione Liguria, DB Geotopografico National Core 1:5000 (NC5), III edizione, Provincia della Spezia** | Strati WFS `M2052:L6871` Edificio (ingombro al suolo), `L6911` Punto quotato, `L6875`/`L6874` Manufatto monumentale e di arredo, `L6885` Localizzazione di manufatto, `L6938` Elemento di copertura. Nel centro: **2045 edifici, 4374 punti quotati** (2095 "in gronda o su copertura", 2100 "al piede", 179 "suolo"), 18 fontane, 1 monumento areale, 8 monumenti/tabernacoli puntuali, 77 pensiline [V] | `https://geoservizi.regione.liguria.it/geoserver/M2052/wfs`, scaricato 2026-11-28; metadati `srvcarto.regione.liguria.it/geoservices/REST/metadata/scheda_xml/2329` (anno 2021, restituzione aerofotogrammetrica con indagini di campagna) [V] | **CC BY 4.0** (letto nei metadati 2329 e 2658) [V]. Attribuzione da aggiungere in `docs/CREDITS.md`: "Contiene dati Regione Liguria, DB Geotopografico NC5, CC BY 4.0" |
| **Copernicus DEM GLO-30** (`ref/dem/`) | Già disponibile; è un DSM a 30 m e nel centro non distingue una piazza dai tetti. Per i dislivelli ho usato i **punti quotati NC5** "al piede" degli edifici (precisione decimetrica), molto più adatti | — | vedi `ref/dem/README.md` |
| **Wikimedia Commons** (API) | (a) file nelle categorie dedicate, sottocategorie a profondità 1; (b) file **geolocalizzati** entro 80-110 m dal centro (`list=geosearch`), con licenza di ognuno | commons.wikimedia.org, 2026-11-28 [V] | CC0/PD, CC BY, CC BY-SA (vedi tabella). **CC BY-SA**: se una texture deriva dalla foto, la texture va condivisa con la stessa licenza; meglio usarle come riferimento |
| **Panoramax** (foto a livello strada, alternativa aperta a Mapillary) | Foto entro il raggio di ogni candidata; griglia di celle ~280 m su tutto il centro | api.panoramax.xyz, 2026-11-28 [V] | **CC BY-SA 4.0** (tutte) [V] |
| **Mapillary** | **Non misurabile**: l'API Graph e le tile vettoriali richiedono un token OAuth (risposta "Invalid OAuth 2.0 Access Token", tile 403) [V]. Serve un token dell'utente per contarle | — | CC BY-SA 4.0 |
| **it.wikipedia / Wikidata** | Voci esistenti e misure citate | API, 2026-11-28 [V] | testi CC BY-SA: usati solo come fatti, nulla copiato |
| **Ortofoto regionali** | Il WMS regionale ha risposto 502 al GetCapabilities; nei risultati di ricerca c'è AGEA 2022 citata come fonte di altri strati, ma **licenza e servizio dell'ortofoto non verificati** [S] | — | da chiedere allo Sportello cartografico (infoter@regione.liguria.it) |
| **Google Street View** | Non interrogato (solo riferimento visivo, CLAUDE.md §5). Copertura presumibile in tutte le candidate su strada pubblica; scarsa o assente dentro il Castello e sotto la tettoia del mercato [S] | — | solo visivo |

### Scoperta importante: altezze reali degli edifici (vale per tutte le zone)
Il DB NC5 ha per quasi ogni edificio un **punto quotato in gronda** (dentro l'impronta) e uno o più **punti al piede** (sul perimetro).
**Altezza in gronda = quota gronda − quota al piede.** Nelle candidate la copertura è del **97-100 %** degli edifici affacciati [V].
Inoltre la geometria `L6871` porta la Z della gronda su ogni vertice.
**Controllo su Piazza Garibaldi** (stime da foto in `ref/piazza_garibaldi.md` §6, NC5 in gronda, quindi senza cornicione e attico):
A 17,3 m (foto ~19) · B 21,6 (~19) · C 17,3 (17-20) · D 17,1 (~19, non fotografato) · G 21,1 (22-23) · H 18,4 (~19) [V NC5, S foto].
Accordo entro 1-2 m, coerente con cornicioni di 1-2 m sopra la gronda. **Si può usare anche per correggere Garibaldi** (D, E, F).
OSM invece ha `building:levels` solo per **213 edifici su 2186 (9,7 %)**, `height` per 16, `roof:shape` per 19 [V].

---

## 2. Tabella comparativa

Punteggi 0-10 [S] (giudizio del geo-scout sui numeri sotto). **Dati** = OSM + NC5 + Commons + Panoramax + Wikipedia/Wikidata + documentazione
dell'elemento iconico. **Interesse** = riconoscibilità per uno spezzino, spazio giocabile, idee di gioco. **Complessità** = lavoro di modellazione
(B bassa, M media, A alta). Totale = 0,6 × dati + 0,4 × interesse (la scelta va fatta soprattutto sui dati, come richiesto).

| # | Candidata | Area aperta OSM [V] | Edifici affacciati: OSM con piani / NC5 con altezza [V] | Dislivello al piede (NC5) [V] | Elementi iconici in OSM/NC5 [V] | Commons: categoria / geolocalizzati [V] | Panoramax [V] | Dati | Interesse | Compl. | **Totale** |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | **Piazza Verdi** (Archi di Buren, Palazzo delle Poste) | 8854 m² | 2/14 · 12/12 (4,8-30,3 m) | 1,2 m | Archi di Buren (Wikidata Q113388745), Poste (Q3891521), 2 fontanelle | 11 / 6 | 0 | 7 | 9 | M | **7,8** |
| 2 | **Via del Prione** (tratto Garibaldi → Beverini) | via, ~6-9 m di luce [S] | 15/26 · 26/26 (3,9-30,7 m, più 61,5 m) | 3,6 m | edificio con Wikidata Q3868269; nessun arredo mappato | – / 11 | **403** (+1000 attorno a Garibaldi) | 8 | 7 | M | **7,6** |
| 3 | **Piazza Europa + Cattedrale di Cristo Re** | 6673 m² | 0/9 · 9/9 (9,1-46,5 m) | **11,2 m** (piazza ~2 m, sagrato 13,3 m) | 4 fontane (poligoni), Memoriale ai Caduti, Cattedrale (Q2942687) | 12 / 14 | 0 | 7 | 8 | M | **7,4** |
| 4 | **Castello San Giorgio** | 1711 m² (impronta) | 0/5 · 5/5 (7,7-14,2 m) | **13,4 m** (34,5-47,9 m s.l.m.) | castello (Q1048817), rovine | **40 / 21** | 0 | 6 | 8 | **A** | 6,8 |
| 5 | **Piazza Cavour + mercato coperto** | 9794 m² (tettoia 5582 m²) | **11/12** · 12/12 (10,3-25,0 m) | 1,7 m | tettoia del mercato, 6 filari d'alberi, panchina, lampione | 8 / 7 | 0 | 6,5 | 7 | M | 6,7 |
| 6 | **Piazza Brin** | 5148 m² | 1/8 · 6/6 (20,5-27,4 m) | 0,9 m | Fontana delle voci, NS della Salute (Q3669417), **17 panchine**, 9 aiuole | 20 / 5 | 0 | 6,5 | 6 | B-M | 6,3 |
| 7 | **Piazza Beverini** (Santa Maria Assunta) | 3002 m² | 1/12 · 11/11 (8,8-25,9 m) | 1,5 m | chiesa (Q3667833) | **34** / 11 | 0 | 6,5 | 6 | M-A | 6,3 |
| 8 | **Piazza Chiodo** (Porta dell'Arsenale) | 4665 m² | 0/5 · 6/6 (16,4-27,2 m) | 2,6 m | monumento a Chiodo (NC5), arsenale | 42* / 11 | 0 | 6 | 6 | M | 6,0 |
| 9 | **Piazza Sant'Agostino** | 747 m² | 2/8 · 8/8 (3,9-40,5 m) | 0,6 m | statue di Wagner (bronzo, 2019) e Virginia Oldoini, fontana NC5, chiesa (Q3668204) | 9 / 9 | 0 | 6 | 5 | M-A | 5,6 |
| – | *Piazza Garibaldi (riferimento, già fatta)* | 2143 m² | 2/11 · 11/11 (2,7-22,4 m) | 1,5 m | Fontana del Dialogo | 2 / 7 | ~1000 | – | – | – | – |

\* Per Chiodo la categoria "Arsenal of La Spezia" include piante storiche e il museo navale: solo una parte riguarda la piazza.
Escluse dopo il primo passaggio (pochi dati e poco riconoscibili): Piazza Mentana (604 m², nessun elemento), Piazza Cesare Battisti,
Piazza Matteotti (parcheggio), Piazza Ramiro Ginocchio (411 m²), Piazza Saint Bon (troppo vicina a Garibaldi, 11 alberi mappati).
"Piazza del Bastione" non esiste in OSM con questo nome [V].

---

## 3. Le candidate in dettaglio

### 3.1 Piazza Giuseppe Verdi
- **Posizione** [V OSM]: centro lat 44.10619, lon 9.82571 (way 514984616, `place=square`, `surface=paved`, Wikidata Q111988479). ~330 m a NE
  della Cattedrale di Cristo Re lungo Via Chiodo/Via Veneto [S], ~560 m dall'origine del progetto.
- **OSM** [V]: area 8854 m²; 14 edifici affacciati, 2 con piani (Palazzo degli Studi Umberto I, `school`, 4 piani); Palazzo delle Poste con
  Wikidata; opera d'arte "Archi di Daniel Buren" (nodo 13045313005, `artwork_type=arch`, autore Daniel Buren). Superfici delle vie: 7 concrete,
  3 asphalt, 3 paving_stones, 2 sett. **Nessun albero mappato.**
- **NC5** [V]: 12/12 edifici con altezza in gronda: 4,8 · 6,5 · 14,7 · 20,8 · 20,8 · 22,1 · 22,2 · 22,5 · 23,6 · 24,1 · 26,6 · 30,3 m.
  Piazza quasi piana (piede 1,7-2,9 m s.l.m.).
- **Wikipedia** [V]: voce "Palazzo delle Poste (La Spezia)": progetto di Angiolo Mazzoni, inaugurato nel novembre 1933; mosaico futurista di
  Fillia e Prampolini nella torre (~200 m²); **"nel 2015 gli alberi sono stati eliminati per dare spazio a un progetto di riqualificazione
  dell'artista Daniel Buren"**; fontana restaurata nel 2022. Nessuna voce dedicata alla piazza su it.wikipedia.
- **Commons** [V]: categoria "Piazza Giuseppe Verdi (La Spezia)" + "Palazzo delle Poste (La Spezia)": 11 file (10 CC BY-SA, 1 PD);
  6 file geolocalizzati entro 100 m (tutti CC BY-SA 4.0). Panoramax: 0.
- **Iconico:** gli archi bianchi e colorati di Buren e la torre delle Poste. Gli archi sono **un modulo ripetuto** (poca modellazione, molta
  riconoscibilità). Numero, misure e colori degli archi **non sono in nessuna fonte aperta trovata** [S]: vanno contati dalle foto.
- **Gioco:** spazio ampio e piano, archi come coperture e percorsi a slalom, torre delle Poste come faro visivo; buona "arena" per liberare la
  piazza dalle Ombre.
- **Attenzione diritti** [S]: Buren è vivente e l'Italia non ha una libertà di panorama piena per le opere d'arte. Prima di pubblicare,
  l'utente decida se riprodurre gli archi fedelmente o in versione ispirata (vale anche per le opere recenti delle altre candidate).
- **Manca:** misure degli archi, materiali della pavimentazione, facciata delle Poste dal vero, alberi rimasti (se ce ne sono).
- **Foto da chiedere all'utente:** (1) panoramica da ogni lato (4 foto); (2) un arco di Buren di fronte e di lato, con una persona vicino
  per la scala; (3) Palazzo delle Poste: facciata intera e torre; (4) pavimentazione da vicino; (5) i fronti degli altri palazzi; (6) fontana.

### 3.2 Via del Prione (tratto basso, da Piazza Garibaldi a Piazza Beverini)
- **Posizione** [V OSM]: way 104071891 (`highway=pedestrian`, `surface=paving_stones`, Wikidata Q134690594), centro lat 44.10620, lon 9.81917.
  Parte proprio dallo sbocco SE di Piazza Garibaldi, dove c'è già il ritorno (`ref/piazza_garibaldi.md` §11).
- **OSM** [V]: 26 edifici affacciati, **15 con piani** (il miglior rapporto fra le candidate dopo Cavour), 1 con `roof:shape`; superfici:
  12 paving_stones, 2 concrete:plates, 4 asphalt. Arredi quasi assenti (1 cestino).
- **NC5** [V]: 26/26 edifici con altezza: da 3,9 a 30,7 m (mediana ~17 m), più un edificio da 61,5 m (probabile palazzo alto in seconda linea,
  da verificare). Pendenza dolce: piede da 2,4 a 6,0 m s.l.m.
- **Panoramax** [V]: **403 foto CC BY-SA 4.0** in una sequenza del febbraio 2026 lungo la via, più ~1000 attorno a Garibaldi (febbraio-marzo
  2026). **Unica candidata con foto aperte a livello strada.** Commons: nessuna categoria per la via; 11 file geolocalizzati entro 90 m
  (8 CC BY-SA 4.0, 2 PD, 1 CC BY 2.0). Wikipedia: voce "Prione" (storia del borgo).
- **Gioco:** corridoio stretto e lungo, bello per un inseguimento o una "corsa delle Ombre" da Garibaldi verso il centro storico; meno adatto
  a una piazza-arena. Riusa il kit di facciate di Garibaldi (stesso periodo e stile [S]).
- **Nota:** non è una piazza separata; potrebbe essere un'**estensione a piedi della zona Garibaldi** invece di un nuovo teletrasporto.
- **Manca:** facciate dal vero per le texture (le foto Panoramax sono CC BY-SA: se ne derivano texture, vanno rilasciate CC BY-SA), insegne,
  larghezza esatta (OSM senza `width`).
- **Foto da chiedere:** una foto per facciata, a coppie dai due lati, ogni ~15 m; incroci con Via D'Isengard e Via Cavour.

### 3.3 Piazza Europa e Cattedrale di Cristo Re
- **Posizione** [V OSM]: relation 19172605 (`highway=pedestrian`, `surface=paving_stones`), centro lat 44.10770, lon 9.82853; cattedrale way
  205837080 (`building=cathedral`, `start_date=1975`, Wikidata Q2942687, impronta 2095 m²).
- **OSM** [V]: area 6673 m²; **4 fontane** mappate come poligoni (way 1346453626-629), "Memoriale ai Caduti di tutte le Guerre" (way 912883773),
  2 memoriali puntuali, 3 scalinate attorno alla cattedrale; nessun edificio con piani o altezza; nessun albero.
- **NC5** [V]: 9 edifici entro 40 m, tutti con altezza (9,1-46,5 m; la cattedrale 16,3 m in gronda sopra il suo piede a 13,3 m s.l.m.).
  **Dislivello 11,2 m** fra la piazza (~2 m s.l.m.) e il sagrato della cattedrale (13,3 m): scalinate e portici da modellare.
- **Wikipedia** [V] (voce "Cattedrale di Cristo Re (La Spezia)"): progetto di Adalberto Libera (1956), completata da Cesare Galeazzi e consacrata
  il 3 maggio 1975; **si eleva fino a 17 m sulla piazza**; **cupola ribassata Ø 50 m** monolitica; **12 pilastri Ø 1 m alti 8 m**; cripta sotto i
  portici al livello della piazza. Pianta circolare: volume semplice da modellare in proporzione alla sua presenza.
- **Commons** [V]: "La Spezia Cathedral" + "Cattedrale Cristo Re" + "Palazzo municipale (La Spezia)": 12 file (9 CC BY-SA, 3 PD); 14 geolocalizzati
  entro 110 m (8 CC BY-SA 4.0, 5 PD, 1 CC0). Panoramax: 0.
- **Gioco:** la piazza più grande e "monumentale"; la cattedrale su podio è una perfetta **fortezza del boss** (scalinate, portici, terrazza
  circolare); le fontane fanno da coperture.
- **Attenzione diritti** [S]: architettura di Libera (morto nel 1963) e Galeazzi: diritti d'autore ancora vivi; stesso discorso di Buren.
- **Manca:** pianta del podio e delle scalinate (OSM ha solo le linee), quote dei portici, aspetto delle fontane, facciate del Palazzo civico.
- **Foto da chiedere:** cattedrale dai 4 lati e da lontano; scalinate con una persona per la scala; portici; le 4 fontane; i palazzi attorno.

### 3.4 Castello San Giorgio
- **Posizione** [V OSM]: way 1092365286 (`historic=castle`, `castle_type=fortress`, Via XXVII Marzo 36, Wikidata Q1048817), centro lat 44.10649,
  lon 9.82160. Sopra Piazza Sant'Agostino e Piazza Beverini.
- **NC5** [V]: 5 edifici, altezze 7,7-14,2 m; **dislivello 13,4 m** fra i piedi degli edifici (34,5-47,9 m s.l.m.).
- **Wikipedia** [V]: primo nucleo del 1262 (Nicolò Fieschi), corpo a valle del 1443, Bastia del 1554, nuovo corpo a pianta quadrata con bastioni
  poligonali 1607-1608, restauri 1985-1998; resto di torre a pianta quadrata di **5,50 m di lato**.
- **Commons** [V]: **40 file** in categoria (27 CC BY-SA, 13 PD) e **21 geolocalizzati** (17 CC BY-SA 4.0, 4 PD): la candidata più fotografata.
- **Gioco:** verticalità, bastioni, vista sul golfo; ideale come zona finale. **Complessità alta**: muri a scarpa, terrazze, pendio, museo.
- **Manca:** pianta delle mura e delle quote (NC5 ha i muri di sostegno: strato `L6889/L6890` non ancora scaricato), interni.
- **Foto da chiedere:** giro completo esterno, rampe d'accesso, bastioni, cortile, vista verso il golfo.

### 3.5 Piazza Cavour e mercato coperto
- **OSM** [V]: way 1209507203 (`place=square`), 9794 m²; tettoia del mercato way 191987965 (`building=roof`, `amenity=marketplace`, lun-sab
  7-14), 5582 m²; **11 edifici su 12 con piani** (il meglio di OSM); 6 filari d'alberi, 1 panchina, 1 lampione, 1 cestino.
- **NC5** [V]: 12/12 con altezza (10,3-25,0 m); piede 2,5-4,2 m.
- **Commons** [V]: 8 file in categoria (6 CC BY-SA, 2 PD), 7 geolocalizzati. Panoramax: 0. Nessuna voce Wikipedia dedicata.
- **Gioco:** bancarelle come coperture, la tettoia come tetto praticabile. Complessità media (struttura della tettoia modulare [S]).
- **Nota:** per Garibaldi l'utente ha scelto "niente mercato"; qui il mercato è il soggetto stesso della piazza.
- **Foto da chiedere:** struttura della tettoia (pilastri, travi, copertura), bancarelle, fronti delle case.

### 3.6 Piazza Benedetto Brin
- **OSM** [V]: relation 15756944 (`surface=paving_stones`), 5148 m²; Fontana delle voci (way 526429515), chiesa di Nostra Signora della Salute
  (Q3669417), **17 panchine, 9 aiuole**, 1 fontanella. Quartiere Umbertino.
- **NC5** [V]: 6/6 con altezza (20,5-27,4 m): palazzi regolari, buoni per un kit modulare. Piede 6,9-7,8 m: piana.
- **Commons** [V]: 20 file (10 CC BY-SA, 9 CC0/PD, 1 CC BY), 5 geolocalizzati (CC BY-SA 2.0).
- **Gioco:** piazza giardino a pianta regolare, facile da leggere; meno iconica fuori dal quartiere [S].

### 3.7 Piazza Giulio Beverini (Santa Maria Assunta)
- **OSM** [V]: way 1361170138, 3002 m², nessuna superficie; chiesa di Santa Maria Assunta (way 305162261, Q3667833), antica procattedrale (voce
  Cristo Re). **NC5**: 11/11 con altezza (8,8-25,9 m), piede 1,7-3,1 m s.l.m.
- **Commons** [V]: **34 file** in categoria (21 CC BY-SA, 13 PD: anche fotografie storiche), 11 geolocalizzati.
- **Gioco:** facciata a fasce della chiesa molto riconoscibile [S]; piazza raccolta. Vicina al Prione (~150 m [V calcolo]) e a Sant'Agostino.

### 3.8 Piazza Domenico Chiodo (Porta dell'Arsenale)
- **OSM** [V]: way 797136339, 4665 m², vie tutte in asfalto; 5 edifici, nessuno con piani. **NC5**: monumento (colonna/monumento puntuale) e
  6 edifici con altezza (16,4-27,2 m).
- **Commons** [V]: 42 file nella categoria dell'Arsenale (24 PD/CC0, molte piante storiche), 11 geolocalizzati. Voce Wikipedia "Monumento al
  Generale Chiodo" esistente.
- **Nota:** ~370 m dall'origine del progetto [V calcolo], quindi vicina alla Morin: forse più adatta a un'estensione del fondale che a una zona
  a teletrasporto. Area militare oltre la porta: solo fondale.

### 3.9 Piazza Sant'Agostino
- **OSM** [V]: way 329670435 (`paving_stones`), solo **747 m²**; statue "Richard Wagner" (Aidyn Zeinalov, bronzo, 2019) e "Busto a Virginia
  Oldoini"; 3 ristoranti; chiesa dei Santi Giovanni e Agostino (Q3668204, **navata 40 × 7,50 m, alta 14 m** [V it.wikipedia]).
- **NC5** [V]: 8/8 con altezza (3,9-40,5 m), fontana. **Commons**: 9 in categoria, 9 geolocalizzati.
- **Gioco:** troppo piccola da sola; potrebbe stare in una zona "centro storico" insieme a Beverini e al Castello.

---

## 4. Raccomandazione

**Prima scelta: Piazza Verdi** (totale 7,8).
- I dati bastano per costruirla fedelmente senza indovinare: impronte e **altezze reali NC5 per 12 edifici su 12** (licenza **CC BY 4.0**, senza obbligo di condivisione),
  piazza piana (1,2 m di dislivello), poligono OSM con Wikidata, fatti storici verificati sulle Poste (Mazzoni 1933, alberi tolti nel 2015 per
  Buren), 17 foto aperte su Commons.
- Ha la massima riconoscibilità per uno spezzino ("gli archi di Buren", "le Poste"), uno spazio grande e piano adatto a un'arena da liberare
  dalle Ombre, e l'elemento iconico è **un modulo ripetuto**: tanta resa con poca modellazione. Il pezzo unico difficile è la torre delle Poste.
- Punti deboli: nessuna foto aperta a livello strada (Panoramax 0, Mapillary non verificabile senza token), misure degli archi assenti dalle fonti,
  questione dei diritti sull'opera di Buren (decisione dell'utente).

**Alternativa: Via del Prione** (7,6), se l'utente preferisce **massimizzare i dati e il riuso**.
- È la candidata con più dati in assoluto: 26 edifici con altezza NC5, 15 con piani in OSM e **403 foto Panoramax CC BY-SA** lungo la via.
- Parte da Piazza Garibaldi (già costruita, ritorno già posato all'imbocco del Prione) e riusa il suo kit di facciate; si potrebbe fare come
  estensione a piedi della zona Garibaldi, senza un nuovo teletrasporto.
- Punto debole: è una via stretta e lunga, non una piazza; per il gioco serve un'idea diversa (inseguimento, corsa).

Se l'utente vuole il "colpo d'occhio" più forte, **Piazza Europa con la Cattedrale** (7,4) è la terza: misure ufficiali della cattedrale
(17 m, cupola Ø 50 m, 12 pilastri 1 × 8 m), ma c'è un dislivello di 11 m con scalinate da rilevare.

### Cosa serve dall'utente (per Piazza Verdi)
1. **Foto** (le sue foto valgono anche come texture, CLAUDE.md §5): 4 panoramiche dagli angoli; un arco di Buren di fronte, di lato e
   dall'alto (se possibile), **con una persona accanto** per la scala; il **numero degli archi** e i colori; Palazzo delle Poste intero e torre;
   pavimentazione da vicino; la fontana; i fronti degli altri palazzi; eventuali alberi o aiuole.
2. **Misure al sopralluogo** (bastano passi o metro): luce e altezza di un arco, spessore del pilastro, distanza fra due archi.
3. **Decisioni:** archi fedeli o ispirati (diritti di Buren); se dare un token Mapillary per contare le foto a livello strada.
4. Per l'attribuzione: aggiungere "Regione Liguria, DB Geotopografico NC5, CC BY 4.0" in `docs/CREDITS.md` quando si useranno le altezze.

---

## 5. Riproducibilità
- Query OSM: `[out:json];(nwr(44.099,9.806,44.114,9.833););out geom tags;` più le relation 19172605 e 15756944 con `out geom`.
- WFS NC5: `https://geoservizi.regione.liguria.it/geoserver/M2052/wfs?service=WFS&version=2.0.0&request=GetFeature&typeNames=M2052:L6871`
  (e `L6911`, `L6875`, `L6885`, `L6874`, `L6938`) `&outputFormat=application/json&srsName=urn:ogc:def:crs:EPSG::4326&bbox=44.099,9.806,44.114,9.833,urn:ogc:def:crs:EPSG::4326`.
  Altezza edificio = max(punti `L6911` "in gronda o su copertura" dentro l'impronta) − min(punti "al piede" entro 2,5 m dal perimetro).
- Commons: `list=categorymembers` (profondità 1) e `list=geosearch` (raggio 80-110 m), licenze da `extmetadata.LicenseShortName`.
- Panoramax: `https://api.panoramax.xyz/api/search?bbox=<lon_min>,<lat_min>,<lon_max>,<lat_max>&limit=1000`.
- Gli script e i dati grezzi del 2026-11-28 sono rimasti nello scratchpad della sessione (temporaneo); per la zona scelta il geo-scout
  produrrà la scheda completa con i dati in `ref/<zona>/`, come per Garibaldi.
