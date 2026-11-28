# Piazza Giuseppe Verdi (La Spezia): scheda di riferimento

Terza zona dell'isola, raggiungibile **solo con teletrasporto**, scelta dall'utente il 2026-11-28 (`ref/candidate_prossima_zona.md`).
Come Garibaldi va costruita lontano dalla passeggiata (1-2 km), chiusa dalle facciate, e non nella sua posizione geografica reale.
Autore: geo-scout, 2026-11-28. Nessun lavoro in Blender o UEFN, nessun commit.

**Legenda:** **[V]** verificato da fonte citata · **[S]** stima (foto, regola o ragionamento) da confermare ·
**[F]** letto o misurato sulle foto aperte di `ref/foto/piazza_verdi/web/` (sigle C1-C21, F1-F3 in `fonti.md`) o sulle **foto dell'utente**
`ref/foto/piazza verdi/` (sigle **U1-U16**, §10b), con la tolleranza indicata.
**Aggiornamento 2026-11-28 (geo-scout, foto dell'utente U1-U16):** riscritte §5.2-5.6 (portali: numero, sequenza, passo ~5,8 m), corretti §3,
§4 (tinte A/C e F/G, E senza torrette, D, I, L, M), §7-§9, §10 (C1 guarda a SW), §13, §16. Le righe corrette portano la sigla U della foto.

**Decisione dell'utente (2026-11-28, riportata dall'orchestratore):** gli archi di Daniel Buren vanno riprodotti **fedeli, il più esatti
possibile**. L'utente se ne assume la responsabilità come per le texture Street View. Prima di qualsiasi pubblicazione l'utente ricontrolla
questa scelta (nota in `docs/CREDITS.md`). Non serve quindi una variante "ispirata": la §5 descrive l'opera reale.

**Fonti**
- OpenStreetMap, estratto Overpass del 2026-11-28 (dati al 2026-11-28T06:05Z), bbox lat 44.1035-44.1090, lon 9.8220-9.8295 →
  `ref/osm/piazza_verdi.osm`. **© OpenStreetMap contributors, ODbL.** Impronte degli edifici: import "Regione Liguria".
- **Regione Liguria, DB Geotopografico NC5 (National Core 1:5000), III ed., CC BY 4.0**: WFS `M2052`, strati Edificio (`L6871`), Punto
  quotato (`L6911`), Manufatti (`L6874`, `L6875`, `L6885`), Elemento di copertura (`L6938`), scaricati il 2026-11-28. Dati grezzi in
  `ref/piazza_verdi/nc5/`, query in §18. Restituzione aerofotogrammetrica, validità dal 2018-11-19.
- it.wikipedia "Palazzo delle Poste (La Spezia)" e "Palazzo del Governo (La Spezia)"; Wikidata Q113388745 (Archi di Daniel Buren),
  Q3891521 (Poste), Q111988479 (piazza). Solo fatti, nessun testo copiato.
- Articoli: Finestre sull'Arte (2014, progetto Vannetti-Buren), Artribune (2017-01, inaugurazione), Travel on Art (colori dei filari),
  SiViaggia (vasche d'acqua, specchi, vetrate), Edilportale (2010, concorso). Link in §18.
- 24 foto con licenza libera (Commons + Flickr) in `ref/foto/piazza_verdi/web/`, elenco e licenze in `ref/foto/piazza_verdi/web/fonti.md`.
- **16 catture dell'utente** (Street View 2025, foto di utenti in Google Maps, una vista 3D) in `ref/foto/piazza verdi/` (cartella con lo
  spazio), schede in §10b. Deroga [SV] dell'utente (CLAUDE.md §5): valgono come riferimento e per le texture (non U16, vedi §10b);
  **geometrie Google vietate**. Nessuna altra fonte Google consultata.

---

## 1. Posizione e sistema locale

| Voce | Valore | Fonte |
|---|---|---|
| Piazza (OSM `place=square`) | way **514984616**, 32 vertici, area **8883 m²**, `surface=paved`, `lit=yes`, Wikidata Q111988479 | [V] OSM |
| Centroide d'area (origine locale) | **lat 44.1062178, lon 9.8258703** | [V] calcolo |
| Orientamento | il rettangolo minimo che contiene la piazza ha l'asse lungo ad **azimut 41°**: la piazza è **già allineata agli assi del progetto** (passeggiata 41,3°) | [V] calcolo |
| Posizione reale rispetto all'origine del progetto | E +47,4 m, N +512,3 m → **X 416,0 m, Y 302,5 m** di progetto, ~450 m dallo spawn. Solo informativo: la piazza **non** si costruisce lì | [V] calcolo |
| Quota del suolo | 1,67-2,0 m s.l.m. sul lato SE, 2,23-2,91 m sul lato NW (punti quotati NC5 al piede): **dislivello ~1,2 m** salendo verso il Palazzo delle Poste e la collina | [V] NC5 |

### Sistema locale della piazza (da usare in Blender)
- **Origine (0,0,0):** centroide d'area della piazza (sopra), a **quota 2,00 m s.l.m.** = Z 0 (piano del marciapiede lato SE e delle
  corsie). Le quote NC5 si convertono con `Z = quota − 2,00`.
- **Assi come il progetto e come Garibaldi:** +X = azimut **41,3°** (asse lungo della piazza, verso Via Vittorio Veneto, NE),
  +Y = azimut **311,3°** (verso il Palazzo delle Poste e la collina, NW), Z in alto, metri.
- Conversione da Est/Nord (m, rispetto all'origine): `X = 0,660·E + 0,751·N` · `Y = −0,751·E + 0,660·N` (formule di `ref/area.md` §2).
  E/N da lat/lon (equirettangolare, errore < 0,1 % sui 300 m): `E = (lon − 9.8258703)·π/180·6378137·cos(44.1062178°)`,
  `N = (lat − 44.1062178)·π/180·6378137`.
- Una direzione di azimut *a* forma con +X l'angolo **θ = 41,3° − a** (positivo verso +Y).
- Tutte le coordinate di questa scheda sono **(X; Y) locali**, salvo dove è scritto E/N. La conversione in UE è in §15.

---

## 2. Contorno e dimensioni

| Voce | Valore | Fonte |
|---|---|---|
| Forma | **rettangolo allungato** NE-SW, chiuso sui lati lunghi da 9 edifici e attraversato in testa da due strade (Via Tommaseo a SW, Via XX Settembre a NE) | [V] OSM |
| Lunghezza fra le facciate delle testate | **190,3 m** (X −95,6 → +94,7), **~220 m** fra le facciate oltre le strade di testata (X −107 → +113) | [V] OSM |
| Larghezza fra le facciate dei lati lunghi | **43,4 m** (Y −23,4 → +20,0); davanti alle Poste, arretrate, **51,2 m** (fino a Y 27,8) | [V] OSM |
| Divisione in tre settori | due attraversamenti pedonali a **X −40** (cubetti, `sett`) e **X +35,5** (lastre), allineati alle vie laterali → settore O (X −95…−40, 55 m), **settore centrale davanti alle Poste** (X −40…+35,5, 75 m), settore E (X +35,5…+95, 60 m) | [V] OSM ways 651779508, 249724308 |
| Corsie dei bus e filobus | due corsie a senso unico in calcestruzzo (`service`, `bus=designated`, `trolley_wire=yes`): **Y −13,5** verso +X (NE) e **Y +8,0** verso −X (SW), per tutta la lunghezza; taxi ammessi | [V] OSM ways 796971169-172, 1423017333 |
| Asse pedonale centrale | footway `paving_stones` lungo **Y −3** da X −95 a +94 (è l'asse dei portali e della cavea) | [V] OSM way 651779509 |
| Sezione trasversale (proposta) | marciapiede SE Y −23,4…−15,3 (8 m) · corsia bus Y −15,3…−11,8 (3,5 m) · **fascia centrale** Y −11,8…+6,3 (18 m) · corsia bus Y +6,3…+9,8 · marciapiede NW Y +9,8…+20,0 (10 m, fino a 27,8 davanti alle Poste) | assi [V] OSM; larghezze [S] da C3, C4 |

### Fronti che chiudono la piazza (vertici delle impronte OSM)
| Fronte | Edificio (lettera, OSM) | Da X | A X | Filo Y | Lunghezza |
|---|---|---|---|---|---|
| SE | **A**, way 205841157 | −95,6 | −73,3 | −23,2 | 22,3 m |
| SE | **B**, way 205839930 (corpo basso) | −73,5 | −67,8 | −23,2 | 5,7 m |
| SE | **C**, way 205841098 | −67,9 | −45,6 | −23,1 | 22,3 m |
| — sbocco Via Massimo d'Azeglio — | | −45,6 | −33,7 | | 11,9 m |
| SE | **D**, way 205837714 | −33,7 | +30,4 | −23,6 | 64,1 m |
| — sbocco Via Pietro Micca — | | +30,4 | +41,7 | | 11,3 m |
| SE | **E**, way 205839961 | +41,7 | +94,7 | −23,3 | 53,0 m |
| NW | **F**, relation 2765544 | −95,8 | −71,4 | +20,0 | 24,4 m |
| NW | **G**, way 205842596 | −71,4 | −45,8 | +20,0 | 25,6 m |
| — sbocco Via del Torretto e Scalinata Fillia (fontana futurista) — | | −45,8 | −30,0 | | 15,8 m |
| NW (arretrato) | **H Palazzo delle Poste**, way 205837082 (+ torre way 205841815) | −30,0 | +29,9 | +27,8 (torre +26,5) | 59,9 m |
| — sbocco Via dei Colli — | | +29,9 | +42,0 | | 12,1 m |
| NW | **I Palazzo degli Studi Umberto I**, way 205836693 | +42,0 | +94,3 | +20,6 | 52,3 m |
| Testata SW (oltre Via Tommaseo) | **L** relation 2765560 (Y 7,9…33,6) · **M** relation 2765567 (Y −48,1…−12,2) | −107 | −156 | | Via Chiodo fra le due: luce **20,1 m** |
| Testata NE (oltre Via XX Settembre) | **N Palazzo del Governo** relation 11684853 (Y −48,7…−11,9) · **O** way 205843306 (Y 8,1…33,4) | +113 | +158 | | Via Vittorio Veneto fra le due: luce **20,0 m** |

---

## 3. Vie che sboccano nella piazza

Luce = distanza fra le facciate OSM allo sbocco (nessuna via ha `width`, salvo la ciclabile di Viale Italia). Assi in `vie_osm_locale.csv`.

| Via | Sbocco (X; Y) | Luce | Direzione | Tipo e superficie OSM | Note dalle foto |
|---|---|---|---|---|---|
| **Via Domenico Chiodo** | (−101; −5) | **20,1 m** | −X (SW), verso il mare e Piazza Chiodo | `residential`, asfalto, 2 corsie, senso unico | [F] C1, U13: la via **scende libera** verso il mare e in fondo, sopra i tetti, c'è la **collina grande** (Monte Parodi/Biassa). L'edificio col **grande arco a piano terra** non è in asse: è il fronte di testata a destra (lato NW, L o l'angolo di F) [F U5, U13; C4] |
| **Via Nicolò Tommaseo** | trasversale a X −101 | **11,3 m** | ±Y | `residential`, asfalto, senso unico; strisce zebrate a (−108,5; −5,3) e (−100,7; −15,6) | — |
| **Via Vittorio Veneto** | (+103; −3) | **20,0 m** | +X (NE) | `tertiary`, asfalto, senso unico | [F] U10, U11, C3: in fondo **colline basse** lontane (non la collina grande, che è a SW: C1 guarda a SW); a sinistra (NW) il fronte O, salmone, con un arco a piano terra [F C3, U10] |
| **Via XX Settembre** | trasversale a X +103 | **18,5 m** | ±Y | `tertiary`, asfalto, doppio senso; strisce zebrate a (103,5; −21,7) e (103,5; 14,6) | [F] C7, C18: semafori, cartelli, motorini |
| **Via Massimo d'Azeglio** | (−40; −24) | 11,9 m | −Y (verso il mare) | primi 30 m `pedestrian` asfalto, poi `residential` | — |
| **Via Pietro Micca** | (+35; −24) | 11,3 m | −Y | primi 43 m `pedestrian` asfalto; obelisco OSM a (35,0; −47,9) | [F U12] è la "stradina verso Viale Italia" dell'utente: fra D (crema, magnolia all'angolo) ed E (Liberty bianco, pasticceria con tende rosse); in fondo **le palme** di Viale Italia e dei Giardini, cioè la strada verso la Passeggiata Morin. Allo sbocco il **portale nero a righe B/N** (§5.4) |
| **Via del Torretto** | (−39; +20) | ~15 m con la scalinata | +Y, sale verso la collina | `pedestrian`, **cubetti** (`sett`) | storica (quartiere del Torretto demolito per le Poste [V Wikipedia]) |
| **Scalinata Fillia** | parte da (−39; 30), sale fino a (−32; 56) e (−38; 68) | — | +Y, sale a Via XX Settembre | `steps` | affianca il lato sinistro delle Poste [V Wikipedia]; alla base la **fontana futurista** (§6.6) |
| **Via dei Colli** | (+36; +20) | 12,1 m | +Y, sale | primi 24 m `pedestrian` lastre, poi strada in salita | — |

---

## 4. Edifici affacciati

Altezza **[V] NC5** = quota del punto quotato "in gronda o su copertura" − quota del punto "al piede" **nello stesso punto** (l'NC5 li
mette a coppie). È l'altezza in **gronda**: cornicioni e attici sporgono 1-2 m sopra (controllo su Garibaldi, scheda candidate §1).
Piani: OSM dove c'è (`building:levels`), altrimenti **[S] = (H − 4,5) / 3,4 + 1** (piano terra ~4,5 m, piani umbertini ~3,4 m) e foto.
Dati completi (tutti i 39 edifici entro 40 m) in `ref/piazza_verdi/nc5/nc5_altezze_edifici.csv`.

| Lett. | OSM, nome, attività | H gronda NC5 | Quota piede | Piani | Facciata e tetto [F] (foto) |
|---|---|---|---|---|---|
| **A** | way 205841157; Crédit Agricole (banca e bancomat, (−92; −27)); civici 41, 43 | **20,8 m** | 1,67 | PT + 5 [F U4] | **CORRETTO:** intonaco **rosso-salmone con cantonali, cornici e cornicione giallo ocra**, **persiane verdi**, balconi a balaustrini bianchi, cornicione a mensole; negozi a piano terra (insegna "elegantia" → §11) [F U4, U9, U13, C1, C4 sinistra] |
| **B** | way 205839930, corpo basso fra A e C | **4,8 m** | 1,67 | 1 [S] | passaggio/negozio a un piano [S] |
| **C** | way 205841098 (`house`, **5 piani OSM**); civici 32-40; panetteria "casalini punto caldo" ((−62; −24)) | **20,8 m** | 1,67 | **5** [V] + PT? | **CORRETTO:** come A (rosso-salmone e ocra), stesso isolato [F U13, C1, C4 sinistra] |
| **D** | way 205837714 (area `amenity=university` way 182888955); fermata bus SP117 davanti ((−25; −18,7)) | **22,1 m** | 2,00 | PT + 5 [S] | [F U12, U13, U16] intonaco **crema-avorio chiaro** (non giallo paglierino), finestre con cornici in stucco e **timpani al primo piano**, piano terra a bugnato, persiane marroni/grigie, **tetto a padiglione in coppi** con cortile interno (U16); magnolia grande all'angolo con Via P. Micca (U12). Nel 2022 sotto ponteggio verde (C1). Etichetta della cattura U16: "Curia Vescovile" (OSM: area universitaria): nessuna insegna da riprodurre |
| **E** | way 205839961 (+ cortile 205838009); Bar Tonelli (civ. 16/17, (89; −25), dehors), gelateria ((79; −26)), pasticceria ((47; −29)), studio medico (civ. 19) | **24,1 m** | 1,83 | PT + 5 [F U7] | **Liberty bianco-avorio riccamente decorato**: balconi su mensole a ogni piano, ringhiere in ferro, cornici a stucco, cornicione a mensole [F U7, U12, U14, C3]. **CORRETTO: niente mansarda né torrette** (tetto a padiglione in coppi rossi, U16; le torrette in ardesia di C1 sono di G, sul lato opposto). Pasticceria all'angolo con Via P. Micca con **tende rosse** (U7, U12), gelateria all'angolo NE con figura di **cono gelato gigante** davanti (U15), caffè con **tenda verde** all'angolo NE (U15), insegna verticale "CAFFÈ" (C3) |
| **F** | relation 2765544 (multipoligono); Osteria Da Bartali ((−80; 43), sul retro) | **26,6 m** | 2,23 | PT + 6 [S] | **CORRETTO: Liberty bianco-grigio molto ornato**, balconi in pietra su mensole, piano terra con **aperture ad arco** (U5 destra: grande arco all'angolo con Via Tommaseo) [F U5, U13, C4 destra]; nel 2024 ponteggio blu e dehors con ombrelloni bianchi (U9) |
| **G** | way 205842596 (+ 205839378); Autoscuola Ligure ((−57; 38)) | **30,3 m** | 2,23 | PT + 7 [S] | **CORRETTO:** il più alto della piazza, **Liberty grigio-bianco** come F, con **mansarda in ardesia ad abbaini e due torrette d'angolo** a padiglione [F C1 destra, U13 destra] |
| **H** | **Palazzo delle Poste** (way 205837082, `office`, Q3891521); ufficio postale (civ. 12b), Postamat, cassetta postale, Polizia Postale | corpo principale **14,7 m** (17,32 s.l.m.) · **torre 22,2 m** in gronda (24,88 s.l.m.) · corpo posteriore 6,5 m | 2,64 | 4 [V Wikipedia] | vedi **§6** |
| **I** | **Palazzo degli Studi "Umberto I"** (way 205836693, `school`, **4 piani OSM**; Liceo classico Costa, biblioteca) | **22,5 m** | 2,91 | **4** [V] (PT + 3 alti) | **bugnato liscio a fasce orizzontali** su tutta la facciata, **CORRETTO: tinta beige-sabbia calda** (grigio-bruno solo con cielo coperto, C3), piano terra a bugnato più marcato con finestre a grata, finestre del 1° piano con timpani alternati, cornicione a mensole molto aggettante; **ingresso principale sulla piazza** con portale e scalinata larga di 5-6 gradini (U8), seconda scalinata lungo il fronte verso Via XX Settembre con bandiere (U14) [F U7, U8, U14, U15, C18, C19] |
| **L** | relation 2765560 (`apartments`, **6 piani OSM**); Generali (assicurazioni, (−112; 11)) | **23,6 m** | 1,84 | **6** [V] | testata SW lato NW: piani alti **crema-rosati** con balconi a balaustrini, **basamento rosso-salmone con un grande arco** a piano terra sul fronte verso la piazza [F U13, U5; da confermare se l'arco è di L o del risvolto di F] |
| **M** | relation 2765567 | **28,1 m** | 1,71 | PT + 7 [S] | testata SW lato mare: **Liberty giallo-ocra** con balconi e **mansarda ad abbaini** [F U13 fondo a sinistra, C1]; portici su Via Chiodo [S] |
| **N** | **Palazzo del Governo** (Provincia e Prefettura, relation 11684853, Q3891294; arch. **Franco Oliva**, **1928** [V Wikipedia]) | **26,2 m** | 2,28 | 5-6 [F] (OSM dice 2: errato) | **grigio chiaro**, bugnato, portico a 3 + 2 + 2 grandi archi, colonne composite, **aquile** ad ali aperte, statue di guerrieri sull'attico (Augusto Magli [V]), scritta "PROVINCIA" [F] C15-C17 |
| **O** | way 205843306; panetteria "Magie da Formo" ((131; 11)) | **24,1 m** | 1,66 | PT + 5 [S] | testata NE, lato collina: **Liberty salmone chiaro** con logge e balconi [F U6, U10, U11]; grande arco a piano terra [F C3, U10; S] |

**In seconda linea ma visibili sopra le Poste** (fondale): way 205842851 a (13; 77) **39,8 m** (probabile **Grattacielo Bibbiani**, foto
Commons C20-C21 geolocalizzate a 81-87 m; [S] identificazione), ways 205838135 e 205836698 **31,7 m**, Palazzo "Sala Dante" 19,8 m. Sono quote
al piede 3,2 m s.l.m. ma il suolo dietro le Poste sale (collina del Torretto): le facciate di fondo vanno messe più in alto [S].

**Tetti:** coppi/tegole rosse sulle Poste (C10, falda bassa dietro l'attico in mattoni) e a padiglione in coppi su D, E, A/C (U16);
mansarde in ardesia sui Liberty **G e M** (C1, U13; non su E); Palazzo degli Studi con copertura piana/bassa grigia e cortile interno (U16),
Palazzo del Governo con copertura piana e lucernari (U16) [F].

---

## 5. Gli archi di Daniel Buren (opera reale, da riprodurre fedelmente)

### 5.1 Fatti verificati
| Voce | Valore | Fonte |
|---|---|---|
| Opera | "Archi di Daniel Buren", `tourism=artwork`, `artwork_type=arch`, nodo OSM **13045313005** a **(−65,1; −3,4)** (settore O, sull'asse) | [V] OSM, Wikidata Q113388745 (P170 Daniel Buren, P276 Piazza Verdi) |
| Autori del progetto della piazza | **Daniel Buren** con l'architetto **Giannantonio Vannetti** (Firenze) e C. Baglioni, E. Ciappi, C. Dini, F. C. Franchi; concorso vinto il **4 febbraio 2010** (89 proposte, voto unanime) | [V] Edilportale 2010, Finestre sull'Arte |
| Inaugurazione | **30 dicembre 2016** (lavori conclusi nel 2017: luci e "ultimi pilastri") | [V] Travel on Art, Artribune 2017 |
| Alberi | i pini marittimi del 1938 tolti nel **2015** per il progetto | [V] it.wikipedia (Poste), Finestre sull'Arte |
| Disposizione | gli archi formano una "passeggiata architettonica" **sui due lati esterni dell'anfiteatro centrale** | [V] Travel on Art |
| Colori | **lato est: arancione e verde; lato ovest: giallo e blu** (colori primari e complementari che richiamano il mosaico futurista delle Poste) | [V] Travel on Art, Artribune |
| Specchi | "la parete interna di ogni arco è rivestita da specchio"; "grandi specchi che riflettono le facciate" | [V] Travel on Art, SiViaggia |
| Pilastri | "pilastri bianco-neri cadenzano lo spazio"; "tre colonne **a righe colorate** sopra la vasca rettangolare del teatro"; pilastri luminosi | [V] Artribune, Travel on Art, change.org |
| Materiale del progetto (2014) | archi "in cemento armato colorati, dotati di **nebulizzatori**" | [V] Finestre sull'Arte (descrizione del progetto, non dell'opera finita) |

**Mancano in ogni fonte aperta trovata:** numero degli archi, misure, passo, materiale esatto del rivestimento. Libro di riferimento non
consultabile online: Buren, Vannetti, *La rinascita di Piazza Verdi* (2018). Numero, sequenza e misure qui sotto vengono dalle foto
dell'utente U1-U16 (§10b) e da C1, C5: sono **[F]** con la tolleranza indicata, non dati verificati.

### 5.2 Che cosa sono: tre tipi di portale [F]
Non sono archi curvi: sono **portali rettangolari** (due ritti + architrave, sezione quadrata, spigoli vivi), rivestiti a pannelli lisci
(laccati o a specchio, non calcestruzzo a vista), posati **direttamente sul pavimento** senza basamento, con un **faretto incassato tondo**
Ø ~0,2 m davanti ai ritti (U9, C5). Ogni portale ha due facce grandi (normali a X) e quattro facce di spessore (fianchi esterni, intradosso
dei ritti, sotto dell'architrave).

| Tipo | Facce grandi | Facce di spessore | Dove | Fonte |
|---|---|---|---|---|
| **Colorato** | **tinta piena lucida**, con un profilo metallico chiaro di ~2 cm sul bordo; nel filare O **blu** e **giallo**, nel filare E **arancio-rosso** e **verde** | **righe verticali bianche e nere**, 5 per faccia (B-N-B-N-B) da **8,7 cm** = 0,435 m; nell'intradosso alcune righe sembrano a specchio (riflettono il colore del portale vicino) | parte centrale di ogni filare | U2, U9, U3, U1, U14, U15, C5 |
| **A specchio** | **specchio** (acciaio lucido), cornice sottile | righe B/N sui portali più vicini alla camera (U1, U5); sui più lontani si vedono solo filetti argento [incerto: specchio o righe che riflettono] | estremità di ogni filare | U1, U5, U10, U11, U13, C2 |
| **Nero a righe** | **nero opaco** | **righe verticali bianche e nere** su tutte le facce di spessore | **4, fuori dai filari:** agli attraversamenti X −40 e X +35,5, uno per lato, **ruotati di 90°** (si attraversano lungo Y, verso le vie laterali) | U7, U8, U12, U2 (visti di taglio), C3, C4 |

### 5.3 Numero e sequenza [F/S]
Numerazione **dalla cavea verso la testata** (1 = il portale accanto alla colonna di testa). "Faccia interna" = rivolta verso la cavea
(SW nel filare E, NE nel filare O); "faccia esterna" = rivolta verso la testata. S = specchio, A = arancio, V = verde, B = blu, G = giallo.

**Filare E (verde/arancio, settore E, verso Via XX Settembre)** — **10 portali** [F]:
| Portale | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| Faccia interna (SW) | S | S | S | S | A | V | A | V | S | S |
| Faccia esterna (NE) | S | S | S | S | V | A | V | A | V | A |
- Facce interne: **U1** (dalla colonna verso NE) mostra 4 specchi, poi A-V-A-V e oltre la via con le auto: dimensioni apparenti in
  progressione regolare (scarto < 0,6 m sul passo) [F]; **U11** (verso NE vicino alla testata) mostra **2 specchi** e poi la strada [F].
- Facce esterne: **U15** (dall'angolo di Via XX Settembre) vede per primo un portale **arancio**, poi colori alternati per ≥ 5 portali [F];
  **C5** (dentro il filare, verso SW) vede 5 colorati V-A-V-A-V e poi la cavea senza altri colori [F; foto desaturata, colori da ricontrollare].
- Ne segue [S, è la lettura più semplice compatibile con tutte le foto]: i **4 portali lato cavea sono a specchio su tutte e due le facce**;
  i **4 centrali sono bicolori** (arancio da una parte, verde dall'altra, alternati); i **2 di testata sono a specchio verso la cavea e
  colorati verso l'esterno** (il 10° arancio, il 9° verde). Chi entra dalla testata vede subito i colori, chi esce dalla cavea vede prima gli
  specchi.

**Filare O (giallo/blu, settore O, verso Via Tommaseo)** — **10 portali** [S per simmetria; contati con certezza 2 S + 5 colorati + ≥ 1 S]:
| Portale | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| Faccia interna (NE) | S | S | S | S | G? | B? | G? | B? | S | S |
| Faccia esterna (SW) | S | S | S | S | B | G | B | G | B | G? |
- **U5** (vicino alla testata, verso SW): i 2 portali di testata hanno la faccia interna **a specchio** [F].
- **U2** e **U9** (dalla testata verso NE): **B-G-B-G-B** e poi la cavea con le colonne, senza altri colori [F] (la camera di U2 è 3 m prima
  del primo blu, cioè fra il 10° e il 9° portale [S]; il 10° esterno giallo è [S]).
- **U3** (dal bordo della vasca NW, verso SW): facce interne **gialle e blu** sui portali centrali [F]; **U13** (dalla cavea verso SW): il
  primo portale dopo la colonna è **a specchio** [F]. Il numero dei portali a specchio lato cavea (4) è **[S] per simmetria** col filare E.

**Totale [F/S]: 20 portali nei filari (10 + 10) + 4 portali neri a righe agli attraversamenti = 24.**

### 5.4 Misure del portale [F]
Metodo: in U2 e U1 i ritti si vedono di fronte e l'intradosso di scorcio. La profondità dell'intradosso (5 righe di Buren da 8,7 cm =
**0,435 m**, contate in U5 e U2) dà la distanza della camera e la focale; si verifica che larghezza e altezza di tutti i portali della fila
diano distanze coerenti (U2: centro ottico calcolato 513 px su 517; U1: 355 su 342) e che l'altezza della camera torni (~1,6 m in U2).

| Voce | Valore | Stima da |
|---|---|---|
| Sezione di ritti e architrave | **0,435 × 0,435 m** (5 righe × 8,7 cm; sezione quadrata [S]) | U2, U5 righe contate; rapporto ritto/larghezza 0,133 in U2 |
| Larghezza esterna | **3,27 m** (3,2-3,35) | U2: ritto 115 px su 865 px |
| Altezza esterna | **2,85 m** (2,75-2,95); rapporto H/L **0,85-0,88** in U1, U2, U10, C5 | U1, U2, U10 |
| Luce libera | **2,40 × 2,41 m** | differenza |
| **Passo** (asse-asse) | **~5,8 m** (misurato 5,3-6,8: U2 filare O 5,6 · 5,3 · 6,6 · 6,2; U1 filare E 6,0-6,7). Con 10 portali il filare è lungo ~52 m e **riempie il settore** (E: X +41…+94; O: X −44…−95): la vista dall'alto U16 mostra prati e vasche lungo tutto il settore | U1, U2, U16 |
| Vecchia stima della scheda (3,8 m da C5) | **superata**: C5 è un 12 mm con prospettiva molto spinta | — |
| Basamento | nessuno; faretti incassati Ø ~0,2 m davanti ai ritti | U9, C5, F2 |
| Portali neri a righe | stesse proporzioni a vista (H/L ~0,9-1,0 di scorcio) [S: stessa misura dei portali dei filari] | U7, U12 |

### 5.5 Disposizione [F salvo dove indicato]
- **Asse dei filari:** Y ≈ −3 [V OSM footway e nodo dell'opera a (−65,1; −3,4), che cade proprio a metà del filare O].
- **Colonne di testa** (§5.6) sull'asse, alle due estremità della cavea: **E a X ≈ +37**, **O a X ≈ −40** [F U8, U13; X ±2 m].
- **Posizioni proposte dei portali** [S, passo 5,8 m]: filare E X = +41,0 + 5,8·(k−1) → **+41,0…+93,2**; filare O X = −44,0 − 5,8·(k−1)
  → **−44,0…−96,2** (k = 1…10 dalla cavea). Da rifinire se l'utente conta i passi (§16).
- **Portali neri a righe:** centrati sugli attraversamenti, al bordo della fascia centrale verso le corsie bus, piano del portale parallelo a X
  (si passa lungo Y): **(+35,5; −10,5)** verso Via P. Micca, **(+35,5; +5,0)** verso Via dei Colli, **(−40; −10,5)** verso Via d'Azeglio,
  **(−40; +5,0)** verso Via del Torretto [F U7, U8, U12 per E; U2 per O; coordinate S ±2 m].
- **Corridoio dei portali:** lastre a correre lungo X con **striscia tattile** centrale beige (~0,4 m) e bordi in travertino (§8).
- **Filare O (giallo/blu) fra due vasche d'acqua** (§7): verso il corridoio bordo a raso con griglia di sfioro; verso i marciapiedi muro in
  travertino ~0,5 m da cui scendono **cascatelle**; nell'acqua **fioriere tonde in travertino** con alberelli caducifogli (magnolie da fiore,
  rosa in febbraio-marzo, U5); **piattaforme trasversali** pavimentate che attraversano le vasche con **panchine in alluminio** (U4, U9);
  dissuasori cilindrici in travertino sul marciapiede (U3, F1) [F U2, U3, U4, U5, U9].
- **Filare E (verde/arancio) fra due prati:** prati rettangolari divisi da **fasce pavimentate trasversali** con panchine (con e senza
  schienale), **aranci amari** a chioma tonda in file (~9-10 per lato, U16), panchine verdi in acciaio [F U7, U8, U10, U16].

### 5.6 Colonne a righe [F]
| Colonna | Dove | Aspetto | Misure | Fonte |
|---|---|---|---|---|
| **Colonne di testa dei filari** (2) | sull'asse, all'estremità dei filari verso la cavea: E X ≈ +37, O X ≈ −40 | **bianche**, sezione quadrata; ogni faccia a **5 bande verticali**: bianco pieno, **lamiera microforata**, bianco, microforata, bianco; luminose di notte [V change.org; S] | lato **~0,45-0,50 m**; altezza **~5,3 m** (5,0-6,0: orizzonte dai portali in U8 con camera Street View a 2,2-2,5 m) | U8, U7, U13, C2 |
| **Colonne della vasca centrale** (≥ 2, Travel on Art ne cita 3) | una per estremità della vasca stretta in asse alla cavea (U6 estremità NE, U13 estremità SW); la terza [V] non si vede nelle foto: forse in mezzo [S] | **bianco-travertino con due righe verticali verdi** per faccia (ceramica o vetro verde [S]); nascono dall'acqua | altezza **~7 m** sopra il fondo della cavea (U6: orizzonte dalle gradonate, camera a ~2,5 m); lato **~0,6-0,7 m** [±20 %] | U6, U13, C1 |

Ricetta per blender-artist (portali): 3 box (2 ritti 0,435 × 0,435 × 2,415 + architrave 3,27 × 0,435 × 0,435), smusso 5 mm, profilo
del bordo come linea nella texture; UV separati per facce grandi e facce di spessore. Materiali: `M_Verdi_Buren_Colore` (parametro tinta:
Arancio, Verde, Giallo, Blu; lucido, roughness ~0,25), `M_Verdi_Buren_Righe` (righe verticali B/N 8,7 cm, roughness ~0,4),
`M_Verdi_Buren_Specchio` (metallo, roughness ~0,05), `M_Verdi_Buren_Nero` (nero opaco). Un solo asset `SM_Verdi_Buren_Portale` con slot
"faccia interna", "faccia esterna", "spessore": le varianti (S/S, A/V, V/A, G/B, B/G, S/A, S/V, S/G, S/B, Nero) sono solo istanze di
materiale. Tinte indicative (sRGB, da tarare): blu ≈ (30, 140, 215) (campionato in U2 con cielo coperto (2, 80, 148)), giallo ≈ (245, 205,
30) (U2 coperto (196, 150, 18)), arancio-rosso ≈ (225, 70, 35), verde ≈ (40, 165, 50) [S, C5 e U1]. Collisione: 3 box UCX.

**Schizzo quotato del portale** (metri; X lungo il filare, Y trasversale, Z dal pavimento) [F]:
```
          Y -1,635                                   Y +1,635
           |<----------------- 3,27 ------------------>|
   Z 2,85  +-------------------------------------------+   architrave 0,435 (sotto: righe B/N)
           |  faccia grande: colore / specchio / nero   |
   Z 2,415 |     +-------------------------------+     |
           |     |                               |     |
           |0,435|        luce 2,40 x 2,415      |0,435|   ritti 0,435 x 0,435
           |     |  intradosso: 5 righe B/N      |     |   (B-N-B-N-B da 8,7 cm)
           |     |  da 8,7 cm (alcune a specchio)|     |
   Z 0,00  +-----+                               +-----+
          (o)                                         (o)   faretti incassati Ø 0,20 davanti ai ritti
```
**Pianta del filare E** (X crescente verso NE; filare O speculare verso SW, con G/B al posto di A/V):
```
 cavea                                                                              Via XX Settembre
  X +37   +41   +46,8  +52,6  +58,4  +64,2  +70,0  +75,8  +81,6  +87,4  +93,2
   ||     [1]   [2]    [3]    [4]    [5]    [6]    [7]    [8]    [9]    [10]
 colonna  S/S   S/S    S/S    S/S    A/V    V/A    A/V    V/A    S/V    S/A     (faccia interna / faccia esterna)
   0,47      <-- passo ~5,8 m -->                                  portali 3,27 m centrati su Y = -3
   prati con aranci e panchine ai due lati (filare O: vasche d'acqua con fioriere tonde e piattaforme con panchine)

 portali neri a righe (ruotati di 90°): (+35,5; -10,5) e (+35,5; +5,0); (-40; -10,5) e (-40; +5,0)
```
**Tutte le misure sono [F] ±10 % (la scala viene dalla riga di 8,7 cm)**: un portale misurato col metro (§16 domanda 2) le chiude.
Il blockout e anche il modello definitivo si possono fare subito con queste misure.

---

## 6. Palazzo delle Poste (Angiolo Mazzoni, 1933)

### 6.1 Fatti [V it.wikipedia salvo dove indicato]
- Progetto (architettura e arredi) di **Angiolo Mazzoni**, inaugurato nel **novembre 1933**; decisione del 1928. Futurismo.
- **Pianta a U, quattro piani**, volumi squadrati, **arretrato** rispetto al filo degli altri edifici e **rialzato da un'ampia scalinata in travertino**.
- Facciata: **nove nicchie** con altrettante **alte aperture ad arco sormontate da finestre**; **mattoni a vista** con rivestimento parziale in **travertino**.
- **Torre dell'orologio a pianta quadrata**, con **tre finestre in cima per lato** e **due lunghe finestre verticali** sulle pareti esterne;
  **due scalinate angolari simmetriche**; la base della scalinata di destra, sotto la torre, ha aperture ad arco.
- **Scalinata Fillia** sul lato sinistro, sale a Via XX Settembre; alla sua base la **fontana futurista** (§6.6).
- **Mosaico futurista** di **Fillia e Prampolini** (1933), ~**200 m²**, "Le Comunicazioni", **all'interno** della torre (tessere Ceramica
  ligure Vaccari): non si vede dall'esterno → **non serve modellarlo** (eventuale easter egg: un pannello visibile da una finestra).

### 6.2 Sagoma e quote [V NC5/OSM, F foto C10]
| Voce | Valore | Fonte |
|---|---|---|
| Impronta principale | X −30,0…+29,9 (60 m sul fronte), Y +27,8…+57,3 (profondità 29,5 m), 966 m² | [V] OSM 205837082 |
| Corpo principale, gronda | **14,7 m** sul piede (17,32 − 2,64 s.l.m.) → **Z 15,3** locale | [V] NC5 |
| Torre | impronta **X 10,9…17,8, Y 26,5…33,5** (~7 × 7 m, 47 m²), gronda **22,2 m** sul piede → **Z 22,9**; sporge 1,3 m davanti al filo | [V] OSM 205841815, NC5 |
| Corpo posteriore | gronda 6,5 m (9,14 s.l.m.) a (4; 46) | [V] NC5 |
| Piano del portico/ingresso | ~1,0 m sopra la piazza (6-7 gradini di ~0,15 m) → Z ~ +1,6 (piede NC5 2,64 s.l.m.) | [F] C10; [S] |
| Facciata | **zoccolo di 2 piani in travertino** a conci rettangolari irregolari (fasce) con **9 grandi arcate** (h ~7 m, larghe ~1,8 m, con infissi metallici scuri a fasce orizzontali e porte vetrate in basso); sopra **fascia in mattoni rossi** con finestre rettangolari (3° piano) e **attico in mattoni** con finestre (4° piano); cornicione sottile, tetto a falde basse in coppi | [F] C10 |
| Torre | **rivestita in travertino**, quadrata, **orologio** con 12 tacche a bastoncino nero (senza numeri) ~3 m di diametro sul fronte, **feritoia verticale** alta a destra, in cima **3 finestre ad arco per lato**, cornice aggettante e coronamento piatto | [F] C10 |
| Scalinate | gradinata frontale lungo tutto il fronte; **scalinata angolare a gradoni in travertino** a destra (sotto la torre, verso Via dei Colli) e simmetrica a sinistra | [F] C10; [V] |
| Pennoni | due alti pennoni portabandiera davanti alla facciata (basi-lampada disegnate da Mazzoni [V]) | [F] C10 |
| Arredi | Postamat giallo nell'arcata sinistra (marchio: da sostituire, §11), cassetta postale rossa, fioriere quadrate verdi | [F] C10; [V] OSM |

### 6.3 Note per la modellazione
- Pezzo unico (come ponte e faro): budget proposto **≤ 25k triangoli** con torre e scalinate (deroga ai 5k del fondale, va nel log decisioni).
- Texture: travertino a conci (Poly Haven CC0 "travertine" o foto dell'utente), mattone rosso a vista, infissi scuri; C10 e C11 utili come
  riferimento (CC BY-SA: preferire foto dell'utente per le texture).

### 6.6 Fontana futurista (Mazzoni) [V Wikipedia, F C13-C14]
- Alla base della Scalinata Fillia, **(−37; +29) ±3 m** [S: estremo inferiore dello `steps` OSM 1270911799 a (−39; 30); foto C13 geolocalizzata a (−50; 34)].
- "In marmo, laterizio e ceramica blu", **linee ascensionali**; vasca demolita in parte in guerra (ingresso a un rifugio) e **restaurata nel 2022** [V].
- Dalle foto notturne [F]: parete in **mattoni** con **4 canali verticali a U** (nicchie semicilindriche in mattoni a corsi curvi), bordati in alto
  da una **cornice bianca sagomata a U**; da una **fessura verticale** in ogni canale esce un **getto** che scende nella vasca. Larghezza di ogni
  canale ~1,2 m, altezza ~4-5 m [S]. Ceramica blu non visibile di notte: da fotografare (§16).

---

## 7. Cavea centrale, vasche e fontane

| Elemento | Descrizione | Fonte |
|---|---|---|
| **Cavea** (settore centrale, davanti alle Poste) | la piazza è **abbassata davanti alle Poste** e raccordata da **gradinate** | [V] Finestre sull'Arte (progetto), SiViaggia ("cavea leggermente sotto il livello") |
| Gradoni | **due gradoni** lunghi in **blocchi di travertino** lungo i due lati lunghi della cavea (verso le corsie bus), alzata ~**0,45 m** (sedute: persone sedute in C10), pedata ~0,6-0,9 m; agli estremi della cavea si sale in asse senza gradoni | [F] U13, U6, C1, C10 |
| Profondità della cavea | **~0,9 m** (due alzate) [S] | [F] C1, U13 |
| Pavimento della cavea | campi di **graniglia di cemento chiara** (inerte grigio-beige) con **disegni circolari incisi** (archi di cerchio, C3) e una fascia centrale in lastre grigie lungo l'asse | [F] C1, C3, C10, U6, U13 |
| **Vasca centrale** | **stretta e lunga in asse** (Y ≈ −3), al centro della cavea: acqua ferma a specchio, bordo in travertino di ~0,3 m; lunga **~16-18 m**, larga **~2,6-3 m** (acqua ~2,3 m) [F ±20 %]; una **colonna a righe verdi** a ogni estremità (§5.6) | [F] U6, U13, U16 (rettangolo scuro al centro del settore centrale), C1; [V] Travel on Art |
| **Vasche del filare O** | **due vasche lunghe** ai due lati del corridoio dei portali, per quasi tutto il settore O. Verso il corridoio: bordo **a raso** con **griglia lineare di sfioro** (canaletta in ghisa) e acqua ~0,1-0,2 m sotto il pavimento; verso i marciapiedi: **muro in travertino ~0,5 m** con coronamento a blocchi (seduta) da cui escono **cascatelle** a lama; dentro l'acqua **fioriere tonde in travertino** Ø ~1,6-2 m, h ~0,4 m sopra l'acqua, con alberelli caducifogli; **piattaforme trasversali** pavimentate che tagliano le vasche, con **panchine in alluminio** | [F] U3, U5, U9, U4, U2, C6, F1, F2; [V] SiViaggia |
| Nebulizzatori | previsti nel progetto 2014 sugli archi [V]; **non visti in nessuna foto** (neanche U1-U16) [S: non ci sono] | — |
| Fontanelle | 2 `drinking_water` a **(−42,0; 5,9)** e **(36,5; 6,3)** (vicino agli attraversamenti; quella E con riempimento bottiglie) | [V] OSM |
| Fontana futurista | §6.6; la cattura U16 ne conferma la posizione accanto alla scalinata a sinistra delle Poste [F]; nessuna foto ravvicinata di giorno | [V] |

---

## 8. Pavimentazione [F salvo OSM]

| Zona | Materiale e disegno | Fonte |
|---|---|---|
| Corridoi dei portali e fascia sull'asse | **CORRETTO:** lastre rettangolari di **pietra grigia a toni variati** (grigio-azzurro, grigio medio, con lastre **beige e rosate**; da bagnate brune-rosate), **non scure**: medie al sole (U1, U10), più scure solo con cielo coperto (C1, C5). Superficie fiammata/porosa, formati ~0,3-0,4 × 0,6-1,0 m a correre lungo X [S materiale: gneiss tipo Luserna o simile]; **striscia tattile** centrale **beige** (pietra rigata) ~0,4 m | U1, U2, U5, U10, C1, C5, C6 |
| Fasce di bordo | **fasce di travertino** chiaro larghe ~0,4-0,5 m che incorniciano i campi e disegnano grandi rettangoli e diagonali | C1, C2, U8 |
| Campi chiari | **graniglia di cemento / calcestruzzo lavato** chiaro con inerte bianco e grigio, giunti in travertino (cavea e fasce laterali del settore centrale) | C1, C3, U13 |
| Settore E (ai lati del corridoio) | **prati** rettangolari con fasce pavimentate trasversali (lastre come il corridoio) e piazzole delle panchine; cordoli in travertino | U7, U8, U10, U16 |
| Settore O (ai lati del corridoio) | **vasche d'acqua** (§7), piattaforme trasversali in lastre, coronamenti in travertino | U2, U3, U9, U16 |
| Corsie bus | **calcestruzzo** chiaro grigio-beige/rosato con inerte a vista (OSM `concrete`), canaletta di scolo laterale in **marmo bianco** con griglia in ghisa; **bus e filobus passano ancora** (2024-2025) | [V] OSM; C3, C4, U9, U14 |
| Marciapiedi | **graniglia grigia** a lastroni, cordoli e canalette in marmo/travertino; davanti ai negozi del lato SE **lastre policrome** (grigio, beige, rosato) a correre | C3, C4, F3, U15 |
| Attraversamenti | X −40: **cubetti** (`sett`) [V]; X +35,5: lastre [V], con le zebre sulle corsie bus (U14, U15); zebre bianche sulle strade di testata [V OSM] | OSM, U14, U15 |
| Superficie OSM della piazza | `paved` (generico) | [V] |

---

## 9. Verde, illuminazione e arredi

### Mappati in OSM [V] (posizione)
| Elemento | (X; Y) locali | Note |
|---|---|---|
| Fermata bus/filobus "Verdi" SP117 | (−25,0; −18,7) | pensilina, panchina, cestino, tabellone, illuminata |
| Fermata bus/filobus "Verdi" SP116 | (21,1; 11,6) | pensilina, panchina, tabellone in tempo reale |
| Fontanelle | (−42,0; 5,9), (36,5; 6,3) | |
| Cestino | (−44,2; 12,0) | |
| Cassetta postale | (−8,1; 37,2) | davanti alle Poste |
| Bancomat | (−94,0; −26,0) Crédit Agricole · (−12,7; 33,6) Postamat | |
| Linee aeree del filobus | sopra le corsie bus (`trolley_wire=yes`) | si vedono in tutte le foto |
| Obelisco | (35,0; −47,9) in Via Pietro Micca | fuori dalla piazza, fondale |
| Alberi, lampioni, panchine della piazza | **nessuno mappato** | |

### Visti nelle foto [F] (posizioni [S])
- **Magnolie sempreverdi** (Magnolia grandiflora) ai lati della cavea, in aiuole rialzate bordate di travertino, ~4-6 per lato (U13, U6, U16)
  e una grande all'angolo di D con Via P. Micca (U12): totale ~10-14 [S].
- **Aranci amari** (chioma tonda potata a palla, h ~3-3,5 m, frutti) in file nei prati del filare E: **~9-10 per lato, ~18-20** [F U16, U10].
- **Alberelli caducifogli** nelle fioriere tonde delle vasche O (magnolie da fiore, fioritura rosa a fine inverno, U5; spogli a gennaio, U3):
  ~4-6 per vasca, **8-12** in tutto [S]. **Cipressini** in fioriere quadrate in **acciaio corten** davanti ai negozi di E (U15),
  **siepi** di pittosforo/alloro lungo i marciapiedi (C3, C4, U14).
- **Lampioni:** pali **bianchi sottili ~8-9 m** con testa piatta rettangolare, lungo i marciapiedi e ai bordi della fascia centrale
  (U6, U9, U10, U15, C3, C4, C7, C10); faretti incassati ai portali; luci dentro le colonne [S].
- **Panchine** (tre tipi) [F]: (1) **alluminio/acciaio chiaro a doghe con schienale e braccioli** sulle piattaforme delle vasche O (U4, U9);
  (2) **acciaio verniciato verde a doghe con schienale** nei prati E (U7, U8, C2); (3) **panche senza schienale** su piazzole nei prati E
  (U10). Più le **sedute in blocchi di travertino** (gradoni, coronamenti delle vasche).
- **Dissuasori** cilindrici in travertino sui marciapiedi lungo le vasche (U3, F1); ringhiere tubolari grigie ai gradoni (C1).
- **Pensiline bus** (2) in vetro con telaio grigio scuro (U6 lato NW, U13 lato SE), **cartelli** stradali, **semafori** agli attraversamenti
  su Via XX Settembre e sulle corsie bus (U14, U15, C7), **dehors** dei caffè di E (U15) e del lato SE (F3).
- Davanti alla gelateria di E una **figura di cono gelato gigante** (insegna da marciapiede) [F U15]: buon prop, senza marchio.
- **Luminarie natalizie** (F1, F2) e **transenne di cantiere** (U7, U12, U13) solo temporanee: non riprodurre.

---

## 10. Analisi delle foto
Posizione della camera: EXIF GPS dove c'è (iPhone, precisione ±5-15 m in un canyon urbano), altrimenti [S] dalle facciate riconosciute.
**CORRETTO (2026-11-28):** C1 guarda davvero verso **SW** (EXIF 225° giusto, GPS sbagliato): a sinistra D (ponteggio verde) e A/C rossi, a
destra G Liberty con le torrette e le Poste in mattoni; la **collina grande** in fondo è quella oltre **Via Chiodo** (stessa vista in U13,
U14). Elenco completo e licenze in `ref/foto/piazza_verdi/web/fonti.md`.

| Foto | Camera ~(X; Y), sguardo | Utile per |
|---|---|---|
| C1 | cavea, ~(+25; −3) [S], **verso SW** | cavea, gradoni, vasca con colonna, lastre in asse e fasce in travertino, fronti D, C/A (rossi), G (Liberty con torrette), fondale di **Via Chiodo con la collina** |
| C2 | (62,7; −6,0) EXIF, verso NE | colonna bianca forata, portali a specchio, aranci, panchine verdi, fronti I (beige) ed E (ponteggio blu) |
| C3 | (−2,9; 8,2) EXIF, verso NE | corsia bus, canaletta, marciapiede, panche, portale nero a righe e colonne bianche, lampade sospese, fronte I a sinistra ed E a destra, fondale di Via Veneto (O con l'arco) |
| C4 | (−3,2; 10,0) EXIF, verso SW | fronti A/C (rossi, a sinistra) e F/G (Liberty, a destra), portale nero a righe, testata di Via Chiodo |
| C5 | dentro il filare E presso la testata NE, in asse, verso SW | facce esterne colorate V-A-V-A-V (foto desaturata salvo i portali: colori da prendere con cautela); il passo 3,8 m ricavato in origine è superato (§5.4) |
| C6 | filare O in asse, notte | portali a specchio e giallo/blu, intradosso a righe, vasche, luci |
| C7 | da Via XX Settembre (~(105; −7)), verso SW | colpo d'occhio d'arrivo da NE: portali colorati, aiuole tonde, torre delle Poste in fondo |
| C10 | davanti alle Poste, ~(0; 5), verso NW | **facciata delle Poste**, torre, gradoni con persone sedute (scala) |
| C13-C14 | base della Scalinata Fillia, notte | fontana futurista |
| C15-C19 | Via Veneto / Via XX Settembre | Palazzo del Governo (N) e Palazzo degli Studi (I) |
| F1-F2 | filare O, crepuscolo, verso SW | **fianchi a righe B/N** dei portali, vasche, fioriere, dissuasori |

---

## 10b. Foto dell'utente (U1-U16)

Cartella `ref/foto/piazza verdi/` (con lo spazio). Catture di Google Maps fornite dall'utente il 2026-11-28: Street View 2025 (giugno-luglio,
con l'interfaccia), foto di utenti pubblicate in Maps (senza interfaccia o quasi) e una vista 3D aerea. **Deroga [SV]** (CLAUDE.md §5):
riferimento e texture; mai geometrie. I nomi dei file seguono la sequenza dell'utente da Via Chiodo verso Via XX Settembre, ma molte foto
guardano all'indietro: la direzione qui sotto è quella **ricavata dal contenuto** (facciate riconosciute). Posizioni [S] ±5 m.

| Sigla | File | Camera ~(X; Y) e sguardo | Cosa mostra | Texture [SV] |
|---|---|---|---|---|
| **U1** | `archi centrali.png` | (+38; −3), in asse, verso **NE** | filare E dalla colonna: **4 portali a specchio**, poi A-V-A-V, poi la strada; righe B/N sull'intradosso del primo; prati con aranci; la colonna riflessa nell'architrave | lastre del corridoio (in basso, senza testo); niente specchi (riflettono la scena) |
| **U2** | `archi.png` | (−99; −3), in asse, verso **NE**, cielo coperto, pavimento bagnato | filare O dalla testata: **B-G-B-G-B**; profilo chiaro sul bordo delle facce, **5 righe sull'intradosso**; vasche ai lati; i 2 portali neri a righe di X −40 visti di taglio; colonne della vasca centrale in fondo; Poste e Palazzo degli Studi a sinistra | **lastre del corridoio O** (bagnate: toni bruni-rosati; x 420-760, y 560-790), faccia blu (solo per la tinta) |
| **U3** | `fontana e alberi.png` | (−50; +4), bordo della vasca NW, verso **SW**, gennaio | **vasca NW**: coronamento in travertino, acqua, **cascatelle** dal muro lato marciapiede, fioriere tonde con alberelli spogli, dissuasori; facce interne gialle/blu dei portali; fronte F/G a destra | **travertino** (il blocco in primo piano, y 580-900: frontale, pulito, ottimo), acqua |
| **U4** | `panchine e palazzo rosso.png` | (−75; −9), piattaforma fra le vasche, verso **SE** | **panchina in alluminio a doghe** con schienale e braccioli; **palazzo rosso-salmone con cantonali ocra, persiane verdi** (A/C), PT + 5; vasca con fioriera e alberello | **intonaco rosso + ocra + persiane** (facciata quasi frontale, y 0-430; escluse insegna e persone al piano terra), doghe della panchina |
| **U5** | `primi archi_da via chiodo.png` | (−82; −5), in asse vicino alla testata, verso **SW** (Via Tommaseo) | i **2 portali di testata a specchio** sulla faccia interna (il primo con righe B/N sui fianchi: 5 righe), vasca SE con griglia di sfioro, magnolia rosa in fioritura nella fioriera, palazzo rosso a sinistra, F/L con il grande arco a destra | **righe B/N** (fianco del ritto, x 370-445: proporzioni), lastre chiare con fasce rosate (in basso a sinistra) |
| **U6** | `quarta parte con liceo classico sulla sinistra.png` | (+0; −4), nella cavea, verso **NE** (SV lug 2025) | **colonna NE della vasca centrale** (travertino con righe verdi, ~7 m), vasca, due gradoni per lato, pensilina SP116, Palazzo degli Studi a sinistra, E (Liberty bianco, tende rosse) a destra | graniglia della cavea (in basso a destra, lontano dal testo "Piazza Giuseppe Verdi" e dalle persone) |
| **U7** | `quinta parte palazzo opposto al liceo.png` | (+30; −4), verso **ENE** (SV lug 2025) | **portale nero a righe** verso Via P. Micca (piano parallelo all'asse), **colonna bianca microforata**, filare E (specchi, poi rosso), prati, panchine verdi, **E** con la pasticceria a tende rosse | facciata E (tre quarti, alta: x 700-1500, y 0-450, senza icone); faccia nera opaca del portale |
| **U8** | `quinta partre liceo .png` | (+32; −1), verso **NE** (SV lug 2025) | **colonna di testa E** in primo piano (5 bande per faccia, lamiera microforata), **portale nero a righe** verso Via dei Colli, **Palazzo degli Studi** con ingresso e scalinata, filare E (specchi), aranci, panchine verdi | **lamiera microforata** della colonna (x 740-810, y 120-700), facciata del Liceo (x 0-700, y 0-480, beige-sabbia) |
| **U9** | `seconda parte venendo da via chiodo.png` | (−90; +1), accanto al filare O lato NW, verso **NE** | filare O: B-G-B-G-B con i fianchi a righe B/N, vasche ai due lati con fioriere, panchina chiara sulla piattaforma, bus arancione sulla corsia SE, fronte rosso a destra, F/G con ponteggio blu e dehors a sinistra, lampioni bianchi | acqua e bordo delle vasche (in basso a sinistra) |
| **U10** | `seta parte.png` | (+40; −3), in asse appena prima del 1° portale, verso **NE** (SV giu 2025) | filare E: specchi poi arancio e verde; prati con **aranci con frutti**, **panche senza schienale** su piazzole; I a sinistra, E a destra, O salmone con l'arco in fondo | prato, corteccia/chioma degli aranci |
| **U11** | `settima parte.png` | (+84; −3), in asse vicino alla testata NE, verso **NE** (SV giu 2025) | gli **ultimi 2 portali a specchio** (faccia interna) e oltre Via XX Settembre / Via Veneto con colline basse; I (beige) a sinistra, O salmone, N a destra | — (persone in primo piano) |
| **U12** | `stradina in mezzo vicino palazzo antico che va verso viale italia e quindi verso passegiata morin.png` | (+36; −6), verso **SE** lungo Via Pietro Micca (SV lug 2025) | **portale nero a righe** quasi frontale (faccia nera, 4-5 righe B/N sui fianchi), E Liberty bianco con la pasticceria, **D crema** con magnolia; in fondo le palme verso Viale Italia e la Passeggiata Morin | facciata E (x 0-800, y 0-450), **righe B/N** (x 270-330 e 485-560) |
| **U13** | `teraza parte venendo da via chiodo.png` | (+5; −3), nella cavea, verso **SW** | **colonna SW della vasca centrale** (bianca a righe verdi), vasca stretta col bordo in travertino, **due gradoni** per lato, pensilina SP117; a sinistra D e **A/C rossi**, M Liberty ocra con mansarda; a destra **G Liberty grigio** e le Poste in mattoni; in fondo il primo portale a specchio del filare O, la colonna O e la **collina grande** oltre Via Chiodo | **graniglia** della cavea (x 0-420, y 450-588, lontano dal testo), travertino dei gradoni (sinistra) |
| **U14** | `vista angolo liceo.png` | (+98; +17), angolo Liceo / Via XX Settembre, verso **SW** (SV giu 2025) | filare E di fianco: portali arancio e verde con fianchi a righe; corsia bus con bus e filobus, zebra e semafori; E bianco a sinistra, Liceo con bandiere a destra; **collina grande in fondo a SW** | facciata E (x 130-800, y 120-480, sopra le icone) |
| **U15** | `vista angolo opposto liceo.png` | (+98; −24), angolo E / Via XX Settembre, verso **W-SW** (SV giu 2025) | facce esterne del filare E: **arancio il portale di testata**, poi colori alternati; aranci, cordoli e muretti in travertino, fioriere in corten con cipressini, cono gelato gigante, dehors; Liceo quasi frontale a destra, torre delle Poste in fondo | **facciata del Liceo** (x 1150-1470, y 60-420: quasi frontale, la migliore), muretti in travertino |
| **U16** | `vista dall'alto.png` | vista 3D aerea da NE, verso SW | pianta d'insieme: prati del settore E con file di aranci, vasca centrale scura, gradoni, vasche del settore O, coperture (coppi su D/E/A-C, piano su I e N), cortili; etichette dei negozi | **nessuna** (mesh e texture 3D Google: solo riferimento visivo; niente geometrie né texture da qui) |

**Nelle texture da U1-U15:** niente pannello "Google Street View", frecce, cerchi di navigazione, icone dei negozi, scritte "Piazza Giuseppe
Verdi" stampate sul pavimento (U6, U7, U8, U10, U11, U13-U15), mini-mappa, filigrane "© Google", persone e targhe. Le zone indicate sopra ne
sono già libere. Ogni texture derivata va in `docs/CREDITS.md` con la marca **[SV]** (foto U e ritaglio).

---

## 11. Attività commerciali e nomi-parodia

Regole come Garibaldi §9: nomi reali di vie e monumenti sì (Palazzo delle Poste, Palazzo del Governo, Palazzo degli Studi, Scalinata Fillia);
attività e marchi → parodia; **niente "BAR", alcol, tabacco**; niente nomi di persone private (studi medici: non riprodurre).

| Attività reale (fonte OSM) | Dove | Parodia proposta |
|---|---|---|
| Bar Tonelli (caffè, dehors) | E, civ. 16/17 | **Caffè Tondelli** |
| gelateria (senza nome) | E | **Gelateria Archi e Coni** |
| pasticceria (senza nome) | E, angolo Via P. Micca | **Pasticceria Bignè di Buren** (o "Pasticceria a Righe") |
| Crédit Agricole (banca, bancomat) | A | **Banca del Salvadanaio** (come a Garibaldi, nessun logo) |
| Poste Italiane / Postamat (marchi) | H | insegna **"POSTE"** generica senza logo (il palazzo si chiama così da sempre) e bancomat **"PostaPiccione"**; cassetta rossa generica |
| Polizia Postale | H | non riprodurre (nessuna insegna) |
| casalini punto caldo (panetteria) | C | **Casaloni Punto Tiepido** |
| Magie da Formo (panetteria) | O | **Malie da Forno** |
| Autoscuola Ligure | G | **Scuola Guida Frizione Ligure** |
| Osteria Da Bartali (ristorante) | F, retro | **Osteria Da Coppi** (se si vede) |
| Generali (assicurazioni) | L | **Assicurazioni Particolari** |
| Liceo Costa / Palazzo degli Studi | I | nome reale del palazzo; nessun logo scolastico |
| Fermate "Verdi" SP116/SP117, filobus | — | paline con scritta "VERDI" e numero di linea inventato, nessun logo dell'azienda dei trasporti |

**Nomi letti nelle catture dell'utente (U4, U7, U12, U15, U16) [F]** — confermano le attività OSM e ne aggiungono alcune. Le parodie già usate
nella tranche 1 restano valide (non contengono i nomi reali): non serve cambiare le insegne, salvo la forma (tende rosse della pasticceria).
| Nome reale visto | Dove | Parodia |
|---|---|---|
| Pasticceria Fiorini (tende rosse con scritta "PASTICCERIA", U7, U12) | E, angolo Via P. Micca | resta **Pasticceria Bignè di Buren**; alternativa **Pasticceria Petalini** |
| Il Cerchio dei Golosi (gelateria, U16; cono gelato gigante U15) | E, angolo NE | resta **Gelateria Archi e Coni**; alternativa **Il Quadrato dei Golosi** (gioco con i portali) |
| caffè con tenda verde all'angolo NE (U15) | E | resta **Caffè Tondelli** (tenda verde, coerente con la foto) |
| negozio "elegantia" (insegna bianca, U4) | A/C, piano terra | **Eleganza in Piazza** |
| Libellula di Piazza Giuseppe Verdi (negozio, U16) | F/G | **La Farfalla di Piazza Verdi** |
| La Terrazza (alloggio, U16) | testata SW, lato NW | **La Terrazzina** (solo se si vede) |
| Curia Vescovile (etichetta U16 sul fronte D) | D | nessuna insegna (istituzione, non attività) |
| Monumento ai Caduti della Polizia (U16) | via laterale a NE di E | monumento reale: nome reale ammesso, fuori dal perimetro |
| Move Medical Training, Calidum Spa, Yours Poke, Mazikeen, Gelateria Riccardo, Istituto Vassale, INPS (U16) | vie oltre le testate, non sulla piazza | non riprodurre; se servono nei fondali: **Muovi Medical**, **Calidarium**, **Poke Tuo**, generici |

---

## 12. Riepilogo misure principali

| Misura | Valore | |
|---|---|---|
| Piazza | 8883 m²; 190,3 × 43,4 m fra le facciate (51,2 m davanti alle Poste); asse lungo az 41° | [V] OSM |
| Settori | O X −95…−40 · centrale X −40…+35,5 · E X +35,5…+95 | [V] OSM |
| Quote | piede 1,67-2,91 m s.l.m.; Z 0 locale = 2,00 m | [V] NC5 |
| Edifici affacciati | 9 sui lati lunghi + 4 di testata; gronda **4,8-30,3 m**, tipicamente **20,8-26,6 m** | [V] NC5 |
| Poste | corpo 14,7 m, torre 22,2 m (gronda), fronte 60 m, torre 7 × 7 m | [V] NC5, OSM |
| Sbocchi | Chiodo 20,1 · Veneto 20,0 · XX Settembre 18,5 · Tommaseo 11,3 · d'Azeglio 11,9 · Micca 11,3 · Torretto/Fillia 15,8 · Colli 12,1 m | [V] OSM |
| Portale di Buren | **3,27 × 2,85 m**, sezione **0,435 m** (5 righe da 8,7 cm), luce 2,40 × 2,415 m, **passo ~5,8 m**, **10 per filare** + 4 neri a righe agli attraversamenti (24) | [F] ±10 % (U1, U2, U5, U11) |
| Colonne a righe | testa dei filari: ~0,47 m, h ~5,3 m (microforate); vasca centrale: ~0,65 m, h ~7 m (righe verdi), ≥ 2 | [F] U6, U8, U13 |
| Cavea | profonda ~0,9 m, **2 gradoni** da 0,45 m; vasca centrale ~17 × 2,8 m | [F]/[S] |

---

## 13. Proposta di perimetro giocabile

### Che cosa entra
- **Tutta la piazza** (X −101…+103 fino all'asse delle strade di testata) + **i primi 15-30 m di ogni via**, chiusi da **fondali prospettici**
  con barriera invisibile 0,5-1 m davanti e pavimento invisibile in fondo (come Garibaldi v4).
- Ingombro dell'area giocabile: **X −130…+135, Y −50…+45** (≈ 265 × 95 m); con facciate, tetti e fondali ≈ **330 × 200 m** (X −165…+165,
  Y −100…+100). Le Poste e la Scalinata Fillia fino al primo pianerottolo (Y ~45) sono giocabili [proposta].
- Soffitto invisibile a **+32 m** (sopra il palazzo più alto, G 30,3 m): i tetti non si raggiungono. Costruzione già disattivata sull'isola.

| Via | Profondità giocabile | Chiusura proposta |
|---|---|---|
| Via Chiodo (SW) | 25-30 m (fino a X ~ −130) | **fondale curato**: la via **in discesa** verso il mare con la **collina grande** (Monte Parodi/Biassa) che sale dietro i tetti, in asse [F C1, U13, U14]; l'edificio col grande arco è a destra, sul fronte di testata (L/F), non in asse [F U5, U13] |
| Via Vittorio Veneto (NE) | 25-30 m (X ~ +135) | fondale con **colline basse e lontane** in fondo (U11, C3), O salmone con l'arco a sinistra e il fianco del Palazzo del Governo a destra |
| Via XX Settembre / Via Tommaseo (trasversali) | 15 m per parte | fondali con auto ferme e semaforo (XX Settembre, C7, C18) |
| Via d'Azeglio, Via P. Micca (verso il mare) | 15 m | fondali corti; in Micca l'obelisco (35; −48) come fondale |
| Via del Torretto + Scalinata Fillia, Via dei Colli (in salita) | scalinata fino al primo ripiano; Colli 15 m | la scalinata in salita con la fontana futurista alla base è un bel punto panoramico; chiusura con cancello o ripiano |

### Arrivo (teletrasporto d'andata)
- **Punto d'arrivo:** marciapiede SE davanti al fronte D, **(0,0; −19,0)**, Z 0, sguardo **verso +Y** (le Poste con la torre al centro, i due
  filari di portali a sinistra e a destra, la cavea davanti). Yaw locale 90° → yaw UE −90° (regola di `docs/scala.md`: yaw UE = −yaw locale).
- Libero: 4 m dal fronte D, 4 m dalla corsia bus; la fermata SP117 a (−25; −18,7) resta 25 m a sinistra. Tenere sgombro un cerchio di 6 m.

### Ritorno
- **Proposta A (consigliata):** le **strisce zebrate reali di Via Chiodo** (OSM node 10960386107, **(−108,5; −5,3)**) diventano "strisce
  magiche" azzurre con la scritta **"TORNA ALLA PASSEGGIATA MORIN"**: nella realtà Via Chiodo scende proprio verso il mare.
- **Proposta B:** zebra di Via XX Settembre (103,5; −21,7), vicino all'ingresso da NE.

---

## 14. Zona delle Ombre (idee per la progressione)
Schema di Garibaldi (`docs/design_progressione.md`, tappe 4-5): boss + scorta con `boss_encounter_device`, sblocco per giocatore.
**Solo proposte: nessun lavoro su Verse finché l'utente non lo chiede.**
1. **Sblocco:** Piazza Verdi si apre per chi ha sconfitto **il Signore delle Ombre** in Piazza Garibaldi (oggi il device di Garibaldi non
   sblocca zone: servirebbe un campo persistente nuovo, es. `VerdiUnlocked`). Andata dalle **strisce di Viale Garibaldi** (proposta A di
   `ref/piazza_garibaldi.md` §11, rimasta libera) oppure da un secondo varco sulla passeggiata.
2. **Boss "La Regina degli Specchi"** (o "Il Riflesso delle Ombre") nella cavea, davanti alle Poste; la scorta compare **dai portali a specchio**
   dei due filari (generatori di guardie sui filari O ed E).
3. **Liberare la piazza = riaccendere i colori:** 3 colonne a righe come obiettivi da "attivare" (pulsante + luce che si accende); quando sono
   tutte accese i portali tornano colorati (materiale emissivo che passa da grigio a colore) e compare il boss. Lettura immediata del progresso.
4. **Coperture naturali** per il combattimento: gradoni della cavea, aiuole delle magnolie, pensiline, vasche (rallentano); i portali **non
   coprono** (sono aperti): corsa a slalom.
5. **Premio panoramico:** la Scalinata Fillia porta a un ripiano con vista sulla piazza dove compare un NPC informatore (prossima zona).

---

## 15. Collocazione nell'isola (per uefn-builder)

Zone esistenti (verificate in `docs/uefn_arte.md` §49, `docs/design_progressione.md`, `exports/fondale/fondale_posizioni.csv`):
- **Passeggiata Morin:** attorno all'origine, Z 0; spawn a UE (1700, −9400…−10000, 15); giocabile ~X −100…57000, Y −15000…+20000 uu.
- **Piazza Garibaldi:** T = **(27500, −150000, 30000)** uu (1,4 km verso la città, +300 m), vie lunghe fino a ~470 m dall'origine locale;
  `LDMaxDrawDistance` 40000 uu su tutti i suoi componenti.
- **Fondale:** città a Z 0 entro ~1,5 km (Citta_*), colline e tenda fino a 15 km; a +300 m sopra la città e il golfo non c'è nulla.

**Proposta principale: T_Verdi = (−50000, +130000, 30000) uu**, cioè **sopra il golfo**, 1,3 km verso il mare e 0,5 km a SW dello zero, a +300 m.
- Distanze: dallo spawn **1,49 km**; da Garibaldi **2,9 km**; dalla Morin (passeggiata e ponte) ≥ 1,1 km. Nessuna sovrapposizione: l'ingombro
  della zona (±165 × ±100 m più vie fino a ±250 m) occupa X −75000…−25000, Y +105000…+155000 uu.
- Sotto c'è solo mare (Z ≤ 0) e, lontane, le colline S/SE: il sole arriva libero e niente buca il pavimento. Con `LDMaxDrawDistance` 40000 uu
  come Garibaldi è invisibile dalla passeggiata e da Garibaldi.
- **Alternativa:** T = (−122500, −150000, 30000) uu, 1,5 km a SW di Garibaldi sul lato città (1,87 km dallo spawn): sotto ci sono le mesh delle
  colline O/SO, quindi va verificata la quota massima dei vertici entro 400 m (come fatto per Garibaldi).
- **Da verificare comunque** (uefn-builder): quota massima dei vertici di `SM_Fondale_Colline_S`, `_SE`, `SM_Fondale_Citta_S_01` e della tenda entro
  400 m da T (deve essere < 25000 uu) prima della posa.
- Formula: locale (X; Y; Z) m → UE = (−50000 + 100·X, 130000 − 100·Y, 30000 + 100·Z); yaw locale → yaw UE = −yaw.
  Esempi: arrivo (0; −19; 0) → **UE (−50000, 131900, 30000)**; strisce di ritorno (−108,5; −5,3) → **UE (−60850, 130530, 30000)**;
  centro delle Poste (0; 42) → UE (−50000, 125800, 30000).

---

## 16. Dati mancanti: foto e misure da chiedere all'utente (in ordine di priorità)

**Coperto dalle foto U1-U16 (2026-11-28), non serve più chiederlo:** tipi e colori dei portali e delle righe, sequenza del filare E, i
2 specchi di testata del filare O, i 4 portali neri a righe, sezione e proporzioni (scala dalla riga di 8,7 cm), aspetto delle colonne,
cavea a due gradoni, vasca centrale e vasche O (struttura), pavimentazione (toni), fronti D, F/G, L/M, O, E, I, panchine, lampioni, alberi
(conteggio indicativo da U16), passaggio dei bus (sì).

1. **Filare O visto dalla cavea:** una foto in asse dalla colonna O verso SW (come U1 per il filare E) e una dalla testata di Via Tommaseo
   verso NE **stando prima del primo portale**: servono a contare i portali a specchio lato cavea (4 come nel filare E?) e a vedere la faccia
   esterna del portale di testata. Se possibile, anche una foto **di fianco** a un portale centrale di ciascun filare (per confermare che le
   due facce hanno colori diversi: arancio/verde, giallo/blu).
2. **Una misura col metro** (basta una): **larghezza esterna di un portale**, oppure la larghezza di una riga bianca o nera sul fianco
   (attesa 8,7 cm), oppure **i passi fra due portali** (attesi ~5,8 m, cioè 7-8 passi). Chiude la scala di tutta la §5.
3. **Colonne:** quante sono nella vasca centrale (2 o 3? la terza in mezzo?) e una foto con una persona alla base (altezza attesa ~7 m per
   quelle della vasca, ~5,3 m per quelle di testa); colore delle luci di notte.
4. **Palazzo delle Poste:** facciata intera di fronte (da lontano, al centro), torre dai due lati, scalinate d'angolo, numero dei gradini
   d'ingresso, **fontana futurista di giorno** (ceramica blu, vasca).
5. **Vasche del filare O:** profondità dell'acqua e altezza del muro con le cascatelle (atteso ~0,5 m), diametro delle fioriere tonde.
6. **Fronti di testata:** a chi appartiene il grande arco a piano terra vicino a Via Chiodo (L, oppure il risvolto di F su Via Tommaseo?);
   foto frontale del fronte O (salmone con l'arco) e del fronte M.
7. **Facoltativo:** gradoni della cavea misurati (alzata, pedata); token Mapillary per foto aperte a livello strada (CC BY-SA).

---

## 17. Asset da modellare (budget CLAUDE.md §4)

| Asset | Tipo | Triangoli LOD0 (stima) | Note |
|---|---|---|---|
| `SM_Verdi_Buren_Portale` (slot faccia interna / esterna / spessore; istanze S/S, A/V, V/A, G/B, B/G, S/A, S/V, S/G, S/B, Nero) | prop ripetuto **×24** (20 nei filari + 4 neri ruotati di 90°) | **≤ 300** | 3 box smussati; LOD1 36 tris; 4 materiali, UCX 3 box |
| `SM_Verdi_Buren_Colonna_Testa` (×2, microforata) e `SM_Verdi_Buren_Colonna_Vasca` (×2-3, righe verdi) | prop | ≤ 1500 | bande in rilievo + lamiera microforata come texture masked |
| `SM_Verdi_Suolo` (pavimentazione, corsie, cordoli, canalette) | pezzo per settore ×3 | ≤ 8k ciascuno | lastre/fasce come texture + decal; UCX a box |
| `SM_Verdi_Cavea_Gradoni` | modulo 4 m | ≤ 1k | travertino, ringhiere a parte |
| `SM_Verdi_Vasca_Centrale`, `SM_Verdi_Vasca_Filare_Mod` | modulo | ≤ 2k | acqua come mesh piatta (deroga già usata a Garibaldi) |
| `SM_Verdi_Fioriera_Tonda`, `SM_Verdi_Aiuola_Magnolia` | prop | ≤ 800 | travertino |
| `SM_Verdi_Poste` (con torre, scalinate, pennoni) | **pezzo unico** | **≤ 25k** | deroga da annotare; texture 2048-4096 |
| `SM_Verdi_Fontana_Futurista` | prop | ≤ 4k | mattoni + cornice + getti (particelle o mesh) |
| `SM_Verdi_Facciata_A…O` (11 fronti) | fondale vicino | 5-8k ciascuna | come Garibaldi (deroga >5k già accettata per i fondali delle vie) |
| `SM_Verdi_Fondale_<Via>` ×8 | fondale | ≤ 5k | Chiodo con la via in discesa e la collina grande, Veneto con colline basse |
| `SM_Verdi_Magnolia` (2 varianti) | vegetazione | ≤ 8k | card masked two-sided; ×10-14 |
| `SM_Verdi_Arancio` (2 varianti) | vegetazione | ≤ 5k | **×18-20**, chioma a palla, frutti come card |
| `SM_Verdi_Alberello_Vasca` (magnolia da fiore, caducifoglia) | vegetazione | ≤ 4k | ×8-12, nelle fioriere tonde delle vasche O |
| `SM_Verdi_Panchina_Alluminio`, `SM_Verdi_Panchina_Verde`, `SM_Verdi_Panca_Prato`, `SM_Verdi_Dissuasore` | prop | ≤ 1,5k / 1,5k / 600 / 100 | riuso se possibile dal kit Morin |
| `SM_Verdi_ConoGelato` (insegna da marciapiede), `SM_Verdi_Fioriera_Corten` | prop | ≤ 1k / 300 | senza marchi (U15) |
| `SM_Verdi_Lampione_Bianco`, `SM_Verdi_Lampada_Sospesa`, cavi del filobus | prop | ≤ 1k / 300 / 1k | |
| `SM_Verdi_Pensilina_Bus` | prop ×2 | ≤ 3k | |
| **Totale stimato** | | **~230-280k** | di cui facciate ~80k, Poste 25k, vegetazione ~150k istanziati (con LOD) |

Ogni asset ripetuto con LOD1 (~50 %) e LOD2 (~15 %). Texture: 2048 px per portali, colonne, pavimentazione, Poste (4096 se serve);
1024 per fondali.

---

## 18. Query e riferimenti ripetibili

**OSM (Overpass):**
```
[out:xml][timeout:90];
(node(44.1035,9.8220,44.1090,9.8295);way(44.1035,9.8220,44.1090,9.8295);
 rel(44.1035,9.8220,44.1090,9.8295)[type=multipolygon];);
(._;>;);out meta;
```
(POST a `https://overpass-api.de/api/interpreter`; senza il filtro `type=multipolygon` sulle relation arrivano i confini amministrativi, 100 MB.)

**NC5 Regione Liguria (WFS, CC BY 4.0)**, per ogni strato `L6871` (edifici), `L6911` (punti quotati), `L6875`, `L6874`, `L6885` (manufatti), `L6938` (coperture):
```
https://geoservizi.regione.liguria.it/geoserver/M2052/wfs?service=WFS&version=2.0.0&request=GetFeature
  &typeNames=M2052:L6911&outputFormat=application/json&srsName=urn:ogc:def:crs:EPSG::4326
  &bbox=44.1043,9.8230,44.1082,9.8290,urn:ogc:def:crs:EPSG::4326
```
Metodo altezze: per ogni edificio `L6871`, i punti `L6911` "in gronda o su copertura" dentro l'impronta; per ognuno il punto "al piede"
**nelle stesse coordinate** (< 0,5 m); altezza = gronda − piede. Tutti i 39 edifici entro 40 m hanno la coppia [V]. Nell'area: 180 edifici,
352 punti quotati; 3 fontane e 3 monumenti NC5 sono fuori dalla piazza (Piazza Europa / Giardini).

**Script** (Python 3, solo libreria standard): `ref/piazza_verdi/script/` — `osmlib.py` (proiezione e terna), `proc.py` (OSM → geojson/csv locali),
`nc5.py` (altezze), `commons.py` + `dl.py` (ricerca e download Commons). Esempio:
`python -I proc.py <cartella script> ref/osm/piazza_verdi.osm ref/piazza_verdi`.

**Commons:** `list=categorymembers` su "Category:Piazza Giuseppe Verdi (La Spezia)" e "Category:Palazzo delle Poste (La Spezia)" (prof. 1),
`list=geosearch` 150 m dal centro, `list=search` "Buren Spezia" e "piazza Verdi Spezia"; licenze da `extmetadata.LicenseShortName`.
Openverse: `https://api.openverse.org/v1/images/?q=piazza%20verdi%20la%20spezia&page_size=20`.

**Articoli consultati:** https://www.finestresullarte.info/focus/un-giro-in-piazza-verdi-alla-spezia-arteascuola ·
https://www.artribune.com/progettazione/architettura/2017/01/la-spezia-piazza-verdi-daniel-buren/ ·
https://www.travelonart.com/arte-contemporanea/arte-contemporanea-a-la-spezia-itinerario-scoperta-citta/ ·
https://siviaggia.it/informazioni-utili/piazza-verdi-la-spezia-tour-guidato-della-piazza/243523/amp/ ·
https://www.edilportale.com/news/2010/05/risultati/la-spezia-vannetti-e-buren-per-la-riqualificazione-di-piazza-verdi_18721_37.html

---

## 19. File prodotti
| File | Contenuto |
|---|---|
| `ref/piazza_verdi.md` | questa scheda |
| `ref/osm/piazza_verdi.osm` | estratto OSM grezzo (Overpass, 2026-11-28), © OpenStreetMap contributors, ODbL |
| `ref/piazza_verdi/piazza_verdi_osm_locale.geojson` | **terna locale** (origine centroide, X az 41,3°): piazza, impronte entro 70 m (con piani, nome, distanza), vie e aree entro 160 m, punti entro 150 m |
| `ref/piazza_verdi/piazza_verdi_osm_EN.geojson` | stessi dati in Est/Nord (stessa origine), per controlli |
| `ref/piazza_verdi/edifici_impronte_locale.csv` | vertici delle impronte (X, Y, E, N), tipo, piani OSM, nome, distanza dalla piazza |
| `ref/piazza_verdi/vie_osm_locale.csv` | assi delle vie (punti locali), tipo, superficie, larghezza, corsie, senso unico |
| `ref/piazza_verdi/punti_osm_locale.csv` | attività, arredi, attraversamenti, ingressi con coordinate locali |
| `ref/piazza_verdi/nc5/NC5_L*.geojson` | dati grezzi NC5 (WGS84 con quota), Regione Liguria, CC BY 4.0 |
| `ref/piazza_verdi/nc5/nc5_altezze_edifici.csv` | edificio NC5 → OSM, quota gronda, quota piede, **altezza in gronda**, uso |
| `ref/piazza_verdi/nc5/nc5_punti_quotati_locale.csv` | 352 punti quotati in coordinate locali |
| `ref/piazza_verdi/commons_ricerca_2026-11-28.json` | tutti i risultati Commons con licenza, autore, dimensioni |
| `ref/piazza_verdi/script/` | script ripetibili |
| `ref/foto/piazza_verdi/web/` + `fonti.md` | 24 foto con licenza libera e relativa tabella |
| `ref/foto/piazza verdi/` (con lo spazio) | 16 catture dell'utente U1-U16 (deroga [SV]), schede in §10b |
