# Piazza Giuseppe Garibaldi (La Spezia): scheda di riferimento

Zona separata dell'isola, raggiungibile **solo con teletrasporto** (decisione dell'utente 2026-11-25). Costruita lontano dalla
passeggiata (1-2 km), racchiusa dalle facciate, non nella posizione geografica reale.
Autore: geo-scout, 2026-11-25. Nessun lavoro in Blender o UEFN.

**Legenda:** **[V]** verificato da fonte citata · **[S]** stima (foto, regola o ragionamento) da confermare ·
**[F]** letto dalle foto dell'utente (`ref/foto/piazza_garibaldi/`: catture Street View giugno 2025 e, per la fontana, foto web W1-W10).

**Fonti**
- OpenStreetMap, estratto API 0.6 del 2026-11-25, bbox lat 44.1074-44.1096, lon 9.8150-9.8190 → `ref/osm/piazza_garibaldi.osm`.
  Dati **© OpenStreetMap contributors, ODbL** (già citato in `docs/CREDITS.md`). Impronte degli edifici: import "Regione Liguria" (cartografia regionale).
- Wikidata Q105714290 e it.wikipedia "Fontana del dialogo" (fatti: autore, anno, materiale, forma). Nessun testo copiato.
- 10 foto in `ref/foto/piazza_garibaldi/`: 9 catture Street View (deroga **[SV]** dell'utente: si possono usare anche per le texture,
  senza interfaccia, persone, targhe) + `vista_alto_piazza_garibaldi.png` = **Google Earth 3D: solo riferimento visivo, nessuna geometria derivata**.
- 10 foto web della fontana (W1-W10, aggiunte il 2026-11-25): riferimento e texture per dichiarazione dell'utente, marca **[WEB]** (§5.1, §8).
- Dati grezzi per blender-artist in `ref/piazza_garibaldi/` (§15).

---

## 1. Posizione e sistema locale

| Voce | Valore | Fonte |
|---|---|---|
| Piazza (OSM `place=square`, area pedonale) | way **329637834**, centro lat 44.10853, lon 9.81692; `loc_name` "Piazza Culo" (soprannome popolare, **non** da usare nel gioco) | [V] OSM |
| Fontana del Dialogo | way **125421142**, centroide lat **44.1085751**, lon **9.8168503** (Wikidata P625: 44.108574, 9.816847, scarto 0,3 m) | [V] OSM, Wikidata |
| Posizione reale rispetto all'origine di progetto | E −673,6 m, N +774,8 m → **X 137,5 m, Y 1017,4 m** di progetto, ~930 m dallo spawn. Solo informativo: la piazza **non** si costruisce lì | [V] calcolo |
| Quota | piazza in piano; nessuna pendenza visibile nelle foto | [S] |

### Sistema locale della piazza (da usare in Blender)
- **Origine (0,0,0):** centro della Fontana del Dialogo, a quota pavimento della piazza (fuori dalla piattaforma della fontana).
- **Assi allineati al progetto:** +X = azimut **41,3°** (come la passeggiata), +Y = azimut **311,3°**, Z in alto, metri.
  Così uefn-builder deve solo **traslare** la piazza (yaw 0) e il sole dell'isola fa le ombre con l'orientamento reale.
- Conversione da Est/Nord (m, origine fontana): `X = 0,660·E + 0,751·N` · `Y = −0,751·E + 0,660·N` (stesse formule di `ref/area.md` §2).
- Una direzione di azimut *a* forma con +X l'angolo **θ = 41,3° − a** (verso +Y positivo).
- Tutte le coordinate di questa scheda sono **(X; Y) locali**, salvo dove è scritto E/N.

---

## 2. Contorno e dimensioni

| Voce | Valore | Fonte |
|---|---|---|
| Area pedonale OSM (way 329637834) | **2150 m²**, 28 vertici; rettangolo minimo 86,0 × 40,5 m | [V] OSM |
| Forma | quadrilatero irregolare allungato **Via Fiume ↔ Via del Prione** (azimut 330°/150°, cioè θ ≈ 71°/251° locali); la fontana sta nella metà NO, all'incrocio con l'asse trasversale Via Torino-Viale Garibaldi / Via Spallanzani | [V] OSM |
| Lunghezza dello spazio aperto | ~**88 m** dallo sbocco di Via Fiume (20,4; 26,2) a quello di Via del Prione (−6,6; −57,0) | [V] OSM |
| Larghezza all'altezza della fontana | **~37 m** fra il fronte NE (a 16,6 m dal centro) e lo spigolo del fronte SO (a 20,2 m) | [V] OSM, scansione polare |
| Larghezza nella metà SE (verso il Prione) | 22-26 m fra i fronti NE e SO, che convergono fino ai 9,2 m del Prione | [V] OSM |
| Distanze delle facciate dal centro della fontana | NE 16,7-23 m · SO 20-25 m · NO (palazzo a 6 piani) 27,7-31,5 m · N 24-34 m · O (farmacia) 20,6-25 m | [V] OSM (raggi ogni 3°) |
| Anello carrabile/pedonale attorno alla fontana | way 1389535367, cerchio di **raggio ~10 m**, `surface=sett` (cubetti), `taxi=designated`, consegne 07:30-09:30 e 14:00-16:00 | [V] OSM |
| Accesso veicoli | da Via Torino (strada) attraverso il lato O fino a Viale Garibaldi (way 191827119, asfalto, solo consegne); auto e furgoni in transito nelle foto 4, 5, 8 | [V] OSM, [F] |

### Fronti che chiudono la piazza (vertici delle impronte OSM, in senso orario da N)
| Fronte | Edificio (lettera, way OSM) | Da (X; Y) | A (X; Y) | Lunghezza |
|---|---|---|---|---|
| N, verso la piazza | H, 205842374 | (25,97; 23,62) | (21,41; 10,02) | 14,4 m |
| N, su Via Spallanzani | H, 205842374 | (21,41; 10,02) | (26,54; 8,27) | 5,4 m |
| — sbocco Via Spallanzani — | | | | 17,3-17,8 m |
| NE | A, 205840879 | (15,22; −6,87) | (10,78; −20,61) | 14,4 m |
| NE | B, 205836884 | (10,78; −20,61) | (8,33; −27,82) | 7,6 m |
| NE | C, 205840650 | (8,33; −27,82) | (3,36; −42,31) | 15,3 m |
| — sbocco Via D'Isengard — | | | | 7,2 m |
| SE (testata) | D, 205838388 | (0,87; −49,02) | (−2,11; −57,90) | 9,4 m |
| — sbocco Via del Prione — | | | | 9,2 m |
| SO | E, 205836878 | (−11,14; −56,11) | (−12,89; −15,18) | 41,0 m |
| — sbocco Viale Garibaldi — | | | | 29,2 m |
| O (angolo) | F, 205836810 | (−14,33; 14,04) | (−14,88; 26,33) | 12,3 m |
| — sbocco Via Torino — | | | | 10,8-11,0 m |
| NO | G, 205842801 | (−3,89; 27,46) | (14,89; 28,66) | 18,8 m |
| — sbocco Via Fiume — | | | | 12,1-12,2 m |

---

## 3. Vie che sboccano nella piazza

Larghezza = luce fra le facciate OSM allo sbocco (nessuna via ha il tag `width`, salvo Via Napoli 10 m, fuori zona). Direzione = azimut
del primo tratto in uscita dalla piazza e angolo θ locale.

| Via | Centro dello sbocco (X; Y) | Luce fra le facciate | Direzione | Tipo e superficie OSM | Note dalle foto |
|---|---|---|---|---|---|
| **Via Fiume** | (20,4; 26,2) | **12,1 m** | az 329-340° (θ ≈ 72°) | `pedestrian`, `paving_stones`, consegne a orario | [F] foto 6: dehors e ombrelloni, pedonale; lastre |
| **Via Torino** | (−9,4; 26,9) | **10,8 m** | az 309° (θ ≈ 92°) | `residential`, asfalto, **carrabile** | [F] foto 4-5: auto che entrano in piazza, pavimento in lastre all'imbocco |
| **Viale Giuseppe Garibaldi** | (−13,6; −0,5) | **29,2 m** (tutto lo sbocco) | az 218° (θ ≈ 183°, cioè −X) | ramo carrabile a senso unico con **sosta a spina** (`parking:left=diagonal`), corsia di servizio, **parcheggio moto** (15 posti, way 1422500092), marciapiedi in pietra, **due filari di alberi** (`natural=tree_row`, latifoglie) | [F] foto 3: alberi a chioma larga, moto e scooter, monopattini in sharing, strisce pedonali sul ramo carrabile, cartelli |
| **Via del Prione** | (−6,6; −57,0) | **9,2 m** | az 150° (θ ≈ 251°) | `pedestrian`, `paving_stones`; via storica dello shopping | [F] foto 9: lastre grigie, dehors, **luminarie a festone** sospese fra le facciate, torre residenziale in fondo |
| **Via Luigi D'Isengard** | (2,1; −45,7) | **7,2 m** | az 58° (θ ≈ 343°) | primi 5 m `pedestrian`, poi `residential` asfalto | nessuna foto |
| **Via Lazzaro Spallanzani** | (18,3; 1,6) | **17,3-17,8 m** | az 57-60° (θ ≈ 344°) | primi 13 m `pedestrian` asfalto, poi `residential` con **sosta in linea** su entrambi i lati | [F] foto 6-7: auto parcheggiate, alberi |

Altre vie citate nel task ma non affacciate sulla piazza: Via Carlo Pisacane (traversa di Via Fiume a ~75 m), Via Capellini e Via Napoli
(oltre i fronti SO/SE). "Piazza/Viale Garibaldi" sono la stessa direttrice (Viale) più l'area pedonale (Piazza).

---

## 4. Edifici affacciati

Piani OSM dove ci sono (`building:levels`), altrimenti contati sulle foto. Altezza: regola di progetto (piano terra commerciale 4,5 m +
3,2 m per piano) **e** stima da foto: sono palazzi umbertini/fine Ottocento con piani più alti (piano terra ~5 m, piani ~3,6-3,8 m),
quindi la stima da foto è più alta. **Per il modello conviene la stima da foto** [S]. Tetti: falde in coppi/tegole rosse
(dal riferimento Google Earth, solo visivo [S]); dalla piazza si vede soprattutto il cornicione.

| Lett. | Way OSM, indirizzo/attività | Piani | Altezza (regola / foto) | Facciata [F] | Piano terra [F] |
|---|---|---|---|---|---|
| **A** | 205840879 (`apartments`, `building:colour=#eecfaf`, `cement_block` [V]); angolo Via Spallanzani; Mozzachiodi (gioielleria), MAE paninoteca, C'era una volta | PT + 4 = **5** [F] | 17,3 / **~19 m** | **bianco** (in ombra crema; il colore OSM pesca chiaro è da verificare), **persiane arancio-terracotta**, balconi con balaustre a colonnine al 1°, 2° e 3° piano (centrali), cornici delle finestre in rilievo, cornicione aggettante | **portoni ad arco a tutto sesto** con lunetta a raggiera; tenda rossa (gioielleria), tende bianche (paninoteca) |
| **B** | 205836884; nessuna attività in OSM sul fronte (dehors e tende nelle foto) | PT + 4 = 5 [F] | 17,3 / ~19 m | **Liberty** color avorio-crema, ricche decorazioni a stucco attorno alle finestre (festoni, mascheroni), **tende verdi** ai piani alti, fioriere con gerani | loggia/balconata continua al 1° piano, finestre ad arco; dehors con ombrelloni |
| **C** | 205840650; Gusto Gelateria, La Réserve (caffè) | PT + 4-5 [S] | 17-20 m [S] | rosa-salmone chiaro con cornici bianche, balconi in ferro [S] (visto solo di sbieco, foto 2) | dehors, tende |
| **D** | 205838388; negozio di abbigliamento; testata fra D'Isengard e Prione | ? [S] | ~19 m [S] | **non fotografato**: da chiedere | — |
| **E** | 205836878 (blocco unico OSM di più case, fronte di 41 m); Bar Remo, Gelateria Artigianale, Ruggia (scarpe), Chicken Chicken Punjabi Dhaba, L'orologiaio, Merani (salumeria, sul Viale) | **PT + 4 = 5** [F] (angolo sul Viale); seconda casa PT + 4 | 17,3 / **~19,5 m** | **ocra-albicocca**, **persiane verdi**, cantonali e lesene in ocra più scuro, marcapiani, balconcini in ferro; verso il Prione una casa **arancio-salmone con cornici bianche** e persiane verdi; poi una casa giallo chiaro | **bugnato in pietra** grigio-bruna con **aperture ad arco**, lunette con tende semicircolari rosse e bianche; tende diritte bianche lunghe sopra il dehors; **lanterne a muro** in ferro; insegna verticale del bar all'angolo; insegna "Gelateria artigianale" |
| **F** | 205836810; Farmacia Baracchini ("FARMACIA · OMEOPATIA", Viale Garibaldi 91), "SANITARIA", distributore automatico | **PT + 5 = 6** [F] | 20,5 / **~23 m** | **grigio chiaro/beige**, marcapiani grigi, persiane grigie, balconi in ferro battuto ai piani 1-3; terrazza con sovrastruttura sul tetto (foto 7) | **bugnato** grigio, vetrine con cornice in pietra, insegna a lettere verdi sopra le vetrine, croce verde a bandiera |
| **G** | 205842801 (`house`, **`building:levels=6`** [V]); Crédit Agricole (banca, P.za Garibaldi 11) con bancomat; ingresso "Piazza Garibaldi 24"? [S] | **6** [V] = PT + 4 + attico [F] | 20,5 / **~22-23 m** | **crema/giallo paglierino** con **lesene, marcapiani e cornici grigio-pietra**, **persiane grigie**, timpani triangolari e curvi sulle finestre del 1° piano, balconi in ferro battuto, attico basso con finestrelle | **bugnato in arenaria** ocra-bruna con **7+ grandi archi** (vetrine, portone in legno, una lunetta a vetri): è il palazzo più riconoscibile della piazza |
| **H** | 205842374 (`apartments`, **`building:levels=5`** [V]); Mr.Lisa/L4G e Baggy Lockers su Via Spallanzani | **5** [V] = PT + 4 [F] (la casa a sinistra, su Via Fiume, ha piani più bassi: PT + 5) | 17,3 / ~19 m | **ocra-pesca** (in ombra giallo), **persiane verdi**, balconcini in ferro; cantonale bianco all'angolo | negozi con **tende bianche a falda**, graffiti sul basamento, cartellone pubblicitario a totem davanti |

Edifici di seconda linea (solo fondale delle vie, entro 40 m): impronte in `ref/piazza_garibaldi/edifici_impronte_locale.csv`
(colonna `dist_piazza_m`). OSM dà i piani solo per 205844699 (5) e 205844809 (6) su Via Fiume.

---

## 5. La Fontana del Dialogo

| Voce | Valore | Fonte |
|---|---|---|
| Nome, autore, anno | "Fontana del dialogo", scultura di **Viliano Tarabella** (1937-2003), inaugurata nel **2002**; progetto architettonico di Antonio Leone e Cesarina Zanetti | [V] Wikidata Q105714290, it.wikipedia |
| Materiale | **marmo di Carrara** bianco; fondo della vasca chiaro | [V] it.wikipedia |
| Concetto | luogo di sosta: **tutto l'anello della balaustra è liscio e fa da seduta**; al centro "un corpo cavo" con **due grandi vele che si compenetrano e convergono verso l'alto, dove c'è il getto d'acqua**; illuminazione notturna | [V] it.wikipedia |
| Contorno OSM | cerchio a 19 lati, **raggio 6,42-6,43 m → Ø 12,85 m**, area 127,5 m²; `lit=yes`, acqua non potabile | [V] OSM |
| Che cosa è il Ø 12,85 m | il **bordo esterno del cordolo della piattaforma**: il rapporto fra Ø del bordo-sedile e Ø della piattaforma misurato in 4 foto lontane (W2, W4, W5, W10: 0,76-0,78) dà la vasca qui sotto, coerente con le persone | [F] |

### 5.1 Fonti di questa sezione e metodo
Le 10 foto web della fontana (sigle **W1-W10**, elenco e filigrane in §8) sono state aggiunte dall'utente il 2026-11-25. **Uso:** per
dichiarazione dell'utente (2026-11-25, riportata dall'orchestratore: "usa le foto per prendere tutti i dati che servono fino all'ultimo
dettaglio. Mia autorizzazione") valgono **come riferimento e anche per le texture** (marmo, acqua, dettagli), con le stesse regole della
deroga [SV]: nelle texture niente filigrane, persone, targhe; ogni texture derivata va in `docs/CREDITS.md` con la marca **[WEB]**.
Le zone con filigrana da evitare sono in §8.

Metodo: scala dal **Ø 12,85 m [V OSM]** (rapporti di larghezze misurati in pixel su foto riprese da lontano, dove la distorsione
prospettica è minima), controllata con **persone in piedi (~1,60-1,70 m) e sedute** sul bordo (W9), con la **larghezza dei cubetti**
(~8-10 cm, W6) e con le lastre del muro della vasca. **[F]** = misurato sulle foto con la tolleranza indicata; **[S]** = stima.
Nota: tutte le misure [S] della versione precedente sono state controllate; alcune erano sbagliate (bordo-sedile 0,50 → **0,78 m**;
scultura 3,5 m → **2,5 m** sull'acqua; "conci orizzontali" non confermati).

### 5.2 Orientamento (in terna locale)
- Le due vele sono separate da un **piano di taglio verticale** il cui asse (la "fessura") corre **circa NO-SE, azimut ~135°/315° ±15°**
  → θ ≈ −94° → **praticamente parallelo all'asse Y locale** [F]. Le due metà stanno una sul lato **+X (NE)** e una sul lato **−X (SO)**.
- Prove: la vista "**a cuore**" (fessura in asse, si vede il cuore) si ha da **SE guardando NO** (W6: farmacia F a sinistra, palazzo G a destra)
  e da **NO guardando SE** (W10, W7, W8: palazzo A con la tenda "Mozzachiodi" a sinistra, fronte E con la gelateria a destra, la torre del
  Prione in fondo). La vista "**a uovo**" chiuso si ha da **SO guardando NE** (W9: palazzo H a sinistra, A a destra, Via Spallanzani in mezzo).
  Le viste oblique (W2, W3, W4, W5) mostrano le due vele sovrapposte.
- **Per Blender:** fessura lungo **Y**, vele a ±X. Chi arriva dallo spawn della piazza (−2; −31), guardando verso +Y, vede la fontana
  quasi "a cuore" (come W6): ottimo, è la vista più riconoscibile.

### 5.3 Piattaforma (gradino attorno alla vasca)
| Voce | Valore | Fonte |
|---|---|---|
| Ø esterno (filo del cordolo) | **12,85 m** (R 6,425) | [V] OSM |
| Altezza del gradino sulla piazza | **0,16 m** (0,15-0,18) | [F] W4, W5 (alzata contro i cubetti) |
| Cordolo | pietra **grigio scuro/antracite** (tipo luserna scura o basalto), pedata **~0,25-0,30 m**, spigolo vivo appena smussato; la faccia verticale è più scura (bagnata, sporca) | [F] W4, W5, W9 |
| Larghezza calpestabile | dal cordolo al piede del muro della vasca **~1,3 m** (R 4,83 → 6,15) | [F] |
| Pavimento | **cubetti di marmo bianco e grigio chiaro misti** (~8-10 cm), posati **ad archi** piccoli (corda degli archi ~0,6-0,7 m), più chiari della piazza; **una fila di cubetti in giro** lungo il piede del muro e una lungo il cordolo | [F] W4 zoom, W6 |
| Fughe | sottili, grigio scuro; erba e muschio in qualche fuga vicino al muro | [F] W6 |
| Pozzetti | **almeno 2 chiusini quadrati ~0,6 × 0,6 m** con telaio metallico e riempimento a cubetti (lato SE, a R ~5,4-6,0) | [F] W6 |
| Fari incassati | **faretti tondi a pavimento Ø ~0,25 m** (anello in acciaio, vetro verdastro), a **~0,4 m dal muro** (R ~5,25), puntati in su sul muro; **2 visti a ~80-90° fra loro** sul lato SE → in tutto probabilmente **4 (ogni 90°)**, forse 8 | [F] W6; numero [S] |
| Caditoie | **griglia lineare in ghisa ~0,8 × 0,2 m** sul pavimento della piazza, **al piede del gradino**, lato SO (~(−6,7; 0)); fessure trasversali | [F] W4, W5, W9 |
| Usura | cubetti bagnati più scuri vicino al muro, macchie scure e verdastre al piede del muro | [F] |

### 5.4 Vasca e bordo-sedile
| Voce | Valore | Fonte |
|---|---|---|
| Ø esterno del bordo-sedile (massimo aggetto) | **9,8 m** (9,5-10,0; media di W2 0,77, W4 0,73 (vicina, sottostima), W5 0,76, W10 0,78 × 12,85) | [F] |
| Ø del muro (faccia delle lastre) | **~9,65 m**: il bordo sporge **~0,07 m** oltre il muro | [F] W6, W9 |
| **Altezza del bordo-sedile** sulla piattaforma | **0,78 m** (0,72-0,85): donna in piedi appoggiata al bordo (W9: bordo all'altezza dell'inguine), donna seduta con i piedi che non toccano terra (W9), lastre e cubetti (W6). Quota assoluta del piano di seduta **Z ≈ 0,94** | [F] |
| Muro (zoccolo) | **lastre verticali di marmo bianco** larghe **~0,25 m** (0,22-0,30) e alte **~0,48 m**, giunti verticali sottili, ~120 lastre in giro; patina grigia, **colature scure verticali**, biofilm verde-nero al piede, qualche lastra più beige | [F] W4, W6, W9 zoom |
| Profilo del bordo (toro) | blocco di marmo bianco **alto ~0,30 m**: faccia esterna a **grande toro arrotondato** (raggio ~0,15 m) che sporge sul muro; **piano superiore quasi piatto, largo ~0,60-0,65 m**, leggermente in pendenza verso l'interno; spigolo interno arrotondato (r ~0,05 m), poi **faccia interna inclinata** larga ~0,18 m che scende di ~0,20 m | [F] W6 (zoom lato sinistro), W9 |
| Conci del bordo | **segmenti lunghi ~1,9 m** (≈ 7-8 lastre del muro), **~16 pezzi** in giro, giunti radiali sottili | [F] W9 zoom; numero [S] |
| Cordolo interno | **anello beige caldo** (travertino o marmo giallino) **largo ~0,10-0,12 m**, a bauletto, a filo dell'acqua: è il "bordo dell'acqua" che si vede da lontano | [F] W6 |
| Distanza bordo esterno → acqua | **~0,95 m** in pianta (toro 0,07 + piano 0,60 + faccia interna 0,18 + anello beige 0,10) | [F] W2, W6 |
| Ø dello specchio d'acqua | **~7,9 m** (R 3,95) | [F] |
| Livello dell'acqua | **~0,22-0,25 m sotto il piano di seduta** → **Z ≈ 0,70**; 2-4 cm sotto la cresta dell'anello beige | [F] W6, W9 |
| Pannello scuro nel muro | **un pannello bruno-ruggine** (bronzo o ferro brunito, sportello d'ispezione o targa **illeggibile**) **largo ~1,35 m** (≈ 5 lastre) **e alto quanto lo zoccolo (~0,48 m)**, lato **SO-O** ~(−4,8; 0) ±1 m; nessuna scritta leggibile in nessuna foto | [F] W4, W9; posizione [S] |
| Fondo della vasca | chiaro (marmo o intonaco bianco-grigio), visibile attraverso l'acqua, chiazze più scure; **profondità apparente ~0,35 m** (fondo Z ≈ 0,35) | [F] colore; profondità [S] |
| Bocchette sul fondo | 2+ **piccole griglie rettangolari ~0,2 × 0,1 m** vicino al bordo interno (ricircolo/sfioro) | [F] W6 |

### 5.5 Acqua
| Voce | Valore | Fonte |
|---|---|---|
| Colore di giorno | **turchese pallido / verde acqua chiaro, trasparente**, fondo ben visibile; riflessi del cielo e delle facciate; quasi ferma, increspata solo vicino al gorgogliatore | [F] W2, W6, W9 |
| Variante estiva | **verde intenso torbido** (alghe, W8, giornata estiva): da non usare come colore base | [F] W8 |
| Di notte | **ciano luminoso** dai fari subacquei; riflessi caldi delle vetrine | [F] W10, W4 |
| Lamina sul basamento | velo d'acqua di pochi cm che scorre sul disco del basamento e trabocca dal suo bordo | [F] W3, W10 |

### 5.6 Scultura "Il Dialogo" (due vele)
**Forma generale [F].** Un **ovoide di marmo cavo** (largo in basso, **appuntito in alto** come un bocciolo o una goccia rovesciata),
**tagliato a metà da un piano verticale** (la fessura, lungo Y). Ognuna delle due metà è un **guscio spesso ~0,30 m** con l'interno
scavato. Le due metà sono **ruotate in senso opposto attorno a un asse orizzontale parallelo alla fessura (Y)**, di **~12-13° ciascuna**,
con il perno a **~0,65 m** sopra il basamento: **sopra il perno si aprono a V** (le punte si allontanano), **sotto si compenetrano**
e lasciano alla base un'**apertura triangolare a Λ** (vista in asse la scultura forma una **X**: W6, W7, W8, W10). Wikipedia: "due vele che
si compenetrano". Vista dalla fessura, la cavità interna delle due metà disegna un **cuore** (il tratto più famoso), con in basso un
foro passante a "buco di serratura".

| Voce | Valore | Fonte |
|---|---|---|
| Altezza sul basamento | **2,50 m** (2,3-2,7; W2 2,55 · W3 2,5 · W4 2,4 · W9 2,3-2,8 con le persone) → **cima Z ≈ 3,22** | [F] |
| Larghezza lungo Y (vista "a uovo", da ±X) | **~2,45 m** (2,35-2,75) | [F] W9, W5 |
| Larghezza lungo X (vista "a cuore", da ±Y) | **~2,20 m** (rapporto L/H 0,85-0,90 in W6, W10) | [F] |
| Massima larghezza | a **~1/3 dell'altezza** (≈ 0,85 m sul basamento, Z ≈ 1,57) | [F] W9 |
| Profilo | sotto il massimo: curva che rientra a una **base d'appoggio ~1,0-1,2 m** (le metà sono **troncate da faccette piane** alla base, W3, W8); sopra: **ogiva** che chiude a punta, angolo al vertice ~70-80° | [F] |
| Spessore del guscio (sul taglio) | **~0,30 m** (0,26-0,32) | [F] W3, W10 |
| Apertura a V in cima | **~0,8 m** fra i bordi delle due punte (Z ~3,0) | [F] W10 |
| Perno della X (dove le metà si incrociano) | **~0,65 m** sul basamento (0,55-0,75) → Z ≈ 1,37 | [F] W8, W10 |
| Apertura a Λ alla base | **larga ~0,7 m, alta ~0,6 m**, con le facce interne piane (faccette); dentro c'è il gorgogliatore | [F] W8, W10 |
| Cuore (vista in asse) | **largo ~0,75 m, alto ~1,2 m**: lobi in alto a **~2,05 m** sul basamento (Z ≈ 2,8), punta a **~0,9 m** (Z ≈ 1,6); sotto la punta un **foro passante a serratura** (~0,25 m) da cui si vede la piazza | [F] W8, W10 |
| Faccia di taglio | ogni metà mostra sul taglio una **fascia piana a forma di C/falce** (lo spessore del guscio), perfettamente piatta e a spigoli vivi; vista di sbieco (W3) la C della metà lontana è larga ~0,3 m e lascia vedere la cavità scura | [F] W3 |
| Marmo | **bianco di Carrara** [V]; fondo bianco-grigio freddo con **venature grigie sottili** diagonali e qualche macchia; finitura **levigata opaca/satinata** (riflessi morbidi, non a specchio) | [V] materiale; [F] finitura |
| Giunti | **nessun giunto evidente** nelle foto ravvicinate (W3, W8): superfici continue. La nota precedente sui "conci orizzontali" non è confermata | [F] |
| Usura e macchie | **alone grigio-verde di ~0,1-0,2 m sopra il pelo dell'acqua**, colature grigie dalle punte, interno della cavità più grigio e meno pulito, verde d'alga alla base d'estate (W8) | [F] |
| Basamento | **disco di marmo Ø ~3,0 m** (1,25-1,3 × la larghezza della scultura), bordo arrotondato, **a filo dell'acqua** (Z ≈ 0,72) coperto da un velo d'acqua che trabocca; sotto le vele c'è una zona scura e bagnata | [F] W3, W10 |

### 5.7 Getti, luci, dettagli
| Voce | Valore | Fonte |
|---|---|---|
| Getto attuale | **un gorgogliatore** al centro della base, **dentro l'apertura a Λ** fra le vele: ugello scuro Ø ~0,15 m, schiuma alta **~0,3-0,5 m** che ricade sul basamento; più il **velo d'acqua** che trabocca dal disco | [F] W8, W10, W3 |
| Getto storico | nella foto d'epoca (W7, colori anni 2000) un **getto dalla punta** alto **~1 m** (spruzzo a pennacchio): "convergono verso l'alto, dove c'è il getto" (Wikipedia). **In nessuna foto recente il getto in cima è acceso** → oggi spento | [F] W7; [V] it.wikipedia; stato [S] |
| Luce nella scultura | faro subacqueo **caldo (~3000 K)** sotto il gorgogliatore che illumina il **cuore** dall'interno (W10, la foto notturna) | [F] W10 |
| Luce del basamento | anello luminoso lungo il bordo del disco (strip o faretti subacquei, luce bianca fredda): l'acqua attorno diventa ciano | [F] W10 |
| Fari a pavimento | sulla piattaforma (§5.3), illuminano il muro della vasca | [F] W6 |
| Targa / scritte | **nessuna targa leggibile** nelle 10 foto; l'unico candidato è il pannello scuro nel muro (§5.4). Nel gioco: niente scritta oppure una targhetta inventata "Fontana del Dialogo" | [F] |

### 5.8 Schizzo quotato per Blender (terna locale, origine al centro della fontana, Z = 0 pavimento della piazza, metri)

**Pianta** (non in scala; raggi dal centro):
```
                         +Y (az 311°, verso Via Fiume/palazzo G)
                                   ^
             cordolo scuro R 6,15-6,425 (gradino h 0,16)
          .-----------------------------------------------.
        /   cubetti di marmo ad archi (piattaforma)  [faro] \      faretti Ø0,25 a R 5,25 (4, ogni 90°) [S n.]
       |    .-------------------------------------------.    |
       |   /  muro a lastre R 4,83 | toro bordo R 4,90   \   |
       |  |   piano di seduta R 4,25-4,85 (largo 0,60)    |  |
       |  |    .-----------------------------------.      |  |
       |  |   /  faccia interna R 4,05-4,25         \     |  |
       |  |  |   anello beige R 3,95-4,05            |    |  |
  -X   |  |  |   ACQUA R 3,95 (Ø 7,9), Z 0,70        |    |  |   +X (az 41°, NE)
  (SO) |  |  |        .-----------.                  |    |  |
 [pann.|  |  |       /  disco R 1,5 \                 |    |  |
  scuro|  |  |      | vela  |  | vela|  <-- fessura    |    |  |
 ~(-4,8;0)| |      | -X    |  | +X  |      lungo Y      |    |  |
       |  |  |      |  ±1,1 | ±1,1|  impronta 2,2×2,45 |    |  |
       |  |  |       \ ±1,23 in Y/                  |    |  |
       |  |   \        '-----------'                /     |  |
       |   \   '-----------------------------------'     /   |
        \   '-------------------------------------------'   /
[griglia 0,8×0,2 ~(-6,7;0)]  chiusini 0,6×0,6 lato SE (R 5,4-6,0)
          '-----------------------------------------------'
                                   v -Y (verso Via del Prione e lo spawn)
```

**Sezione verticale radiale** (dal centro verso l'esterno; quote Z):
```
Z 3,22  .                          punta (apertura a V 0,8 m fra le due punte, Z ~3,0)
        |\
Z 2,80  | ) lobi del cuore
        |  \       guscio sp. 0,30
Z 1,57  |   )  max larghezza (½ = 1,1 in X / 1,23 in Y)
Z 1,37  X  perno della X (le metà ruotate ±12,5° attorno a Y)
Z 0,94  |   |                                              ____ piano di seduta (0,60) ____
Z 0,74  |   |                                  anello beige/  faccia interna 0,18        (toro r 0,15, aggetto 0,07)
Z 0,72  ==disco R 1,5==                                  |                                 |
Z 0,70  ~~~~~~~~~~~~~~~~~~~~~ ACQUA ~~~~~~~~~~~~~~~~~~~~~|                                 | Z 0,64 fondo del toro
Z 0,35  _____________________ fondo vasca [S] ___________|   muro a lastre 0,25 × 0,48     |
Z 0,16                                                   |_________________________________|__ cubetti piattaforma __[cordolo]
Z 0,00                                                                                                          |__ piazza
R:      0    1,1/1,23    1,5                           3,95 4,05 4,25                  4,83 4,90              6,15  6,425
```

**Ricetta per la scultura (proposta di modellazione):**
1. Ovoide di rotazione attorno a Z: altezza 2,50, Ø massimo 2,45 a 0,85 dal fondo, punta ogivale, fondo arrotondato
   (poi scala X 0,90 per avere 2,20 in X). Solidify verso l'interno 0,30 m (cavo).
2. Taglio col piano X = 0 → due metà. Ogni metà ruotata attorno all'asse Y passante per Z = 0,65 (sopra il basamento) di **±12,5°**
   (la metà +X con la punta verso +X). Unione booleana nella zona in cui si compenetrano (sotto il perno).
3. Faccette piane di troncatura alla base di ogni metà (piani inclinati ~45° verso l'interno) che formano l'apertura a Λ 0,7 × 0,6 m;
   appoggio piano sul disco.
4. Ritaglio a **mezzo cuore** sul bordo interno di ciascuna metà in modo che, guardando lungo Y, la cavità disegni il cuore 0,75 × 1,2 m
   (lobi a 2,05, punta a 0,9 dal basamento) con il foro a serratura sotto la punta. Controllare la silhouette su W10 (notte, in asse) e W9 (a uovo).
5. Collisione: un convesso per metà + un cilindro per il bordo e un anello di box per il muro (§4 CLAUDE.md).

**Texture e materiali consigliati:** marmo della scultura e del bordo da W2 (vela di destra, zona centrale, senza persone), W9 (muro a lastre)
e W6 (toro del bordo) — marca [WEB] in `docs/CREDITS.md` — oppure Poly Haven CC0 (marmo bianco venato). Cordolo scuro e cubetti della
piattaforma da W6 (parte bassa). Acqua: Acqua V2 non entra in una vasca a quota 0,70 su area così piccola → probabile **mesh piatta con
materiale traslucido** turchese (decisione di blender-artist/uefn-builder).

---

## 6. Pavimentazione

| Zona | Materiale e disegno | Fonte |
|---|---|---|
| Disco attorno alla fontana | **cubetti** (porfido o pietra, grigio con toni caldi) posati **a coda di pavone/ad archi**, fino a un raggio di **~10-12 m** dal centro (l'anello OSM a raggio 10 m è `surface=sett`) | [V] OSM `sett`; [F] foto 1, 2, 6, 7; raggio [S] |
| Resto della piazza, Via Fiume, Via del Prione | **lastre rettangolari di pietra grigia** (tipo luserna/beola), posate a correre, ~0,5-0,6 × 0,8-1,2 m [S]; nel passaggio fra cubetti e lastre il bordo del disco è un arco netto | [V] OSM `paving_stones`; [F] foto 3, 6, 9 |
| Imbocco di Via Torino e corsia per Viale Garibaldi | lastre grigie (foto 4-5) e asfalto (OSM `asphalt` per la corsia consegne) | [V]/[F] |
| Viale Garibaldi | asfalto per il ramo carrabile, **strisce pedonali bianche**, stalli moto; marciapiedi in lastre con **cordoli in pietra**; dissuasori e paletti | [F] foto 3 |
| Cordoli e gradini | nessun gradino nella piazza a parte la piattaforma della fontana; marciapiedi rialzati solo su Viale Garibaldi e Via Spallanzani | [F]; [S] |
| Segni | qualche tombino e griglia; nessun disegno a terra | [F] |

---

## 7. Arredi ed elementi minori

### Mappati in OSM [V] (posizione)
| Elemento | (X; Y) locali | Note |
|---|---|---|
| Panchina in legno | (10,7; −14,4) | lungo il fronte NE, davanti a B |
| Cestini | (12,0; −10,6), (−11,0; 4,2), (−6,6; 23,1) | |
| Rastrelliera bici | (17,0; −4,0) | angolo Via Spallanzani |
| Cassetta postale | (−15,4; −2,3) | sbocco di Viale Garibaldi |
| Distributori automatici | (−14,8; 14,0) farmacia; (24,6; 7,6) Via Spallanzani | |
| Bancomat | (0,7; 31,5) | palazzo G |
| Raccolta rifiuti | (31,3; −7,9) | su Via Spallanzani, fuori zona |
| Alberi | due `tree_row` lungo Viale Garibaldi, da ~25 m dal centro verso SO | la chioma entra nella vista dalla piazza |

### Visti nelle foto [F] (posizioni [S])
- **Dehors**: tavolini, sedie, **ombrelloni bianchi quadrati ~3 × 3 m**, **fioriere in cotto** con bossi e piante, **tende da sole bianche** a braccio (~3-4 m) su tutti i fronti commerciali (E, A, B, C).
- **Lampioni: assenti [utente, 2026-11-25]** ("in piazza non ci sono lampioni": non si modellano). Restano le **lanterne a braccio** in ferro sulle facciate (E, H). Nessun lampione mappato in OSM nella piazza.
- **Fronte A, civici 23/24** (`oggetti.png`, cattura SV, aggiunta 2026-11-25) [F]: piano terra in **bugnato liscio crema** su zoccolo grigio; portone ad arco con lunetta a raggiera e serranda (23), portoncino ad arco con cancello dorato (24); targa stradale in marmo "PIAZZA GARIBALDI" sul pilastro, targa "QUARTIERE DEL PRIONE" e lapide a destra del 24; palo di **segnaletica turistica pedonale** (pannelli azzurro/grigio con frecce: Stazione, Centro, Musei…) con cartello tondo blu; **cestino cilindrico nero** con anello e base; bicicletta appoggiata al palo; **panchina in legno con fianchi in ghisa** (la panchina OSM (10,7; −14,4)); chiusini quadrati nelle lastre; a terra, in basso a destra, un **disco chiaro con rombo scuro**: non è la piattaforma della fontana (dista ~10 m dal fronte A), è un intarsio a sé [S Ø ~2,6 m, posizione S].
- **Luminarie a festone** attraverso Via del Prione (foto 9): fili con piccole lampadine e una scritta luminosa.
- **Totem pubblicitario** (~1 × 2,2 m) davanti al palazzo H, vicino alla fontana (foto 1, 5); **paline e cartelli** stradali allo sbocco di Viale Garibaldi.
- **Monopattini in sharing** in fila (Viale Garibaldi), **moto e scooter** parcheggiati, **biciclette**.
- **Furgoni** e auto di servizio in transito (Via Torino → Viale).
- Nessuna panchina attorno alla fontana: si siede sul bordo della vasca.

### Mercato / bancarelle
- OSM: **nessun `amenity=marketplace`** mappato nella piazza [V].
- Il riferimento Google Earth mostra **~25-30 gazebo bianchi** a falde (~3 × 3 m e ~3 × 5 m) a O e NO della fontana, verso Via Torino,
  Viale Garibaldi e Via Fiume, più un furgone blu: è un giorno di mercato [S]. Le catture Street View (giugno 2025) non hanno bancarelle.
- Giorno e frequenza del mercato **non verificati**. Proposta: gazebo come **variante facoltativa** (kit di 2 gazebo + banco + cassette),
  da usare anche come chiusura morbida dello sbocco di Viale Garibaldi (§11).

---

## 8. Analisi delle foto

Coordinate della camera e direzione sono stime [S] ricavate dalle facciate riconosciute. Indirizzo = etichetta della cattura (non affidabile).

| Foto | Camera ~(X; Y), sguardo | Che cosa mostra | Utile per |
|---|---|---|---|
| `piazza_garibaldi1.png` | lato SO della fontana, ~(−13; 0), verso NE | a sinistra il palazzo **G** (bugnato con archi), al centro dietro la fontana il palazzo **H** ocra con persiane verdi e tende, a destra il palazzo **A** bianco con persiane arancio e tenda rossa; fontana in primo piano con gente seduta; furgone bianco | profilo della fontana "a uovo", bordo-sedile, piattaforma, facciate A/G/H |
| `piazza_garibaldi2.png` | stesso punto, verso E | fontana a sinistra; **A** bianco al centro, **B** Liberty con tende verdi, **C** rosa, dehors con ombrelloni e fioriere, palo dell'illuminazione; insegna verticale del bar a destra (E) | facciate A, B, C; dehors; pavimento a cubetti ad archi |
| `piazza_garibaldi_3.png` | sbocco di Viale Garibaldi, ~(−12; −5), verso SO | Viale Garibaldi: alberi, moto, monopattini, strisce pedonali, palina con cartelli; a destra la **farmacia F** ("FARMACIA" in lettere verdi, croce verde), a sinistra ristorante sotto tenda | chiusura di Viale Garibaldi, strisce del ritorno (§11), lastre e cordoli |
| `piazza_garibaldi_4.png` | lato O, ~(−8; 10), verso Via Torino | **F** d'angolo con "FARMACIA · OMEOPATIA", **Via Torino** che si allontana, a destra **G** con il basamento ad archi; auto in uscita | facciate F e G, imbocco Via Torino |
| `piazza_garibaldi_5.png` | stesso punto, verso N | **F** a sinistra, **G** d'angolo (6 piani), **H** ocra a destra con tende e negozi, fontana a destra | conteggio dei piani di G e H; totem |
| `piazza_garibaldi_6.png` | fra Via Fiume e Via Spallanzani, ~(18; 9), verso S-SO | a sinistra **A** con archi al piano terra; al centro la fontana "a vele" davanti al fronte **E** ocra (5 piani) con dehors; a destra alberi e auto di Viale Garibaldi | fronte E completo, disco di cubetti e lastre attorno |
| `piazza_garibaldi_7.png` | Via Spallanzani, ~(18; 0), verso SO | fronte **E** a sinistra con dehors e lunette, fontana al centro (vista "a uovo"), Viale Garibaldi con alberi e collina sullo sfondo, **F** (FARMACIA, SANITARIA) e **G** a destra | sfondo collinare di Viale Garibaldi, facciata F |
| `piazza_garibaldi_8.png` | lato SE della fontana, ~(5; −14), verso NO | fontana in primo piano: piattaforma a gradino, vasca, scultura a **due vele** con l'interno cavo; dietro F (farmacia) e G (archi); dehors di E a sinistra | **riferimento migliore per la scultura** e per G |
| `piazza_garibaldi_verso_via_prione.png` | metà SE della piazza, ~(5; −25), verso il Prione | a sinistra il fronte NE (tenda rossa "Mozzachiodi orafi", insegna "MAE", stucchi Liberty), a destra il fronte **E** ocra con persiane verdi, insegna "Gelateria artigianale", lanterne a muro; **Via del Prione** stretta con luminarie e una torre residenziale in fondo | fondale prospettico del Prione, dehors, insegne da parodiare |
| `vista_alto_piazza_garibaldi.png` | Google Earth 3D, dall'alto verso ~N | pianta d'insieme, tetti a falde rossi, cortili, gazebo del mercato, etichette delle attività | **solo riferimento visivo** (vietato derivarne geometria o texture) |

### Foto web della Fontana del Dialogo (aggiunte il 2026-11-25, sigle W1-W10)
Posizione della camera stimata dalle facciate riconoscibili [S]. Uso: riferimento **e** texture per dichiarazione dell'utente (§5.1),
marca **[WEB]** in `docs/CREDITS.md`. Controllo filigrane: immagine intera a contrasto forzato + metadati del file.

| Sigla e file | Camera ~(X; Y), sguardo | Che cosa mostra | Utile per | Filigrane / provenienza |
|---|---|---|---|---|
| **W1** `832920747.jpg` (480×360) | dall'alto, finestra al 3°-4° piano del fronte E/F, ~(−15; −10), verso NE | piazza intera dall'alto: fontana, disco di cubetti, palazzo A con tenda rossa, dehors di B-C, colline | proporzioni d'insieme (rapporto piattaforma/bordo 0,78), disegno del disco di cubetti | nessuna filigrana visibile; **metadati: "Image published on idealista.it. All rights reserved … No AI training"** (foto di un annuncio immobiliare) |
| **W2** `fontana-del-dialogo-piazza (1).jpg` (1080×1100) | sul bordo lato O-SO, ~(−6; 2), verso E | vela in primo piano di sbieco, sera; dietro A, B, C | vista obliqua delle vele, cavità, basamento con velo d'acqua, faccette della base | nessuna; probabile ricondivisione social (1080 px) |
| **W3** `fontana-del-dialogo-piazza-garibaldi-la-spezia-italia-475883570.webp` (800×533) | da NE, ~(14; 3), verso SO | fontana davanti al fronte E ocra, pioggia, operatore ecologico | fronte E, piattaforma e cordolo, vela obliqua | **filigrana Dreamstime visibile** (scritta "dreamstime" con spirale) in diagonale al centro, **sulla facciata di E a metà altezza (y ~150-260) fino alla punta della scultura**; nome file con ID numerico tipico dello stock; colori HDR molto spinti. Convertita in PNG solo nello scratchpad per leggerla |
| **W4** `fontana-del-dialogo-piazza.jpg` (1080×810) | lato O-SO, ~(−14; 5), verso E-NE | fontana intera al tramonto: piattaforma, cordolo scuro, muro a lastre, **pannello scuro**, griglia al piede del gradino; dietro A, B, C | Ø relativi, gradino, pannello, griglia | nessuna; ricondivisione social |
| **W5** `generico-agosto-2025-471681.jpg` (1024×768) | lato S, ~(0; −14), verso N-NO | fontana intera in luce estiva, persone sedute sul bordo; dietro G (archi) e H | rapporti Ø, altezza scultura, colore dell'acqua, muro con colature | nessuna; EXIF **iPhone 11**, nome file da testata giornalistica online |
| **W6** `piazza-garibaldi-4713.jpg` (800×600) | lato SE vicino al bordo, ~(1; −9), verso NO (in asse) | vista **a cuore**, grandangolo: toro del bordo, faccia interna, anello beige, **faretti a pavimento**, chiusini, cubetti di marmo; dietro F e G | profilo del bordo, dettagli della piattaforma, orientamento | nessuna |
| **W7** `la-spezia-fontana-del-dialogo.jpg` (800×400) | da NO, ~(−2; 12), verso SE (in asse) | foto d'epoca (anni 2000) con il **getto dalla punta** acceso; dietro il Prione | getto storico, cuore | nessuna; colori ritoccati (foto promozionale) |
| **W8** `funtain.jpg` (516×387) | ravvicinata da NO, ~(0; 6), verso SE | base della scultura: **apertura a Λ, ugello del gorgogliatore**, cuore; acqua verde | gorgogliatore, perno della X, faccette | nessuna; bassa risoluzione |
| **W9** `piazza-garibaldi-la-spezia.jpg` (1134×850) | lato SO, ~(−8; −2), verso NE | vista **a uovo**; donne in piedi e sedute sul bordo; muro a lastre, conci del bordo, pannello scuro | **altezza del bordo**, larghezza della scultura, lastre | nessuna |
| **W10** `the-modern-abstract-fountain.jpg` (1200×1200) | da NO, ~(−1; 7), verso SE (in asse) | **notte**: cuore illuminato, faro sotto il gorgogliatore, anello di luce del basamento; dietro A ("Mozzachiodi"), E (gelateria), torre del Prione | luci, cuore, V in cima, X | nessuna visibile; titolo del file da galleria/stock |

Per le texture: evitare in W3 la fascia centrale con la filigrana; in tutte, ritagliare lontano da persone (W2, W4, W5, W9 hanno gente
sul bordo) e da insegne/tende con nomi reali (W10 "Mozzachiodi", W3 insegne del fronte E).

**Texture [SV] utilizzabili** (con la deroga, ripulite da interfaccia, persone, targhe, insegne reali): basamento a bugnato con archi di G
(foto 5, 8), facciata ocra di E (foto 6), facciata bianca di A e Liberty di B (foto 2), facciata di F (foto 4), lastre e cubetti (foto 3, 6).
Le facciate sono quasi sempre parzialmente coperte da persone e dehors al piano terra: per il piano terra serviranno tinte e pezzi modellati.

---

## 9. Attività commerciali e nomi-parodia

Regole: nomi reali delle vie e della fontana sì; attività commerciali → parodia (stile "I Piccioni"); **niente alcol né tabacco/sigarette
elettroniche** nelle insegne (moderazione Epic 1.15.4, `docs/qa/moderazione_2026-11-24.md`): niente parola "BAR" (→ "CAFFÈ", come per il chiosco
v4), niente bottiglie, niente "T" dei tabacchi, niente "riserva" (allusione al vino).

| Attività reale (fonte) | Dove | Proposta di parodia |
|---|---|---|
| Bar Remo (OSM; insegna verticale [F]) | E, angolo Viale | **Caffè Romolo** (il gemello) |
| Gelateria Artigianale (OSM, insegna [F]) | E | **Gelateria Sgocciolona** |
| Gusto Gelateria (OSM) | C | **Gelateria Gusto Matto** |
| La Réserve, caffè (OSM) | C | **Caffè Posto Riservato** |
| Mozzachiodi orafi (OSM, tenda rossa [F]) | A | **Mozzabulloni Orafi** |
| MAE Paninoteca (insegna "MAE" [F], etichetta GE) | A | **MAH! Paninoteca** |
| C'era una volta (etichetta GE) | A | **C'era una Svolta** |
| D'Junior Fast Fried (etichetta GE) | Via Spallanzani | **D'Senior Slow Fried** |
| Farmacia Baracchini, "Farmacia · Omeopatia", "Sanitaria" (OSM, [F]) | F | **Farmacia Baracchetti** (croce verde generica e "SANITARIA" vanno bene: sono servizi) |
| Crédit Agricole (OSM, icona € [F]) | G | **Banca del Salvadanaio** (nessun logo) |
| Ruggia, scarpe (OSM) | E | **Ruggine Calzature** |
| Chicken Chicken Punjabi Dhaba (OSM) | E | **Piccione Piccione Dhaba** |
| L'orologiaio (OSM) | E, verso Prione | **L'Orologiaio in Ritardo** |
| Pizzicheria Salumeria Merani (OSM) | Viale Garibaldi | **Salumeria Merende** |
| Futura Immobiliare (OSM) | Viale Garibaldi | **Passata Immobiliare** |
| Immobiliare Giannecchini (OSM) | Via Fiume | **Immobiliare Gianmattoni** |
| Baggy Lockers / L.G.4 (OSM) | H, Via Spallanzani | **Deposito Valigie Pesanti** |
| Mr.Lisa · L4G (sigarette elettroniche, OSM) | H, Via Spallanzani | **non riprodurre**: al suo posto **Mr. Lisca, articoli da pesca** |
| Tabaccheria (OSM, Via Spallanzani; etichetta GE) | fuori zona | **non riprodurre** (→ **Edicola Il Pettegolo**, se serve) |
| Ubik, libreria; B315 Caffetteria Italia; Canese Dante ferramenta (OSM) | Via del Prione | **Libreria Ubì** · **Caffetteria B316** · **Ferramenta Inferno di Dante** (per il fondale del Prione) |
| Bar gelateria Borrini; Ristorante La mia nonna (etichette GE) | fuori dalla piazza | **Gelateria Borraccini** (senza "bar") · **Ristorante La Mia Bisnonna** |
| Masaniello, Pulcinella, Pesto Fiore (OSM) | Via Fiume, fuori zona | **Masanello** · **Pulcinello** · **Pesto Sfiorito** (solo se si vede il fondale) |
| Monopattini in sharing, auto, furgoni | Viale | colori generici, nessun logo né targa |

---

## 10. Riepilogo misure principali

| Misura | Valore | |
|---|---|---|
| Fontana: Ø piattaforma | 12,85 m | [V] OSM (interpretazione [S]) |
| Fontana: Ø bordo-sedile / Ø acqua / altezza bordo-sedile | 9,8 m / 7,9 m / 0,78 m (Z 0,94) | [F] §5.4 |
| Fontana: gradino della piattaforma / livello dell'acqua | 0,16 m / Z 0,70 | [F] §5.3-5.4 |
| Scultura: altezza / larghezza | 2,50 m sul basamento (cima Z 3,22) / 2,20 (X) × 2,45 (Y) m, guscio 0,30 m, fessura lungo Y | [F] §5.6 |
| Disco di cubetti | raggio ~10-12 m | [V] OSM `sett` r 10 m + [S] |
| Spazio aperto | ~88 × 22-37 m, 2150 m² pedonali | [V] |
| Palazzi | 5-6 piani, 19-23 m al cornicione | [V] G=6, H=5; resto [F]/[S] |
| Sbocchi | Fiume 12,1 · Torino 10,8 · Viale Garibaldi 29,2 · Prione 9,2 · D'Isengard 7,2 · Spallanzani 17,5 m | [V] OSM |

---

## 11. Proposta di perimetro giocabile

### Che cosa entra
- **La piazza intera** + **i primi metri di ogni via**, chiusi da un **fondale prospettico** (pannello dipinto o facciate a bassa profondità
  che "continuano" la via) con una **barriera invisibile** 0,5-1 m davanti. Le facciate dei due lati di ogni via proseguono fino al fondale.
- Ingombro indicativo dell'area giocabile: X −45…+42, Y −75…+46 (≈ 90 × 120 m); con le facciate e i tetti ≈ 150 × 150 m.
- Costruzione (build) **disattivata** nella zona o barriera "soffitto" sopra i cornicioni (~25 m): i tetti non devono essere raggiungibili.

| Via | Profondità giocabile | Fondale a (X; Y) | Chiusura proposta |
|---|---|---|---|
| Via del Prione | 15-20 m | (−11,8; −72,9) | **fondale prospettico curato** (è la via più riconoscibile): lastre, dehors, luminarie a festone che proseguono nel dipinto, torre sullo sfondo. Facciate laterali modellate fino al fondale |
| Via Fiume | 12-15 m | (26,3; 39,8) | fondale prospettico della via pedonale con dehors e ombrelloni |
| Via Torino | 12-15 m | (−9,9; 44,6) | fondale + **transenna "strada chiusa"** e un'auto parcheggiata davanti (la via è carrabile: un'auto ferma spiega la chiusura) |
| Viale Garibaldi | 20-25 m | (−44,0; −1,4) | fondale largo (~30 m) con gli **alberi del viale** in 3D davanti, moto e monopattini; facoltativo: fila di gazebo del mercato come chiusura morbida |
| Via D'Isengard | 6-8 m | (11,0; −48,9) | fondale corto o transenne da cantiere "lavori in corso" (via stretta, poco vista) |
| Via Spallanzani | 12-15 m | (39,9; 3,1) | fondale con auto in sosta su entrambi i lati e alberi |

### Arrivo (spawn del teletrasporto d'andata)
- **Punto d'arrivo:** metà SE della piazza, **(−2,0; −31,0)**, a ~31 m dalla fontana, guardando verso la fontana (θ ≈ 86° locali,
  cioè quasi +Y; conversione dello yaw in UEFN secondo `docs/scala.md`). È la vista della foto 8: fontana "a vele" al centro, palazzo G con
  gli archi e la farmacia dietro, Via Fiume a destra. Riproduce l'arrivo reale dal mare (si sale dal Prione).
- Libero: ~10 m dal fronte NE, ~13 m dal fronte SO. Attenzione ai dehors (tenerli lungo le facciate, a meno di 5 m da esse).

### Ritorno (teletrasporto verso la passeggiata)
- **Proposta A (consigliata, simmetrica all'andata):** le **strisce pedonali reali di Viale Garibaldi** (foto 3), sul ramo carrabile allo
  sbocco, ~(−21,7; 3,5) [S posizione], diventano **"strisce magiche"** con scritta a terra **"TORNA ALLA PASSEGGIATA MORIN"**. A ~20 m dalla
  fontana, ben visibili dall'arrivo.
- **Proposta B:** strisce magiche nel tratto chiuso di Via del Prione (verso il mare), ~(−9; −65).
- Il ritorno porta allo spawn della passeggiata (X 17 m) o davanti alle strisce d'andata (vedi §12), guardando verso il mare.

---

## 12. Strisce di partenza sulla passeggiata (andata)

Fonte: `blender/scripts/morin_incrocio.py` (`X_ZEBRA_V`, `build_incrocio`, `build_asfalto_incrocio`), `PLAN.md` (Fase 3, "Via il marciapiede
all'incrocio"), `docs/decisioni.md` 2026-11-20, `docs/uefn_arte.md` §20, §26, §48. Coordinate di **progetto** (Blender m; UE: X·100, −Y·100).

**Spawn attuale:** 3 pedane a UE (1700, −9400 / −9700 / −10000, 15) = progetto **X 17,0; Y 94-100**, Z 0,15 (`docs/uefn_arte.md` §48.E).
I vecchi `Test_Teletrasporto_*` sono stati **cancellati** il 2026-11-21 (`docs/decisioni.md`): oggi non ci sono teletrasporti in scena.

### Candidate
| Strisce | Coordinate (progetto) | Dimensioni | Asset / attore | Verso la città? | Distanza dallo spawn |
|---|---|---|---|---|---|
| **1. Attraversamento di Viale Italia** (OSM way 1486816240 `footway=crossing`, X ~15,2 da Y 120,9 a 138,0) | barre **X 14,0-16,5**; carreggiata A **Y 121,25-130,75** (10 barre: Y 121,25 + k, k = 0…9), varco a raso nello spartitraffico **Y 131-132**, carreggiata B **Y 132,15-137,65** (6 barre: Y 132,15 + k, k = 0…5); quota asfalto +0,02 + segnaletica +0,005 = **Z ≈ 0,025** | barre **2,5 m (lungo X) × 0,5 m (lungo Y)**, passo 1,0 m; attraversamento lungo **16,4 m** | mesh `SM_Viale_Italia_Incrocio_v3` (+LOD1/LOD2), materiale `M_Viale_Segnaletica`, istanza `Viale_Strada_SO_00` dell'HISM **`Arte_Viale_Incrocio`** a UE (300, −12085, 0) (modulo X 3-22, Y 120,85-145) | **sì** (attraversa Viale Italia verso la città) | ~25-30 m (centro (15,25; 129,5)) |
| 2. Imbocco della strada del molo (OSM node 3822323975 `crossing=zebra`, (9,1; 121,0)) | 3 barre **X 6,70-7,20 / 7,70-8,20 / 8,70-9,20**, **Y 117,9-120,4**, Z 0,014; linea d'arresto X 6,6-9,45, Y 117,2-117,5 | barre 0,5 × 2,5 m | mesh `SM_Viale_Incrocio_Asfalto` (attore **`Arte_Incrocio_Asfalto`** a (0,0,0)) | **no**: attraversa la strada del molo lungo X, parallela al viale | ~23 m |

Le altre strisce su Viale Italia (X 300,7 zebra, 506,4 e 520 semaforiche, `ref/blocco2.md`) sono a ~285-500 m dallo spawn. La foto nuova
`ref/foto/vista/attraversamento_pedonale_vle_italia_vicino_giardini_5.png` (portali con cartelli di attraversamento, isola salvagente
in cubetti rossi) mostra una di queste, probabilmente X 300,7 [S]: non è vicina allo spawn.

**Consigliate: le strisce 1** (sono le uniche che vanno "verso la città", in linea con l'uscita dalla piazzetta dello spawn).
Semafori vicini: `Semaforo_02` (13,2; 120,45) su base tonda Ø 0,7 m, `Semaforo_00` (13,55; 131,5), `Semaforo_03` (16,95; 131,5),
`Semaforo_01` (17,0; 139,1). Linee d'arresto: A X 12,4-12,9 / Y 121,3-130,75; B X 17,6-18,1 / Y 132,25-138,3.

### Vincoli trovati (importanti per uefn-builder)
1. **Le strisce 1 sono oltre le barriere invisibili lato città.** `Barriera_LatoCitta_SO` copre X −35,1…16,1 / **Y 118,02-120,58**;
   `Barriera_LatoCitta_RaccordoSO` X 14,45-17,01 / Y 118,65-123,77; `Barriera_LatoCitta_Parcheggio` X 15,36-107,5 / Y 121,85-124,41
   (`docs/uefn_arte.md` §20). Oggi il giocatore arriva al massimo a **Y ≈ 118,0** (asfalto dell'incrocio, UCX X 9,55-20 / Y 113,75-120,85):
   la prima barra (Y 121,25) è ~3,2 m oltre.
2. **Il modulo del viale non ha collisione** (`SM_Viale_Italia_Incrocio_v3`: niente UCX, è fondale).
3. **Traffico animato:** auto della sequenza `LS_Viale_Traffico` sugli assi Y 125,15 / 128,9 (carreggiata A) e 133,35 / 136,45 (B):
   la prima corsia occupa ~Y 124,2-126,1.

Quindi due modi (decide uefn-builder con l'utente):
- **(a) Senza toccare le barriere:** volume di attivazione e teletrasporto sull'asfalto raggiungibile **X 13,5-17,0, Y 114,5-118,0**;
  le barre oltre la barriera si accendono in sequenza "verso la città" come effetto. Scritta a terra sull'asfalto dell'incrocio,
  **X ~10,5-20, Y ~114,5-117,8**, leggibile per chi guarda verso +Y, su due righe "VAI VERSO" / "PIAZZA GARIBALDI"
  (lettere ~0,6-0,8 m; evitare la base del `Semaforo_02` a (13,2; 120,45), che comunque è oltre la barriera).
- **(b) Si cammina sulle strisce:** varco largo 2,5 m (X 14,0-16,5) nelle barriere SO e Raccordo fino a **Y ~123,0**, box di collisione
  sotto le prime 2 barre, barriere laterali del varco, teletrasporto sulle barre Y 121,25-122,75. Così il giocatore non entra mai nella
  corsia delle auto (Y ≥ 124,2). Scritta a terra come in (a).

---

## 13. Collocazione nell'isola (vincoli, per uefn-builder)
- La posizione reale (X 137, Y 1017 di progetto) **non** si usa (decisione dell'utente). Zona a 1-2 km dalla passeggiata, completamente
  racchiusa: dalla piazza non si deve vedere nulla dell'isola, e dalla passeggiata nulla della piazza.
- Il fondale lontano occupa anelli fino a 10-15 km (`docs/uefn_fondale.md`): scegliere un punto **fuori dalle mesh delle colline e della
  cortina edilizia** e fuori dalla linea di vista dello spawn (`ref/dem/copertura_per_azimut_spawn.csv`), oppure molto sotto/sopra la quota 0
  con un proprio cielo visibile solo dall'alto (le facciate chiudono tutto attorno).
- Con gli assi allineati al progetto (§1) basta una traslazione; il sole dà le ombre con l'orientamento reale
  (il fronte E, a SO della piazza, è in ombra nel tardo pomeriggio come nelle foto 6, 7, 9).

---

## 14. Dati mancanti (da chiedere all'utente)
1. ~~Foto ravvicinate della fontana~~ → **arrivate il 2026-11-25** (W1-W10, §5 e §8). Restano [S]: numero dei faretti a pavimento,
   profondità della vasca, posizione esatta del pannello scuro, se il getto in cima è ancora attivo. Richiesta originale: vista frontale e di fianco della scultura con una persona accanto (altezza e larghezza),
   dettaglio del bordo-sedile (altezza, profilo arrotondato, larghezza), gradino della piattaforma, getto d'acqua (da dove esce, quanto è alto),
   luci notturne (dove sono i fari).
2. **Fronte D** (testata fra Via D'Isengard e Via del Prione) e **fronte C**: nessuna foto frontale.
3. **Fronte E verso il Prione** e **imbocco di Via del Prione** dal lato opposto (facciate laterali del Prione per il fondale).
4. **Via D'Isengard e Via Spallanzani** guardando fuori dalla piazza (per i fondali).
5. **Pavimentazione**: foto dall'alto (in piedi, verso il basso) del disco di cubetti e delle lastre, con un oggetto di misura (piede, scarpa):
   disegno, colore, dimensioni delle lastre; dove finisce il disco di cubetti.
6. **Mercato**: in che giorni c'è e se l'utente lo vuole nel gioco (gazebo come variante facoltativa).
7. ~~**Lampioni** della piazza~~ → **assenti** (utente, 2026-11-25).
8. Conferma dei colori di **A** (bianco o pesca chiaro come dice OSM?) e del numero di piani di **C** e **F**.
9. Preferenza per il ritorno: strisce di Viale Garibaldi (A) o Via del Prione (B); e se aprire le barriere sulle strisce d'andata (§12 b).

**Risposte dell'utente (2026-11-25):** andata **(b)** (varco e si cammina sulle strisce); ritorno dall'**imbocco di Via del Prione**
(proposta B); **niente mercato**; palazzo **A bianco**. Foto della fontana e dei lampioni in arrivo; gli altri fronti si stimano dalle foto esistenti.

---

## 15. File prodotti
| File | Contenuto |
|---|---|
| `ref/piazza_garibaldi.md` | questa scheda |
| `ref/osm/piazza_garibaldi.osm` | estratto OSM grezzo (API 0.6, 2026-11-25), © OpenStreetMap contributors, ODbL |
| `ref/piazza_garibaldi/piazza_garibaldi_osm_locale.geojson` | **terna locale di progetto** (origine fontana, X az 41,3°): area pedonale, fontana, impronte degli edifici entro 60 m dalla piazza, vie, punti (attività, arredi) |
| `ref/piazza_garibaldi/piazza_garibaldi_osm_EN.geojson` | stessi dati in Est/Nord (origine fontana), per controlli |
| `ref/piazza_garibaldi/edifici_impronte_locale.csv` | vertici delle impronte (X, Y locali ed E, N), tipo, piani OSM, distanza dalla piazza |
| `ref/piazza_garibaldi/vie_osm_locale.csv` | assi delle vie (punti locali), tipo, superficie |
| `ref/piazza_garibaldi/punti_osm_locale.csv` | attività e arredi OSM con coordinate locali |
