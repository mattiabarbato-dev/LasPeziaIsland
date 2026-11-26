# Lato città di Viale Italia davanti alle strisce d'andata: il "Pin", Parco Allende, imbocco di Viale Diaz

Scheda geo-scout del 2026-11-26. Serve a blender-artist e uefn-builder per rifare ciò che si vede **dalle strisce del teletrasporto**
(X 14,0-16,5, Y 121,25-137,65) e **dallo spawn** (X 17, Y 94-100) guardando verso la città.

Legenda: **[V]** verificato (fonte citata) · **[F]** letto dalle foto dell'utente (catture Street View, deroga [SV] di CLAUDE.md §5) ·
**[S]** stima da confermare.

**Fonti.** OpenStreetMap, © OpenStreetMap contributors (ODbL): estratto dell'API 0.6 del 2026-11-26, bbox lat 44.10155-44.10395,
lon 9.82200-9.82530, salvato in `ref/osm/viale_lato_citta_pin.osm`; cronologia del poligono del Pin in
`ref/osm/pin_205843492_history.xml` (più le cronologie dei suoi nodi, lette dall'API, coordinate trascritte al §3.1). Overpass era
saturo (502): il download è dall'API principale. Per il tratto X 100-420 anche `ref/osm/morin_blocchi23.osm` (2026-11-20).
Foto: 18 catture dell'utente in `ref/foto/vista/` (elenco §2). La vista aerea `vista_dall_alto_giardini.png` è Google Earth: solo
riferimento visivo, niente geometrie.

**Terna.** Progetto come `ref/area.md` (origine node 10249190464, lat 44.1016154, lon 9.8252769; X az 41,3° lungo la passeggiata,
Y verso la città; proiezione equirettangolare R = 6 371 000 m). UE secondo `docs/scala.md`: **UE_X = 100·X, UE_Y = −100·Y, UE_Z = 100·Z**;
yaw UE = −rotazione Blender. Nelle tabelle "φ" è la direzione di vista in gradi di progetto (0 = +X verso NE, 90 = +Y verso la città).

---

## 0. In breve
1. Dalle strisce si guarda **dritto dentro l'imbocco di Viale Armando Diaz** (asse X ≈ 9,5, a 6 m a sinistra delle strisce): un viale
   a senso unico sotto un tunnel di **platani**, che porta in città [V OSM + F].
2. A destra dell'imbocco, dietro una **recinzione metallica con siepe di fotinia rossa**, c'è il **padiglione del Pin**: edificio
   basso **a un piano, intonaco rosa-salmone, grandi vetrate fra pilastri, tetto a padiglione grigio a bassa pendenza**, X 24,9-50,2,
   fronte a **Y 150,1**: **28 m davanti alle strisce** [V impronta OSM 2013 + F]. Accanto, verso NE, un **annesso basso a tetto
   piano** (X ~50-58 [S]) con insegna sul tetto.
3. Recinzione e siepe sono il bordo del **Parco Salvador Allende**, recinto (X 17,6-168,6, Y 146,7-191,9) [V OSM 913139320]: Pin,
   area giochi con torrette e altalene (X ~95-168), campo da basket, pini domestici altissimi dietro.
4. Fra viale e recinzione: **siepe bassa con magnolie** sul cordolo, **pista ciclabile** larga 2,5 m [V], marciapiede, poi la
   recinzione. All'angolo delle strisce: **semaforo alto** (anche pedonale), lampione in ghisa, centraline grigie, pannello verde.
5. **Nel progetto oggi** al posto del Pin c'è `SM_Fondale_EdificioVetrate` (scatola di mattoni e vetro blu 32 × 12 × 7 m, tetto piano,
   spostata di 5-12 m verso NE), davanti c'è un **prato aperto** con platani sparsi; mancano recinzione, siepi, magnolie, Viale Diaz,
   lampioni e cartelli (§5).
6. **I portali a bandiera e lo spartitraffico in cubetti rossi zebrato non sono davanti allo spawn**: la foto
   `attraversamento_pedonale_vle_italia_vicino_giardini_5.png` mostra le strisce **zebrate di X 300,7**, ~285 m più a NE, senza
   semaforo. Le strisce d'andata (X 15) sono **semaforiche** e senza portali [F + V OSM]. Vedi §4.6 e domanda D2.

---

## 1. Cosa c'è (OSM) di fronte alle strisce, X −45 … +75

### 1.1 Viale Italia e attraversamento
| Elemento | Coordinate di progetto | UE (uu) | Fonte |
|---|---|---|---|
| Attraversamento pedonale | way 1486816241: X 15,3-15,6 da Y 120,8 a Y 137,8; `crossing=uncontrolled`, `crossing:markings=yes`, `surface=paving_stones` (tag di superficie probabilmente errato: in foto è asfalto con barre bianche) | (1530, −12080) → (1560, −13780) | [V] |
| Semafori sulle due carreggiate | node 1352945064 **(15,29; 129,21)** e 7933688341 **(15,25; 135,01)**, `highway=traffic_signals` | (1529, −12921) · (1525, −13501) | [V]: le strisce sono semaforiche |
| Carreggiata verso +X (sul lato mare) | way 850396602, asse Y **129,2** da X −26 a 52,5; 2 corsie, senso unico | — | [V] |
| Carreggiata verso −X (sul lato città) | way 850396590, asse Y **135,0** da X −17,6 a 45,1 (raccordi a X −26 e 52,5); 2 corsie, senso unico | — | [V] |
| Separazione delle carreggiate | solo fra X −26 e X 52,5 (fuori da qui un'unica way a 4 corsie, Y ~128-129) | — | [V] |
| Telecamere del traffico | node 9892152098 (12,3; 125,5) su palo · node 9892152097 **(7,7; 138,6)** all'imbocco di Viale Diaz | (1230, −12550) · (770, −13860) | [V] |
| Pista ciclabile "Linea 5 - Italia" | way 84393784 + 1209479964: asse **Y 141,4** (X −111,7 → 9,5 → 187 → …), `width=2.5`, asfalto, illuminata, doppio senso → **Y 140,15-142,65** | asse UE Y −14140 | [V] |
| Marciapiede lato città a SO di Diaz | way 183535318, lastre (`paving_stones`), Y 142,0-142,2 da X −111,8 a 15,1, poi sale sull'attraversamento a (15,6; 137,8) | — | [V] |
| Fila di alberi a SO di Diaz | way 378875630 `natural=tree_row`, latifoglie semi-sempreverdi, **Y 137,0**, X −107,8 … −3,7 (in foto: magnolie; nel modello Y 137 cade sul bordo della carreggiata: la fila sta in realtà nell'aiuola Y ~139,5 [S]) | — | [V] posizione ±2 m |
| Cordolo lato città | non mappato. Nel modello Y 138,6-138,75 (`morin_viale.py`, `BANDE`) | — | [S] |

### 1.2 Viale Armando Diaz (imbocco)
| Elemento | Coordinate | Fonte |
|---|---|---|
| Asse | ways 1209479965 + 521482285 + 521482284: **(9,32; 134,96) → (9,47; 141,41) → (9,68; 153,09) → (10,52; 199,11) → (12,3; 298)**; perpendicolare al viale (89°) | [V] |
| Regime | `oneway=yes` nel verso della way, cioè **si entra da Viale Italia verso la città**; `access=no`, `motor_vehicle=designated`, `cycleway=yes`; entra nella ZTL (way 1418879058, confine a Y ~145) | [V] |
| Marciapiede est (lato Pin) | way 1486816240: (15,12; 142,05) → (14,32; 157,05) → (15,70; 199,13) → … (20,8; 288) | [V] |
| Attraversamento non segnato | node 5562200409 (9,49; 142,16), sulla ciclabile | [V] |
| Sentiero verso i Giardini pubblici | way 1159120336 (ciottoli) da **(9,68; 153,09)** verso SO: (−12,3; 163,7) → (−16,7; 181) → (−16,3; 199,4) | [V] |
| Larghezza fra i cordoli | ~8-9 m: corsia ~3,5 m + sosta in linea ai due lati (foto 2016, strisce arancioni) [F]; marciapiedi ~3-4 m sotto i platani [S] | [F]/[S] |
| Alberi | **platani** in doppio filare, passo ~7-8 m [F foto Diaz e incrocio], nessuno mappato in OSM | [F] |
| Lampioni | in ghisa scura con **un globo bianco** (~4-4,5 m), lungo il lato ovest [F foto Diaz 2016] | [F] |

### 1.3 Parco Salvador Allende (recinto) e Pin
| Elemento | Coordinate di progetto | UE (uu) | Fonte |
|---|---|---|---|
| Recinzione | way 913139320 `barrier=fence`, `fence_type=bars`, metallo: **(17,63; 147,48) → (61,72; 147,27) → (167,94; 146,74) → (168,58; 190,53) → (105,94; 191,10) → (37,22; 191,70) → (18,75; 191,86) → (17,78; 153,31) → chiude** | fronte UE Y ≈ −14748 … −14674 | [V] |
| Cancello lato Diaz | node 9806153983 **(17,78; 153,31)** | (1778, −15331) | [V]; in foto con pannello informativo (pin2) |
| Cancello carraio su Viale Italia | node 9806153984 **(61,72; 147,27)** | (6172, −14727) | [V]; in foto pin4 (al centro, viale interno verso le giostre) |
| Cancelli posteriori | 8482515348 (37,22; 191,70), 8482515347 (105,94; 191,10) | — | [V] |
| **Pin, padiglione** | impronta 2013 (§3.1): **X 24,85-50,16, Y 150,12-162,87** + corpo posteriore X 32,7-44,0, Y 162,9-176,3 | (2485…5016, −15012…−16287) | [V] (OSM 2013, Regione Liguria) |
| Ristorante "Terrazza Olivia" | node 13030974242 (29,4; 161,4), `amenity=restaurant` (posizione approssimata: in foto l'insegna sta sull'annesso a NE) | — | [V] nome · [S] posizione |
| Area giochi | node 3161424128 **(127,5; 161,7)** `leisure=playground`; basket 6676895654 (106,2; 163,2); fontanella 6676876034 (99,9; 183,5); casetta 1383525364 X 97,5-101,0, Y 167,4-173,4 | — | [V] |
| Giostra (carosello) | node 6676843573 (125,9; 208,0), fuori dal recinto | — | [V] |
| Area cani | way 913130117 X 170-185, Y 143,6-188,7 | — | [V] |
| Palco della Musica | way 352041626 X 72,1-83,1, Y 223,4-234,3 (gazebo bianco con tetto a punta, visibile in pin4 oltre il cancello) | — | [V] |

### 1.4 Giardini pubblici a SO di Viale Diaz
- Poligono del parco 107277712: bordo su Viale Italia a **Y 144,6-145,7** da X −110 a 184 [V].
- Ingressi dal marciapiede: sentieri in ciottoli a **X −19,8** (way 1159120345) e **X −44,6** (1159120346), più X −72,9 [V].
- Edificio a un piano, tetto piano: way 205837697, **X −39,9…−24,7, Y 152,2-160,5** (`building=house`, `building:levels=1`) [V];
  dalle strisce è a ~45 m, a sinistra, dietro gli alberi [S].
- Monumento a Garibaldi (−73; 199) [V `ref/elementi.md`].

### 1.5 Cosa NON c'è in OSM
Nessun albero singolo, siepe, lampione, cestino, cartello o centralina in questa zona: vengono tutti dalle foto ([F]/[S]).

---

## 2. Le foto: punto di presa e contenuto

Posizioni stimate dai riferimenti OSM visibili in ciascuna foto; le catture Street View hanno un campo visivo ampio (~110-150°),
quindi la precisione è di ±3-5 m e ±10°. Le scritte "Viale Italia" sull'asfalto, i segnaposto viola, le frecce e i riquadri sono
**interfaccia di Google**: non vanno nelle texture.

| Foto | Presa (X; Y; Z) di progetto | φ | Cosa mostra |
|---|---|---|---|
| `pin.png` | (20; 131; 2,5) sulla carreggiata lato città, appena a NE delle strisce | ~100° | **Vista chiave**: in primo piano le barre delle strisce (sinistra), all'angolo il **semaforo alto** verde scuro con lanterna in cima e lanterna più bassa, imbocco di Viale Diaz con folla, cartelli ZTL/P/divieto di sosta, lampione in ghisa, cestino nero e bici; a destra **recinzione + fotinia rossa**, 2 **centraline grigie**, **pannello verde-bianco** su due pali, **magnolia**, siepe bassa sul cordolo, e il **Pin** con il tetto grigio; a destra in fondo l'annesso a tetto piano. Pini domestici dietro |
| `pin2.png` | (13; 147; 2) sul marciapiede est di Viale Diaz, vicino al cancello (17,8; 153,3) | ~20° | Il Pin da vicino (estate): pilastri rosa-salmone, vetrate a **telai bianchi** su due ordini, trave orizzontale, un tratto di muro pieno con **gronda raccordata a curva**, pluviali grigi scuri, applique tonde; il fronte lungo che fugge a destra con ~12 pilastri; in fondo l'annesso basso. **Recinzione a barre con archetti a ogiva** sui montanti più alti, rampicante verde, cancello con **leggio informativo** e un blocco di pietra; marciapiede in ghiaietto con cordolo in granito |
| `pin3.png` | (49; 136,5; 2,5) sulla carreggiata lato città | ~90° | Il fronte su Viale Italia: vetrate (7 campate visibili, le altre dietro una magnolia), **due ombrelloni quadrati bianchi** nel dehors, **cancelletto pedonale** con cartello bianco, recinzione e fotinia rossa, annesso con condizionatore; in primo piano **ciclabile** grigia con linee bianche, **siepe bassa**, palo dritto del lampione e palo di un cartello, magnolie |
| `pin4.png` | (62; 136,5; 2,5) | ~90° | **Annesso** rosa a tetto piano con **insegna sul tetto** (nome reale: non riprodurre), dehors con ombrelloni; **cancello carraio** (61,7; 147,3) con pilastrino e targa nera tonda col logo; viale interno con palme, gazebo bianco in fondo; **teli stampati a foglie tropicali** sulla recinzione (X ~64-80); dietro, box in legno arancione e pergola bianca; cartello "semaforo" (triangolo) a sinistra |
| `dopo_pin_giostre.png` | (88; 136,5; 2,5) | ~90° | Recinzione a ogive, pergole bianche e pannelli in legno (X ~70-90), palme nane, area giochi con **torrette a tetto verde-grigio**, scivoli rossi e verdi, barriera rossa da cantiere; pini domestici enormi; corsia di sosta con **linea blu** |
| `giostre.png` | (115; 136,5; 2,5) | ~90° | Area giochi dietro la recinzione e una siepe bassa: torrette, scivoli, **altalene a portale blu con travi giallo-verdi**; palazzo giallo d'epoca dietro; magnolia sulla siepe stradale; auto in sosta a strisce blu |
| `giostre2.png` | (120; 136,5; 2,5) | ~90° | Come sopra, più largo: torrette e altalene, lampioni a lanterna nel parco, pini; palazzi rosa e gialli dietro |
| `giostre_giardini.png` | (168; 136,5; 2,5) | ~95° | Fine del recinto Allende (altalene a sinistra), **ingresso con vialetto** fra siepi, poi i Giardini pubblici aperti: prato, cedri, magnolia, il **cilindro in mattoni** (OSM 352041397, (199,7; 153,5), Ø ~3 m), una statua bianca su piedistallo, agavi; due palazzi d'epoca in fondo |
| `giardini_1.png` | (205; 136,5; 2,5) | ~95° | Giardini aperti: cilindro in mattoni, cartello verde "Palmaria" su pali, cedri, palme Washingtonia, magnolie, siepe di bordo, vialetti in ghiaietto, lampioni in ghisa. Palo alto ricurvo del lampione del viale |
| `giardini2.png` | (212; 136,5; 2,5) | ~95° | Stessa zona, più a NE |
| `giardini3.png` | (222; 136,5; 2,5) | ~90° | Palma Phoenix, cedri, vialetti, panchine |
| `giardini_4.png` | (235; 136; 2,5) | ~45° | Vista obliqua lungo il viale verso NE: fila di auto in sosta lato città, siepe e magnolie, ciclabile con ciclista, palazzo rosa a destra |
| `giardini_5.png` | (305; 136; 2,5) | ~90° | Barre zebrate di X 300,7 in basso a sinistra, siepe con varco, cedri, palme, panchine, palazzo bianco d'epoca |
| `giardini_6.png` | (300; 137; 2,5) | ~65° | Ingresso dei giardini con **cartello di attraversamento pedonale** e vialetto verso un'aiuola tonda con la **stele "Nazario Sauro"** (OSM 7952694060, (314,7; 166,3)); palazzi rosa e bianco |
| `attraversamento_pedonale_vle_italia_vicino_giardini_5.png` | (288; 126; 2,5) sulla carreggiata lato mare | ~0° (verso NE) | **Strisce zebrate di X 300,7**: due **portali a bandiera** con cartello di attraversamento (uno per lato), cartelli di attraversamento anche su pali bassi, **isola spartitraffico in cubetti rossi con zebratura bianca e rossa**, cartello blu di **passaggio obbligatorio a destra** e paletto con disco; nessun semaforo. A destra Giardini a Mare con palme e cartello P, a sinistra magnolie |
| `viale armando diaz.png` | (10; 165; 2) su Viale Diaz (cattura 2016) | ~90° | Tunnel di **platani**, sosta in linea ai due lati (strisce arancioni del 2016), lampioni in ghisa con globo bianco a sinistra; a sinistra Giardini pubblici (vialetti, cicas, palme), a destra **la recinzione del Parco Allende** e un tabellone pubblicitario |
| `vista_dall_alto_giardini.png` | aerea obliqua (Google Earth 3D) | — | Riferimento d'insieme: Giardini pubblici, Viale Diaz in diagonale, Parco Allende con il tetto grigio del Pin vicino all'imbocco, Viale Italia, passeggiata. Solo riferimento |
| `incrocio_molo_italia_passegiata_morin_verso_giardini.png` | (5; 128; 2,5) sulla carreggiata lato mare, dietro lo spartitraffico fiorito | ~95° | **Imbocco di Viale Diaz visto quasi di fronte**: platani, parcheggio sotto gli alberi a sinistra, scooter, **cerchio dipinto rosso-bianco** al centro della corsia di Diaz, cartelli di divieto di transito ed eccezioni, cartello P, semaforo con **sbraccio** sul lato del Pin; il Pin a destra con vetrate a **due ordini** e tetto grigio; in primo piano i fiori rossi dello spartitraffico (già modellati) |

---

## 3. Il Pin

### 3.1 Impronta: perché non si usa il poligono OSM attuale
- Il poligono attuale **205843492** "PIN La Spezia" (`amenity=bar`, nessun tag `building` dalla v8 del 2026-04-01) è un
  **rettangolo di 71,4 × 40,7 m** (X 23,3-95,4, Y 149,2-191,2): è stato **allargato nel 2025-01** (changeset 161255846), spostando
  4 nodi e cancellandone 4. Non è l'edificio: copre metà del Parco Allende [V cronologia OSM].
- La **versione 1 (2013, import Regione Liguria, `building=house`)** ha 8 nodi. Coordinate originali [V cronologia dei nodi]:

| Nodo | lat, lon (v1) | X | Y | UE |
|---|---|---|---|---|
| 2158191014 | 44.1028457, 9.8242785 | 50,16 | 150,18 | (5016, −15018) |
| 2158190771 | 44.1026743, 9.8240699 | 24,85 | 150,12 | (2485, −15012) |
| 2158190885 | 44.1027482, 9.8239477 | 24,58 | 162,87 | (2458, −16287) |
| 2158190969 | 44.1028044, 9.8240173 | 32,94 | 162,82 | (3294, −16282) |
| 2158191055 | 44.1028806, 9.8238926 | 32,74 | 175,89 | (3274, −17589) |
| 2158191167 | 44.1029567, 9.8239784 | 43,62 | 176,33 | (4362, −17633) |
| 2158191052 | 44.1028795, 9.8241082 | 44,01 | 162,88 | (4401, −16288) |
| 2158191134 | 44.1029178, 9.8241609 | 49,98 | 162,53 | (4998, −16253) |

  Pianta a T rovesciata, 467 m²: **corpo principale 25,3 × 12,6 m** (fronte su Viale Italia a Y 150,1, fianco su Diaz a X 24,7) +
  **corpo posteriore 11 × 13,4 m** (X 32,7-44,0, Y 162,9-176,3), non visibile dalle strisce.
- Le foto confermano un fronte lungo ~25 m su Viale Italia e un fianco corto su Diaz: si usa l'impronta 2013 [V + F].
- La distanza fronte-recinzione risulta 2,6 m (147,5 → 150,1), ma in pin3 il dehors con ombrelloni 3 × 3 sta fra le due: la facciata
  è probabilmente **1-2 m più arretrata** (Y ~151-152) [S, errore tipico dell'import ±1-2 m]. Proposta: fronte a **Y 151,0**.

### 3.2 Volumi e misure
| Voce | Valore | Stato |
|---|---|---|
| Piani | 1 (`building:levels=1` nelle versioni 4-7) | [V] |
| Altezza alla gronda | **~5,0 m** (vetrata inferiore ~2,5 m + trave ~0,4 m + vetrata superiore ~1,4 m + fascia ~0,7 m) | [S] da pin2 |
| Tetto | **a padiglione**, pendenza bassa ~15°, colmo ~**6,7 m** (corpo 25,3 × 12,6: colmo lungo ~12,7 m); bordo sottile, sbalzo ~0,4 m | [F] forma · [S] misure |
| Fronte su Viale Italia | ~11 campate, passo ~2,3 m; pilastri ~0,5 m; vetrate su **due ordini** (sopra ~1/3, sotto ~2/3), separati da una trave orizzontale che corre fra i pilastri | [F] pin, pin3, incrocio |
| Fianco su Diaz | ~12,6 m: tratto con 3 finestre strette alte, tratto con 2-3 campate larghe a due ordini, tratto di **muro pieno** con la sommità **raccordata a curva concava** verso la gronda (effetto "a vela") e pluviale | [F] pin2 (lato del muro pieno da confermare: D4) |
| Angoli | pilastri d'angolo un po' più larghi; gronda leggermente rialzata agli spigoli | [F] pin2 · [S] |
| Annesso a NE | corpo basso a **tetto piano** con coronamento bianco, ~**8 × 8 m**, h ~**4 m**, X ~50-58, Y ~150-158; porte vetrate, condizionatore, **cassonetto-insegna sul tetto** | [F] pin, pin3, pin4 · [S] misure |
| Corpo posteriore | 11 × 13,4 m, stessa altezza [S]: dalle strisce non si vede, basta un volume semplice | [V] impronta · [S] resto |

### 3.3 Materiali e colori (sRGB mediani dalle foto, da riportare a luce piena)
| Parte | Colore misurato | Note |
|---|---|---|
| Intonaco | **#A4856E** al sole (pin2), #9A816D nuvoloso (pin) → in texture ~**#D9A88E** rosa-salmone | liscio, opaco, leggere colature sotto le gronde |
| Telai | bianco / grigio chiarissimo | [F] pin2 (in pin3, controluce, sembrano scuri) |
| Vetri | scuri, riflettenti (verde dei pini e cielo) | tende interne bianche in alcune campate [F] |
| Tetto | **#6C706C** grigio medio (pin), #616669 (pin3) | lamiera o fibrocemento grigio [S] |
| Pluviali, lattoneria | grigio antracite | [F] |
| Applique | tonde bianche sotto la gronda | [F] pin2 |

### 3.4 Dehors, insegne, nome
- Dehors: **ombrelloni quadrati bianchi ~3 × 3 m** (2 visibili in pin3, altri in pin4), tavoli e sedie fra recinzione e vetrate e
  davanti all'annesso [F]. Riuso: `SM_Molo_Ombrellone3x3` (bianco) + `SM_Molo_TavoloNero`/`SM_Molo_SediaNera` [S].
- Insegne viste: **targa nera tonda col logo** sul pilastrino del cancello carraio (pin4), **cassonetto bianco sul tetto dell'annesso**
  con il nome del ristorante, **teli a foglie tropicali** con piccoli loghi sulla recinzione X ~64-80, **cartello bianco** sul
  cancelletto pedonale (pin3). Nessuna grande insegna sul padiglione [F].
- **Nomi-parodia** (attività commerciali, niente nome reale né logo; niente alcol/tabacco, moderazione Epic):
  - padiglione: **"LA PUNTINA"** (pin = puntina/spillo), sottotitolo "caffè · giardino"; alternativa "LO SPILLO";
  - annesso: **"TERRAZZA OLIVONA"**; alternativa "TERRAZZA DEL PINOLO";
  - targa nera tonda: disco nero con una puntina stilizzata bianca;
  - teli: stampa a foglie tropicali **senza** loghi.
  Nessuna parola come bar, aperitivo, spritz, cocktail, birra, vino.
- Nome pubblico (si tiene): "Parco Salvador Allende" (nome del parco e storico del padiglione, "Centro Allende" in OSM v2-v4) [V].

---

## 4. Fronte del giardino su Viale Italia e angolo delle strisce

### 4.1 Sezione lato città (X 18-60), dal viale verso il parco
| Fascia | Y di progetto | Larghezza | Cosa | Stato |
|---|---|---|---|---|
| Sosta in linea (strisce blu) | ~136,6-138,6 | ~2,0 m | auto in sosta in tutte le foto (oggi nascoste nel progetto per decisione dell'utente) | [F] · D3 |
| Cordolo in granito | 138,6-138,75 | 0,15 m, h 0,15 | — | [S] (modello) |
| Aiuola stradale | 138,75-140,15 | ~1,4 m | **siepe bassa** sempreverde (pittosporo/ligustro) h ~0,9-1,0 m, interrotta ogni ~10-15 m da **magnolie** (Magnolia grandiflora, h 7-9 m, chioma Ø 4-6 m), pali dei lampioni e cartelli; varchi in ghiaietto con foglie secche | [F] pin3, giostre, giardini_* · posizioni [S] |
| Ciclabile | **140,15-142,65** | **2,5 m** [V] | asfalto grigio **#686C70**, linea bianca tratteggiata in mezzo e linee continue ai bordi (nel modello ci sono solo le linee a 140,0 e 142,5) | [V] larghezza · [F] aspetto |
| Marciapiede | ~142,65-146,5 | ~3,5-4 m [S] | asfalto/masselli grigi, ghiaietto lungo la recinzione | [F] pin3 · [S] |
| Cordolo + recinzione | **147,3-147,5** | — | recinzione a barre verticali grigio-antracite, h ~1,6 m, montanti più alti con **archetti a ogiva** ogni ~2 m [F pin2, giostre], su cordolo in pietra | [V] posizione · [F] |
| Siepe di fotinia | ~147,5-148,5 | ~1 m | **Photinia × fraseri** a foglie rosse (#5D3831 mediano, foglie giovani rosso vivo, sotto verde scuro), h ~1,8 m, cresce attraverso la recinzione; da X 17,6 a ~X 60 | [F] pin, pin3 |
| Dehors / facciata Pin | 148,5-151 | — | §3 | — |

Più a NE (X 64-168) la fotinia lascia il posto ai **teli a foglie** (X 64-80) e poi a una **siepe bassa verde** dietro la recinzione
(area giochi) [F pin4, giostre].

### 4.2 Angolo delle strisce (X 8-25, Y 138-148), da `pin.png` e dall'incrocio
| Oggetto | Posizione | Misure | Stato |
|---|---|---|---|
| Approdo delle strisce | X 13-18, Y 138,6-142,6: marciapiede abbassato a raso, senza siepe | — | [F] |
| **Semaforo alto lato Pin** | ~(17,5; 139,6) nell'aiuola | palo verde scuro Ø ~0,12 m, h ~5,5-6 m, lanterna veicolare in cima rivolta verso la carreggiata lato città + **sbraccio** ricurvo sopra la carreggiata (incrocio); lanterna più bassa (~2,8 m) con **lanterna pedonale** e pulsante | [F] posizione [S] |
| Semaforo lato Diaz | ~(7,5; 139) vicino alla telecamera OSM (7,7; 138,6) | palo con sbraccio corto + telecamera | [F] · [S] |
| Lampione in ghisa | ~(11; 140), angolo sinistro dell'approdo | base a balaustro verde scuro, fusto ~4 m, lanterna | [F] pin |
| Palo cartelli all'imbocco di Diaz | ~(8-12; 140-142) | dall'alto: **ZTL "zona a traffico limitato"** (disco rosso su targa bianca con orari), **P**, **divieto di sosta**, **divieto di transito** con pannelli integrativi | [F] pin, incrocio (testi da non copiare alla lettera) |
| Cestino nero tondo + bicicletta appoggiata | ~(9; 140,5) | cestino h ~1 m | [F] |
| 2 **centraline** grigio chiaro | ~(23; 146,2) e (27; 146,2), davanti alla fotinia | 0,6 × 0,3 × 1,3 m e 0,7 × 0,4 × 1,0 m con tettuccio | [F] pin |
| **Pannello verde-bianco** su due pali | ~(21; 146,5), parallelo al viale | ~2,2 × 1,3 m, bordo superiore a ~3 m; cornice verde con motivo a foglie, testo in elenco (contenuto inventato) | [F] pin, pin2 (retro) |
| Magnolie stradali | ~(22; 139,5), (43; 139,5), poi ~ogni 12-15 m | come §4.1 | [F] · [S] |
| Siepe bassa stradale | da X ~19 verso NE (si ferma all'approdo) | h ~0,9 m | [F] |
| Cartello "pericolo semaforo" (triangolo) | ~(60; 139,5) | — | [F] pin4 |
| Pali dei lampioni del viale | nell'aiuola, ~ogni 30 m [S]: palo dritto grigio ~9 m con testa laterale (pin3); più a NE **pali alti ricurvi** ~10-12 m (giardini_*, attraversamento) | — | [F] · passo [S] |

### 4.3 Imbocco di Viale Diaz (X 4-16, Y 138,6-160)
- Asfalto a raso con la ciclabile (attraversamento non segnato a (9,5; 142,2)) [V]; **cerchio dipinto rosso-bianco** al centro
  della corsia a Y ~142 [F incrocio; funzione incerta].
- Sul lato ovest **sosta sotto i platani** con auto e scooter, cartello P [F]; sul lato est il marciapiede largo con l'approdo [F].
- Platani grandi, chioma alta (tronco nudo fino a ~5 m), h 15-20 m [F]; il tunnel di platani chiude la vista verso la città.
- In fondo (Y ~295-300) Via Chiodo con palazzi alti 5-7 piani: fuori dalla vista diretta, coperti dai platani [S].

### 4.4 Spartitraffico all'attraversamento X 15
- OSM separa le carreggiate fra X −26 e 52,5; i semafori sono sulle due aste [V]. In `incrocio_*.png` in primo piano c'è lo
  **spartitraffico con fiori rossi** (già modellato, `SM_Viale_Spartitraffico_Fiori` da X 16,7 a NE) [F].
- Nessuna foto mostra un'isola in cubetti rossi zebrata a X 15. Il modello ha un varco a raso in pietra Y 131-132 [S].

### 4.5 Larghezze
- Viale Italia fra i cordoli: ~17,8 m (Y 120,85-138,6 nel modello; assi OSM a 129,2 e 135,0 [V]); lato città dal cordolo alla
  recinzione **~8,7 m** (138,75-147,4) [V estremi · S ripartizione].

### 4.6 Portali, isola in cubetti rossi, cartelli di direzione obbligatoria: dove sono
- Stanno all'attraversamento **zebrato di X 300,7** (OSM way 850396595 `crossing=zebra`, Y 118-141,6; `ref/blocco2.md`) [V posizione
  + F foto]: 2 **portali a bandiera** (montante ~6 m, braccio ~3,5 m, cartello quadrato blu di attraversamento ~0,9 m illuminato
  da sotto), cartelli di attraversamento su pali da 2,5 m ai due lati, **isola in cubetti rossi** ~2 × 5 m con bordo zebrato
  bianco-rosso e testate triangolari zebrate, cartello blu **"passaggio obbligatorio a destra"** e paletto con disco sulle testate [F].
- Davanti allo spawn non ci sono: metterli lì sarebbe un falso. Proposta: modellarli comunque come kit e usarli a X 300,7
  (Blocco 2, voce B2.6 del PLAN). Decide l'utente (D2).

---

## 5. Confronto con quanto c'è già nel progetto

| Cosa | Nel progetto (fonte) | Nella realtà | Giudizio |
|---|---|---|---|
| Edificio dietro le strisce | `Fondale_EdificioVetrate_00` (`SM_Fondale_EdificioVetrate`, 44/44/10 tri) a **(46; 151)**, 32 × 12 × 7 m, X 30-62, **mattoni + vetro blu, tetto piano** (`exports/incrocio/incrocio_posizioni_v1.csv`; posato sul poligono OSM del 2025) | Pin X 24,9-50,2, fronte Y ~151, h 5 + tetto a padiglione grigio, intonaco salmone, telai bianchi; annesso basso X ~50-58 | **Sbagliato** (posizione +5…+12 m, altezza, tetto, materiali). Il pezzo più visibile dalle strisce: da sostituire per primo |
| Alberi davanti al Pin | 9 `GiardiniPubblici_Platano_00…08` (`SM_Albero_LatifogliaA/B`, HISM `Arte_Incrocio_PlataniA/B`) a Y 147-168 | magnolie sull'aiuola stradale Y ~139,5; platani lungo Diaz; pini domestici dietro il Pin | **Da spostare**: `_03` (19,3; 147,5) sta sulla recinzione accanto al cancello; **`_05` (8,9; 168,5) in mezzo a Viale Diaz**; `_06` (71,1; 147,0) e `_07` (93,0; 149,3) sulla linea della recinzione; `_00`-`_02` e `_04` possono diventare platani di Diaz o alberi del giardino |
| Suolo oltre Y 145 | prato verde uniforme di `Blockout_Fondale_v5` (slot Verde su `MI_Morin_Prato_Mondo`) | recinzione, fotinia, dehors, viali interni in ghiaietto, area giochi; a SO di Diaz prato con vialetti e siepi | Prato vuoto **poco credibile** dalle strisce |
| Fascia lato città | moduli `SM_Viale_Italia_Strada` / `_Incrocio_v3`: banda unica Y 138,75-145 a +0,15, stesso materiale, due linee bianche (140,0 e 142,5) | aiuola con siepe e magnolie, ciclabile grigia con tratteggio centrale, marciapiede, recinzione a 147,4 | **Mancano** siepe, magnolie, recinzione; ciclabile poco leggibile. Il bordo a Y 145 non tocca la recinzione (147,4): fra 145 e 147,4 c'è solo prato |
| Viale Diaz | assente (nessun asset) | strada a senso unico perpendicolare, X ~5-14, sosta, platani a tunnel, lampioni a globo | **Manca**: dalle strisce si guarda dentro proprio qui |
| Semafori | `Semaforo_01` (17,0; 139,1) e `_00`/`_03` sullo spartitraffico, `_02` sul lato mare (`SM_Morin_Semaforo`, 214/104/54 tri) | lato Pin: palo alto ~6 m con sbraccio + lanterna pedonale; lato Diaz: palo con sbraccio e telecamera | Posizione di `_01` giusta; forma **troppo semplice** (niente sbraccio né lanterna pedonale). Manca il palo lato Diaz |
| Strisce | barre di `SM_Viale_Italia_Incrocio_v3` + 16 strisce dorate e scritta del teletrasporto | barre bianche semaforiche | ok |
| Spartitraffico | `SM_Viale_Spartitraffico_Fiori` da X 16,7; varco in pietra a X 13,8-16,7 | fiori rossi [F] | ok; l'isola in cubetti rossi è a X 300,7 (§4.6) |
| Auto in sosta lato città | `Arte_Viale_Auto*_v2_*` (Y 137,45) **nascoste** per decisione dell'utente 2026-11-20 | sosta a strisce blu in tutte le foto | Coerente con la decisione; da riconfermare (D3) |
| Lampioni del viale | nessuno sul lato città (esiste `SM_Morin_LampionePastorale`, globo, usato sul Molo Italia) | palo dritto ~9 m e pali alti ricurvi; lampione in ghisa all'angolo; globi su Diaz | **Mancano** |
| Oleandri | `Arte_Giardini_Oleandri*` a Y 119,5 da X 131 (lato mare) | — | non riguardano il lato città |
| Palazzi lato città | `SM_Fondale_Palazzo_A/B/C` sui fronti OSM a Y 206-266 per X > 117; `Blockout_Fondale_v5` più a SO | oltre i Giardini pubblici; davanti alle strisce la città è a Y ~295 (Via Chiodo), nascosta da platani e pini | ok come fondale; dalle strisce contano gli alberi alti |
| Pini domestici dietro il Pin | nessuno (il kit ha `SM_Morin_PinoDomestico`, nel parcheggio) | 4-6 pini enormi (h 18-22 m, chioma a ombrello Ø 15-18 m) dietro e a NE del Pin | **Mancano**: sono la sagoma che chiude la vista in pin.png |
| Isole del blockout | nel 2026-11-18 il poligono del Pin non aveva già più `building` → nessuna scatola di `Blockout_Fondale` sull'area [S] | — | da verificare a vista in UEFN (uefn-builder) |

---

## 6. Proposta di lavoro

Priorità: **P1** si vede dalle strisce e dallo spawn entro 60 m · **P2** dettagli dell'angolo · **P3** sfondo del parco.
Budget da CLAUDE.md §4 (LOD0; LOD1 ~50 %, LOD2 ~15 %). Texture [SV] solo dalle catture dell'utente, senza UI, persone, targhe, loghi
né scritte reali; ogni texture derivata va in `docs/CREDITS.md` con **[SV]**.

### 6.1 blender-artist
| P | Asset (nome proposto) | Contenuto | Budget LOD0 | Texture |
|---|---|---|---|---|
| P1 | `SM_Viale_Padiglione` | Pin: corpo 25,3 × 12,6 m, fronte a Y 151,0, X 24,85-50,16, gronda 5,0, tetto a padiglione (colmo 6,7); 11 campate sul fronte, fianco Diaz come §3.2, pilastri in rilievo 0,15 m, vetrate a due ordini con telai bianchi (vetro opaco scuro-riflettente, non trasparente), trave, gronda sottile, pluviali, applique; corpo posteriore come volume semplice. Origine al centro del fronte a terra | **≤ 5 000** (edificio di fondale) | atlante 2048: intonaco salmone [SV da pin2/pin], vetrata [SV], tetto grigio; N/ORM |
| P1 | `SM_Viale_PadiglioneAnnesso` | 8 × 8 × 4 m, tetto piano con coronamento bianco, porte vetrate, condizionatore, cassonetto-insegna "TERRAZZA OLIVONA" | ≤ 1 500 | stesso atlante |
| P1 | `SM_Viale_RecinzioneOgive_Mod4m` | barre su card masked two-sided, montanti con ogiva ogni 2 m, cordolo in pietra; h 1,6 m | ≤ 200 | 1024 masked |
| P1 | `SM_Viale_SiepeFotinia_Mod4m` | volume + card a foglie rosse e verdi, h 1,8, prof. 1,0 | ≤ 600 | 1024 [SV] da pin/pin3 |
| P1 | `SM_Viale_SiepeBassa_Mod4m` | siepe stradale h 0,95, prof. 1,2 | ≤ 400 | 1024 |
| P1 | `SM_Albero_Magnolia` (+ variante B) | Magnolia grandiflora h 8 m, chioma densa a foglie lucide scure, card | ≤ 6 000 | 2048 |
| P1 | `SM_Viale_FasciaCitta_Mod19m` (o nuova versione del modulo viale) | aiuola stradale (terra/ghiaietto + foglie), **ciclabile grigia con tratteggio centrale**, marciapiede fino a **Y 147,4**, cordolo della recinzione; stessi moduli da 19 m del viale | ≤ 300 | riuso `M_Molo_Asfalto` + segnaletica |
| P1 | `SM_Viale_Diaz_Imbocco` | Viale Diaz da Y 138,6 a ~Y 200 (pezzo unico in coordinate di progetto): carreggiata X ~5-14, marciapiedi, cordoli, sosta, cerchio dipinto, linea d'arresto | ≤ 800 | riuso asfalto, cubetti/masselli |
| P1 | `SM_Viale_SemaforoSbraccio` | palo 6 m + sbraccio 4 m con lanterna, lanterna bassa veicolare + **pedonale** (omino rosso/verde) + pulsantiera | ≤ 1 500 | atlante prop esistente `T_Incrocio_Props` |
| P2 | `SM_Viale_Centralina` (2 varianti) | box grigi con antine e tettuccio | ≤ 150 ciascuna | atlante prop |
| P2 | `SM_Viale_PannelloParco` | pannello verde-bianco su 2 pali, testo inventato ("PARCO SALVADOR ALLENDE · orari · regolamento") | ≤ 200 | 512 |
| P2 | `SM_Viale_CancelloCarraio` + `SM_Viale_Cancelletto` | cancello a due ante a barre con pilastrini, targa tonda nera (puntina stilizzata) | ≤ 400 ciascuno | atlante recinzione |
| P2 | `SM_Viale_TeloFoglie_Mod2m` | telo teso sulla recinzione, stampa a foglie (senza loghi) | ≤ 20 | 1024 |
| P2 | `SM_Viale_LampioneStrada` | palo dritto grigio ~9 m con testa LED laterale (variante ricurva per il Blocco 2) | ≤ 800 | atlante prop |
| P2 | `SM_Viale_LampioneGlobo` | ghisa scura, globo bianco emissivo, ~4,5 m (Diaz); variante a lanterna per l'angolo | ≤ 600 | atlante prop |
| P2 | `SM_Viale_PaloCartelliZTL` | palo con ZTL, P, divieto di sosta, divieto di transito (grafica generica, testi inventati) | ≤ 300 | riuso `T_Morin_Cartelli` |
| P2 | `SM_Viale_CartelloPericoloSemaforo` | triangolo con semaforo | ≤ 100 | riuso |
| P3 | `SM_Viale_Giochi_Torretta` / `_Altalena` / `_Scivolo` | torrette con tetto a punta verde-grigio, altalene a portale blu e giallo-verde, scivoli rossi/verdi; solo fondale, X 95-168 | ≤ 1 500 ciascuno | 1024 |
| P3 | `SM_Viale_PergolaLegno` | pergola bianca + box rivestito in legno arancione (X 70-90) | ≤ 800 | 1024 |
| — | Kit attraversamento X 300,7 (se D2 = sì): `SM_Viale_PortaleAttraversamento`, `SM_Viale_IsolaCubetti`, `SM_Morin_CartelloPassaggioDestra` | §4.6 | ≤ 1 200 / ≤ 400 / ≤ 100 | atlante prop + cubetti rossi 1024 |

Riuso senza modellare: `SM_Morin_PinoDomestico` (scala 1,3-1,5 per i pini da 20 m dietro il Pin), `SM_Albero_LatifogliaA/B`
(platani di Diaz), `SM_Molo_Ombrellone3x3` bianco, `SM_Molo_TavoloNero`, `SM_Molo_SediaNera`, `SM_Morin_Cestino_v2`,
`SM_Garibaldi_Bicicletta`, auto v2 per la sosta su Diaz (se D3 la vuole), `SM_Morin_Semaforo` per il palo pedonale basso.

**CSV di posa** `exports/viale/viale_lato_citta_v1.csv` (coordinate UE, regola `docs/scala.md`). Posizioni chiave:

| Istanza | Progetto (X; Y; Z) | UE (uu) | yaw UE |
|---|---|---|---|
| Padiglione (centro del fronte) | (37,5; 151,0; 0,15) | (3750, −15100, 15) | 0 (fronte verso −Y progetto = verso il viale) |
| Annesso (centro del fronte) | (54,0; 150,5; 0,15) | (5400, −15050, 15) | 0 |
| Recinzione (fronte) | da (17,6; 147,4) a (168; 146,8), moduli 4 m; lato Diaz da (17,6; 147,5) a (18,8; 191,9) | Y UE ≈ −14740 | 0 / 90 |
| Fotinia | Y 148,0, X 18-60 | Y UE −14800 | 0 |
| Siepe bassa stradale | Y 139,45, X 19-170, varchi per magnolie e pali | Y UE −13945 | 0 |
| Magnolie | (22; 139,5), (43; 139,5), poi passo 13 m [S] | Y UE −13950 | casuale |
| Semaforo a sbraccio lato Pin | (17,5; 139,6; 0,15), sbraccio verso −Y sopra la carreggiata lato città | (1750, −13960, 15) | da orientare verso +X (traffico da NE) |
| Semaforo a sbraccio lato Diaz | (7,5; 139,0; 0,15) | (750, −13900, 15) | — |
| Centraline | (23; 146,2), (27; 146,2) | (2300, −14620) · (2700, −14620) | 0 |
| Pannello verde | (21; 146,5) | (2100, −14650) | 0 |
| Cancello carraio | (61,7; 147,3) | (6172, −14730) | 0 |
| Cancelletto pedonale | (~50; 147,4) [S] | (5000, −14740) | 0 |
| Cancello lato Diaz | (17,8; 153,3) | (1780, −15330) | 90 |
| Pini domestici | ~(30; 182), (48; 186), (62; 168), (78; 160), (92; 178) [S] | — | casuale |
| Platani di Diaz | X 4,5 e 14,5, Y 146 → 200 passo 7,5 [S] | — | casuale |

### 6.2 uefn-builder (dopo l'import, metodo `docs/uefn_arte.md` §12)
1. **Nascondere** (non cancellare) `Fondale_EdificioVetrate_00`; posare padiglione e annesso.
2. Togliere dagli HISM `Arte_Incrocio_PlataniA/B` (trasformazioni annotate, come al §25) almeno **`_03`, `_05`, `_06`, `_07`**;
   gli altri si spostano sulle file di Viale Diaz o restano nel giardino a SO di Diaz.
3. Posare recinzione, fotinia, siepe, magnolie, fascia lato città, Diaz, semafori, prop dal CSV.
4. Tutto oltre `Barriera_LatoCitta_*` è fondale: **No Collision** o Query Only come il resto del viale; il varco d'andata
   (X 14,0-16,5, Y 118-123,1) e le sue strisce/scritta non si toccano; niente oggetti sulle barre Y 121,25-122,75.
5. Controllo visivo dallo spawn (17; 97) e dalle strisce (15,25; 122) con camere a φ 90°, confrontando con `pin.png` e
   `incrocio_molo_italia_passegiata_morin_verso_giardini.png`; verificare che non ci siano scatole grigie del blockout nel parco.
6. Memoria: atlanti 2048 nuovi (padiglione, magnolia) ~+20-25 MB stimati: controllare il Memory Calculation dopo l'import.

---

## 7. Dati mancanti (da chiedere all'utente)
- **D1.** Una foto **frontale del Pin dal marciapiede lato città** (tutto il fronte, con l'annesso) e una con **una persona
  accanto** alla facciata, per altezza della gronda e delle vetrate (oggi 5,0 m [S]).
- **D2.** Portali a bandiera, isola in cubetti rossi e cartelli "passaggio obbligatorio a destra" sono all'attraversamento zebrato di
  **X ~300** (foto `attraversamento_…giardini_5.png`), non davanti allo spawn. Li modelliamo lì (Blocco 2) o li vuoi anche
  davanti allo spawn, sapendo che nella realtà non ci sono?
- **D3.** Le foto mostrano **auto in sosta a strisce blu** sul lato città e **sosta su Viale Diaz**. La decisione del 2026-11-20
  ("Viale Italia senza sosta") vale anche per il lato città e per Diaz?
- **D4.** Il **tratto di muro pieno con la gronda curva** (pin2) è sul fianco di Viale Diaz verso il viale o verso il parco?
  Il **tetto** è in lamiera o in tegole/lastre grigie?
- **D5.** I **telai** delle vetrate sono bianchi (come in pin2) o grigio scuro (come sembra in pin3)?
- **D6.** Il **cerchio rosso-bianco** dipinto all'imbocco di Viale Diaz che cos'è (mini-rotatoria, dosso, altro)?
- **D7.** Facoltativa: una foto da dentro il Parco Allende (dehors, retro del Pin, pergole) e una dell'imbocco di Diaz attuale
  (la foto di Diaz è del 2016: strisce arancioni, alberi più bassi).

---

## 8. File
- `ref/viale_lato_citta_pin.md` (questa scheda).
- `ref/osm/viale_lato_citta_pin.osm`: estratto OSM API 0.6 del 2026-11-26 (© OpenStreetMap contributors, ODbL).
- `ref/osm/pin_205843492_history.xml`: cronologia del poligono 205843492.
