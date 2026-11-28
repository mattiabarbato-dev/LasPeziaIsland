# Crediti — Morin Rush

## Dati geografici
- Dati cartografici © OpenStreetMap contributors, disponibili con licenza ODbL
  (https://www.openstreetmap.org/copyright).
  Lato città davanti alle strisce d'andata (Pin, Parco Allende, Viale Diaz): estratto API OSM 0.6 del 26.11.2026 e cronologia del
  poligono 205843492 (impronta 2013, import Regione Liguria), in `ref/osm/viale_lato_citta_pin.osm`; scheda `ref/viale_lato_citta_pin.md`.
- **Regione Liguria, DB Geotopografico NC5, CC BY 4.0** ("Contiene dati Regione Liguria, DB Geotopografico National Core 1:5000,
  III edizione, licenza CC BY 4.0", https://creativecommons.org/licenses/by/4.0/): impronte e altezze in gronda degli edifici (punti quotati)
  di Piazza Verdi, WFS `geoservizi.regione.liguria.it/geoserver/M2052`, scaricato il 28.11.2026; dati in `ref/piazza_verdi/nc5/`.
- Piazza Verdi: estratto Overpass del 28.11.2026 (© OpenStreetMap contributors, ODbL) in `ref/osm/piazza_verdi.osm`; scheda `ref/piazza_verdi.md`.
- Modello del terreno (fondale delle colline, dati in `ref/dem/`): Copernicus DEM GLO-30, licenza
  "Copernicus WorldDEM-30" (https://documentation.dataspace.copernicus.eu/APIs/SentinelHub/Data/DEM/resources/license/License-COPDEM-30.pdf),
  accesso da https://registry.opendata.aws/copernicus-dem/ il 19.11.2026. Nota obbligatoria per i dati modificati (mesh del fondale):
  "produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under
  COPERNICUS by the European Union and ESA; all rights reserved."
  In caso di ridistribuzione dei dati: "The organisations in charge of the Copernicus programme by law or by delegation do not
  incur any liability for any use of the Copernicus WorldDEM-30". Il progetto non è approvato né sostenuto dal programma Copernicus.
- Copertura del suolo (colori del fondale): CORINE Land Cover 2018 (vettoriale), "Generated using European Union's Copernicus
  Land Monitoring Service information", https://doi.org/10.2909/71c95a07-e296-44fc-b22b-415f42acfdf0 (accesso 19.11.2026,
  servizio EEA image.discomap.eea.europa.eu). Dati modificati (rasterizzati e ricolorati).

## Asset di terze parti
| Asset | Fonte | Autore | Licenza | Usato in |
|---|---|---|---|---|
| Concrete Floor Worn 001 (texture) | https://polyhaven.com/a/concrete_floor_worn_001 | Poly Haven | CC0 | grana fine (high-pass) in `T_Banchina_Ciglio_D`, `T_Pav_Lastre_D`, `T_Pav_Cubetti_D`, `T_Pav_Fascia_D`; normal e ORM di `T_Banchina_Ciglio_N/ORM` |
| Large Sandstone Blocks (texture) | https://polyhaven.com/a/large_sandstone_blocks | Rob Tuytel / Poly Haven | CC0 | `T_Banchina_Paramento_D/N/ORM` (luminanza; colore campionato dalle foto, fascia bagnata e alghe aggiunte) |
| Rusty Painted Metal (texture) | https://polyhaven.com/a/rusty_painted_metal | Poly Haven | CC0 | `T_Banchina_Ghisa_D/N/ORM` (ricolorata come vernice nera consumata) |
| Palm Tree Bark (texture) | https://polyhaven.com/a/palm_tree_bark | Poly Haven | CC0 | grana fine (high-pass) in `T_Morin_PalmaA_Tronco_D/N` |
| Rusty Metal 02 (texture) | https://polyhaven.com/a/rusty_metal_02 | Poly Haven | CC0 | `T_Morin_Corten_D/N/ORM` 1024 (Blocco 2, scultura REDAMARE): maschera della ruggine ricolorata come corten, normal e AO ridotti a 1024 (2026-11-20) |

Poly Haven: CC0, citazione facoltativa ma gradita. Poly Pizza: verificare la licenza di ogni modello;
se CC-BY, l'autore va citato qui.

Scaricate ma non usate negli asset (in `blender/textures/src/`): palm_bark, seaworn_sandstone_brick,
granite_wall (Poly Haven, CC0).

## Texture derivate dalle foto dell'utente (v2, 2026-11-19)
Fonte: foto fornite dall'utente in `ref/foto/`, pubbliche, con autorizzazione del Comune della Spezia dichiarata
dall'utente (CLAUDE.md §5). Strumento: `blender/scripts/morin_texphoto.py` (raddrizzamento prospettico, de-lighting,
sintesi tileable). Nei ritagli non ci sono persone, targhe, loghi o scritte (la scritta "PASSEGGIATA MORIN" di
060033 è esclusa dal ritaglio).

| Texture | Foto sorgente | Cosa è preso dalla foto | Parte procedurale o CC0 |
|---|---|---|---|
| `T_Banchina_Ciglio_D` | `banchina/passegiata_1.png` (fascia del ciglio, raddrizzata) | superficie e colore della pietra, sintetizzati a pezze | grana fine Poly Haven (concrete_floor_worn_001) |
| `T_Banchina_Paramento_D` | `banchina/passegiata_1.png` (zone bagnate del ciglio) | tinta grigia campionata | luminanza Poly Haven large_sandstone_blocks; fascia bagnata/alghe procedurali |
| `T_Pav_Lastre_D/N/ORM` | `banchina/passegiata_2.png` (lastre in primo piano, raddrizzate); verificato su `pavimentazione/pav_1.png` | superficie delle lastre (pezze), colore | posa a correre procedurale (corsi da 0,4 m, lastre 0,6-0,8 m), giunti, normal/ORM derivati |
| `T_Pav_Cubetti_D/N/ORM` | `banchina/Immagine 2026-11-19 060033.png` (cubetti in basso, sotto la scritta); disegno verificato su `Immagine 2026-11-19 060216.png` | colore di ogni cubetto (campionato dai pixel della foto), colore dei giunti | disegno a coda di pavone procedurale (archi R 1,15 m, cubetti 10 cm), normal/ORM derivati |
| `T_Pav_Fascia_D/N/ORM` | `banchina/Immagine 2026-11-19 060216.png` (fascia chiara al sole) | superficie e colore della pietra chiara | giunto ogni 1 m, grana Poly Haven |
| `T_Morin_PalmaA_Tronco_D/N/ORM` (metà sinistra, fusto) | `palme/Immagine 2026-11-19 055957.png` (tronco in primo piano, striscia centrale) | corteccia e cicatrici del fusto, colore | resa tileable, grana Poly Haven palm_tree_bark, normal/AO derivati dall'albedo |
| `T_Morin_PalmaA_Tronco_D/N/ORM` (metà destra, ananas) | `palme/Immagine 2026-11-19 055957.png` (ananas sotto la chioma) | colori delle placche e dei solchi (campionati) | squame a rombi procedurali (più grandi del fusto) |
| `T_Pav_Terra_D/N/ORM` (2026-11-19, aiuole) | `banchina/Immagine 2026-11-19 060216.png` (terra dell'aiuola in basso a sinistra) | solo i colori della terra (campionati, de-lit a occhio) | tutto il resto procedurale (rumore periodico, sassolini, normal/AO derivati dall'altezza); nessun asset di terzi |
| `T_Morin_PalmaA_Fronde_D/N/ORM` | `palme/palma_1.png` e `palme/Immagine 2026-11-19 055957.png` (chiome) | verdi delle foglioline e bruni delle fronde secche (campionati) | fronde modellate in Blender e renderizzate dall'alto (atlas con alfa) |

`palme/palma_1.png`, `banchina/Immagine 2026-11-19 055927.png` e `passegiata_2.png` sono state usate anche come riferimento
visivo per forma della chioma, quota del ciglio e colori.

## Texture procedurali (2026-11-19, kit pavimentazione v2)
Generate con `blender/scripts/morin_pav_kit.py` (numpy), nessun asset di terzi e nessun pixel delle foto: le foto
`ref/foto/pavimentazione/tombini.png` e `ref/foto/arredi/gazzebo*.png` sono state usate solo come riferimento visivo.

| Texture | Contenuto |
|---|---|
| `T_Morin_Tombino_D/N/ORM` (1024) | chiusino in ghisa con telaio e bugne rettangolari alternate, usura e ruggine procedurali |
| `T_Morin_Gazebo_Fregio_D/N/ORM` (2048 × 512, alfa) | fregio della pensilina: traversi, tre anelli raggiati per lato, riccioli e gocce pendenti |

`M_Morin_Ghisa` (lampione, pensilina) riusa `T_Banchina_Ghisa_*` (Poly Haven Rusty Painted Metal, CC0) con una tinta.

## Fondale (2026-11-19, `blender/scripts/morin_fondale.py`)
- Mesh `SM_Fondale_Colline_*` e `SM_Fondale_Tenda`: produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence
  and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved (dati modificati: filtrati,
  triangolati, riproiettati).
- Texture `T_Fondale_Colline_*_D`: colori derivati da CORINE Land Cover 2018 ("Generated using European Union's Copernicus Land
  Monitoring Service information"), rumore, terrazze e case dipinte procedurali. Nessuna foto e nessun dato Google.
- Edifici `SM_Fondale_Citta_*`: footprint © OpenStreetMap contributors (ODbL), Overpass API 19.11.2026, entro 1,5 km dalla partenza;
  altezze da `building:levels`/`height` OSM o dal DSM Copernicus. `T_Fondale_Facciata_D` e `T_Fondale_Tenda_D`: procedurali.

## Foto web della Fontana del Dialogo [WEB] (dichiarazione dell'utente 2026-11-25)
Fonti: 10 foto in `ref/foto/piazza_garibaldi/`, sigle W1-W10 della scheda `ref/piazza_garibaldi.md` §8. L'utente ha dichiarato il 2026-11-25
(tramite l'orchestratore) di autorizzarne l'uso anche per le texture e se ne assume la responsabilità, come per la deroga [SV].
Provenienza nota: **W1** `832920747.jpg` con metadati "Image published on idealista.it. All rights reserved"; **W3** `…-475883570.webp`
con **filigrana Dreamstime** al centro (zona da non usare). Ogni texture derivata va elencata qui con la marca **[WEB]** (foto e porzione
in pixel), senza filigrane, persone, targhe, insegne reali; l'utente la ricontrolla prima di qualsiasi pubblicazione.
Nessuna texture [WEB] ancora prodotta (2026-11-25).

## Catture Street View [SV] (deroga dell'utente 2026-11-19, CLAUDE.md §5)
Fonti per la radice del molo (scheda `ref/radice_molo.md` §8, porzioni consigliate): `ref/foto/vista/inizio_passegiata_ristoranti_che_vanno_verso_il_ponte.png`,
`ref/foto/vista/ristoranti_visti_da_di_fronte.png`, `ref/foto/vista/strada_cheProsegue_verso_il_ponte.png`,
`ref/foto/pavimentazione/pavimento verso il ponte.png`. Sigle: F1 = `inizio_passegiata_ristoranti_che_vanno_verso_il_ponte.png`,
F2 = `ristoranti_visti_da_di_fronte.png`, F3 = `strada_cheProsegue_verso_il_ponte.png`, F4 = `pavimento verso il ponte.png`.

Texture ricavate il 2026-11-19 (radice del molo, tranche 1, `blender/scripts/morin_molo.py`, in `blender/textures/molo/`).
Dalle foto si prendono **solo** il colore medio (mediana di una porzione) e la grana fine (luminanza in alta frequenza, rimescolata
a pezze casuali e resa ripetibile). Nessun pixel della foto finisce in chiaro nella texture: niente UI, persone, targhe, scritte o loghi.
Pixel in coordinate della foto originale (x, y). N e ORM sono generate dallo script.
- **[SV]** `T_Molo_Masselli_D/N/ORM` (2048, tile 2,8 m): grana da **F4** x 10-380, y 10-190 (tutta la foto, senza bordi) e da
  **F3** x 0-380, y 700-895 (sotto la scritta di UI a x 195-290 / y 500-680 e a sinistra del cerchio a x ≥ 395). Disegno dei masselli
  28 × 14 cm a correre, giunti con erba e colore: procedurali, tarati a occhio su F4. Usata anche da `M_Molo_Masselli_Grigio` (stessa texture, tinta).
- **[SV]** `T_Molo_Asfalto_D/N/ORM` (2048, tile 4 m): grana da **F1** x 950-1250, y 690-800 (lontano dalla croce a x 750-890 e dal cerchio
  di UI a y < 640). Rattoppi, inerti e colore: procedurali.
- **[SV]** `T_Molo_Facciate_D/N/ORM` (2048, atlante 8 × 8 m a 256 px/m): grana dell'intonaco da **F2** x 800-840, y 430-500 (giallo
  fra lo scudo e la porta, escluso lo scudo a x 732-790 e la filigrana "© Google" a x 930-990) e **F2** x 150-182, y 400-445 (bianco di A4).
  Colori di intonaco giallo, rosa, bianco, cornicione rosso-bruno, legno delle porte, tenda crema, porte rosso scuro: mediane delle
  porzioni della scheda `ref/radice_molo.md` §8 corrette a mano (luce). Porte, finestre, grate, tende, cornicione: disegnati dallo script.
  **Niente insegne reali:** lo scudo rosso del ristorante è sostituito da uno scudo generico inventato (banda arancio, pesce bianco stilizzato,
  nessuna scritta); l'insegna della pescheria rosa è un rettangolo bianco liscio; la fascia blu sopra le vetrate di A3 è liscia, senza testo.
- **[SV]** `T_Albero_Latifoglia_Chioma_D/N/ORM` (2048, 4 ciuffi con alfa): colori delle foglie campionati dai pixel della chioma di **F2**
  x 330-900, y 130-330 (scartati i pixel di cielo). Forma delle foglie, ciuffi e **alfa ricostruiti** dallo script (nessun ritaglio dalla foto).
- `T_Albero_Platano_Corteccia_*` (1024), `T_Morin_PinoDomestico_Chioma_*` (2048, alfa), `T_Morin_PinoDomestico_Corteccia_*` (1024):
  **procedurali**. La tinta del pino è scelta a occhio guardando F2 (chioma scura a destra, x 955-1030), senza campionare pixel.
- Cubetti dell'angolo: riuso di `T_Pav_Cubetti_*` / `T_Pav_Fascia_*` (sezioni sopra). Lampione a due globi: riuso di `M_Morin_Ghisa` e `M_Morin_Globo`.
Ogni texture che ne deriva va elencata qui con la marca **[SV]** (foto e porzione usata), senza UI di Street View, filigrane, persone,
targhe, loghi o insegne, e l'utente la ricontrolla prima di qualsiasi pubblicazione.
Dati: verifica live Overpass API (© OpenStreetMap contributors, ODbL) del 19.11.2026 per alberi, lampioni e recinzioni della radice del molo.

### Chiosco-bar e dehors (blender-artist, 2026-11-19) — `blender/textures/chiosco/`, `blender/scripts/morin_chiosco.py`
Foto: `ref/foto/vista/chiosco_con_ombrelloni_e_tavolini.png` (C1) e `..._2.png` (C2), catture Street View fornite dall'utente.
- **[SV]** `T_Morin_Chiosco_D/N/ORM` (2048, atlante): **procedurale**; dalle foto solo i colori campionati (mediane dei pixel):
  crema del corpo da C1 x 215-235 / 300-480, y 320-400 (lato al sole e lato in ombra), bianco di tettoia e mantovana da C1
  x 330-520, y 232-266, lilla della striscia-menu in vetrina a occhio da C1. Vetrina, bottiglie, porta e fughe disegnate dallo script.
  Insegna: nome inventato "Chiosco del Golfo" (font interno di Blender), l'insegna reale non è riprodotta.
- **[SV]** `T_Morin_Dehors_D/N/ORM` (2048, atlante condiviso da ombrellone, fioriera, tavolino, sedia, sgabello): **procedurale**;
  grigio delle fioriere campionato da C2 x 160-200 / 880-915, y 280-330; tela degli ombrelloni da C2 x 600-900, y 95-160.
- Arbusti delle fioriere (v2, 3 varianti): riuso di `T_Albero_Latifoglia_Chioma_*` (sezione molo, [SV]) e `T_Morin_PinoDomestico_Chioma_*` (procedurale). Pavimento `SM_Pav_Chiosco`: riuso di `T_Pav_Cubetti_*`.
- Nessun ritaglio di foto nelle texture: niente persone, targhe, UI o insegne.

### Giardini a Mare v1 (2026-11-19, `blender/scripts/morin_giardini.py`)
- **[SV]** `T_Morin_Oleandro_Chioma_D/N/ORM` (2048, atlante RGBA: quadranti in alto fiori bianchi, in basso rosa): **procedurale**
  (foglie lanceolate e fiori a 5 petali disegnati dallo script); dalla cattura `ref/foto/vista/prato con alberelli.png` solo i colori
  campionati (bianco x 345-440, y 110-170; rosa x 840-925 e 1040-1100, y 120-190; foglie x 840-925), riportati a luce piena.
- `T_Morin_Oleandro_Fusto_D/N/ORM` (1024): procedurale.
- `SM_Morin_PanchinaLunga_Mod`: riuso di `T_Pav_Fascia_*` (kit pavimentazione).
- Nessun ritaglio di foto nelle texture. La cattura nel confronto `docs/qa/arte_giardini_v1_confronto.png` ha freccia, logo e filigrana sfocati
  (file di QA, non va pubblicato).
- v2 (2026-11-19): `T_Morin_Oleandro_Chioma_*` rigenerata con più fiori e rosa fucsia (stessa origine [SV], solo colori campionati).
  Confronto `docs/qa/arte_giardini_v2_confronto.png` (file di QA con la cattura sfocata nelle parti di UI, non va pubblicato).

### Vista verso la città: prato, Viale Italia, palazzi (blender-artist, 2026-11-19) — `blender/textures/viale/`, `blender/scripts/morin_viale.py`
Foto: `ref/foto/vista/prato con alberelli.png` (cattura Street View) e `ref/foto/vista/vista_dall_alto_2.png` (solo riferimento).
- **[SV]** `T_Fondale_Palazzo_A/B/C_D/N/ORM` (1024, facciata intera + strisce coppi/stucco/muro): **procedurali** (finestre, persiane,
  cornici, timpani, bugnato, cornicione disegnati dallo script); dalla cattura solo i colori a occhio (giallo, rosa, ocra delle facciate,
  verde delle persiane, stucco chiaro) e lo schema (5-6 piani, persiane verdi, cornici chiare). Nessun ritaglio di foto.
- **[SV]** `T_Morin_Prato_D/N/ORM` (2048, tileable 4 m): procedurale; verde del prato tarato sulla mediana dei pixel del prato nella
  cattura (x 860-940, y 240-262), riportata a luce piena.
- `T_Morin_Bosso_*` (1024), `T_Viale_Segnaletica_*` (512), `T_Morin_Auto_*` (1024, atlante): procedurali. Auto generiche senza marchi,
  vano targa vuoto (niente targhe).
- Riusi: `T_Molo_Asfalto_*` (asfalto del viale, sezione molo [SV]), `T_Pav_Fascia_*` (cordoli). Fronti dei palazzi da OSM
  (© OpenStreetMap contributors, ODbL; isole di `SM_Blockout_Fondale_v2_Edifici`).
- Il confronto `docs/qa/arte_viale_v1_confronto.png` contiene la cattura con UI e una persona: file di QA, non va pubblicato.

### Parcheggio iniziale (blender-artist, 2026-11-20) — `blender/textures/parcheggio/`, `blender/scripts/morin_parcheggio.py`
Foto: `ref/foto/vista/parcheggio_iniziale.png` (cattura Street View), `ref/foto/vista/vista_dall_alto_2.png` (solo riferimento).
Pianta del parcheggio e della corsia da OSM (© OpenStreetMap contributors, ODbL: amenity=parking 850396611, parking_aisle 378872040).
- **[SV]** `T_Parcheggio_Asfalto_D/N/ORM` (2048, tileable 8 m): la grana fine dell'asfalto è un high-pass della cattura
  (porzione x 300-520, y 560-680: solo asfalto, niente UI, persone, targhe o marchi) risintetizzata a splat; crepe, rattoppi,
  macchie d'olio e inerti sono procedurali; colore medio a occhio dalla cattura.
- `T_Morin_Cartelli_*` (512, atlante: P blu, divieto di sosta, pannello integrativo senza testo leggibile, zincato) e
  `T_Morin_NewJersey_*` (1024, cemento con sporco al piede): procedurali, nessun ritaglio di foto.
- Riusi: `T_Viale_Segnaletica_*` (strisce), `T_Pav_Fascia_*` (cordoli), `T_Pav_Terra_*` (aiuola), mesh e `T_Morin_Auto_*` delle auto.
- Il confronto `docs/qa/arte_parcheggio_v1_confronto.png` contiene la cattura con UI e targhe sfocate: file di QA, non va pubblicato.

### Auto generiche v2 (blender-artist, 2026-11-20) — `blender/textures/auto/`, `blender/scripts/morin_auto_v2.py`
- `T_Morin_Auto_v2_D/N/ORM` (2048, atlante 3 × 3: modello × colore): **procedurali**, nessun pixel da foto. Dalla cattura
  `ref/foto/vista/parcheggio_iniziale.png` solo la scelta dei colori (bianco, grigi, nero, argento, rosso, blu) e le proporzioni.
  Nessun marchio, logo, scritta o targa: la targa è un rettangolo bianco vuoto.
- Il confronto `docs/qa/arte_auto_v2_confronto.png` contiene la cattura con UI e targhe sfocate: file di QA, non va pubblicato.

### Banchina v2: ciglio a blocchi, nicchia, testate, ancora (blender-artist, 2026-11-20) — `blender/textures/banchina_v2/`, `blender/scripts/morin_banchina_v2.py`
- `T_Banchina_Blocchi_D` (2048): derivata da `T_Banchina_Ciglio_D` (foto utente `banchina/passegiata_1.png` + grana Poly Haven
  concrete_floor_worn_001, CC0), ritarata sul colore dei blocchi campionato in `ref/foto/vista/banchina_vista_montagne_verso_ponte.jpg`
  (faccia al sole ~206,208,205 sRGB → albedo 200,199,193), più contrasto e macchie procedurali. Dalla foto **solo il colore** (nessun pixel copiato).
- `T_Banchina_Blocchi_N/ORM`: copie di `T_Banchina_Ciglio_N/ORM` (Poly Haven CC0, vedi sopra).
- Ancora, scaletta v2, testate: nessuna texture nuova (riusano `T_Banchina_Ghisa_*`, `T_Banchina_Paramento_*`, `T_Banchina_Blocchi_*`).
- `docs/qa/arte_banchina_v3_confronto_*.png` contengono la foto di riferimento accanto al render: file di QA, non vanno pubblicati.

### Imbarco v1: battello, pontile, biglietteria, cestino, rastrelliera, parabordo (blender-artist, 2026-11-20) — `blender/textures/imbarco/`, `blender/scripts/morin_imbarco.py`
- `T_Morin_Imbarco_{D,N,ORM}` (atlante 2048) e `T_Morin_Imbarco_Legno_{D,N,ORM}` (2048): **interamente procedurali** (numpy), nessuna foto né texture esterna.
- Colori della livrea solo ispirati a `ref/foto/vista/parcheggio_iniziale.png` [SV] (bianco con fascia blu): nessun pixel copiato. Nome del battello di fantasia ("STELLA DEL GOLFO"), nessun marchio o livrea reale.
- Scritte in geometria con il font predefinito di Blender (libero, incluso in Blender).
- `docs/qa/arte_imbarco_v1_confronto.png` contiene una cattura Street View: file di QA, non va pubblicato.

### Incrocio Viale Italia v1 e parcheggio v3 (blender-artist, 2026-11-20) — `blender/textures/incrocio/`, `blender/scripts/morin_incrocio.py`
- `T_Incrocio_Props_{D,N,ORM}`, `T_Viale_Fiori_{D,N,ORM}`, `T_Fondale_EdificioVetrate_{D,N,ORM}` (1024): **interamente procedurali** (numpy), nessun pixel da foto.
  Forme, colori e posizioni da `ref/foto/vista/vissta_entrata_parcheggio_e_passeggiata_da_viale_italia.png` [SV] e `parcheggio_iniziale.png` [SV] (solo riferimento).
- Segnali stradali generici (Codice della strada, simboli pubblici); nessun nome o insegna del ristorante reale.
- Planimetria dell'incrocio: © OpenStreetMap contributors (ODbL).
- `docs/qa/arte_incrocio_v1_confronto.png` e `arte_parcheggio_v3_confronto.png` contengono catture Street View: file di QA, non vanno pubblicati.

### Ponte Thaon di Revel v1 (blender-artist, 2026-11-20) — `blender/textures/ponte/`, `blender/scripts/morin_ponte.py`
Texture **procedurali** (numpy, nessun pixel da foto o da terzi); dalle foto dell'utente `ref/foto/ponte/ponte1.png`,
`ponte_verso_passegiata.png`, `ringhiera_ponte.png` solo i colori campionati e la disposizione (doghe longitudinali, file di borchie,
forma del parapetto). Nessuna geometria o texture Google.
- `T_Ponte_Legno_{D,N,ORM}` 4096: tavolato grigio invecchiato 6 × 6 m (tono mediano della foto al sole ~118/116/112).
- `T_Ponte_Acciaio_{D,N,ORM}` 4096: acciaio verniciato bianco con usura leggera, 4 × 4 m.
- `T_Ponte_Cavo_{D,N,ORM}` 1024: fune spiroidale.
- Riusata `T_Banchina_Paramento_*` (spalla Mirabello), già elencata sopra.

## Audio

### Ambiente Viale Italia (2026-11-20) — `exports/audio/`
Fonte: **BigSoundBank** (libreria di Joseph Sardin, https://bigsoundbank.com). Ogni pagina dichiara
"License CC0 (public domain): Free and royalty-free". Attribuzione non richiesta, citata per cortesia. Data di accesso: 2026-11-20.
File scaricati in WAV originale (link `UPLOAD/bwf-en/<n>.wav`). Gli originali, non toccati, sono in `exports/audio/originali/`
(stessi nomi del download: `A_Viale_Clacson_01..05.wav`, `A_Viale_TrafficoLontano_Loop.wav`).

| Originale (`originali/`) | Sorgente (n., titolo) | URL | Autore (come in pagina) | Licenza |
|---|---|---|---|---|
| `A_Viale_TrafficoLontano_Loop.wav` | #2457 "City garden atmosphere" (Dreux) | https://bigsoundbank.com/city-garden-atmosphere-s2457.html | Joseph SARDIN | CC0 |
| `A_Viale_Clacson_01.wav` | #3506 "Horn #3" | https://bigsoundbank.com/horn-3-s3506.html | Le tiroir du fond | CC0 |
| `A_Viale_Clacson_02.wav` | #0260 "Car horn #4" | https://bigsoundbank.com/car-horn-4-s0260.html | DenisChardonnet | CC0 |
| `A_Viale_Clacson_03.wav` | #0258 "Recent Car Horn #2" | https://bigsoundbank.com/recent-car-horn-2-s0258.html | DenisChardonnet | CC0 |
| `A_Viale_Clacson_04.wav` | #0850 "Recent car horn #5" (3 colpi) | https://bigsoundbank.com/recent-car-horn-5-s0850.html | Joseph SARDIN | CC0 |
| `A_Viale_Clacson_05.wav` | #0969 "Recent Car Horn #7" (5 colpi) | https://bigsoundbank.com/recent-car-horn-7-s0969.html | Joseph SARDIN | CC0 |

**Elaborazione (blender-artist, 2026-11-20)** in Blender 5.3 (Video Sequence Editor + `bpy.ops.sound.mixdown`, Audaspace;
niente ffmpeg esterno): scena temporanea poi rimossa, tagli, fade con keyframe di volume, mixdown WAV PCM S16 48 kHz, troncamento
al campione esatto con il modulo `wave` (il mixdown arrotonda al blocco). Picco normalizzato a −6 dBFS. File finali in `exports/audio/`:

| File finale | Da (originale, secondi) | Durata | Canali |
|---|---|---|---|
| `A_Viale_TrafficoLontano_Loop.wav` | #2457, 0-60 s + crossfade equal-power di 2 s (la coda 60-62 s sfuma sopra l'inizio) | 60,00 s | stereo |
| `A_Viale_Clacson_01.wav` | #3506, 0,00-0,85 | 0,85 s | mono |
| `A_Viale_Clacson_02.wav` | #0258, 0,00-1,55 | 1,55 s | mono |
| `A_Viale_Clacson_03.wav` | #0850, 0,10-0,60 (1° colpo) | 0,50 s | mono |
| `A_Viale_Clacson_04.wav` | #0850, 4,30-6,30 (3° colpo, lungo, tagliato a 2 s) | 2,00 s | mono |
| `A_Viale_Clacson_05.wav` | #0969, 1,35-2,05 (2° colpo) | 0,70 s | mono |
| `A_Viale_Clacson_06.wav` | #0969, 4,95-5,55 (5° colpo) | 0,60 s | mono |

#0260 ("Car horn #4") non è usato nei file finali (0,49 s, 2 campioni in clipping).

### Testata di Porto Mirabello v1 (blender-artist, 2026-11-20)
- Geometria da OpenStreetMap (© OpenStreetMap contributors, ODbL): ways 850283512 (scala), 1120598342 (passerella), 851093571 (siepe),
  850283513 (recinzione), 379766626/379766628 (parcheggio e strada), 175935357/379778073 (multipiano), 912795085…089 (pontili),
  175935420/421/422 (prati), node 1327347935 (fanale).
- Nessuna texture nuova: riusate `T_Parcheggio_Asfalto`, `T_Viale_Segnaletica`, `T_Molo_Masselli`, `T_Morin_Bosso`, `T_Morin_Prato`,
  `T_Ponte_Legno`, `T_Ponte_Acciaio`, `T_Banchina_Paramento`, `T_Pav_Fascia`, `T_Morin_Imbarco`, `T_Morin_Imbarco_Legno` (già elencate sopra).

## Blocco 2 (2026-11-20)
- Estratto OSM `ref/osm/morin_blocchi23.osm` (© OpenStreetMap contributors, ODbL): posizioni di cannoni, ancora 2, vialetti, prato,
  chiosco ottagonale, coastline dello smusso, Viale Italia (`blender/scripts/morin_blocco2.py`).
- `SM_Morin_Redamare`: riproduce solo la **forma** della scultura "REDAMARE" di Sabrina D'Alessandro (2022) come elemento urbano
  riconoscibile; lettere generate col font incorporato in Blender (licenza libera), proporzioni dalla foto
  `ref/foto/arredi/scultura_caratteri_cubitali_affianco_cannone.png`. Vedi `docs/decisioni.md` 2026-11-20.
- `SM_Pav_Scritta_Morin`: testo "PASSEGGIATA / MORIN" (nome del luogo, non un marchio) col font incorporato in Blender.
- Nessuna texture nuova derivata da foto o da Street View nel Blocco 2: il chiosco ottagonale usa gli atlanti esistenti
  `T_Morin_Chiosco` e `T_Morin_Dehors`; l'affusto dei cannoni usa `T_Morin_Imbarco_Legno` (tinta scura nel materiale).

## Blocco 2 v2 e Blocco 3 — Molo Italia v1 (2026-11-20)
- OSM `ref/osm/morin_blocchi23.osm` (© OpenStreetMap contributors, ODbL): coastline 137121074 (bordi del molo, dita, calata), ways 851135245
  (ristorante), 205843153 / 205839145 / 205839033 (edifici della radice), 352041386/87/88 (info point), node 1327347929 (faro).
- Faro: dati della luce da "Lighthouses of Italy: Liguria" (R. Rowlett, ibiblio.org) e tag `seamark` di OSM (solo dati, nessun testo copiato).
- Foto dell'utente usate come **riferimento di forma, proporzioni e colori** (nessuna texture ritagliata dalle foto): `ref/foto/vista/molo_italia_1..7`,
  `faro_2`, `faro_3`, `ristorante_giallo_blu_gallegiante`, `guardia_costiera_molo_italia(_2)`, `info_point_e_parcheggio_guardia_costiera`,
  `3_aste_bandiere_molo`, `monumento_molo`, `incrocio_molo_italia_passegiata_morin*` (catture Street View **[SV]**) e
  `Molo_Italia_dall_alto.png` (**vista satellitare Google Maps**, ammessa dall'utente il 2026-11-20: usata per pianta dei moli a dito,
  posizione dei battelli e del monumento sul ramo 2; nessuna geometria ricalcata, la pianta viene da OSM).
- Texture nuove, tutte **procedurali** (nessun pixel da foto): `T_MoloItalia_Tinte` (atlante di tinte, colori campionati a occhio dalle foto [SV]),
  `T_MoloItalia_Facciata` (mattoni, marcapiano, finestre verde acqua; colori dalle foto [SV] della Capitaneria), `T_Molo_Scogliera` (massi),
  `T_MoloItalia_Cemento` (base Poly Haven **concrete_floor_worn_001**, CC0, ritarata; normal dal set originale). Tutte in `blender/textures/molo_italia/`.
- `T_Morin_Bandiere` (bandiere delle 3 aste, procedurale): tricolore; stemma del Comune della Spezia **semplificato** dalla blasonatura pubblica
  (stemma civico, R.D. 4/12/1923; fonte: voce "La Spezia" di it.wikipedia.org); aquila "FORZA AQUILE" **disegnata ex novo** per il progetto
  (non deriva dallo stemma dello Spezia Calcio). Testi col font incorporato in Blender.
- Scritte 3D col font incorporato in Blender: "LA SPEZIA" (nome della città), "GUARDIA COSTIERA" (ente pubblico, decisione dell'utente),
  "RISTORANTE", "I PICCIONI", "TIRAMOLLA", "SPINGITUTTO", "OSTINATO" (storico; dal 2026-11-28 sostituito da "TESTARDO", `SM_MoloItalia_Rimorchiatore_Testardo`), "PICCIONISSIMA" (nomi parodia, nessun marchio reale).

## Chiosco ottagonale v3, nave da crociera v2, colline NE v3 (2026-11-20)
- **[SV]** `T_Morin_ChioscoOtt_v3_D/N/ORM` (2048) e `T_Morin_ChioscoOtt_v3_Vetro_D/N/ORM` (512), `blender/textures/blocco2/`
  (`blender/scripts/morin_chiosco_ott_v3.py`): **procedurali**; dalla cattura Street View `ref/foto/vista/chiosco_2_fine_passegiata_morin.png`
  solo i colori campionati (legno del bancone, crema dei pannelli, bianco). Nessun ritaglio di foto, niente persone, targhe o insegne reali.
  Nome inventato "IL GABBIANO INGORDO", locandine e menu inventati; testo col font incorporato in Blender.
- `T_MoloItalia_NaveCrociera_v2_D/N/ORM` (2048), `blender/textures/molo_italia/` (`morin_nave_v2.py`): procedurali; livrea, gabbiano del fumaiolo
  e nome "PICCIONISSIMA" inventati, nessuna compagnia reale. Forma e posizione da OSM (© OpenStreetMap contributors, ODbL): coastline 137121074
  e nodo 3701128402 "Molo Garibaldi" (estratto dall'API OSM il 2026-11-20); proporzioni confrontate con `ref/foto/vista/faro_2.png` (solo riferimento).
- `SM_Fondale_Colline_NE_v3`: stessa origine della v2 (DEM e texture già elencati), solo geometria modificata.

## Texture v2, passaggio realismo (2026-11-20)
Texture in `blender/textures/v2/` (`blender/scripts/morin_texture_v2.py`, elenco in `docs/texture_v2.md`). Sorgenti **Poly Haven, CC0**
(licenza verificata su polyhaven.com/license il 2026-11-20: "Our assets are all licensed as CC0", attribuzione non richiesta),
scaricate in `blender/textures/src/<asset>/`:
- `patterned_cobblestone` → `T_Pav_Cubetti_v2`; `rock_surface` → `T_Pav_Lastre_v2` (grana per lastra);
- `rock_boulder_dry` → `T_Pav_Fascia_v2`, `T_Banchina_Blocchi_v2`; `seaside_rock` → `T_Molo_Scogliera_v2`, `T_Banchina_Paramento_v2`;
- `asphalt_04` → `T_Parcheggio_Asfalto_v2`, `T_Molo_Asfalto_v2` (`asphalt_02` scaricato e scartato); `dirty_concrete` → `T_MoloItalia_Cemento_v2`,
  `T_Morin_NewJersey_v2`; `rust_coarse_01` → `T_Morin_Corten_v2`; `wood_planks_grey` → `T_Ponte_Legno_v2`; `pine_bark` →
  `T_Morin_PinoDomestico_Corteccia_v2`; `leafy_grass` → `T_Morin_Prato_v2`.
- Procedurali o ritarature delle v1 (nessuna sorgente nuova): `T_Ponte_Acciaio_v2`, `T_Morin_PalmaA_Tronco_v2`, `T_Albero_Latifoglia_Chioma_v2`,
  `T_Morin_Auto_v3`, `T_Morin_MacroVar`.
- Foto dell'utente (`ref/foto/pavimentazione/*`, `ref/foto/ponte/*`, `ref/foto/arredi/giardini.webp`) usate **solo per tarare colore e scala**:
  nessun pixel copiato, nessuna texture [SV].

## Marina del Blocco 1 (2026-11-20)
- `T_Morin_Marina_D/N/ORM` (2048), `blender/textures/marina/` (`blender/scripts/morin_marina.py`): **interamente procedurale** (tinte con
  rumore, doghe, teak, cuscini, finestre). Nessuna foto copiata; le foto `ref/foto/vista/*` e `ref/foto/ponte/*` solo come riferimento di colori
  e proporzioni. Testi rasterizzati col font incorporato in Blender. Nomi inventati (nessun marchio, nessuna barca reale): circolo
  "CIRCOLO NAUTICO VENTO CONTRARIO" (sostituisce il nome reale dell'impianto), barche "SGABEO", "BOLLICINA", "MUGUGNO", "MESCIUA",
  "ZIA PINA", "MUSCOLO FELICE", "FOCACCINA", "NON CI PENSO", "ACCIUGA RAZZO", "CALMA PIATTA", "SCIROCCO PIGRO", "PESTO E VELA";
  striscione generico "SCUOLA VELA".
- Geometria dei pontili e posizioni: OSM (© OpenStreetMap contributors, ODbL), ways in `ref/marina_blocco1.md` §2.
- `SM_Morin_Marina_Pontile12`, `_PontileLargo`, `_Passerella`, `SM_Mirabello_Pontile_Col`: riusano le texture già elencate di
  `M_Morin_Imbarco` / `M_Morin_Imbarco_Legno` (procedurali).

## Texture v3 (2026-11-20)
`blender/textures/v3/` (`blender/scripts/morin_texture_v3.py`, elenco in `docs/texture_v3.md`). Sorgenti **Poly Haven, CC0** già elencate
nella sezione Texture v2: `wood_planks_grey` → `T_Ponte_Legno_v3`; `asphalt_04` → `T_Viale_Segnaletica_v2`; `patterned_cobblestone` →
`T_Pav_Cubetti_v3`; `T_Morin_Prato_v3` deriva da `T_Morin_Prato_v2` (`leafy_grass`, CC0, più procedurale); `T_Morin_Prato_MacroVar` procedurale.
Foto dell'utente (`ref/foto/ponte/ponte1.png`, `ponte_verso_passegiata.png`) usate **solo** come riferimento per la disposizione delle doghe
e delle borchie e per la tinta: nessun pixel copiato, nessuna texture [SV].

## Ristorante dell'edificio C e dehors a righe (2026-11-20) — `blender/textures/molo/`, `blender/scripts/morin_ristorante_c.py`
- `T_Molo_RistoranteC_D/N/ORM` (2048, atlante 8 × 8 m) e `T_Molo_TendaRighe_D/N/ORM` (1024): **interamente procedurali** (intonaco, finestra a
  griglia, porte-vetrate, vano del bancone con bottiglie generiche, lavagna con scarabocchi illeggibili, tasselli di legno, metallo, sedute,
  tela bianca e righe blu-bianche). Nessun pixel di foto: `ref/foto/vista/strada_cheProsegue_verso_il_ponte.png` (cattura Street View, F3)
  usata solo per forme, proporzioni e colori; niente UI, persone, targhe, loghi né il testo della lavagna reale. Nessuna marca [SV].
- Insegna con **nome inventato**: "AL MUSCOLO STANCO" (scherzo su *muscoli* = cozze in spezzino), lettere in rilievo dal font incorporato in
  Blender. Nessun nome o marchio del ristorante reale.
- Riusi: fogliame `M_Albero_Latifoglia_Chioma` (procedurale, già elencato) per le piante sul tetto; fronde `T_Morin_PalmaA_Fronde` (già elencate)
  per `SM_Molo_PalmaVaso`; fioriere `SM_Morin_Fioriera/B/C` e palma `SM_Morin_PalmaA` solo come istanze nel CSV.
- Pianta dell'edificio: OSM way 205840540 (© OpenStreetMap contributors, ODbL).

## Imbarco v2 e ingresso della marina dalle foto nuove (2026-11-20) — `blender/scripts/morin_imbarco_v2.py`, `morin_marina_ingresso.py`, `morin_atlas_v2.py`
Foto sorgente: catture Street View messe dall'utente in `ref/foto/vista/` (deroga CLAUDE.md §5): **T1** `traghetto_bigliettaria_azzurra.png`,
**T2** `biglietteria_traghetto_di_fronte.png`, **M1** `nautica_marina.png`, **M2** `marina_nautica.png`. Nessuna geometria Google; nelle texture
niente UI, filigrane "© Google", persone, targhe, loghi o nomi reali di privati. Texture marcate **[SV]**: l'utente le ricontrolla prima della pubblicazione.
- **[SV]** `blender/textures/imbarco_v2/T_Morin_Bigl_Righe_D/N/ORM` (1024, 1,08 m): righe blu-bianche da 18 cm ricostruite, con lo **sporco vero**
  della fascia bassa della casetta ovest in T2 (x 955-1158, y 401-479), raddrizzata e normalizzata per classe di colore; tinte campionate da T2.
- **[SV]** `T_Morin_Pontile_Legno_v2_D/N/ORM` (2048, 2 m): doghe trasversali procedurali con tinta e dispersione campionate dal tavolato di T2
  (x 560-660, y 450-560).
- **[SV]** `T_Morin_Imbarco_v2_D/N/ORM` (atlante 2048): pannelli ridisegnati in vettoriale (insegna ad arco, zoccoli, fianchi, bacheca, orari,
  tenda, bandiera) con impaginazione e colori presi da T1/T2; testi rasterizzati da font di sistema (Arial). Logo e nomi della compagnia in
  **parodia**: "NAVIGAZIONE GOLFO dei POETASTRI" (gabbiano con la penna d'oca sul timone), traghetto "PICCIONE VIAGGIATORE", schermo
  "Enjoy the mugugno". Testi generici/pubblici tenuti: "Biglietteria / Ticket Office", "Trasporto di linea via mare / Ferry lines",
  "Linea 01 Golfo della Spezia". Bandierina italiana sull'albero (simbolo pubblico).
- `T_Morin_Bigl_Rete` (maglia romboidale con alfa) e `T_Morin_Bigl_Schermo` (mare e battello inventati, niente persone): procedurali.
- **[SV]** `blender/textures/marina_ingresso/T_Morin_Marina_Doghe_D/N/ORM` (1024, 1,2 m): doghe orizzontali da 12 cm; tinte delle doghe dalla
  fascia sotto la scritta dell'ufficio in M1 (x 162-698, y 300-364), raddrizzata e "de-light"; venatura procedurale.
- **[SV]** `T_Morin_Marina_LamieraBlu_D/N/ORM` (1024, 1 m): tinta dal montante del portale in M2 (x 685-700, y 300-400), graffi procedurali.
- **[SV]** `T_Banchina_Bitta_Ruggine_D/N/ORM` (512 × 1024): ruggine **ritagliata** dalla bitta di M2 (x 968-1012, y 383-503), de-light, resa ripetibile.
- `T_Morin_Marina_Ingresso_D/N/ORM` (atlante 2048): ridisegnato. Parodie: **"ASSONNAUTICA"** (logo tondo con una vela che sbadiglia) e
  **"Porto Turistico Vento Contrario"** al posto dei nomi reali dell'associazione e del porto; "PORTO TURISTICO" e il cartello generico di
  videosorveglianza tenuti. La foto d'epoca del pannello (con persone) è sostituita da un'immagine d'epoca **inventata** (banchina, faro, veliero).
- Posizioni: OSM (© OpenStreetMap contributors, ODbL) e `ref/foto_nuove_2026-11-20.md`.

## Dettagli della radice dalle foto nuove (2026-11-20) — `blender/scripts/morin_dettagli_radice.py`
Foto sorgente (deroga CLAUDE.md §5): **R2** `ref/foto/vista/ristoranti_visti_da_di_fronte_2.png` (cattura Street View), **K** `ref/foto/arredi/cestino.png`,
**G** `ref/foto/arredi/cartelli_inizio_passegiata.png`, **S** `ref/foto/arredi/scultura_donna_con_pinne_su_sedia.png`. Nessuna geometria Google;
nelle texture niente UI (l'icona arancione di R2 è esclusa), filigrane, persone, targhe, loghi o nomi reali di privati. Marca **[SV]**: l'utente
le ricontrolla prima della pubblicazione.
- **[SV]** `blender/textures/dettagli/T_Molo_Dettagli_D/N/ORM` (atlante 2048), porzioni di foto: fascia in rilievo del cestino con lo stemma
  comunale (K x 62-96, y 52-176, stemma pubblico); fronte e fianco del basamento della Sirena (S, raddrizzati: fronte (182,318)-(363,286)-(363,348)-(182,406),
  fianco (107,286)-(178,318)-(178,404)-(108,372)); fianco della fioriera (R2 x 578-648, y 318-346, tinta portata ad antracite #222B35);
  grana della plastica delle new jersey (G x 22-98, y 232-290, solo passa-alto; tinta blu ricostruita).
- Pannelli dello stesso atlante ridisegnati in vettoriale (font di sistema Arial, Georgia, Segoe Script/Print): cavalletto **"RISTO LISCHERIA"**
  (parodia), scudo **"dai pescatori PIGRI"** col polpo che dorme sull'amaca (parodia), pannello **"CONSORZIO RETI BUCATE — Sapori di Mare e di
  Tèra"** (parodia), lavagna con menù inventato, targhe pubbliche "banchina G. Thaon di Revel", "banchina Costantino Morin", avviso
  "ATTENZIONE — I bambini devono essere accompagnati per mano lungo la banchina" (testi pubblici, ricomposti), targhetta gialla illeggibile,
  targa "La Sirena del Golfo dei Poeti — Aidyn Zeinalov" (opera pubblica), nomi inventati dei pescherecci "MUGUGNO II", "ACCIUGA FELICE",
  "NON CE N'È" e sigla finta "SP 0000". Telo degli ombrelloni procedurale (in R2 è bianco saturato).
- **[SV]** `T_Molo_Arbusto_D/N/ORM` (1024, ripetibile 0,5 m): massa degli arbusti dalle fioriere di R2 (x 500-780, y 222-318), de-light e schiarita;
  `T_Molo_Arbusto_Card` (512, alfa procedurale a foglie ovali, colori dalla stessa porzione) **[SV]**.
- "La Sirena del Golfo dei Poeti" di Aidyn Zeinalov (opera pubblica, OSM node 9592234744): forma **ricreata stilizzata** come elemento urbano,
  nessuna texture presa dalla statua. Posizioni da OSM (© OpenStreetMap contributors, ODbL) e `ref/foto_nuove_2026-11-20.md`.

## Correzione per la moderazione Epic, regola 1.15.4 (2026-11-24)
Contesto: `docs/qa/moderazione_2026-11-24.md`. Nuove versioni degli atlanti senza riferimenti ad alcol. Origine e licenze invariate
rispetto alle versioni precedenti (voci sopra); cambia solo il contenuto indicato. Script solo-texture, gli originali non sono modificati.
- **[SV]** `T_Morin_ChioscoOtt_v4_D/N/ORM` (2048), `blender/textures/blocco2/` (`blender/scripts/morin_chiosco_ott_v4_tex.py`), da
  `T_Morin_ChioscoOtt_v3`: "SPRITZ" → "GRANITE" (fascia) e "GRANITA 3,00" (menu), "BAR" → "CAFFÈ" nell'insegna, bottiglie dello scaffale →
  vaschette di gelato, coni e barattoli. Stessa origine [SV] della v3 (solo colori campionati, nessun ritaglio di foto).
- **[SV]** `T_Morin_Chiosco_v2_D/N/ORM` (2048), `blender/textures/chiosco/` (`blender/scripts/morin_chiosco_v2_tex.py`), da `T_Morin_Chiosco`:
  bottiglie della vetrina → barattoli, vaschette e tazze. Stessa origine [SV] della v1 (solo colori campionati).
- `T_Molo_RistoranteC_v2_D/N/ORM` (2048), `blender/textures/molo/` (`blender/scripts/morin_ristorante_c_v2_tex.py`), da `T_Molo_RistoranteC`:
  bottiglie dietro il bancone → piatti, ciotole e vasetti. Interamente procedurale come la v1, nessuna marca [SV].

## Piazza Garibaldi, guscio v1 (2026-11-25) — `blender/scripts/garibaldi_*.py`, `blender/piazza_garibaldi.blend`
Geometria da OpenStreetMap (impronte "Regione Liguria" e vie, © OpenStreetMap contributors, ODbL) via `ref/piazza_garibaldi/`.
Nessuna geometria Google: la vista dall'alto `vista_alto_piazza_garibaldi.png` (Google Earth) non è stata usata per nulla.
Texture **interamente procedurali** (numpy, `garibaldi_tex.py`), nessun ritaglio di foto: dalle catture Street View di
`ref/foto/piazza_garibaldi/` (deroga CLAUDE.md §5) sono stati solo **campionati i colori** (mediane di riquadri 16 × 16 px) e letti forme e
proporzioni. Marca **[SV]** sulle texture con tinte campionate, come per i chioschi; l'utente le ricontrolla prima della pubblicazione.
Cartella `blender/textures/garibaldi/` (2048 px, D e ORM in JPG q92, N in PNG DirectX; i PNG D/ORM non compressi sono stati cancellati il 2026-11-25 con conferma dell'utente, si rigenerano con `garibaldi_tex.py`).
- **[SV]** `T_Garibaldi_Intonaco_<Bianco|Avorio|Rosa|Giallo|Ocra|Arancio|Grigio|Paglierino|Pesca>_D` + `T_Garibaldi_Intonaco_N/ORM`
  (tile 4 × 4 m): tinte dalle foto 2, 5, 6, 8 e `verso_via_prione` (palazzi A, B, C, E, F, G, H), corrette a mano per l'albedo.
- **[SV]** `T_Garibaldi_Bugnato_<Arenaria|Grigio>_D` + `_N/ORM` (tile 4 × 4 m, corsi da 0,5 m): tinte dei basamenti di G (foto 5, 8) e di E/F (foto 3, `verso_via_prione`).
- **[SV]** `T_Garibaldi_Lastre_D/N/ORM` (tile 4 m), `T_Garibaldi_Cubetti_D/N/ORM` (coda di pavone, tile 3,2 m): tinte dalle foto 2, 3, 6. `T_Garibaldi_Asfalto_D/N/ORM` procedurale.
- **[SV]** `T_Garibaldi_Dettagli_D/N/ORM` (atlante 8 × 8 m): persiane verdi/arancio/grigie/marroni (tinte dalle foto 2, 5, `verso_via_prione`),
  finestre a vetri, vetrina e portone ad arco con lunetta a raggiera, vetrina, serranda, portoncino, coppi, tasselli di colore. Disegno procedurale.
- `T_Garibaldi_Ringhiere_D/N/ORM` (1024, alpha): ferro battuto, balaustra a colonnine, ringhiera, luminarie. Procedurale.
- Insegne: testo geometrico (font Bfont di Blender) con i **nomi-parodia** di `ref/piazza_garibaldi.md` §9 (Caffè Romolo, Gelateria Sgocciolona,
  Ruggine Calzature, Piccione Piccione Dhaba, L'Orologiaio in Ritardo, Salumeria Merende, Passata Immobiliare, Mozzabulloni Orafi,
  MAH! Paninoteca, C'era una Svolta, Caffè Posto Riservato, Gelateria Gusto Matto, Farmacia Baracchetti + "SANITARIA" e croce verde generica,
  Banca del Salvadanaio, Immobiliare Gianmattoni, D'Senior Slow Fried, Mr. Lisca articoli da pesca, Deposito Valigie Pesanti,
  Caffetteria B316) più "Moda Sbottonata" (inventato, negozio di abbigliamento della testata D). Niente loghi, niente alcol né tabacco.

## Piazza Garibaldi v2: Fontana del Dialogo e arredi (2026-11-25) — `blender/scripts/garibaldi_fontana*.py`, `garibaldi_arredi.py`
Fontana del Dialogo: scultura di Viliano Tarabella (2002), riprodotta come elemento urbano della piazza (dati: Wikidata Q105714290,
it.wikipedia; nessun testo copiato). Geometria modellata da script sulle misure di `ref/piazza_garibaldi.md` §5.
Texture in `blender/textures/garibaldi/` (2048 px, D/ORM JPG, N PNG DirectX): struttura procedurale + tinta e variazione dai ritagli indicati.
Foto web W1-W10 utilizzabili anche per texture per dichiarazione dell'utente (2026-11-25). **Non usate**: W1 (metadati "All rights reserved"
di un portale immobiliare) e W3 (filigrana Dreamstime). Nessuna persona, targa o insegna nei ritagli.
- **[WEB]** `T_Garibaldi_Marmo_D/N/ORM` (tile 2 m, marmo di Carrara satinato): venature procedurali; tinta e dettaglio da W2
  `fontana-del-dialogo-piazza (1).jpg` px (575,430)-(745,690) (vela di destra) e W9 `piazza-garibaldi-la-spezia.jpg` px (585,470)-(680,615).
- **[WEB]** `T_Garibaldi_MarmoLastre_D/N/ORM` (2048 × 256, 4 m × 0,5 m, muro a lastre con colature e biofilm): tinta da W9 px (320,738)-(600,778).
- **[WEB]** `T_Garibaldi_CubettiMarmo_D/N/ORM` (tile 2 m, archi da 0,67 m): tinte da W6 `piazza-garibaldi-4713.jpg` px (330,540)-(620,598).
- **[WEB]** `T_Garibaldi_PietraScura_D/N/ORM` (tile 1 m, cordolo antracite): tinta da W9 px (300,800)-(600,814).
- **[WEB]** `T_Garibaldi_FontanaDettagli_D/N/ORM` (atlante: fondo vasca, pannello bruno senza scritte, caditoia, faretto, telaio dei chiusini,
  ugello, bocchette, anello beige, fila di cubetti): anello beige tinta da W6 px (250,380)-(550,392); il resto procedurale.
- `T_Garibaldi_Acqua_D/N/ORM` (1024, increspature): procedurale; colore turchese pallido stimato da W2/W6/W9.
- **[SV]** `T_Garibaldi_Bugnato_Crema_D` (piano terra del fronte A): ricolorazione di `T_Garibaldi_Bugnato_Grigio_D` con la tinta campionata
  da `ref/foto/piazza_garibaldi/oggetti.png` px (215,60)-(270,200) (bugnato fra i portoni, nessuna persona); N/ORM condivisi del bugnato.
- Arredi `SM_Garibaldi_*` (panchina, cestino, palo di segnaletica, kit targhe, bicicletta, lanterna, totem, fittone, scooter, moto, monopattino,
  rastrelliera, cassetta postale, intarsio): geometria da script, atlante `M_Garibaldi_Dettagli` esistente, scritte in testo geometrico.
  Scritte: nomi reali di luoghi (PIAZZA GARIBALDI, QUARTIERE DEL PRIONE, STAZIONE FS, CENTRO, MUSEI, CASTELLO S. GIORGIO), civici 23/24,
  "AREA PEDONALE"; totem con grafica inventata ("LA SPEZIA / ESTATE IN PIAZZA / CONCERTI AL TRAMONTO"); lapide con righe illeggibili;
  nessun logo (cassetta postale, monopattini, moto senza marchi né targhe). Riferimento: `oggetti.png` [SV] e catture 1-9 [SV].

## Piazza Garibaldi v3: correzioni fontana, fronte A, segnaletica (2026-11-25) — `garibaldi_fontana_tex.py`, `garibaldi_tex.py`, `garibaldi_arredi.py`
- **[WEB]** `T_Garibaldi_Marmo_D/N/ORM` rigenerata: tinta bianco-grigio caldo (224,221,213), roughness 0,38 (bordo-sedile, W6 e W9); stessi ritagli W2/W9.
- **[WEB]** `T_Garibaldi_MarmoScultura_D/N/ORM` (nuova, tile 2 m): come `Marmo` ma avorio-beige (226,210,182), roughness 0,34; tinta della scultura in W6
  `piazza-garibaldi-4713.jpg` (W8, W10 di confronto). Ritagli di dettaglio W2 px (575,430)-(745,690). Nessuna persona né scritta.
- **[WEB]** `T_Garibaldi_MarmoLastre_D/N/ORM` rigenerata: base bianco-grigio (224,223,217), colature più leggere, patina grigio-bruna al piede 2-4 cm (W6, W9).
- **[WEB]** `T_Garibaldi_PietraScura_D/N/ORM` rigenerata: base (96,95,94) (W9 px (300,800)-(600,814)).
- **[SV]** `T_Garibaldi_Bugnato_Crema_D` (rifatta) + `T_Garibaldi_BugnatoLiscio_N/ORM` (nuove): bugnato liscio a corsi da 0,40 m, giunti orizzontali
  marcati, verticali sottili; tinta (234,216,186) da `ref/foto/piazza_garibaldi/oggetti.png` px (220,190)-(280,300) e (640,200)-(700,300) riportata ad albedo.
  Struttura procedurale.
- **[SV]** `T_Garibaldi_ArchiA_D/N/ORM` (nuova, 2048, atlante 4,4 m): arco del civico 23 (lunetta in ferro battuto a raggiera, serranda grigia con foglio
  bianco senza testo) e del 24 (cancello in ferro dorato a sbarre verticali, vetro scuro). Disegno procedurale; tinte da `oggetti.png`
  (serranda px (60,180)-(180,350), sbarre px (455,150)-(470,380)). Nessuna persona, targa o scritta copiata.
- `T_Garibaldi_Segnaletica_D/N/ORM` (nuova, 1024): pannello grigio-azzurro a righe con frecce in cerchi rossi e pittogrammi blu, disco blu "i" + QR;
  **grafica inventata** sul modello di `oggetti.png` [SV] (nessun logo né QR reale). Nomi delle mete in testo geometrico (luoghi reali).

### Scritte a terra della Piazza Garibaldi (uefn-builder, 2026-11-26)
- `blender/textures/garibaldi/T_Garibaldi_Scritta_Andata.png`, `T_Garibaldi_Scritta_Ritorno.png`: testo disegnato in UEFN con il font **Roboto** (Google, Apache License 2.0, incluso nel motore); nessuna foto.

## Piazza Garibaldi v4: vie aperte (2026-11-26) — `blender/scripts/garibaldi_vie_aperte.py`
Asse reale delle 6 vie, filo delle facciate, traverse e filari d'alberi del Viale da OpenStreetMap (© OpenStreetMap contributors, ODbL):
estratto dall'API OSM il 2026-11-26 (bbox 9.8115,44.1050,9.8222,44.1122) in `ref/osm/piazza_garibaldi_vie.osm`, convertito in terna locale
in `ref/piazza_garibaldi/vie_estese_locale.json`. Nessuna geometria Google. Nessuna texture nuova: riuso delle texture della piazza e di
`T_Fondale_Colline_N_D` (fondale dell'isola, procedurale) per le colline in fondo alle vie (`M_Garibaldi_Collina`).

## Lato città davanti alle strisce d'andata: Pin, Parco Allende, imbocco di Viale Diaz (2026-11-26) — `blender/scripts/viale_lato_citta.py`
Geometrie da OpenStreetMap (© OpenStreetMap contributors, ODbL): impronta 2013 del padiglione (cronologia del poligono 205843492),
recinzione del Parco Salvador Allende (way 913139320), ciclabile (ways 84393784/1209479964), asse di Viale Diaz, telecamera del varco
(`ref/osm/viale_lato_citta_pin.osm`). Nessuna geometria Google. Texture in `blender/textures/viale_lato_citta/`:
- **[SV]** `T_Viale_Pin_Intonaco_D/N/ORM` (1024, tile 2 m): dettaglio fine dal muro pieno del Pin in `ref/foto/vista/pin2.png` px (718,100)-(785,230)
  (sintesi a toppe), tinta portata a #D9A88E. Nessuna persona, targa o scritta.
- **[SV]** `T_Viale_Fotinia_D/N/ORM` (1024): foglie disegnate proceduralmente; colori campionati dalla siepe rossa di `pin.png` px (585,440)-(1470,498)
  (35 %, il resto palette rossa fissa) e verde scuro.
- **[SV]** `T_Viale_SiepeVerde_D/N/ORM` (1024): foglie procedurali; colori dalla siepe bassa di `pin3.png` px (650,528)-(1260,600) (50 %).
- **[SV]** `T_Viale_Magnolia_Chioma_D/N/ORM` (2048, masked): foglie ellittiche procedurali; colori dalla chioma delle magnolie di `pin4.png`
  px (1050,100)-(1560,560) senza cielo (35 %, il resto verdi fissi). `T_Viale_Magnolia_Corteccia` (512) procedurale.
- `T_Viale_Pin_Tetto_D/N/ORM` (1024) e `T_Viale_Recinzione_D/N/ORM` (1024, masked): procedurali, nessuna foto (forma da `pin.png`/`pin2.png`).
- `T_Viale_LatoCitta_Atlas_D/N/ORM` (2048): vetrate a telai bianchi, porte, vetrine, lanterne semaforiche, centralina, condizionatore,
  cartelli stradali generici, pannello del parco, cassonetto-insegna e targa: **tutto disegnato** (Canvas + font Windows Arial/Georgia),
  nessun pixel di foto. Testi **inventati**: "PARCO SALVADOR ALLENDE" (nome pubblico) con regolamento generico; nomi-parodia
  **"TERRAZZA OLIVONA"** (cassonetto sul tetto dell'annesso) e **"LA PUNTINA"** (targa tonda con puntina stilizzata) al posto delle
  insegne reali del locale; "ZONA TRAFFICO LIMITATO", "VARCO ATTIVO", "ECCETTO BICI" testi generici, nessun logo.
- Riuso senza modifiche: `T_Molo_Asfalto`, `T_Molo_Masselli` ([SV], vedi sopra), `T_Pav_Terra`, `T_Pav_Fascia`.

## Piazza Verdi (2026-11-28, geo-scout) — `ref/piazza_verdi.md`
- **Opera d'arte riprodotta: gli archi (portali) e le colonne a righe di Piazza Verdi sono un'opera di Daniel Buren** (con l'architetto
  Giannantonio Vannetti, inaugurata il 30.12.2016). **Riprodotta fedelmente per scelta dell'utente (2026-11-28)**, che se ne assume la
  responsabilità come per le texture [SV]. **Da ricontrollare prima di qualsiasi pubblicazione** (artista vivente; in Italia la libertà di
  panorama non copre le opere d'arte). Marca **[BUREN]** per ogni asset derivato (`SM_Verdi_Buren_*`).
- Palazzo delle Poste (Angiolo Mazzoni, 1933), Palazzo del Governo (Franco Oliva, 1928): architetture riprodotte come edifici della città.
- Foto di riferimento con licenza libera in `ref/foto/piazza_verdi/web/` (autori e licenze in `ref/foto/piazza_verdi/web/fonti.md`):
  Wikimedia Commons (Chabe01, WikiEgo7, Al*from*Lig, Valdivarino, Formkurve92, Davide Papalini, Jacopo Bertella: CC BY-SA 3.0/4.0;
  Tangopaso e autori ignoti: pubblico dominio) e Flickr (Puntin1969: CC BY 2.0; Stuart Smith: CC BY-SA 2.0). Per ora solo riferimento:
  se una texture ne deriva, va elencata qui con autore e licenza (CC BY-SA → texture rilasciata CC BY-SA).

## Piazza Verdi, tranche 1: suolo, facciate, Poste, fondali (blender-artist, 2026-11-28) — `blender/scripts/verdi_*.py`, `blender/piazza_verdi.blend`
Geometrie da OpenStreetMap (© OpenStreetMap contributors, ODbL; impronte e assi delle vie di `ref/piazza_verdi/piazza_verdi_osm_locale.geojson`)
e altezze in gronda/piede dal **DB Geotopografico NC5 Regione Liguria (CC BY 4.0)**. Nessuna geometria né texture Google.
**Nessun pixel delle foto di Piazza Verdi è nelle texture**: tutte le texture nuove in `blender/textures/piazza_verdi/` sono procedurali
(numpy); dalle foto libere di `ref/foto/piazza_verdi/web/` sono state lette **solo tinte e disegni** (uso come riferimento, quindi la
clausola share-alike delle foto CC BY-SA non si applica alle texture). Foto consultate per ogni texture:
- `T_Verdi_LastreScure_D/N/ORM` (2048, tile 4 m, lastre di basaltina 0,30 × 0,6-1,0 m): C1, C5 (Chabe01 CC BY-SA 4.0; WikiEgo7 CC BY-SA 4.0).
- `T_Verdi_Graniglia_D/N/ORM` (graniglia/calcestruzzo lavato chiaro): C1, C3, C10 (Chabe01 CC BY-SA 4.0; Formkurve92 CC BY-SA 3.0 de).
- `T_Verdi_Travertino_D/N/ORM` (tile 2 m, fasce, cordoli, gradoni, scalinate): C1, C3, C10.
- `T_Verdi_Calcestruzzo_D/N/ORM` (corsie bus rosato-beige): C3, C4 (Chabe01 CC BY-SA 4.0).
- `T_Verdi_Marciapiede_D/N/ORM` (lastroni di graniglia grigia 0,60 × 0,40): C3, C4.
- `T_Verdi_Intonaco_Salmone_D`, `T_Verdi_Intonaco_Rosso_D` (fronti A e C; N/ORM = `T_Garibaldi_Intonaco_N/ORM`): C4, F2 (Puntin1969 CC BY 2.0).
- `T_Verdi_BugnatoLiscio_Grigio_D` (Palazzo del Governo, C17) e `_Bruno_D` (Palazzo degli Studi, C3, C19): ricolorazione della luminanza di
  `T_Garibaldi_Bugnato_Crema_D` (procedurale), N/ORM = `T_Garibaldi_BugnatoLiscio_N/ORM`.
- `T_Verdi_TravertinoConci_D/N/ORM` (paramento delle Poste), `T_Verdi_Mattoni_D/N/ORM` (mattoni a vista), `T_Verdi_Coppi_D/N/ORM` (1024),
  `T_Verdi_Poste_D/N/ORM` (atlante 8 × 8 m: arcata con infisso a fasce, finestre, orologio a 12 tacche, finestre della torre, feritoia,
  bancomat giallo **generico senza marchio**, tasselli): disegni procedurali, proporzioni e tinte da C10 (Formkurve92 CC BY-SA 3.0 de) e C11
  (Davide Papalini CC BY-SA 3.0). La scritta "POSTE" in testo geometrico (nome storico del palazzo, nessun logo).
- Riuso senza modifiche dal kit Garibaldi: `M_Garibaldi_Dettagli` (finestre, persiane, vetrine, tende, insegne), `_Ringhiere`, `_Intonaco_*`,
  `_Bugnato_Grigio/_Crema`, `_Cubetti`, `_Asfalto` (crediti nella sezione Piazza Garibaldi).
- Insegne in testo geometrico con **nomi-parodia** (scheda §11): CAFFÈ TONDELLI, GELATERIA ARCHI E CONI, PASTICCERIA BIGNÈ DI BUREN,
  BANCA DEL SALVADANAIO, CASALONI PUNTO TIEPIDO, SCUOLA GUIDA FRIZIONE LIGURE, ASSICURAZIONI PARTICOLARI, MALIE DA FORNO; "PROVINCIA" sul
  Palazzo del Governo (iscrizione pubblica). Nessun marchio reale.
- Nessuna parte dell'opera di Daniel Buren è in questa tranche (portali e colonne rimandati alla tranche 2, marca [BUREN]).
- Ritocchi 2026-11-28: `T_Verdi_TravertinoConci_D/N/ORM` e `T_Verdi_Mattoni_D/N/ORM` rigenerate (procedurali; tinte, colature e conci letti
  da C10, Formkurve92 CC BY-SA 3.0 de, solo riferimento). Terreno dei fondali `SM_Verdi_Fondale_Veneto` e `_Chiodo`: **Copernicus DEM GLO-30**
  (`ref/dem/morin_local_30m.npy`; "produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018
  provided under COPERNICUS by the European Union and ESA; all rights reserved.") con le texture del fondale dell'isola `T_Fondale_Colline_*`
  (CORINE Land Cover 2018, vedi Dati geografici).

## Piazza Verdi, tranche 2: correzioni e opera di Daniel Buren (blender-artist, 2026-11-28) — `blender/scripts/verdi_buren.py`, `verdi_verde.py`
- **[BUREN]** `SM_Verdi_Buren_Portale` (24 istanze: 20 nei filari + 4 neri a righe), `SM_Verdi_Buren_Colonna` (2, microforate),
  `SM_Verdi_Buren_ColonnaVasca` (2, righe verdi), `SM_Verdi_Vasca_Centrale`: riproduzione **fedele** dell'opera di **Daniel Buren** (con
  G. Vannetti, 2010-2017) per **decisione dell'utente** del 2026-11-28, che se ne assume la responsabilità; **da ricontrollare prima di qualsiasi
  pubblicazione**. Misure e sequenze dalle foto dell'utente U1-U16 (scheda `ref/piazza_verdi.md` §5), solo come riferimento: **nessun pixel
  delle foto nelle texture o nei materiali dei portali**. Righe B/N `T_Verdi_Buren_Righe_D/N/ORM` (procedurale, 5 bande da 8,7 cm) e
  lamiera `T_Verdi_Buren_Microforata_D/N/ORM` (procedurale); tinte piene `M_Verdi_Buren_*` (blu/giallo campionati in U2, arancio/verde da C5
  e U1: solo misura del colore).
- **Texture [SV] ricavate da ritagli delle catture: nessuna** in questa tranche. Dalle catture U1, U2, U8, U10, U15 (Street View, deroga [SV]
  dell'utente) sono state **misurate solo le tinte medie** per tarare texture procedurali: `T_Verdi_LastreScure_D/N/ORM` rigenerata (più chiara,
  base ~(125,125,128), ~18 % di lastre beige/rosate; U1, U10), `T_Verdi_BugnatoLiscio_Sabbia_D` (Palazzo degli Studi beige-sabbia; U8, U15),
  `T_Verdi_Intonaco_CremaRosa_D` (fronte L; U5, U13), `T_Verdi_Tattile_D/N/ORM` (striscia tattile beige rigata, procedurale).
- `T_Verdi_Arancio_Chioma_D/N/ORM` (aranci amari `SM_Verdi_AranciaA/B`): **derivata dalla texture del progetto** `T_Albero_Latifoglia_Chioma`
  (`blender/textures/molo/`, vedi la sua voce) ricolorata, rimpicciolita e con frutti disegnati proceduralmente. Corteccia riusata
  `T_Albero_Platano_Corteccia`.
- Riusi da altre zone già in UEFN: `M_Morin_Prato` (prati del settore E, fioriere), `M_Garibaldi_Acqua` (vasche: acqua come mesh piatta, deroga
  già usata a Garibaldi).
- Insegne nuove in testo geometrico con nomi-parodia (scheda §11): PASTICCERIA / PASTICCERIA BIGNÈ DI BUREN su tende rosse, ELEGANZA IN PIAZZA,
  LA FARFALLA DI PIAZZA VERDI. Nessun marchio reale.

## Baracchino del pescatore su pontone (2026-11-28, blender-artist)
- Elemento **inventato** (non esiste nella Morin reale), scheda `ref/baracchino.md`. Script `blender/scripts/morin_baracchino.py`.
- Texture nuove, tutte **procedurali** (nessuna foto, nessun pixel Google o web), `blender/textures/baracchino/`:
  `T_Morin_Baracchino_D/N/ORM` (2048, atlante: insegna, lavagna, tendone a righe, scaffale interno, cassetta, rete, tinte) e
  `T_Morin_Baracchino_Tavole_D/N/ORM` (2048, perlinato bianco-azzurro scrostato, 2,8 m per ripetizione).
- Riuso: `T_Morin_Imbarco_Legno` (piano del pontone e della passerella), già elencata per l'imbarco.
- Testi dipinti nella texture con font di Windows: insegna **"ER BARACCHIN DE GIANNI"** (nome inventato in dialetto spezzino, decisione
  dell'utente 2026-11-28; Segoe Print Bold), lavagna dei prezzi in PILA (Ink Free). Nessun marchio; casse di munizioni e armi anonime.
- Nessun asset Poly Haven o Poly Pizza usato.

## Baracchino del noleggio di Gino + correzioni _v2 del baracchino di Gianni (2026-11-28 sera, blender-artist)
- Elemento **inventato**, scheda `ref/baracchino.md` §8-§9. Script `blender/scripts/morin_baracchino_noleggio.py` (riusa `morin_baracchino.py`).
- Texture nuove, tutte **procedurali** (nessuna foto, nessun pixel Google o web), `blender/textures/baracchino/`:
  `T_Morin_BaracchinoNoleggio_D/N/ORM` (2048, atlante: insegna "ER NOLEGGIO DE GINO", lavagna "NOLEGGIO IN PILA: MOTOSCAFO 80 · SURF 20 ·
  MOTO DA CROSS 40", tendone bianco-verde, scaffale con caschi/taniche/mute, pannello delle chiavi numerate, tinte dei prop) e
  `T_Morin_BaracchinoNoleggio_Tavole_D/N/ORM` (2048, perlinato bianco-verde scrostato). Font di Windows (Segoe Print Bold, Ink Free).
- Nessun marchio (caschi, tanica, tavola da surf anonimi). Nessun asset Poly Haven o Poly Pizza usato.

## Piazza Verdi non più "sospesa": città bassa e colline attorno alla piazza (2026-11-28 sera, blender-artist) — `blender/scripts/verdi_anello.py`
- `SM_Verdi_CittaBassa_*`: impronte degli edifici **OpenStreetMap** (© OpenStreetMap contributors, ODbL; `ref/dem/edifici_osm_footprint_1600m.json`,
  già in uso per il fondale dell'isola) entro 400 m dalla piazza reale; parchi, giardini, prati e filari da un estratto **Overpass del 28.11.2026**
  (© OpenStreetMap contributors, ODbL) salvato in `ref/piazza_verdi/osm_verde_anello.json`. Altezze da OSM o dal DSM Copernicus.
- Suolo e `SM_Verdi_Colline_*`: terreno dal **Copernicus DEM GLO-30** (nota obbligatoria già riportata in "Dati geografici": "produced using
  Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and
  ESA; all rights reserved."), compresso radialmente (profilo dell'orizzonte reale visto dalla piazza).
- Nessuna texture nuova: riuso di `T_Fondale_Colline_<settore>_D` e `T_Fondale_Facciata_D` (procedurali, fondale dell'isola),
  `T_Garibaldi_Asfalto`, `T_Morin_Prato`.
