# PLAN — Morin Rush (Passeggiata Costantino Morin)

Stato: `[ ]` da fare · `[~]` in corso · `[x]` fatto · `[!]` bloccato
Ogni fase ha un **cancello**: non si passa alla successiva finché non è superato.
Regole, paesaggio e metriche: vedi `CLAUDE.md`.

---

## Punto di ripresa (aggiornato 2026-11-19, fine seconda sessione)
**2026-12-01 - Sfide, documentazione (Task 6):** tre sfide pronte in editor (Morin Rush, Regata, Caccia alle ancore: hub, percorsi, ancore; Verse in
`verse/Progressione/challenge_*.verse`, build 0 errori). **Niente provato in gioco.** Dispositivi, regole, come aggiungere una sfida e **lista prove**
(prima: Regata dal volume in motoscafo, log "30 punti ancora", controllo pubblicazione con `BP_Sfide_Ancora`) in `docs/design_progressione.md`
("Sfide (2026-11-30)"); decisioni in `docs/decisioni.md` (2026-12-01). **Aperti da confermare:** cancellare i 4 `TMP_Sfide_*` e la cartella
`exports/sfide/SM_Sfide_Anello.fbm/`; boss danneggiati da un corridore invulnerabile; modalita prova disattivata durante una sfida.
**2026-12-01 - Sfide, Caccia alle ancore (Task 5):** `Sfide_Caccia` (12 ancore attive su 30, 90 s) con partenza `Sfide_Caccia_Partenza` dietro il gazebo
(4050, −9950), cartello, 30 volumi 2,56 × 2,56 × 2,5 m e 30 ancore `BP_Sfide_Ancora` (Blueprint `BuildingProp` = creative_prop) su camminamento (ai lati),
corridoi fra le palme e prato dei Giardini a Mare, X 13-250 m; Outliner `Gioco/Sfide/Caccia`. Build Verse 0 errori, salvato, attori 1174. Niente provato
in gioco. Dettagli `docs/uefn_arte.md` "Sfide: Caccia alle ancore"; cattura `docs/qa/uefn_sfide_caccia.png`.
**2026-12-01 - Sfide, posa (Task 4):** in editor `Sfide_Hub`, `Sfide_Rush` (9 tappe dal ponte al faro) e `Sfide_Regata` (10 anelli in acqua: pontili, ponte,
faro), cartelli e segnalini, Outliner `Gioco/Sfide/{Hub,Rush,Regata}`; mesh `SM_Sfide_Anello`/`SM_Sfide_Ancora` in `LaSpezia/Sfide`. Build Verse 0 errori,
salvato, attori 1111. Niente provato in gioco. Dettagli `docs/uefn_arte.md` "Sfide: Rush e Regata". **Aperti:** 4 temporanei `LaSpezia/_Temp/TMP_Sfide_*`
da cancellare con conferma; barche ormeggiate senza collisione (il motoscafo le attraversa).
**2026-11-30 - correzioni per console:** Gino, missioni (Nonna Pina e bacheche), Gianni e tastierino della modalita prova ora usano il popup nativo
(controller su console), modulo comune `popup_menu.verse` + 32 popup in `Gioco/Menu`; scrivania sopra la fontana di Garibaldi nascosta; la modalita prova non
ferma piu i progressi; 10 ripari in Piazza Garibaldi. Build Verse 0 errori, niente provato in gioco: lista prove in `docs/design_progressione.md`
("Menu col popup" > "Lista prove"). **Aperti:** 4 asset `LaSpezia/_Temp/TMP7_*` e `TMP_Popup_Prova` in `_Temp` da cancellare solo con conferma dell'utente;
addon Blender MCP su disco obsoleto (protocollo 17: il server MCP non risponde, si lavora con `blender -b`); Memory Calculation non misurata.

**Priorità (decisione dell'utente):** una mappa **il più simile possibile alla Spezia**, grafica **realistica per PC/console**.
La modalità di corsa (Fase 2) è rimandata; il tempo di corsa non è un criterio. Vedi CLAUDE.md §1.
**Ordine di lavoro voluto dall'utente, sempre:** modella → **importa in UEFN → verifica in sessione (utente) → commit e push**.

**Dove siamo** (tutto verificato in sessione dall'utente e pushato):
- Cancello 1 superato. Ora fissa alle 18, Acqua V2 a Z −100, costruzione Nessuno.
- Banchina (58 moduli a Z 0, bitte, scalette) e camminamento a lastre (tinta grigio-bruna).
- Fascia palme v3: **54 palme su filari allineati**, aiuole 3,6 × 3,0 m a terra, strisce chiare laterali + trasversale a metà fra le
  palme, cordolo 15 cm, 13 panchine (una ogni 2 palme, lato mare), 7 lampioni (ogni 4 palme), 8 coppie di tombini, gazebo con tetto
  a piramide fra la 2ª e la 3ª palma dal ponte. Dettagli `docs/uefn_arte.md` §11-12.
- Fondale v1: 8 settori di colline dal DEM Copernicus, tenda a 13 km, 12 blocchi città; foschia (override nebbia) e barriere sui
  bordi dell'acqua. Dettagli `ref/fondale.md`, `docs/uefn_fondale.md`.

**Prima cosa alla ripresa:** verificare che `blender` e `unreal-mcp` rispondano (`blender` usa `uvx --system-certs`).
Import in UEFN: SOLO il metodo di `docs/uefn_arte.md` §12 (ImportFile da zero in `_Temp` + `set_lod_from_static_mesh`;
mai reimport/sostituzioni: aprono finestre modali che bloccano l'editor e ruotano gli asset).

**Prossimi step proposti**
0. (in corso, sessione 3) Radice del molo/incrocio verso il ponte come nella foto `ref/foto/vista/inizio_passegiata_ristoranti_che_vanno_verso_il_ponte.png`
   (Street View, usabile anche per texture per deroga dell'utente, CLAUDE.md §5): strada di servizio, pavé, edifici bassi dei ristoranti con alberi dietro.
   - [x] (geo-scout) Scheda `ref/radice_molo.md` (2026-11-19): punto di presa, planimetria dell'incrocio e del molo, edifici A/B/C
     (un piano, 3,3-4 m), alberi 15-20 m, lampione a 2 globi (asset nuovo), confronto col progetto, texture [SV], proposta asset.
   - [x] (utente) Risposte D1, D2, D4, D8 in `ref/radice_molo.md` §7.1: Sirena c'è; nessuna segnaletica a terra; filari da X 20,4 con
     gazebo fra 2ª e 3ª palma (X ≈ 33,9); dehors completi; auto ignorate. D3, D5-D7 (foto) aperte: si procede con le stime.
   - [~] (blender-artist) Tranche 1: pavimenti (asfalto, masselli, angolo cubetti), edifici A1A2/A3/A4A5/C, tendone, lampione 2 globi,
     latifoglie A/B, pino domestico → `blender/arte_molo.blend`, `exports/molo/`.
   - [~] (blender-artist) Tranche 2: dehors (tavolini, sedie, ombrelloni, tettoie a righe), fioriere, Sirena stilizzata, lampioni alti, piccoli prop.
     Fatto il dehors del ristorante C (sotto); restano i dehors della fila A, Sirena, lampioni alti, piccoli prop.
   - [x] (blender-artist, 2026-11-20) **Ristorante dell'edificio C v2 + dehors a righe** (`blender/scripts/morin_ristorante_c.py`, `blender/arte_molo.blend`
     collezioni `MOLO_C_Kit` / `MOLO_C_Contesto`; texture `blender/textures/molo/T_Molo_RistoranteC_*` 2048 e `T_Molo_TendaRighe_*` 1024). 18 FBX in
     `exports/molo/` (LOD0 con UCX, LOD1/LOD2 con `bake_rotation`), posa `exports/molo/molo_posizioni_v2.csv` (32 righe, coordinate UE).
     Tri LOD0/1/2 e misure: `SM_Molo_Edificio_C_v2` 1.940/773/316 (4,84 × 17,52 × 4,85 m; finestre a griglia, porte-vetrate, vano del bancone,
     porta di servizio, copertina, canna fumaria, 3 clima, sfiati, 4 fioriere con verde sul tetto e verde che ricade, applique, pluviali,
     insegna "AL MUSCOLO STANCO"); `SM_Molo_DehorsRighe` 768/340/162 (3,39 × 12,22 × 3,04; 4 campate, tela bianca con mantovana a righe,
     prima campata nord bianca come in F3, tende laterali raccolte); `SM_Molo_SetLegno` 416/288/92 (1,2 × 1,72 × 0,86; tavolo + 4 sedie a
     sedute colorate); `SM_Molo_OmbrelloneLegno` 340/228/92 (Ø 2,77 × 2,92); `SM_Molo_CavallettoMenu` 68 (0,7 × 0,41 × 1,09);
     `SM_Molo_PalmaVaso` 406/258/162 (2,61 × 2,49 × 3,46). Bbox dei LOD entro lo 0,6 %; normali verificate con ray test dall'esterno
     (0 facce rovesciate; restano 1-3 impatti radenti sulle mantovane doppie), nessun ricalcolo globale. Confronto `docs/qa/arte_ristorante_c_v2.png`
     (foto F3 | render dalla camera F3 | vista ravvicinata). Deroghe e stime nel log decisioni (dehors sulla strada come in foto, corridoio ≥ 8,5 m).
   - [x] (uefn-builder, 2026-11-20 ~20:00) **Import ristorante C v2** fatto (`docs/uefn_arte.md` §42.E-I): 6 mesh × 3 LOD (tri = scheda), convessi = UCX,
     slot dei LOD rimappati, 2 MI e 6 texture nuove, 32/32 righe del CSV posate in `Arte/Molo/RistoranteC` (3 singoli + 8 HISM), `Arte_Molo_Edificio_C`
     v1 nascosto (non cancellato). Line trace: tutto con collisione; corsia libera X −210..740 (tavoli a yaw −92 sporgono 9 cm oltre X −230,
     cavalletto sul bordo); imbocco del ponte libero. 0 sporchi, 486/486 validi. Catture `docs/qa/uefn_ristorante_c_v2.png` (+ `_vicino`).
     Testo originale del task:
     (uefn-builder) **Import ristorante C v2**: le 6 mesh × 3 LOD (metodo §12: ImportFile in `_Temp` + `set_lod_from_static_mesh`), texture
     `T_Molo_RistoranteC_*` e `T_Molo_TendaRighe_*` (D sRGB, N Normalmap, ORM Masks) con `MI_Molo_RistoranteC` e `MI_Molo_TendaRighe` su
     `M_Morin_Master_PBR` (macro 0); slot fogliame → `MI_Albero_Latifoglia_Chioma`, fronde → `MI_Morin_PalmaA_Fronde`. Posa dal CSV v2: edificio e
     dehors in (0,0,0); HISM per `SM_Molo_SetLegno` (10), `SM_Molo_OmbrelloneLegno` (4), `SM_Molo_PalmaVaso` (7), fioriere del chiosco (5),
     `SM_Morin_PalmaA` (3); cavalletto singolo. **Nascondere** (non cancellare) l'attore di `SM_Molo_Edificio_C` v1. Verificare: nessun
     oggetto nel corridoio X −2,3 → 7,4 fra Y 12 e 42, imbocco del ponte libero, collisioni di montanti/tettoia/tavoli, normali in scena.
   - [x] (blender-artist, 2026-11-19) **Chiosco-bar + dehors v1** (scheda `ref/zona_parcheggio_chiosco.md` §3): `blender/arte_chiosco.blend`
     (contesto CTX_Contesto *linkato* da arte_molo.blend), script `blender/scripts/morin_chiosco.py`, texture `blender/textures/chiosco/`
     (2 atlanti 2048 D/N/ORM), 22 FBX in `exports/chiosco/` + `chiosco_posizioni_v1.csv` (39 righe, coordinate UE, quota Z 15 uu).
     Tri LOD0/1/2: Chiosco 2.776/1.288/100 · Ombrellone 894/304/126 · Fioriera 246/116/50 · TavoloSet 672/450/324 ·
     Tavolino 184/106/76 · Sedia 122/86/62 · Sgabello 168/144/68 · `SM_Pav_Chiosco` 8 (solo LOD0). Render `docs/qa/arte_chiosco_v1*.png`
     (confronti foto/render). Nome inventato "Chiosco del Golfo".
   - [x] (blender-artist, 2026-11-19) **Chiosco v2** (ritocchi approvati dall'utente, stessi nomi, FBX sovrascritti): ombrelloni con tela
     5 × 4 m e bordo a 2,36 m (910/304/126 tri), che coprono tutto il dehors; fioriere con vaso da 1 m e arbusti misti su card fino
     a 1,6-1,8 m in **3 varianti** `SM_Morin_Fioriera` 222/116/50, `SM_Morin_FiorieraB` 182/96/46, `SM_Morin_FiorieraC` 206/106/48;
     montanti crema da 12 cm, vetrine con 2 mensole e meno bottiglie (chiosco 2.776/1.288/100). 9 tavoli (prima 6) fra i pali.
     28 FBX, `chiosco_posizioni_v1.csv` riscritto (42 righe). Confronti `docs/qa/arte_chiosco_v2_confronto.png`, `_v2_dehors_confronto.png`.
   - [x] (blender-artist, 2026-11-19) **Blockout passeggiata v3**: `exports/blockout/SM_Blockout_Passeggiata_Pav_v3.fbx` (138 tri, 14 UCX;
     sorgente `blender/arte_pavimentazione.blend`, collezione `Blockout_Passeggiata_Pav_v3`, v2 intatta; backup
     `blender/arte_pavimentazione_pre_blockout_v3.blend`). Tolte le aiuole fra X 94,5 e 117,5 (Y 102-107 e 111-116). Ray test (griglia 0,25 m): nessuna
     superficie sopra il tassello del chiosco, suolo a lastre (Z 0) continuo sotto; fuori zona identica alla v2; bbox identica, posa (0,0,0).
   - [x] (uefn-builder, 2026-11-19 22:00-22:10) Import kit chiosco v2 e blockout v3 (`docs/uefn_arte.md` §16): 10 mesh, 6 texture 2048 e
     `MI_Morin_Chiosco`/`MI_Morin_Dehors` in `LaSpezia/Arte/Chiosco`; `SM_Blockout_Passeggiata_Pav_v3` in `LaSpezia/Blockout`. Posa dal CSV
     (42 righe) in Outliner `Arte/Chiosco`: 2 attori singoli + 6 HISM (ombrelloni 4, tavoli 9, sgabelli 5, fioriere 8/7/7).
     `Blockout_Passeggiata_v3` posato; **`Blockout_Passeggiata_v2` nascosto** (non cancellato: serve la conferma diretta dell'utente).
     Line trace: nessuna aiuola sopra il tassello, suolo continuo. Render `docs/qa/uefn_chiosco_v2.png`, `uefn_chiosco_v2_b.png`.
   - [x] (utente) Conferma per cancellare l'attore `Blockout_Passeggiata_v2` e l'asset `SM_Blockout_Passeggiata_Pav_v2`; pulizia dei 18 `TMPC_*` in `_Temp`. Fatto: cancellati il 2026-11-20 con conferma dell'utente (`docs/uefn_arte.md` §41).
   - [ ] (qa-tester) Prova in sessione del dehors: gradino del tassello (+15), passaggio fra tavoli e fioriere, collisione degli ombrelloni.
   - [x] (blender-artist, 2026-11-19) **Giardini a Mare v1: oleandri ad alberello + panchina lunga** (scheda `ref/zona_parcheggio_chiosco.md` §4,
     foto `prato con alberelli.png`): `blender/arte_giardini.blend` (copia di arte_chiosco.blend, contesto linkato), script
     `blender/scripts/morin_giardini.py`, texture `blender/textures/giardini/` (chioma 2048 RGBA con 2 quadranti bianchi e 2 rosa,
     fusto 1024). 9 FBX in `exports/giardini/`. Tri LOD0/1/2: `SM_Morin_OleandroAlberello_Bianco` e `_Rosa` 1.021/522/155
     (2,18 × 2,14 × 3,71 m, fusto 1,7 m con tutore, UCX solo sul fusto) · `SM_Morin_PanchinaLunga_Mod` 306/134/42 (4,0 × 0,45 × 0,45 m,
     M_Pav_Fascia riusato, UCX box). CSV `giardini_posizioni_v1.csv` (Blocco 1, X ≤ 250: 22 oleandri + 29 moduli panchina) e
     `giardini_posizioni_v1_blocco2.csv` (X > 250: 55 + 69). Oleandri Y 119,5 X 131-549 passo 5,5 m alternati, Z 0; panchina asse Y 101,7,
     Z +0,15, tratti X 122-178 / 183-227 / 233-249 (varchi del blockout v3). Confronto `docs/qa/arte_giardini_v1_confronto.png`.
   - [x] (blender-artist, 2026-11-19) **Giardini a Mare v2** (stessi nomi, FBX sovrascritti; texture chioma rigenerata): oleandri con
     chioma grande, schiacciata e a lobi, ciuffi sporgenti, card fitte, **due forme diverse** (Bianco 7 lobi, Rosa 8 lobi), fusto Ø 12→10 cm
     fino a 1,9 m, più fiori, rosa fucsia. Tri LOD0/1/2: Bianco 2.694/1.309/427 (3,72 × 3,37 × 4,13 m), Rosa 2.734/1.335/427
     (3,21 × 3,35 × 4,05 m). Panchina: lastra 7 cm, pilastrini 14 cm ogni 1,0 m, 372/164/52 tri. CSV invariati (posizioni uguali).
     Confronto `docs/qa/arte_giardini_v2_confronto.png`. Bordura di bosso **non fatta**: disposizione delle aiuole nel prato non chiara.
   - [x] (blender-artist, 2026-11-19) **Blockout passeggiata v4**: `exports/blockout/SM_Blockout_Passeggiata_Pav_v4.fbx` (128 tri, 13 UCX,
     solo LOD0, posa (0,0,0), bbox uguale alla v3 salvo Z max 0,40); sorgente `blender/arte_pavimentazione.blend`, collezione
     `Blockout_Passeggiata_Pav_v4` (v3 intatta; backup `blender/arte_pavimentazione_pre_blockout_v4.blend`). Tolta la `SiepeLimite`;
     aiuole da X 117,5 (Y 102-107 e 111-116) abbassate a Z +0,05 (prato provvisorio, `M_Blockout_Verde`); a X < 94,5 invariate.
     Ray test 0,5 m su X 0-250, Y 62-118 (visivo e UCX): stessi identici punti scoperti della v3 (516, fuori dal bordo del blockout), nessun buco nuovo.
   - [x] (uefn-builder, 2026-11-19 22:47) Import kit giardini v2 e blockout v4 (`docs/uefn_arte.md` §17): 3 mesh in `LaSpezia/Arte/Giardini`
     (tri LOD0/1/2 Bianco 2.694/1.309/427, Rosa 2.734/1.335/427, panchina 372/164/52; 1 UCX ciascuna, fusto/box), 6 texture,
     `MI_Morin_Oleandro_Chioma` (master masked two-sided) e `MI_Morin_Oleandro_Fusto`; HISM `Arte_Giardini_OleandriBianco` 11,
     `_OleandriRosa` 11, `_Panchine` 29 (solo CSV Blocco 1). `Blockout_Passeggiata_v4` posato, **`Blockout_Passeggiata_v3` nascosto**
     (non cancellato). Line trace X 117-250 m: suolo continuo (prato +5, fascia +15), nessuna siepe, panchine su fascia +15.
     Validazione 222/222, 0 errori, 10 avvisi noti. Render `docs/qa/uefn_giardini_v2.png`, `_b.png`.
   - [x] (utente) Conferma per cancellare gli attori nascosti `Blockout_Passeggiata_v2`/`_v3`, le loro mesh e i 6 `TMPG_*` in `_Temp`. Fatto: cancellati il 2026-11-20 con conferma dell'utente (`docs/uefn_arte.md` §41).
   - [ ] (qa-tester) Prova in sessione: panchina lunga (sedersi/saltarci), passaggio tra gli oleandri, gradino fascia +15 → prato +5.
   - [ ] (geo-scout/utente) Disposizione delle aiuole geometriche con bordura di bosso nel prato (foto in pianta o vista aerea), poi
     `SM_Morin_BorduraBosso_Mod` (blender-artist).
   - [ ] (utente) Verificare [S]: altezza oleandri (~4 m), passo 5,5 m, posizione e varchi della panchina, tutore presente o no.
   - [x] (blender-artist, 2026-11-19) **Vista verso la città v1: prato, aiuole, Viale Italia, palazzi** (foto `prato con alberelli.png`):
     `blender/arte_viale.blend` (copia di arte_giardini.blend + fondale linkato per il render), script `blender/scripts/morin_viale.py`,
     texture `blender/textures/viale/`. 25 FBX in `exports/viale/`, CSV `exports/viale/viale_posizioni_v1.csv` (107 righe, coordinate UE).
     Tri LOD0/1/2 e dimensioni LOD0: `SM_Morin_Prato_Giardini` 48 (pezzo unico, 132,5 × 18,95 m, Z +0,08, UCX fino a Y 118) ·
     `SM_Morin_Aiuola_Bosso` 76/40/28 (12 × 3 × 0,36 m, UCX box; 8 istanze Y 110) · `SM_Viale_Italia_Strada` 88/80/32 (modulo 19 × 24,15 m,
     7 istanze X 117-250, origine Y 120,85) · `SM_Morin_Auto_A/B/C` 324/204/124 (3,95/4,35/4,45 × 1,76-1,84 × 1,45-1,64 m; 41 istanze
     in sosta a Y 122,15 e 137,45) · `SM_Fondale_Palazzo_A` 2.264/878/22 (21,2 × 19,2 × 26,9 m), `_B` 2.740/1.186/22 (25,7 × 19,6 × 26,8 m),
     `_C` 1.940/754/22 (21,2 × 17,2 × 22,8 m); 13 istanze sui fronti OSM (Y 206-208 e 253-266). Alberi dei Giardini pubblici nel CSV con
     asset già in UEFN: 24 tra `SM_Albero_LatifogliaA/B` e `SM_Morin_PinoDomestico` + 13 `SM_Morin_PalmaA` (Y 147-200).
     Materiali: `M_Morin_Prato`, `M_Morin_Bosso`, `M_Viale_Segnaletica`, `M_Morin_Auto`, `M_Fondale_Palazzo_A/B/C` (nuovi) + riuso
     `M_Molo_Asfalto`, `M_Pav_Fascia`. Blockout nuovo `exports/blockout/SM_Blockout_Fondale_v3.fbx` (417 tri, 43 UCX; v2 557/57;
     sorgente `blender/blockout_blocco1.blend` collezione `Blockout_Fondale_v3`, backup `blockout_blocco1_pre_fondale_v3.blend`).
     Confronto `docs/qa/arte_viale_v1_confronto.png` (camera `CAM_Viale_F1` a X 221,8, Y 93,4).
   - [x] (uefn-builder, 2026-11-19 23:14-23:22 ora locale) Import vista città v1 (`docs/uefn_arte.md` §18): 9 mesh (`Arte/Viale`,
     `Arte/Fondale/Palazzi`) + `Blockout/SM_Blockout_Fondale_v3`, 21 texture, 8 MI; tri e LOD come da report (Prato 48, Aiuola 76/40/28,
     Strada 88/80/32, Auto 324/204/124, Palazzi 2.264/878/22 · 2.740/1.186/22 · 1.940/754/22, Fondale_v3 417 con 43 convessi).
     13 HISM + 1 attore in Outliner `Arte/Viale` (107 istanze dal CSV; alberi e palme dei Giardini pubblici con gli asset esistenti),
     `Blockout_Fondale_v3` posato, **`Blockout_Fondale_v2` nascosto** (non cancellato). Strada, auto, palazzi e alberi oltre la barriera
     senza collisione. Slot Verde di `SM_Blockout_Fondale_v3` su **`MI_Morin_Prato_Mondo`** (proiezione mondo: le UV del blockout sono nulle).
     Trace: prato +8 continuo su X 117,5-250 m / Y 102-118 m. Validazione 278/278, 0 errori, 11 avvisi (10 noti + "un solo LOD" sul Fondale_v3).
     Render `docs/qa/uefn_viale_v1.png` (camera F1).
   - [x] (utente) Conferma per cancellare `Blockout_Fondale_v2` (nascosto), la sua mesh e i 16 `TMPV_*` in `_Temp`. Fatto: cancellati il 2026-11-20 con conferma dell'utente (`docs/uefn_arte.md` §41).
   - [x] (blender-artist, 2026-11-20) **Correzioni Viale v1** (decisioni.md 2026-11-20): (1) palazzi X 330/357,5 e latifoglia X 333 stanno già
     sul terreno `SM_Fondale_Colline_N` (Z 0..+1,29 sotto le impronte, ray test): nessun suolo nuovo, Palazzo_06 (B) alzato a Z +1,154 m;
     (2) strada +4 moduli a NE (X 250-326) e +6 a SO (X 3-117, davanti al parcheggio), +50 auto in sosta; (3) il "cubo bianco" è l'isola/UCX
     **30** di `SM_Blockout_Fondale_v3_Edifici` (X 197,9-201,9, Y 151,7-155,6, h 4,2 m), tolta con la **36** (X 97,6-101,1, Y 167,6-173,6) in
     `exports/blockout/SM_Blockout_Fondale_v4.fbx` (397 tri, prima 417; 41 UCX, prima 43; collezione `Blockout_Fondale_v4` in
     `blender/blockout_blocco1.blend`, backup `blockout_blocco1_pre_fondale_v4.blend`). CSV nuovo `exports/viale/viale_posizioni_v2.csv`
     (167 righe; v1 intatto). Tangenti degeneri: non toccate.
   - [x] (uefn-builder, 2026-11-20 04:28-04:40 ora locale) Viale v2 (`docs/uefn_arte.md` §19): HISM di `Arte/Viale` = CSV v2 (167 righe,
     confronto per posizione): +10 moduli strada (17), +13/+21/+16 auto A/B/C (26/34/31, senza collisione), Palazzo_06 a Z 115,4; nessun duplicato.
     `Blockout_Fondale_v4` posato (slot Verde → `MI_Morin_Prato_Mondo`), **`Blockout_Fondale_v3` nascosto** (non cancellato).
   - [x] (utente) Conferma per cancellare `Blockout_Fondale_v3` e `Blockout_Passeggiata_v4` (nascosti), le loro mesh e i 12 `TMPP_*` in `_Temp`. Fatto: cancellati il 2026-11-20 con conferma dell'utente (`docs/uefn_arte.md` §41).
   - [x] (blender-artist, 2026-11-20) **Parcheggio iniziale v1** (X 20-95 m, `ref/zona_parcheggio_chiosco.md` §1): `blender/arte_parcheggio.blend`
     (copia di arte_viale + molo e blockout v5 collegati), script `blender/scripts/morin_parcheggio.py`, texture `blender/textures/parcheggio/`
     (asfalto 2048 [SV], cartelli 512, new jersey 1024). 19 FBX in `exports/parcheggio/`, CSV `exports/parcheggio/parcheggio_posizioni_v1.csv`
     (54 righe, coordinate UE). Tri LOD0/1/2: `SM_Parcheggio_Asfalto` 153 (pezzo unico in coordinate di progetto, posa 0,0,0; 86 × 18,85 m,
     asfalto Z +0,02, cordolo +0,15, aiuola +0,12/+0,14; 6 UCX box fino a Y 118) · `SM_Morin_CartelloP` 78/50/20 (0,6 × 2,7 m) ·
     `SM_Morin_CartelloDivieto` 154/94/48 · `SM_Morin_NewJersey` 54/26/18 (2,0 × 0,61 × 0,81 m, UCX convesso) ·
     `SM_Morin_Auto_A/B/C_Col` 324/204/124 (mesh delle auto del viale + 2 UCX box). Istanze: 40 auto `_Col` (in linea Y 103,6 e 112,3,
     pettine Y ~119), 4 cartelli, 3 new jersey (Y 80,6), 6 latifoglie A/B (Y 115,1, aiuola rialzata). Nuovo blockout
     `exports/blockout/SM_Blockout_Passeggiata_Pav_v5.fbx` (98 tri, 10 UCX; tolte le aiuole a X < 94,5; sorgente `arte_pavimentazione.blend`,
     collezione `Blockout_Passeggiata_Pav_v5`, backup `arte_pavimentazione_pre_blockout_v5.blend`). Confronto `docs/qa/arte_parcheggio_v1_confronto.png`.
   - [x] (uefn-builder, 2026-11-20 04:28-04:40 ora locale) Import parcheggio v1 + `SM_Blockout_Passeggiata_Pav_v5` (`docs/uefn_arte.md` §19):
     7 mesh in `Arte/Parcheggio` (Asfalto 153 · CartelloP 78/50/20 · CartelloDivieto 154/94/48 · NewJersey 54/26/18 · Auto_A/B/C_Col 324/204/124,
     2 convessi), 9 texture, 3 MI nuove (`MI_Parcheggio_Asfalto`, `MI_Morin_Cartelli`, `MI_Morin_NewJersey`); 1 attore + 8 HISM in Outliner
     `Arte/Parcheggio` (53 istanze, collisione Query Only come il resto). `Blockout_Passeggiata_v5` posato, **`Blockout_Passeggiata_v4` nascosto**.
     Trace X 20-95 m / Y 100-118 m: asfalto +2, aiuola alberi +14, nessun buco, nessun blockout sopra, salti max 16 cm. Validazione 310/310,
     0 errori, 12 avvisi (11 noti + "un solo LOD" sul Fondale_v4). Render `docs/qa/uefn_parcheggio_v1.png` (camera `CAM_Park_F1`).
   - [x] (orchestratore/utente) Problemi del parcheggio v1 (§19): fila a pettine (Y ~119) dentro `Barriera_LatoCitta` (Y 118,0-120,6);
     `NewJersey_00` (6200, −8060) sopra la bitta 3 (6200, −8052,7) — **corretto nel CSV v2** (X 6070). 2026-11-20: barriera spostata
     davanti al parcheggio (vedi sotto, `docs/uefn_arte.md` §20).
   - [x] (blender-artist, 2026-11-20) **Auto v2 + parcheggio CSV v2 + viale CSV v3**: script `blender/scripts/morin_auto_v2.py`
     (in `blender/arte_parcheggio.blend`, collezione `AUTO_v2_Kit`; backup `arte_parcheggio_pre_auto_v2.blend`), texture
     `blender/textures/auto/T_Morin_Auto_v2_D/N/ORM` (2048, atlante 3 × 3 modello × colore), materiale `M_Morin_Auto_v2`.
     54 FBX in `exports/auto/`: `SM_Morin_Auto_{A,B,C}_v2_<Colore>` e `SM_Morin_Auto_{A,B,C}_Col_v2_<Colore>` (+ `_LOD1/_LOD2`; i `_Col`
     LOD0 con 2 UCX box scocca + abitacolo). Colori: A Bianco/Rosso/Azzurro, B GrigioScuro/Argento/Arancio, C Nero/BluScuro/BiancoPerla.
     Tri LOD0/1/2: A 1.804/812/260 (3,95 × 1,74 × 1,50 m, 2,12 con specchietti), B 1.844/840/260 (4,35 × 1,82 × 1,64),
     C 1.844/840/276 (4,45 × 1,78 × 1,47). CSV: `exports/parcheggio/parcheggio_posizioni_v2.csv` (colonne in più `pitch,roll`;
     auto v2 `_Col`, 7 pini domestici al posto delle 6 latifoglie, `NewJersey_00` a X 6070) e `exports/viale/viale_posizioni_v3.csv`
     (posizioni della v2, auto v2). Confronto `docs/qa/arte_auto_v2_confronto.png`. Decisioni in `docs/decisioni.md` (2026-11-20).
   - [x] (uefn-builder, 2026-11-20 ~04:50-05:05 ora locale) Import auto v2 e ripopolamento (`docs/uefn_arte.md` §20): 18 mesh in
     `Arte/Auto` (3 LOD, Nanite off, UCX 2 box solo sulle `_Col`, convesso automatico tolto dalle altre), 1 set texture
     `T_Morin_Auto_v2_D/N/ORM` 2048 + `MI_Morin_Auto_v2` condivisa (nessun duplicato: FBX importati senza materiali/texture).
     Parcheggio: 9 HISM `Arte_Parcheggio_Auto{A,B,C}_Col_v2_<Colore>` (40 istanze) + `Arte_Parcheggio_Pini` (7, pitch dal CSV);
     `NewJersey_00` a (6070, −8060). Viale: 9 HISM `Arte_Viale_Auto{A,B,C}_v2_<Colore>` (91, No Collision).
     **Nascosti, non cancellati:** `Arte_Parcheggio_AutoA/B/C_Col`, `Arte_Parcheggio_LatifogliaA/B`, `Arte_Viale_AutoA/B/C`.
     Barriera lato città spezzata in 5 device (`Barriera_LatoCitta` X 10624..31104, `_SO` X −3510..1610, `_Parcheggio` Y −12441..−12185
     su X 1536..10752, raccordi `_RaccordoSO`/`_RaccordoNE`): fila a pettine e asfalto ora giocabili, catena senza varchi.
     Salvataggio 05:03 (91 pacchetti), validazione 368/368, 0 errori, 12 avvisi noti. Render `docs/qa/uefn_parcheggio_v2.png`.
   - [ ] (qa-tester) In sessione: le barriere nuove bloccano davvero (in modalità Crea non hanno collisione, verificate solo dai bounds);
     (risolto 2026-11-20: le 13 auto del viale davanti al parcheggio spostate negli HISM `_Col_v2`, ora solide; §20)
   - [x] (uefn-builder, risolto: LODBias 1 → 0 sulle texture auto v2, §20) Auto v2 in scena: tetti e cofani molto chiari/lattiginosi con la luce delle 18 (riflesso del cielo?), mentre la
     miniatura dell'asset è corretta; valutare `Roughness_Mult` di `MI_Morin_Auto_v2`.
   - [x] (blender-artist, 2026-11-20) **Luci auto v2**: `blender/textures/auto/T_Morin_Auto_v2_E.png` (2048, stesse UV dell'atlante;
     nero ovunque, fari anteriori bianco caldo, fanali posteriori rosso, nessuna luce arancione). Generata da `morin_auto_v2.make_emissive()`
     (verifica: `build_material_luci()`). Mesh e FBX invariati. Render `docs/qa/arte_auto_v2_luci.png`.
   - [ ] (uefn-builder) Importare `T_Morin_Auto_v2_E` e creare una MI dedicata alle auto in movimento (es. `MI_Morin_Auto_v2_Luci`,
     E → Emissive, intensità da tarare al tramonto); le auto parcheggiate restano su `MI_Morin_Auto_v2`.
   - [x] (uefn-builder, 2026-11-20 05:25) LODBias 0 sulla selezione dell'utente (~100 MiB): 30 texture `T_Pav_*`, `T_Banchina_Ghisa/Paramento_*`,
     palme, chiosco e dehors. Le altre 30 restano a 1 (Ciglio v1, oleandro chioma, prato, fregio, molo, asfalto parcheggio, chiome alberi).
     Totale stimato texture del progetto **192-233 MiB** (prima 110-133), sotto la soglia di 245. Salvato, validazione 393/393. §21.
   - [ ] (utente/geo-scout) Verificare [S] del parcheggio: larghezza corsia (6,25), seconda fila a pettine dietro gli alberi, senso unico,
     posizione dei cartelli e dei new jersey, lampione a due globi affiancati (non modellato).
   - [x] (blender-artist, 2026-11-20) **Incrocio Viale Italia / strada del molo / parcheggio v1 + parcheggio a pettine v3**
     (foto `vissta_entrata_parcheggio_e_passeggiata_da_viale_italia.png`): `blender/arte_incrocio.blend` (copia di arte_parcheggio, molo
     collegato), script `blender/scripts/morin_incrocio.py`, texture `blender/textures/incrocio/` (atlante prop 1024, fiori 1024 RGBA, edificio 1024,
     procedurali). 28 FBX in `exports/incrocio/` + `exports/parcheggio/SM_Parcheggio_Asfalto_v2.fbx`. Tri LOD0/1/2: Dissuasore 182/130/54 (1 UCX),
     Semaforo 214/104/54 (2 UCX), CartelloPrecedenza 56/50/14 (1), CartelloObbligoDestra 100/70/28 (1), Scooter 440/276/180 (2),
     Viale_Spartitraffico_Fiori 82/58/46, Viale_Italia_Incrocio 256/254/128, Molo_DehorsVetrato 2.496/1.579/246 (7 UCX),
     Fondale_EdificioVetrate 44/44/10; Viale_Incrocio_Marciapiede 27 (2 UCX); Parcheggio_Asfalto_v2 173 (6 UCX). CSV nuovi:
     `exports/incrocio/incrocio_posizioni_v1.csv` (56), `exports/viale/viale_posizioni_v4.csv`, `exports/parcheggio/parcheggio_posizioni_v3.csv`
     (fila lato città a pettine 60°, 18 auto; pini a Y 116,35). Confronti `docs/qa/arte_incrocio_v1_confronto.png`, `arte_parcheggio_v3_confronto.png`.
     Risolve la nota "cordolo che attraversa l'innesto" e il primo piano a lastre X 10-20 / Y 114-118 (ora marciapiede in masselli).
   - [x] (uefn-builder, 2026-11-20 ~09:40-09:55) Import incrocio v1 + parcheggio v3 (`docs/uefn_arte.md` §23): 11 mesh in `Arte/Incrocio`
     e `Arte/Parcheggio` (3 LOD dove previsti, Nanite off, UCX come da Blender, convesso automatico tolto da spartitraffico, modulo viale ed
     edificio), 9 texture 1024 LODBias 0, `MI_Incrocio_Props`, `MI_Fondale_EdificioVetrate` (PBR), `MI_Viale_Fiori` (master masked two-sided
     delle chiome). Outliner `Arte/Incrocio`: 9 HISM (spartitraffico 22, dissuasori 8, semafori 4, scooter 6, cartelli 1+1+2 P, platani 5+4)
     + marciapiede, dehors vetrato, edificio. Viale: `Viale_Strada_SO_00` tolta dall'HISM e ricreata in `Arte_Viale_Incrocio`,
     `Viale_Strada_SO_m1` aggiunta, `Auto_065` tolta (viale = CSV v4, 0 mancanti/duplicati). Parcheggio: `Arte_Parcheggio_Asfalto_v2` posato,
     9 auto `ParkAuto_010-018` tolte, 18 a pettine aggiunte, pini e `Cartello_P_01` spostati; HISM = CSV v3 (0 mancanti/duplicati).
     **Nascosti, non cancellati:** `Arte_Molo_Tendone`, `Arte_Parcheggio_Asfalto`. Verifiche a trace, salvataggio, validazione 460/460.
     Render `docs/qa/uefn_incrocio_v1.png` (FOV 150), `uefn_parcheggio_v3.png`.
   - [x] (blender-artist, 2026-11-20) UCX estesi a tutta l'impronta visibile, **asset nuovi** (v1/v2 intatte):
     `exports/incrocio/SM_Viale_Incrocio_Marciapiede_v2.fbx` (27 tri, 1 UCX convesso pentagonale X 9,55-20, Y 113,75-120,85, Z −0,30..0,15,
     smusso compreso) e `exports/parcheggio/SM_Parcheggio_Asfalto_v3.fbx` (173 tri, 6 UCX: box fino a Y 120,85 + convesso triangolare sullo
     smusso NE X 95-106). Posa (0,0,0), geometria visibile identica. Inoltre: `SM_Molo_DehorsVetrato_v2` (+LOD1/LOD2, 3.168/1.579/366 tri,
     7 UCX): vetro nello slot separato `M_Molo_Vetro` (in UEFN: materiale Translucent o Masked), 6 tavoli interni con 4 sedie al LOD0
     (anche al LOD2 i tavoli); `exports/parcheggio/parcheggio_posizioni_v4.csv` (asfalto v3, `Pino_04` yaw −10 / pitch −4: fusto dentro
     l'aiuola Y 115,86-116,57); battello a X 66,56 (`BATT_POS`, `arte_imbarco.blend`, `imbarco_posizioni_v1.csv` = UEFN 6656).
     Backup: `blender/arte_incrocio_pre_fix_ucx.blend`, `arte_imbarco_pre_fix_battello.blend`, `scripts/*_pre_fix_*.py.bak`.
   - [x] (uefn-builder, 2026-11-20 ~10:00-10:10) Import marciapiede v2, asfalto v3, dehors v2 (`docs/uefn_arte.md` §24): attori
     `Arte_Incrocio_Marciapiede_v2`, `Arte_Parcheggio_Asfalto_v3`, `Arte_Incrocio_DehorsVetrato_v2` a (0,0,0); **nascosti, non cancellati**
     `Arte_Incrocio_Marciapiede`, `Arte_Parcheggio_Asfalto_v2`, `Arte_Incrocio_DehorsVetrato`. Vetro: nuovo master `M_Morin_Master_Vetro`
     (Translucent, two-sided, Volumetric Directional, PS 385 istr.) + `MI_Molo_Vetro`. `Pino_04` aggiornato (yaw −10, pitch −4).
     Trace: marciapiede 100 % OK, nessun buco; **asfalto v3: smusso NE senza collisione** (vedi voce sotto). Validazione 467/467.
     Render `docs/qa/uefn_incrocio_v2.png`.
   - [x] (blender-artist, 2026-11-20) `SM_Parcheggio_Asfalto_v3`: il convesso dello smusso NE (coordinate Blender, m) ha il vertice a (95; 113,50) ma la superficie
     visibile parte da (95; 102,25) → triangolo X 95-106 / Y 102,25-120,85 visibile a Z +0,02 senza collisione propria (sotto c'è il blockout a Z 0,
     piedi 2 cm dentro). Allineare il convesso alla diagonale visibile (95; 102,25)-(106; 120,85). Fatto: `SM_Parcheggio_Asfalto_v4` (voce sotto).
   - [ ] (qa-tester) In sessione: marciapiede dell'incrocio, dehors vetrato (entrata, tetto), corsia del parcheggio, auto a pettine solide.
   - [ ] (utente/geo-scout) Verificare [S] dell'incrocio: posizione del semaforo grande e dei cartelli (spartitraffico di fronte allo sbocco),
     varco dello spartitraffico, dissuasori, angolo dei posti a pettine (60° o 90°), edificio con vetrate (area OSM 205843492).
   - [ ] (utente/geo-scout) Verificare [S]: sezione del viale (sosta lato giardini, spartitraffico, sosta lato città, strisce bianche o blu),
     senso di marcia, disegno delle aiuole di bosso, densità degli alberi dei Giardini pubblici.
   - [x] (uefn-builder, 2026-11-20 ~10:15-10:30) **Viale Italia senza sosta + traffico finto** (decisione dell'utente 2026-11-20,
     `docs/uefn_arte.md` §25): 9 HISM `Arte_Viale_Auto*_v2_*` (78) **nascosti** (§14); 12 istanze del viale tolte dagli HISM
     `Arte_Parcheggio_Auto*_Col_v2_*` (trasformazioni annotate, la 13a `Auto_065` era già tolta al §23): parcheggio = CSV v4 (49/49).
     Trace Y −12100..−14000: nessuna auto in sosta (solo i musi delle auto a pettine del parcheggio fino a Y −12175).
     Traffico: 14 `Arte_Viale_Traffico_00-13` (FortStaticMeshActor Movable, No Collision, `MI_Morin_Auto_v2_Luci`) animati da
     `Arte/Viale/LS_Viale_Traffico` (60 s, loop) col device `Device_Cinematica_TrafficoViale` (autoplay, loop, tutti, sempre).
     Fari: `T_Morin_Auto_v2_E` + master `M_Morin_Master_PBR_Emissive` + `MI_Morin_Auto_v2_Luci` (intensità 4). Audio: **nessun suono
     di traffico/clacson consentito** (vedi sotto). Validazione 471/471, 0 errori. Render `docs/qa/uefn_viale_traffico.png`, `_fari.png`.
   - [ ] (qa-tester / utente) **In sessione**: la sequenza parte da sola e gira in loop per tutti; le auto si muovono fluide (nessuno scatto
     a Viale visibile), compaiono a X −150 m e spariscono a X +330 m senza farsi notare; fari leggibili al tramonto; costo (14 attori mobili).
   - [ ] (utente) **Audio del viale:** servono file esterni (WAV): 1 loop di traffico cittadino lontano (≥ 60 s, senza voci) e 4-6 clacson
     brevi lontani. Fonti CC0: Freesound (filtro licenza CC0), Sonniss GDC bundle (royalty-free). Con i file: import con SoundWaveToolset,
     poi `Device_Audio_TrafficoViale_SO` (già piazzato, audio vuoto) + 1-2 Audio Player per i clacson. Nessun download fatto.
     - [x] (blender-artist, 2026-11-20) **Audio elaborato in Blender** (VSE + mixdown, `docs/CREDITS.md` §Audio): originali in
       `exports/audio/originali/`; finali WAV PCM 16 bit 48 kHz, picco −6,0 dBFS: `A_Viale_TrafficoLontano_Loop.wav` 60,00 s stereo
       (0-60 s + crossfade equal-power 2 s, giunzione verificata: correlazione 0,99999 con la sorgente), `A_Viale_Clacson_01..06.wav`
       mono 0,85 / 1,55 / 0,50 / 2,00 / 0,70 / 0,60 s, fade-out ~50 ms. Nessun transitorio isolato nel loop; due passaggi di veicoli
       vicini (~+20 dB sul fondo) a **14-19 s** (picco 17 s) e **39-44 s** (picco 42 s).
     - [ ] (utente) Ascoltare il loop (14-19 s e 39-44 s) e i 6 clacson; poi (uefn-builder) import e device audio.
     - [x] (uefn-builder, 2026-11-20 ~11:10, `docs/uefn_arte.md` §26) Audio importato in `LaSpezia/Audio/` (7 SoundWave, il loop con
       Looping). `Audio_Viale_BrusioTraffico` (AmbientSound) = loop, auto-activate, volume 0,3, box 180 × 9 × 6 m + falloff lineare 80 m.
       Clacson: l'Audio Player non ha né casualità né intervalli → tracce Audio nella sequenza `LS_Viale_Traffico` (già in loop col device
       `Device_Cinematica_TrafficoViale`), legate alle auto: 3,0 s Clacson_03 + 3,65 s Clacson_06 (auto 12), 19 s Clacson_01 (auto 00),
       41 s Clacson_04 (auto 08) → intervalli 16 / 22 / 22 s, ripetuti ogni 60 s; attenuazione `ATT_Viale_ClacsonLontano` (sfera 15 m +
       120 m lineare), volume 0,45. Clacson_02 e _05 non usati. `Device_Audio_TrafficoViale_SO`: audio = Clacson_01, nessuna riproduzione
       automatica (inerte, pronto per Verse). Traffico riallineato ai centri corsia v2 (Y −12380 / −12860 / −13375 / −13685).
     - [ ] (utente / qa-tester) **In sessione:** il brusio si sente dalla passeggiata come sottofondo? I clacson suonano, lontani e legati
       alle auto? Il loop non ha stacchi? Se le tracce Audio delle cinematiche non suonano in UEFN: piano B Timer device + Audio Player,
       oppure Verse (casualità vera tra i 6 clacson).
   - [x] (blender-artist, 2026-11-20) **Via il marciapiede all'incrocio** (richiesta dell'utente, `ref/foto/ToFIX/Immagine 2026-11-20 104227.png`;
     `docs/decisioni.md`). Sorgente `morin_incrocio.py` (`build_via_marciapiede`, `ucx_ray_test_via_marciapiede`, `export_via_marciapiede`,
     `build_incrocio(..., varco)`); backup `blender/arte_incrocio_pre_via_marciapiede.blend`, `scripts/morin_incrocio_pre_via_marciapiede.py.bak`.
     Asset nuovi, posa (0,0,0) i primi due, posa del modulo gli altri:
     - `exports/incrocio/SM_Viale_Incrocio_Asfalto.fbx`: 100 tri, 13,4 × 7,1 × 0,30 m (X 6,6-20, Y 113,75-120,85; strisce dell'imbocco del
       molo X 6,6-9,45 comprese), asfalto a Z +0,02 `M_Molo_Asfalto`, base tonda del `Semaforo_02` (Ø 0,7, h 0,15, `M_Pav_Fascia`),
       segnaletica `M_Viale_Segnaletica`. 2 UCX: box X 9,55-20 × Y 113,75-120,85 (Z −0,30..0,02) + convesso della base.
     - `exports/molo/SM_Molo_Pav_Strada_v2.fbx`: 22 tri, 17,5 × 35 m, = v1 senza il cordolo del ramo (X 10,15-24, Y 113,75-113,95); 3 UCX
       (aggiunto il convesso dello spicchio d'angolo X 9,55-11,15 / Y 107,65-109,25, scoperto anche nella v1).
     - `exports/incrocio/SM_Viale_Italia_Incrocio_v3{,_LOD1,_LOD2}.fbx`: 244 / 244 / 130 tri, 19 × 24,15 × 0,205 m, = v2 con il cordolo lato
       giardini a raso da X 6,5 a 22 (fine modulo). Niente UCX (come v1/v2).
     - `exports/viale/SM_Viale_Italia_Strada_v2_Varco{,_LOD1,_LOD2}.fbx`: 132 / 132 / 46 tri, 19 × 24,15 × 0,205 m, = Strada_v2 con il cordolo a
       raso per X 22-26 (solo il modulo SO_01). Niente UCX. Lo "spezzone" segnato dall'utente era questo cordolo (banda 0 del viale).
     Ray test a griglia 5 cm: asfalto 29.678 punti visibili, strada molo v2 68.935, **0 senza UCX**. Render `docs/qa/arte_incrocio_fix_marciapiede.png`.
   - [x] (uefn-builder, 2026-11-20 ~11:00-11:20, `docs/uefn_arte.md` §26) Import e sostituzione (nessuna cancellazione): **nascondere** `Arte_Incrocio_Marciapiede_v2` (e lasciare nascosto
     `Arte_Incrocio_Marciapiede`), `Arte_Molo_Pav_Strada`; posare `SM_Viale_Incrocio_Asfalto` e `SM_Molo_Pav_Strada_v2` a (0,0,0);
     `SM_Viale_Italia_Incrocio_v3` (+LOD) al posto della mesh del modulo `Arte_Viale_Incrocio` (SO_00, oggi v1 o v2), `SM_Viale_Italia_Strada_v2_Varco`
     (+LOD) al posto della mesh dell'istanza `Viale_Strada_SO_01` (togliere quell'istanza dall'HISM e ricrearla come attore, stessa posa X 22).
     Materiali esistenti (`M_Molo_Asfalto`, `M_Pav_Fascia`, `M_Viale_Segnaletica`): riassegnare. `Semaforo_02` resta dov'è (Z 15 uu, ora sulla
     base tonda). Con `SM_Parcheggio_Asfalto_v3` ancora in scena resta scoperta la striscia X 20-24 / Y 113,75-114 (dove c'era il cordolo):
     la copre il UCX della v4. Trace: asfalto a Z +2 uu su tutta l'impronta, nessun gradino fra molo, ramo, parcheggio e viale.
   - [x] (blender-artist, 2026-11-20) Viale: la segnaletica degli **stalli di sosta** sulle due strisce laterali (Y 121,0-123,3 e 132,2-134,5 m) contrasta
     con la decisione dell'utente (niente sosta): ridisegnare come corsie di marcia (4 corsie) in `SM_Viale_Italia_Strada`/`_Incrocio`.
     Fatto (voce sotto): `SM_Viale_Italia_Strada_v2` e `SM_Viale_Italia_Incrocio_v2`, 2 corsie per carreggiata.
   - [x] (blender-artist, 2026-11-20) **Corsie del viale v2 + asfalto v4** (`docs/decisioni.md` 2026-11-20). Sorgenti `morin_viale.py`
     (`STRISCE_*_V2`, `build_strada(..., v2)`), `morin_incrocio.py` (`build_incrocio(..., v2)`, ramo `_v4` di `build_asfalto_v2`); backup
     `blender/arte_viale_pre_corsie_v2.blend`, `blender/arte_incrocio_pre_corsie_v2.blend`, `scripts/*_pre_corsie_v2.py.bak`.
     - `exports/viale/SM_Viale_Italia_Strada_v2{,_LOD1,_LOD2}.fbx`: 80 / 80 / 32 tri, 19 × 24,15 × 0,205 m, niente UCX (come la v1: fondale oltre la barriera).
     - `exports/incrocio/SM_Viale_Italia_Incrocio_v2{,_LOD1,_LOD2}.fbx`: 256 / 256 / 130 tri, 19 × 24,15 × 0,205 m, niente UCX (come la v1).
     - Segnaletica (Y Blender): carreggiata A bordo 121,20 · tratteggio 126,40 · bordo 130,80; carreggiata B bordo 132,20 · tratteggio 135,30 ·
       bordo 138,40; niente stalli. Incrocio: bordo 121,20 aperto sull'imbocco del molo, linea d'arresto A estesa a Y 121,30, frecce sui
       nuovi centri corsia (123,80 / 128,60 / 133,75 / 136,85). Le 14 auto del traffico (assi 125,15 / 128,9 / 133,35 / 136,45) restano dentro le corsie.
     - `exports/parcheggio/SM_Parcheggio_Asfalto_v4.fbx`: 173 tri (mesh identica alla v3), **4 UCX**: box X 20-95 × Y 102,25-120,85 (copre anche
       la tacca X 20-24, che la mesh visibile riempie), box cordolo, box aiuola, convesso (94,95; 102,25)-(95; 102,25)-(106; 120,85)-(94,95; 120,85).
       Ray test a griglia (passo 10 cm su tutto, 2 cm su smusso e tacca): 151.175 + 279.025 + 64.125 punti visibili, **0 senza UCX** (la v3 ne
       lasciava 8.098 = ~81 m²: smusso e tacca). Causa: la triangolazione EAR_CLIP dell'OUTLINE riempie tacca e triangolo concavo.
   - [x] (uefn-builder, 2026-11-20 ~11:00-11:20, `docs/uefn_arte.md` §26; incrocio **v3** al posto della v2) **Import e sostituzione** (nessuna cancellazione): `SM_Viale_Italia_Strada_v2` (+ LOD1/LOD2, metodo LOD di §10) in
     `Arte/Viale` al posto di `SM_Viale_Italia_Strada` in tutti i moduli (stessa posa, istanza per istanza), `SM_Viale_Italia_Incrocio_v2`
     (+ LOD) al posto di `SM_Viale_Italia_Incrocio` (modulo SO_00), `SM_Parcheggio_Asfalto_v4` a (0,0,0) al posto di `Arte_Parcheggio_Asfalto_v3`
     (v3 nascosto). Materiali esistenti (`M_Molo_Asfalto`, `M_Pav_Fascia`, `M_Viale_Segnaletica`, `M_Parcheggio_Asfalto`, `M_Pav_Terra`):
     riassegnare, non duplicare. Verifica: trace sullo smusso NE (X 95-106) e sulla tacca (X 20-24, Y 109,25-114): impatto su asfalto a Z +2 uu.
     Opzionale: riallineare il traffico ai centri corsia v2 (Y UE −12380 / −12860 / −13375 / −13685).
   - [—] ~~(blender-artist → uefn-builder) Layout fascia palme **v4**: filari da X 20,4 (via le palme a X 12), tutto il resto −0,6 m,
     gazebo a X ≈ 33,9~~ — **superato dal layout v5** qui sotto (passo 8 m, non 9), mai applicato.
   - [x] (geo-scout, 2026-11-20) Verifica inizio passeggiata e passo delle palme con le foto `vista__statua*.png` e `vista_inizio_passeggiata.png`:
     `ref/palme.md` §6, `ref/foto_nuove_2026-11-20.md` §13. **Passo 8,0 m [V]** (estremi dei filari OSM 20,4 → 556,9 / 555,8, conteggio
     dell'utente 68 per filare, 12 panchine OSM tutte a metà fra due palme della griglia 20,4 + 8k). Oggi nel gioco: coppia a X 12 inesistente
     (la sua aiuola copre il basamento della Sirena per ~0,7 × 1,0 m), passo 9 m, 61 palme per filare invece di 68, gazebo a 25,5 invece di ~40.
     Domande all'utente D-P1 (gazebo dopo 2 o 3 coppie), D-P2 (lampione a 2 globi a (15,3; 101,9) invece di (13,0; 106,0)), D-P3 (palo "area pedonale").
   - [x] (utente) D-P1: gazebo "Come OSM, X 40" → (40,4; 93,2). D-P2: lampione a 2 globi a (15,3; 101,9) confermato. D-P3 (palo "area pedonale"): aperta.
   - [x] (blender-artist, 2026-11-20 sera) **Layout v5 fatto** (dettagli sotto la vecchia descrizione del task).
     - Script: `morin_pav_kit.py` sezione "LAYOUT v5" in fondo (`layout_v5`, `check_layout_v5`, `write_csv_v5`, `build_v5_meshes`, `build_context_v5`;
       un solo layout per i due blocchi), `morin_blocco2.py` sezione v5 (`PALME_X_V5`, `PANCH_X_V5`, `LAMP_X_V5`, `X_FASCIA_V5`, `N_FASCIA_V5`,
       `build_fascia_fine_v5`, `write_csvs_v5`, `scritta_rows_v5`; `link_contesto_b1(pav_csv, palme_csv)` legge anche i CSV v5). Funzioni v1/v3 intatte.
       Backup: `blender/arte_pavimentazione_pre_layout_v5.blend`, `arte_blocco2_pre_layout_v5.blend`, `arte_dettagli_radice_pre_layout_v5.blend`,
       `scripts/morin_pav_kit_pre_layout_v5.py.bak`, `scripts/morin_blocco2_pre_layout_v5.py.bak`.
     - Mesh nuove (1 UCX box ciascuna, normali verificate: 0 facce verso il basso o verso l'interno, origine (0,0,0), si posano a (X, 0, 0)):
       `exports/pavimentazione/SM_Pav_FasciaPalme_8m.fbx` 8,00 × 12,85 × 0,30 m, **36 tri**; `SM_Pav_FasciaPalme_Testa.fbx` 6,65 × 12,85 × 0,30 m, **16 tri**;
       `exports/blocco2/SM_Pav_FasciaPalme_Fine_v2.fbx` 6,35 × 12,85 × 0,30 m, **46 tri** (nome `_v2`: la `_Fine` v1 resta). Materiali `M_Pav_Cubetti` + `M_Pav_Fascia`.
     - CSV nuovi: `exports/pavimentazione/pav_posizioni_v5.csv` (206 righe), `palme_posizioni_v5.csv` (60), `exports/blocco2/blocco2_palme_v5.csv` (76),
       `blocco2_pav_v5.csv` (226, con la riga di spostamento della scritta `B2_Pav_Scritta_Morin` X +420 uu), `blocco2_arredi_v5.csv` (50),
       `exports/dettagli/dettagli_posizioni_v3.csv` (= v2 con i 9 `Cestino_v2_*` spostati + `Lampione2Globi_00` a (1530; −10190)),
       `exports/imbarco/imbarco_posizioni_v3.csv` (solo le 3 rastrelliere). Cordolo 9 m e camminamento: righe identiche a v3/v1.
     - Conteggi (prima → dopo) B1: palme 54 → 60, aiuole 54 → 60, fascia 27 × 9 m → testa + 30 × 8 m, panchine 13 → 14, lampioni 7 → 7, tombini 8 → 8,
       gazebo 1, cestini 9 → 9, rastrelliere 3 → 3. B2: palme 68 → 76, aiuole 68 → 76, fascia 33 × 9 m + Fine → 37 × 8 m + Fine_v2, panchine 17 → 19,
       lampioni 8 → 10, cestini 11 → 11, tombini 10 → 10. Cordolo invariato (27 + 34).
     - Controllo `check_layout_v5`: 358 impronte (229 del v5 + 129 fisse: Sirena, palo dei cartelli, 4 new jersey, cartelli del parcheggio, panchina lunga,
       chiosco e dehors, scritta) → **0 conflitti**, 0 coppie sotto 0,15 m (prima: 43 oggetti attuali sulle aiuole nuove, geo-scout ne contava 48 con i cestini v1).
       Preesistenti fuori dal v5 (solo segnalati): NJPlastica_02/03 si toccano (−6 cm). Corsia: il v5 non mette nulla nel camminamento; minimo 7,47 m a X 19,3
       per `PaloCartelli_00` (19,2; 81,1) già posato, 7,98 m ai new jersey: da valutare con l'utente (non toccati).
     - Catture: `docs/qa/arte_layout_v5_inizio.png` (foto S1/S3 a sinistra, render Cycles CPU a destra; camera S1 a (14,4; 102,6) invece di 14,9 per avere
       il palo del lampione a sinistra come in foto), `docs/qa/arte_layout_v5_alto.png` (X −3 → 63, sopra con le palme, sotto senza chiome).
       Contesto in `arte_dettagli_radice.blend`: collezione `PAV_Contesto_v5` (oggetti `V5_*`); i `V3_*` sostituiti, `DET_Cestino_v2_*` e `CTXM_Lampione2Globi_00` nascosti.
   - [—] ~~(blender-artist) **Layout fascia palme v5** (Blocco 1 + Blocco 2)~~ testo originale del task, fatto sopra; dati in `ref/palme.md` §6.3-6.4:
     - palme e aiuole a **X 20,4 + 8k** (k 0-67), Y 92,6 / 99,6 allineate: Blocco 1 **60** (k 0-29), Blocco 2 **76** (k 30-67); tolta la coppia a X 12;
     - nuova `SM_Pav_FasciaPalme_8m` (strisce trasversali a 24,4 + 8k) + testa `SM_Pav_FasciaPalme_Testa` (X 9,75 → 16,4, solo cubetti)
       + `SM_Pav_FasciaPalme_Fine` rifatta (552,4 → 558,75); `SM_Pav_Cordolo_9m` può restare;
     - panchine a **32,4 + 16k** (14 + 19), lampioni a **32,7 + 32k** (7 + 10), tombini ricalcolati sulle campate da 8 m,
       gazebo a **(40,4; 93,2)** (o 32,4 se D-P1 dice così), rastrelliere a 56,4 / 88,4 / 104,4, cestini (17,9; 91,3), (41,9; 90,5) e sui varchi dispari liberi;
     - script `blender/scripts/morin_pav_kit.py` (`X0_MOD`, `PASSO`, `N_MOD`, `X_TRASV`, `X_PALMA0`, `N_PALME`, `GAZEBO`) e `morin_blocco2.py`
       (`PALME_X`, `PANCH_X`, `LAMP_X`, `X_FASCIA`, `N_FASCIA`, `build_fascia_fine`, lettura di `palme_posizioni_v3.csv`); .blend `blender/arte_pavimentazione.blend`
       e quello del Blocco 2: **salvare una copia prima**;
     - CSV nuovi (non sovrascrivere i vecchi): `exports/pavimentazione/pav_posizioni_v5.csv`, `palme_posizioni_v5.csv`, `exports/blocco2/blocco2_palme_v2.csv`,
       `blocco2_pav_v2.csv`, `blocco2_arredi_v2.csv`, `exports/dettagli/dettagli_posizioni_v3.csv` (cestini), `exports/imbarco/imbarco_posizioni_v3.csv` (rastrelliere);
       se D-P2 confermato, lampione a 2 globi a (15,3; 101,9) nel CSV del molo;
     - controllo impronte (`check_footprints`) esteso a cestini, rastrelliere, Sirena, lampione a 2 globi e cartelli: 0 conflitti
       (oggi, contro le aiuole nuove, sono 48); render dall'angolo della Sirena verso il mare da confrontare con `vista__statua.png`.
   - [x] (uefn-builder, 2026-11-20 ~23:15-23:30 ora locale) **Layout v5 applicato in UEFN** (`docs/uefn_arte.md` §45). Nessuna cancellazione, nessuna sessione.
     - Import: `SM_Pav_FasciaPalme_8m` (36 tri, 8,00 × 12,85 × 0,30 m) e `_Testa` (16 tri, 6,65 m) in `Arte/Pavimentazione`, `SM_Pav_FasciaPalme_Fine_v2`
       (46 tri, 6,35 m) in `Arte/Blocco2`; 1 UCX ciascuna, Use Simple As Complex, Nanite off, solo LOD0, MI esistenti `MI_Pav_Cubetti`/`MI_Pav_Fascia`.
     - HISM = CSV (0 mancanti, 0 in più, X/Y ±1 uu, yaw ±0,05°): palme B1 54 → **60** (yaw/scala seme 20261119 come §12), B2 68 → **76**; aiuole 54 → 60
       e 68 → 76; panchine 13 → 14 e 17 → 19; lampioni 7 → 7 e 8 → 10; tombini 8 e 10; cestini v2 9, B2 11; rastrelliere 3. Fascia: nuovi HISM
       `Arte_Pav_FasciaPalme_8m` (30) e `Arte_B2_Pav_FasciaPalme_8m` (37), attori `Arte_Pav_FasciaPalme_Testa` (975, 0, 0) e `Arte_B2_Fascia_Fine_v2`
       (55240, 0, 0); **nascosti** (§14, cartelle `.../Sostituiti`) `Arte_Pav_FasciaPalme` (27 × 9 m), `Arte_B2_Pav_FasciaPalme_9m` (33), `Arte_B2_Fascia_33`.
       Gazebo (4040, −9320, 15), `Arte_Molo_Lampione2Globi_00` (1530, −10190, 15), `Arte_B2_Pav_Scritta_Morin` X 0 → 420. Camminamento e cordolo già = CSV.
     - Verifiche: **136 palme, 136 aiuole**; impronte (371, bounds XY, tronco palma r 30 cm × scala): **0 contatti nuovi** (solo NJPlastica_02/03, noto);
       corsia Y 80-89 (25.323 trace): nessun oggetto del v5; suolo della fascia continuo X 9,6 → 558,75 (testa/8 m/Fine_v2 a Z +15, nessun buco).
       Catture `docs/qa/uefn_layout_v5_inizio.png`, `uefn_layout_v5_alto.png`. Salvato, 0 pacchetti sporchi, validazione 621/621 (43 avvisi già noti).
     - Fuori dal v5, solo segnalati: `PaloCartelli_00` (19,2; 81,1) nella corsia (7,47 m liberi), NJPlastica_02/03 sovrapposti ~6 cm.
     Testo originale del task:
     1. Import di `exports/pavimentazione/SM_Pav_FasciaPalme_8m.fbx`, `SM_Pav_FasciaPalme_Testa.fbx`, `exports/blocco2/SM_Pav_FasciaPalme_Fine_v2.fbx`
        (metodo `docs/uefn_arte.md` §12, collisione dagli UCX, materiali esistenti `M_Pav_Cubetti`/`M_Pav_Fascia` riassegnati, non duplicati).
     2. HISM ripopolati dai CSV v5 (UE = CSV): palme da `palme_posizioni_v5.csv` + `blocco2_palme_v5.csv`; aiuole, fascia, panchine, lampioni, tombini da
        `pav_posizioni_v5.csv` + `blocco2_pav_v5.csv` + `blocco2_arredi_v5.csv`; cestini B2 da `blocco2_arredi_v5.csv`. Le istanze in eccesso si tolgono
        dagli HISM (non è cancellazione di asset); i moduli fascia 9 m vengono sostituiti dagli 8 m (HISM nuovi o riassegnati), cordolo e camminamento invariati.
     3. Attori singoli: `Gazebo_00` → (4040; −9320; 15); `Cestino_v2_00..08` e `Lampione2Globi_00` → `dettagli_posizioni_v3.csv`; `Rastrelliera_00..02` →
        `imbarco_posizioni_v3.csv`; scritta `SM_Pav_Scritta_Morin` → X +420 uu (riga `B2_Pav_Scritta_Morin` in `blocco2_pav_v5.csv`). Gli attori sostituiti
        (moduli fascia 9 m, `SM_Pav_FasciaPalme_Fine` v1) si **nascondono**, non si cancellano.
     4. Verifiche: trace sui 136 tronchi, gradino del cordolo, Sirena libera dall'aiuola, giunti delle strisce a 24,4 + 8k, linea di vista sulle antenne, memoria.
     Testo originale: import della sola `SM_Pav_FasciaPalme_8m` / `_Testa` / `_Fine` (metodo `docs/uefn_arte.md` §12),
     poi **solo spostamenti di istanze** HISM dai CSV v5 (palme, aiuole, fascia, panchine, lampioni, tombini, cestini, rastrelliere; Blocco 1 e 2),
     gazebo e lampione a 2 globi come attori singoli. Le istanze in più (palme +6 / +8, aiuole idem, panchine +1 / +2, lampioni +2 nel B2) si aggiungono;
     quelle in meno (moduli fascia 9 m) si **nascondono o si chiedono all'utente** prima di cancellarle. Verifiche: trace sui 136 tronchi,
     gradino del cordolo, Sirena libera dall'aiuola, linea di vista sulle antenne, memoria.
   - [ ] (qa-tester) Prova in sessione dell'inizio passeggiata: angolo in cubetti senza palme, Sirena, lampione, prima coppia a X 20,4, gazebo.
   - [x] (uefn-builder, 2026-11-19 18:15) Import e posa del kit molo v2 (`docs/uefn_arte.md` §13): 14 mesh in `LaSpezia/Arte/Molo` e
     `LaSpezia/Arte/Alberi`, 21 texture, 8 MI; 14 attori in Outliner `Arte/Molo` e `Arte/Alberi`; LOD, UCX e materiali verificati,
     validazione 43/43 senza avvisi, tutto salvato. Render `docs/qa/uefn_molo_v2_F1.png`, `_F3.png`, `_alto.png`.
   - [x] (utente → uefn-builder) **Conferma per nascondere/cancellare il blockout della zona**: le scatole di `Blockout_Fondale`
     (Z 4-8 m) coprono per intero A1A2, A3, A4A5, C, tendone e i tronchi delle latifoglie 02, 05, 06; la siepe/aiuole di
     `Blockout_Passeggiata` (Y 116-118, +40 cm) coprono asfalto e ramo verso il parcheggio. Sono mesh uniche: serve una nuova
     versione dei due blockout (blender-artist) oppure nascondere gli attori interi (si perde anche il resto del blockout).
     - [x] (blender-artist, 2026-11-19 18:30) Blockout ritagliati, **asset nuovi** (originali intatti): `exports/blockout/SM_Blockout_Fondale_v2.fbx`
       (557 tri, prima 517; 57 UCX, prima 53; sorgente `blender/blockout_blocco1.blend`, collezione `Blockout_Fondale_v2`) e
       `exports/blockout/SM_Blockout_Passeggiata_Pav_v2.fbx` (128 tri, 13 UCX come prima; sorgente `blender/arte_pavimentazione.blend`,
       collezione `Blockout_Passeggiata_Pav_v2`). Tolte le scatole di A1A2-A5, C e del tendone; tacche 3 × 3 m ai tronchi 02, 03, 05, 06
       nelle scatole D/D3; siepe da X 20, aiuola Y 111-116 da X 24. Bbox identiche agli originali, posa (0,0,0) yaw 0.
       Verifica in Blender (ray test su griglia 0,25 m: nessuna superficie del blockout sopra il kit; nessun vertice di edifici o tendone
       entro 1 m dalle scatole; nessun tronco dentro). Render `docs/qa/blockout_ritaglio_molo.png` (alto), `_F1.png`. Backup
       `blender/blockout_blocco1_v1.blend`, `blender/arte_pavimentazione_v3.blend`.
     - [x] (uefn-builder, 2026-11-19 18:35) Blockout v2 in UEFN (`docs/uefn_arte.md` §14), **niente cancellazioni** (decisione utente):
       asset `LaSpezia/Blockout/SM_Blockout_Fondale_v2` (557 tri, 57 convessi) e `SM_Blockout_Passeggiata_Pav_v2` (128 tri, 13 convessi),
       solo LOD0, MinLOD 0, Nanite off, collisione semplice come complessa; nuovi attori `Blockout_Fondale_v2`, `Blockout_Passeggiata_v2`
       (Outliner `Blockout`, posa 0,0,0). Originali `Blockout_Fondale` e `Blockout_Passeggiata` **nascosti** (Hidden in Game, componente
       Visible = falso, collisioni off), asset originali intatti. Line trace: nessuna collisione vecchia sopra asfalto/masselli, suolo continuo.
       Render `docs/qa/uefn_molo_v2b_F1.png` (ristoranti visibili, niente scatola né siepe), `_F3.png`, `_alto.png`. Validazione 2/2
       (1 avviso atteso "un solo LOD" sul Fondale_v2), tutto salvato.
     - [ ] (utente/geo-scout) In F1 il primo piano (X 10-20 m, Y 114-118 m, dove c'era la siepe) ora mostra le lastre `MI_Pav_Lastre`
       della lastra base del blockout (stesso colore e scala del camminamento; l'ocra in F1 è la luce radente). Da decidere cosa c'è
       davvero lì (marciapiede di Viale Italia? asfalto?) e modellarlo.
     - [ ] (utente) le chiome basse delle latifoglie 01-05 entrano ancora nei tetti delle scatole D/E (6-8 m, area militare), visibile in
       `uefn_molo_v2b_alto.png` e `_F3.png` (non in F1): spostare gli alberi fuori dalle scatole oppure abbassare o togliere D ed E.
     - [x] (uefn-builder, 2026-11-19 20:10, autorizzato dall'utente) Pulizia (`docs/uefn_arte.md` §15): cancellati gli attori nascosti
       `Blockout_Fondale`, `Blockout_Passeggiata`, le mesh `SM_Blockout_Fondale`, `SM_Blockout_Passeggiata_Pav`/`_Passeggiata`/`_Arte`,
       i 130 temporanei di `LaSpezia/_Temp` e i 5 materiali orfani `M_Banchina_*`, `M_Morin_PalmaA_*`. Referencer controllati uno per uno,
       validazione `LaSpezia/` 167/167 valida, log puliti. Render `docs/qa/uefn_pulizia_alto.png`.
     - [x] (uefn-builder, 2026-11-20, confermato dall'utente) Pulizia v2 (`docs/uefn_arte.md` §41): cancellati **44 attori nascosti**
       superati (blockout v2-v4, ponte, Mirabello, palme segnaposto, banchina v1, fondale città NO/N v1, incrocio/molo/parcheggio vecchi,
       HISM auto vecchi, latifoglie parcheggio, raccordi marina) e **412 asset** senza referencer vivi: 57 mesh, 2 materiali, 2 MI,
       53 texture v1 e i 298 temporanei di `_Temp`. Tenuti: `SM_Morin_Sedia`/`_Tavolino`, `T_Morin_ChioscoOtt_v3_Vetro_D`,
       `A_Viale_Clacson_02/_05`. Attori 380 → 336, asset `LaSpezia/` 859 → 447. Validazione 447/447, 0 errori, 15 avvisi noti;
       mappa ricaricata: MapCheck 0 errori/0 avvisi, nessun "Failed to load". Catture `docs/qa/uefn_pulizia2_*_prima/_dopo.png`.
0b. (sessione 2026-11-20) **Foto nuove dell'utente**: dehors, cestini, cartelli, Sirena, pescherecci, imbarco, ingresso marina.
   - [x] (geo-scout, 2026-11-20) Scheda `ref/foto_nuove_2026-11-20.md`: punti di presa delle 8 foto, posizioni in coordinate di progetto e UE,
     misure [V]/[S], nomi parodia (§9), porzioni di foto per texture [SV] (§10), domande D1-D6 (§12).
   - [ ] (utente) Rispondere a D1 (traghetto a est come in foto o a ovest come ora), D2 (cartelli e numero di new jersey), D3 (righe delle
     casette 17-20 cm o 25 cm), D6 (verso dove guarda la Sirena); D4-D5 foto facoltative. Approvare i nomi parodia (§9).
   - [x] (blender-artist, 2026-11-20) Dehors, cestino v2, cartelli e new jersey, Sirena, pescherecci, pontiletto: fatti in Blender e
     esportati (`exports/dettagli/`, vedi Fase 3 "Dettagli della radice"); da importare (uefn-builder).
   - [x] (blender-artist) **Dehors della fila A** (§2): 8 ombrelloni quadrati bianchi (1 da 4 × 4, 7 da 3 × 3, base 0,8 m), ~18 tavoli neri
     0,7 m con ~55 sedie nere, 16 fioriere antracite 1,0 × 0,45 × 0,45 m con arbusto, lavagna e cavalletto (riuso `SM_Molo_CavallettoMenu`
     con texture "RISTO LISCHERIA"); fascia X facciata → 4,2, corsia X 4,2 → 9,55 libera. Insegne parodia "DAI PESCATORI PIGRI" e
     "CONSORZIO RETI BUCATE" sugli edifici A1/A2.
   - [x] (blender-artist) `SM_Morin_Cestino_v2` a capsula grigio grafite 0,50 × 0,38 × 0,95 m (§3), ≤ 600 tri; stesse 9 posizioni
     (eventualmente `Cestino_01` a X ≈ 41,9 col layout v4).
   - [x] (blender-artist) Palo con cartelli pubblici (§4.2, testo vettoriale) a (19,2; 81,1) e 4 new jersey in plastica blu/bianchi
     1,2 × 0,45 × 0,75 m (`SM_Morin_NJPlastica`), dopo D2.
   - [x] (blender-artist) `SM_Molo_Sirena` stilizzata su basamento 1,40 × 1,00 × 0,75 m a (13,8; 91,9) [V OSM], h totale ~2,2 m (§5).
   - [x] (blender-artist) 3 pescherecci (14 m, 11 m, gozzo con tuga 8,5 m) lungo il ciglio est del molo davanti al ristorante C,
     X 12-14, Y 11-47 (§6.3); nomi inventati.
   - [ ] (blender-artist) **Kit imbarco v2** uguale alle foto (§7): 2 casette a capanna a righe bianco-blu, portale con insegna e schermo,
     cancello bianco con l'onda, tettoia a righe, rete; pontile ristretto a ~3 m con copertoni e bitte; battello con zattere rosse,
     salvagenti e oblò. Compagnia: "NAVIGAZIONE GOLFO DEI POETASTRI". Sostituisce `SM_Morin_Biglietteria` (non cancellare: nascondere).
   - [ ] (blender-artist) **Ingresso marina v2** uguale alle foto (§8): ufficio galleggiante ~10 × 6 × 3 m a doghe di legno con terrazza
     (al posto di `SM_Morin_Marina_Circolo`), portale blu con cancello a due ante, ringhiera blu della passerella, bitta a colonna
     arrugginita; nomi "ASSONNAUTICA" e "Porto Turistico Vento Contrario".
   - [ ] (blender-artist) Texture [SV] dalle porzioni del §10, annotate in `docs/CREDITS.md` (ricontrollo dell'utente prima della pubblicazione).
   - [x] (uefn-builder, 2026-11-20 ~22:20) Import e posa dei kit sopra (`docs/uefn_arte.md` §43); resta la verifica in sessione dell'utente.
1. [~] Fondale: tinta MI fatta (facciate ok, colline poco cambiate: colpa della nebbia, `docs/uefn_fondale.md` §9); colle cittadino v2
   importato in UEFN (`docs/uefn_fondale.md` §10), **da verificare in sessione (utente)**; poi alberi del colle troppo chiari (MI dedicata).
   **TO DO (rimandato dall'utente): task nebbia** su `Luce_OraDelGiorno` — densità 0,002-0,003 o diminuzione 0,03, colore più blu/scuro,
   inscattering direzionale ridotto; poi ritarare la Tinta delle colline.
2. Blockout del fondale (scatole bianche vicino al ponte/area militare) da sostituire con edifici bassi come in foto.
3. Ponte Thaon di Revel realistico (foto in `ref/foto/ponte/`: legno a doghe con borchie, ringhiera bianca a montanti piegati e cavi).
4. Dettagli Blocco 1: ancora monumentale vicino al ponte, ciglio a grandi blocchi bianchi, fascia longitudinale nelle lastre [S],
   Giardini a Mare (prato, rose, agavi, panchine a schienale), texture del cordolo (bianco-azzurra, da correggere).
5. Banchina: testata/angolo (X 19,2 e 251 m), normali di bitta e scaletta; Palme B/C.
6. Blocco 2 (dopo): cannone + scultura REDAMARE a ~275 m, scritta "PASSEGGIATA MORIN" a ~550 m.

**Decisioni in attesa dell'utente:** anello di mare solo visivo (per ora non serve, prova ok).
(`_Temp`, `M_Banchina_*`, `M_Morin_PalmaA_*` e blockout v1 nascosti: cancellati il 2026-11-19, `docs/uefn_arte.md` §15.)

**Note:** il progetto UEFN (`Documents/Fortnite Projects/LasPezia_Island`) non è in questo repository. Foto stock (Alamy) in
`ref/foto/vista/` solo come riferimento visivo, mai per texture.

**Riferimenti tecnici:** preset export in `docs/scala.md` (usare sempre `blender/scripts/morin_export.py`); stato UEFN in
`docs/uefn_blockout.md`, `docs/uefn_arte.md`, `docs/uefn_fondale.md`; scelte in `docs/decisioni.md`.

---

## Fase 0 — Riferimenti e verifica dei dati
Obiettivo: trasformare i dati [S] di CLAUDE.md in dati verificati per il Blocco 1.

- [x] (orchestratore) Creare `docs/CREDITS.md` e `docs/decisioni.md`
- [x] (geo-scout) Bounding box del Blocco 1 in lat/lon: ponte + ~250 m di passeggiata + testata Mirabello -> `ref/area.md`
      (bbox lat 44.09993-44.10433, lon 9.82337-9.82953; origine node OSM 10249190464; asse X a 41,3°)
- [x] (geo-scout) Orientamento e lunghezza reale della passeggiata; correggere i dati [S] del quadro generale
      (sezione "Quadro generale verificato" in `ref/area.md`; CLAUDE.md da aggiornare a cura dell'orchestratore)
- [~] (geo-scout) Scheda `ref/ponte.md`: lunghezza, larghezza impalcato, altezza e inclinazione dell'antenna,
      numero di stralli, eventuale parte mobile, materiali e colori. Ogni dato marcato V o S
      Nota: le antenne sono DUE da 35 m. Restano [S] l'inclinazione, il numero esatto di stralli e i parapetti: serve una foto laterale
- [~] (geo-scout) Scheda `ref/sezione.md`: larghezza di ogni fascia della sezione trasversale,
      altezza banchina sull'acqua, passo delle palme, tipo di pavimentazione, lampioni e panchine
      Nota: fasce [V] da OSM. Restano [S] il passo delle palme (proposta 9 m), la quota del ciglio (1,5 m) e i lampioni (non mappati)
- [~] (geo-scout) Scheda `ref/elementi.md`: battelli, bitte, parapetti, chioschi, monumenti nel Blocco 1
      Nota: posizioni [V]. Restano [S] le dimensioni del battello, le bitte e la presenza del parapetto sul ciglio
- [ ] (utente) Foto in `ref/foto/`: ponte (dall'imbocco, di lato, da sotto), pavimentazione in pianta,
      una palma intera, bordo banchina, un lampione, una panchina, vista d'insieme verso il ponte
- [x] (orchestratore) Aggiornare la sezione 2 di CLAUDE.md con i dati verificati (2.1, 2.2, riga ponte in 2.3)

**Cancello 0:** le tre schede esistono e nessun dato necessario al blockout è ancora [S] senza una stima motivata.

---

## Fase 1 — Scala e blockout (solo forme grigie)
Obiettivo: percorrere il Blocco 1 dall'inizio alla fine con volumi semplici, in scala.

- [x] (blender-artist) Cubo di test 1 m -> `exports/test/SM_Test_Cubo1m.fbx`
      (1×1×1 m, 12 tri, origine alla base, UCX incluso; sorgente `blender/test_scala.blend`)
- [x] (uefn-builder) Import del cubo, verifica 100 uu, preset annotato in `docs/scala.md`
      Giro 2 OK: `SM_Test_AssiCm` (FBX_SCALE_NONE + bake_space_transform=True) misura 100 uu, 36 tri, 1 collisione convessa
      100×100×100, nessuna mesh UCX. `SM_Test_Assi` (FBX_SCALE_ALL) misura di nuovo 1 uu: preset scartato.
      Attore `Test_AssiCm` in (2560, −2048, 0), cartella `Test`. Mappatura assi misurata: Blender +X → UE −Y, Blender +Y → UE −X
      (nessuno specchio). Regola: UE_X = −B_Y·100, UE_Y = −B_X·100, UE_Z = B_Z·100; yaw UE = −rotZ Blender.
- [x] (orchestratore) Decidere gli assi — DECISO 2026-11-18: preset giro 2 + rotazione −90° Z solo in export (giro 3 verificato in UEFN). Regola: UE_X = B_X·100, UE_Y = −B_Y·100, UE_Z = B_Z·100, yaw UE = −rotZ Blender. Prossimo: script di export (blender-artist).
  Storico: tenere la regola sopra oppure giro 3 con `axis_forward='X'` (ipotesi: Blender +X → UE +X,
      Blender +Y → UE −Y). Vedi "Decisione aperta" in `docs/scala.md`. Da chiudere prima dell'export del blockout
      Nota blender-artist (giro 3, sorgente `blender/test_assi.blend` non modificato, 36 tri + UCX 12 tri, 1,4 × 1,2 × 1 m):
      - `exports/test/SM_Test_AssiX.fbx` (preset con axis_forward='X', axis_up='Z'): vertici X −50..70 · Y −90..50 · Z 0..100 cm
        (= B_Y, −B_X), header Front=−X, Coord=−Y, Up=+Z, nessuna Lcl Rotation. Blender cambia insieme vertici e header, in modo coerente:
        l'importer UEFN converte dall'header (modello che riproduce il giro 2: target Z-up/front +X, poi Y negata), quindi la PREVISIONE è
        la stessa mappatura del giro 2 (B+X → UE −Y, B+Y → UE −X). L'ipotesi 'X' probabilmente NON funziona: da confermare in UEFN.
      - `exports/test/SM_Test_Assi_RotZm90.fbx` (CANDIDATO): preset del giro 2 (axis_forward='-Y') con mesh e UCX ruotati di −90° in Z
        solo durante l'export (Lcl Rotation Z = −90 nel file, vertici come AssiCm, .blend ripristinato). Previsione: B+X → UE +X,
        B+Y → UE −Y (obiettivo), sia col modello "header" sia col modello "scambio grezzo". Da importare e misurare in UEFN.
      Esito uefn-builder (giro 3, misurato in UEFN, dettagli in `docs/scala.md`):
      - `SM_Test_AssiX`: bounds X −70..50 · Y −90..50 · Z 0..100, 36 tri, 1 convesso ±50/0..100. Mappatura IDENTICA al giro 2
        (B+X → UE −Y, B+Y → UE −X): modello "header" confermato, `axis_forward='X'` non serve. Attore `Test_AssiX` (3072, −2048, 0).
      - `SM_Test_Assi_RotZm90`: bounds X −50..90 · Y −70..50 · Z 0..100, 36 tri, 1 convesso ±50/0..100. **B+X → UE +X, B+Y → UE −Y**
        (come previsto). Attore `Test_Assi_RotZm90` (3584, −2048, 0). Regola: UE = (B_X·100, −B_Y·100, B_Z·100), yaw UE = −rotZ Blender.
      - Preset raccomandato: preset giro 2 + rotazione −90° Z applicata solo in export, da automatizzare con uno script di export.
        In attesa della decisione dell'orchestratore.
      Storico giro 1 — KO: il cubo misura 1 uu (fattore 0,01). L'FBX ha UnitScaleFactor=100 con geometria in metri
      (FBX_SCALE_UNITS) e l'import MCP non converte le unità. Riesportare con FBX_SCALE_ALL e ripetere.
      Pivot, 12 tri e collisione UCX: OK. Da verificare anche una Lcl Rotation Z=180° negli oggetti. Dettagli in `docs/scala.md`
      Nota blender-artist (giro 2, sorgente `blender/test_assi.blend`, cubo asimmetrico `SM_Test_Assi`, 36 tri + UCX 12 tri):
      - `exports/test/SM_Test_Assi.fbx` (FBX_SCALE_ALL, come richiesto): letto dall'FBX è IDENTICO al giro 1
        (UnitScaleFactor=100, vertici in metri, Lcl Rotation 0,0,180). Con global_scale=1 FBX_SCALE_ALL = FBX_SCALE_UNITS: atteso di nuovo 1 uu.
      - `exports/test/SM_Test_AssiCm.fbx` (FBX_SCALE_NONE + bake_space_transform=True): UnitScaleFactor=1, vertici in cm
        (X -90..50, Y -70..50, Z 0..100), nessuna Lcl Rotation/Scaling. Candidato da importare per primo.
      - La rotazione 180° nasce dalla conversione assi axis_forward='-Y' (gli oggetti in Blender hanno rot 0 / scale 1);
        con bake_space_transform finisce nei vertici (X e Y negati). Da misurare in UEFN dove arrivano i marcatori +X (lungo) e +Y (corto).
- [x] (blender-artist) Script di export `blender/scripts/morin_export.py` (preset giro 3: FBX_SCALE_NONE + bake_space_transform,
      −Y/Z, Rz(−90°) solo in export con ripristino try/finally; modi `asset`/`scene`, UCX automatici, controlli, report tri/budget/bbox).
      Verifica 2026-11-18 su `blender/test_assi.blend` (non salvato): `exports/test/SM_Test_Assi_Script.fbx` (13 772 byte, 36 tri + UCX 12)
      uguale a `SM_Test_Assi_RotZm90.fbx` per header, UnitScaleFactor=1, vertici (diff 0,0) e Lcl Rotation (−89,999989° vs −90,000009°).
      Matrici, selezione e attivo ripristinati; is_dirty False/False. Rifiuta l'asset con origine spostata senza toccare nulla. Uso in `docs/scala.md`
- [x] (uefn-builder) Pulizia UEFN 2026-11-18 (confermata dall'utente): rimossi i 4 attori della cartella Outliner `Test`
      e i 5 asset `SM_Test_*` + cartella `LaSpezia/Test` (referencer verificati: solo gli attori di test). Livello salvato,
      24 attori restanti invariati (template: GridPlane 1-4, spawn pad, PlayerStart, IslandSettings, DaySequence...), log senza errori.
      FBX in `exports/test/` non toccati.
- [x] (blender-artist) Import OSM con Blosm del bounding box; fissare l'origine come da CLAUDE.md §3
      2026-11-18, `blender/blockout_blocco1.blend` (Metric, scale 1.0). Bbox esteso lat 44.09906-44.10539, lon 9.82159-9.83045,
      .osm scaricato da Overpass (online access di Blender disattivato, non toccato) e importato con Blosm da file, 3Dsimple, singleObject off.
      Proiezione TM centrata sul node 10249190464 (scene lat/lon impostati prima dell'import), quindi traslazione 0; Empty `OSM_Root`
      con rotZ −48,7°, genitore dei 13 empty di layer; tutto in collezione `OSM_Riferimento` (way_profiles nascosta).
      393 oggetti (139 edifici, 1 coastline, 5 vegetazione, 3 aree pedonali, 245 curve strade/percorsi), ~5,3k tri valutati. SOLO riferimento, non esportare.
      Verifiche: way ponte (0,0)→(−5,2; −178,9), pennoni (−2,3; −80,2) e (−3,8; −128,5); ciglio coastline Y 80,5→79,1 da X 19 a 549
      (−0,15°), bordo area pedonale Y 80,0 da X 0 a 561, footway Morin (9,0; 85,9)→(560,6; 85,4); radice molo NE e punta molo entro 0,5 m.
      Nota: nell'import non ci sono pontili (man_made=pier) né filari/alberi; i 5 poligoni di vegetazione sono anonimi. Le curve stanno a Z +0,3 (offset Blosm).
      La coastline è una sola mesh a soli spigoli, estesa ~5 km (way intera).
- [x] (blender-artist) Blockout: piano banchina, bordo, camminamento, fascia verde, volume del ponte
      (impalcato + antenna come scatole), testata Mirabello, edifici di fondale come blocchi
      2026-11-18, `blender/blockout_blocco1.blend`, collezione `Blockout` (sotto-collezioni Passeggiata, Ponte, Mirabello, Fondale,
      Asset, Palme_Istanze). Camminamento a Z 0, lastre fino a Z −3, cordolo 0,2 m a Y 89, Giardini a Mare con aiuole 0,3-0,4 m,
      vialetto da 4 m e 4 varchi da 4 m, siepe limite 1,5 m a Y 116-118. Ponte: impalcato 6 m (8 m agli anelli), rampa Y 0→−70 al 6,1 %,
      calpestio Z 4,3 da Y −70 a −136,1, discesa al 7 % fino a Z 1,30 a Y −179, parapetti 1,1 m, 2 antenne fino a Z 33,5.
      Mirabello: rampa al 7 % al posto della scala (Z 0 a Y −197,5), testata 30 × 49,4 m a Z 0. Quote [S] e scelte in `docs/decisioni.md`.
      Linea di vista da (240, 84, 1,8): entrambe le antenne libere da Z 10 a 33 (raycast + camera `CAM_Partenza`).
      Da verificare in UEFN: con bCombineMeshes gli UCX_ di più mesh nello stesso FBX devono diventare tutti collisione.
- [x] (blender-artist) Segnaposto cilindrici per le palme al passo reale
      `SM_Blockout_PalmaSegnaposto` (Ø 0,5 × 9 m + chioma 6 m a Z 8-10, 38 tri, UCX tronco). 53 istanze collegate (passo 9 m [S],
      filari sfalsati) in `Blockout_Palme_Istanze`, non esportate; posizioni UE in `exports/blockout/palme_posizioni.csv`
- [x] (blender-artist) Export del blockout in 3-4 FBX per zona -> `exports/blockout/`
      Con `morin_export.py`: Passeggiata 121 tri, Ponte 408, Mirabello 58, Fondale 517 (mode scene), PalmaSegnaposto 38 (mode asset).
      Primo uso del mode scene verificato leggendo gli FBX: bbox in uu ricostruita dal file = bbox prevista per tutti e 5 (UnitScaleFactor 1,
      Lcl Rotation Z −90, Translation 0)
- [x] (uefn-builder) Import e posa; Water Body del golfo alla quota corretta; spawn alla partenza
      2026-11-18, dettagli in `docs/uefn_blockout.md`. 5 asset in `LaSpezia/Blockout`, bbox = attese (±1 uu), tri 121/408/58/517/38,
      convessi 13/34/5/53/1 = numero di UCX (con più mesh per FBX li prende tutti). Nanite già off; LOD auto rimosse (solo LOD0,
      altrimenti su mobile si vedeva LOD2 dimezzata). 4 attori in `Blockout` a (0,0,0); palme = 1 attore HISM con 53 istanze
      (campioni 0/26/52 = CSV). Acqua: **device Acqua V2** (superficie Z −150, X −17100..34100, Y −11954..31054, niente onde):
      il WaterBodyLake nativo dava errori del validatore UEFN (riferimenti illegali a /Water) ed è stato rimosso.
      Spawn pad a (24000, −8250/−8650, 0), yaw 30 → PlayerStart yaw 180 (verso il ponte), su pavimento Z 0. GridPlane spostati
      a Z −10000 (`Template_Spostati`, non cancellati). Antenne visibili dalla partenza (trace + render `docs/qa/uefn_blockout_*.png`).
      Da confermare in sessione (qa-tester): HISM palme in gioco, nuoto e risalita sul ciglio
- [x] (uefn-builder) Barriere invisibili sul lato città e ai limiti del blocco
      6 Barrier device (Invisibile, Sempre, alte 3840 uu da Z −700): lato città Y −11930 (X −3510..27210), fine blocco X 25130
      (Y −12110..−6990; dal 2026-11-19 fino a Y 33970), molo/area militare X −1360 (Y −12020..3340), testata Mirabello su 3 lati. Lato mare aperto.
      Aperto: chi nuota può raggiungere la riva del fondale (area militare, Mirabello) a Z 0 → serve il rientro dall'acqua (Verse)
- [!] (qa-tester) Prova di percorrenza: tempo partenza -> fine ponte, punti d'incastro, linea di vista
      sull'antenna, caduta in acqua. Report in `docs/qa/`
      2026-11-18, report `docs/qa/2026-11-18_blockout_percorrenza.md`. PARZIALE: la sessione non parte
      (matchmaking `invalid_region`, regione NONE). In editor, con sweep di capsula r32/hh75 e r42/hh88: nessun incastro
      sul percorso, antenne visibili da 6 punti, corsie agli anelli 3,36-3,39 m, impalcato 5,7 m. Percorso 502 m fino a
      fine ponte, 530 m fino al traguardo: STIMA 80 s di scatto (630 uu/s) / 112 s di corsa base (450 uu/s).
      Da rifare in sessione: spawn, palme HISM, nuoto e risalita, barriere attive, tempo cronometrato, scala con il personaggio
- [x] (utente) Impostare la regione di matchmaking (Europa) in Fortnite/UEFN: senza, `StartSession` fallisce con
      `invalid_region`. Chiudere l'eventuale finestra di errore "Impossibile giocare" rimasta aperta nell'editor
      2026-11-19: fatto. La sessione parte (matchmaking OK, server DE)
- [!] (qa-tester) Ripetere in sessione le voci non verificate del report 2026-11-18 (§1, 2, 3, 6, 7, 8)
      2026-11-19, report `docs/qa/2026-11-19_blockout_sessione.md`. OK: avvio della sessione, log client senza errori
      dell'isola, spawn sul camminamento rivolto al ponte con le 2 antenne visibili (screenshot `qa_sessione_spawn_partenza.png`).
      NON VERIFICABILE via MCP: il client non registra gli strumenti MCP (`MCPListToolsets` non registrato, `ListClients` vuoto),
      quindi niente posizione del giocatore. `FortPlayerToolset` comunque non muove il giocatore. Restano: tempo cronometrato,
      palme HISM, nuoto e risalita, barriere, costruzione disattivata, scala accanto a parapetti e palme. Nessun tempo misurato.
      Nota: lo scatto consuma resistenza (`TacSprintStamScene`), quindi la stima di 80 s è ottimistica
- [ ] (utente) Prova manuale in sessione con la checklist del report `docs/qa/2026-11-19_blockout_sessione.md` (~10 min):
      tempo partenza → fine ponte / → Mirabello (con e senza scatto), palma, parapetto (screenshot), tuffo e risalita,
      costruzione, barriere. In alternativa l'orchestratore sceglie un altro metodo (vedi task verse-dev qui sotto)
- [ ] (verse-dev) Opzionale, per la QA automatica: device Verse di debug che con `Print()` scrive in `GetVerseOutput`
      i tempi (partenza → fine ponte) e gli eventi (in acqua, fuori area), leggibili via MCP anche senza strumenti client
- [x] (uefn-builder) Bloccare l'ora del giorno sul tardo pomeriggio: in sessione il ciclo giorno/notte del template è attivo
      (`DaySequence` in riproduzione) e alla prova era notte; il ciglio si legge peggio (QA 2026-11-19, gravità bassa)
      2026-11-19: device Sequenza giorno `Luce_OraDelGiorno` (cartella `Luci`), Modalità ciclo = ORARIO FISSO, ora 18,0,
      fase TUTTO, priorità 2000, nessun override di sole/cielo/nebbia. Island Settings "Orario" lasciato PREDEFINITO (una sola fonte).
      In editor: sole a 27° di elevazione, le ombre delle palme cadono sul camminamento verso il mare (`docs/qa/uefn_ora18_*.png`).
      Da confermare nella prova manuale che in sessione resti giorno e non avanzi
- [x] (uefn-builder) Chiudere l'uscita a nuoto oltre la fine del blocco: `Barriera_LatoCitta` finisce a X 27210,
      ma il fondale cittadino a Z 0 continua fino a X 33000 (oppure allungare in mare `Barriera_FineBlocco`, oggi fino a Y −6990)
      2026-11-19: `Barriera_FineBlocco` portata a profondità 90 unità e centro (25130, 10930, −700): copre Y −12110..33970,
      cioè tutto il volume d'acqua (Y −11954..31054), e si sovrappone a `Barriera_LatoCitta`. Oltre X 25258 non si arriva più.
      *Influenza della distanza dissolvenza* = NO sulle due barriere lunghe. Da confermare in sessione che blocchino davvero
- [x] (uefn-builder) Island Settings: "Consenti costruzione" è TUTTI. Proposta: Nessuno per la corsa (da confermare con l'utente)
      2026-11-19 (confermato dall'utente): riletto `AllowBuilding` = None (NESSUNO). Scatto: `bAllowSprinting` = True,
      governato dal preset di locomozione "BR attuale" (moltiplicatore 1,4×), lasciato com'è

**Cancello 1:** si corre dalla partenza al fondo del ponte senza incastri; tempo misurato e annotato;
la scala "sembra giusta" con un personaggio accanto a parapetti e palme.
**[x] Superato 2026-11-19** con prova manuale dell'utente (grafica v2 già posata): palme solide, risalita dalle
scalette con acqua a −1 m, ponte attraversato, barriere ok; ~50 s di corsa sulla banchina con due scatti.
Aperto: la texture delle lastre non appare in gioco (si vede il grigio del blockout), in correzione da uefn-builder.

---

## Fase 2 — Prototipo di gioco (RIMANDATA il 2026-11-19: priorità alla fedeltà della mappa, vedi CLAUDE.md §1)
Obiettivo: la corsa è divertente prima di essere bella.

- [ ] (utente) Confermare o cambiare la modalità proposta (corsa a tempo con ancore dorate)
- [ ] (verse-dev) Documento breve `docs/gameplay.md`: regole, condizioni di vittoria, device usati
- [ ] (uefn-builder) Partenza con conto alla rovescia, 3-4 checkpoint, traguardo a fine ponte
- [ ] (uefn-builder) 10-15 collezionabili: facili sulla corsia, difficili su battelli e fascia verde
- [ ] (verse-dev) Logica: timer, conteggio ancore, rientro da caduta in acqua entro 3 s, classifica finale
- [ ] (uefn-builder) Almeno una scorciatoia rischiosa (salto sui battelli) e una deviazione sicura
- [ ] (qa-tester) 5 corse complete: durata, punti morti, chiarezza del percorso. Report con proposte

**Cancello 2:** una corsa dura 60-90 s, il percorso si capisce senza spiegazioni, l'utente dice che è divertente.

---

## Fase 3 — Arte del Blocco 1
Obiettivo: sostituire il grigio con asset definitivi, uno alla volta, senza rompere il gioco.
Ordine per impatto visivo:

- [~] (blender-artist) **Ponte Thaon di Revel** da `ref/ponte.md`: impalcato, antenna, stralli, parapetti
      - [x] v1 2026-11-20 (in Blender, **da importare**): `blender/arte_ponte.blend`, script `blender/scripts/morin_ponte.py`.
            Stessa giacitura e quote del blockout (raccordi visivi ≤ 7 cm). 4 pezzi in coordinate di progetto, posa (0,0,0)
            (`exports/ponte/ponte_posizioni_v1.csv`), FBX LOD0 + `_LOD1`/`_LOD2` in `exports/ponte/`. Tri LOD0/1/2:
            Impalcato 13.538/6.698/1.964 · Parapetti 33.472/17.148/4.944 · Antenne 1.436/572/380 · Stralli 3.360/2.016/448 ·
            **totale 51.806 / 26.434 / 7.736** (budget 120k). UCX: Impalcato 14, Parapetti 22, Antenne 2, Stralli 0.
            Texture `blender/textures/ponte/` T_Ponte_Legno/Acciaio 4096, Cavo 1024 (+ M_Banchina_Paramento riusato).
            Render `docs/qa/arte_ponte_v1_confronto_calpestio.png`, `_confronto_passeggiata.png`, `arte_ponte_v1_partenza.png`
            (entrambe le antenne visibili, raycast libero Z 10-33). Scelte [S] in `docs/decisioni.md` 2026-11-20.
      - [x] (uefn-builder) Import 2026-11-20 (`docs/uefn_arte.md` §27): 4 mesh in `Arte/Ponte` con LOD 3 (Nanite off, Simple as Complex,
            UCX 14/22/2/0), 9 texture condivise (Legno/Acciaio 4096 a LODBias 0), 3 MI nuove + `MI_Banchina_Paramento`. Attori `Arte_Ponte_*`
            in (0,0,0); `Blockout_Ponte` **nascosto** (non cancellato), Mirabello visibile. Line trace: calpestio continuo 0 → 430 → 130,
            5,7 m liberi, corsie 2,8/2,9 m ai lati delle antenne, raccordi 1 cm (passeggiata) e 0,6 cm (Mirabello), parapetti continui 1,2 m,
            stralli senza collisione, antenne visibili dalla partenza. Validazione 515/515, 0 errori. Render `docs/qa/uefn_ponte_v1_*.png`.
      - [x] Memoria texture: dopo il ponte 313,7-391,5 MiB; applicata la scelta dell'utente ("senza alpha" su 47 D opache + LODBias 1 su
            Ponte_Acciaio, Auto_v2, Imbarco, Imbarco_Legno, Pav_Terra, Banchina_Paramento) → **235,5-236,2 MiB** (soglia 245). §27.
      - [ ] (qa-tester) Sessione: rampa, lati delle antenne, parapetti con montanti visibili, sfarfallio degli stralli a distanza.
      - [ ] (blender-artist) `SM_Ponte_Parapetti` 37k vertici (avviso validatore): valutare divisione in due mesh o moduli.
- [~] (blender-artist) **Testata di Porto Mirabello** v1 2026-11-20 (in Blender, **da importare**): `blender/arte_mirabello.blend`
      (contesto linkato), script `blender/scripts/morin_mirabello.py`, FBX in `exports/mirabello/`, posa `exports/mirabello/mirabello_posizioni_v1.csv`
      (103 righe). Pianta da OSM: pianerottolo in legno a Z 1,30 attaccato alla fine del ponte (Y −179) + scala in cemento verso S (X −17,8…−14,2,
      8 alzate da 16 cm, UCX a rampa) + passerella in legno verso NE (way 1120598342) da Z 1,30 a 0 in X −0,6 → 46,1 (3 %); ringhiere bianche
      h 1,15 su tutti i bordi (risolto il bordo libero X− del blockout). Suolo: quai in masselli, siepe, strada a senso unico, 2 file di stalli,
      strisce pedonali, marciapiede del multipiano (fronte nord reale a Y −208). Tri LOD0: Suolo 104 · Pianerottolo 644 · Passerella 1.292 ·
      Multipiano 1.319 · Fondale 549 · Pontile 248/240/10 · YachtA 600/272/126 · YachtB 522/282/122 · Fanale 144/96/72. **Nessuna texture nuova.**
      Render `docs/qa/arte_mirabello_v1.png`, `arte_mirabello_v1_b.png`. Scelte [S] in `docs/decisioni.md` 2026-11-20.
      - [x] (uefn-builder) Import 2026-11-20 (`docs/uefn_arte.md` §28): 9 mesh in `Arte/Mirabello` (4 con LOD 3), nessuna texture/MI nuova,
            34 attori in Outliner `Arte/Mirabello` (6 singoli + 28 HISM); `Blockout_Mirabello` **nascosto** (non cancellato).
            Barriera spostata (scelta dell'utente): `LatoPiuX` a X 5150, nuove `FronteNE` (davanti al multipiano, Y 20444..20700) e `RaccordoNE`;
            perimetro continuo (passo 4 uu). 20 auto ora dentro l'area passate a `_Col_v2_` (25 con collisione, 16 senza, fuori area).
            Line trace: ponte → pianerottolo senza fessure (0,2 cm), scala a rampa fino a Z 0, passerella fino a terra (X 46,1 m), ringhiere OK
            tranne un bordo aperto, nessun gradino > 40 cm, suolo continuo. Validazione 532/532, 0 errori. Memoria texture invariata 236 MiB.
            Render `docs/qa/uefn_mirabello_v1.png`, `_b.png` (parapetti del ponte a giorno, non pannelli pieni).
      - [x] (blender-artist) Correzioni v2 2026-11-20 (da §28; backup `blender/arte_mirabello_pre_fix_v2.blend`,
            `blender/blockout_blocco1_pre_fondale_v5.blend`, `blender/scripts/morin_mirabello_v1_backup.py.txt`; v1/v4 intatte):
            `SM_Mirabello_Pianerottolo_v2` 704 tri (+60), ringhiera bianca sul varco N X −1,72..−0,56 a Y −179,04 (h 1,15) + UCX_05
            (X −1,97..−0,55, Y −179,1..−179,0, Z 1,30..2,45), 9 UCX · `SM_Mirabello_Fondale_v2` 549 tri, 1 UCX box sottile ruotato lungo
            tutta la recinzione (X −0,5..113,6, h 1,25, spessore 0,12) · `SM_Mirabello_YachtB_v2` 522/282/77 tri, albero e boma in
            alluminio (cella ACCIAIO), genoa avvolto bianco (era il tubo BLU sullo strallo che da lontano sembrava l'albero), no UCX ·
            `exports/blockout/SM_Blockout_Fondale_v5.fbx` 397 tri, 41 UCX, blocco Z 7 m tagliato a X ≥ −136 (mesh e UCX_Edifici_00),
            collezione `Blockout_Fondale_v5` in `blockout_blocco1.blend`. FBX in `exports/mirabello/` (`_v2`, `_v2_LOD1/2`).
      - [x] (uefn-builder) **Import correzioni Mirabello v2** 2026-11-20 ~13:10 (`docs/uefn_arte.md` §29): mesh v2 su `Arte_Mirabello_Pianerottolo`
            (704 tri, 9 UCX), `Arte_Mirabello_Fondale` (549 tri, 1 UCX, ora Query Only), HISM `Arte_Mirabello_YachtB` (522/282/77, 23 istanze, No Collision);
            nuovo `Blockout_Fondale_v5` (397 tri, 41 UCX); `Blockout_Fondale_v4` **nascosto** (non cancellato). Trace: ringhiera N colpita 30/30 fino a
            +115 cm (alta ~1,15-1,25 m); recinzione 81/81 fino a Z 120 (Y 17243..17500); Fondale senza altre collisioni (0/1035); v5 = v4 tranne
            X −150,5..−138 (blocco Z 7 m tolto, lì nessun suolo: fuori area). Genoa bianco al LOD0. Validazione 538/538, 0 errori; nessun pacchetto sporco.
            Decisione dell'utente: pontili e yacht restano senza collisione (`decisioni.md`).
      - [x] (uefn-builder) **Auto tutte bianche** risolto (§29 B): 4 texture (`T_Morin_Auto_v2_D`, `T_Morin_Imbarco_D`, `T_Morin_Imbarco_Legno_D`,
            `T_Ponte_Acciaio_D`) avevano dati di piattaforma vuoti ("no miplevels") dal passo memoria del §27 (LODBias scritto durante la ricompilazione
            "senza alfa"); ricostruite con le stesse impostazioni. Memoria invariata 235,5-236,2 MiB. Render `docs/qa/uefn_auto_colori_fix.png`,
            `uefn_auto_colori_prima.png`, `uefn_mirabello_auto_fix.png`, `uefn_mirabello_v2_yacht.png`.
      - [ ] (blender-artist) `SM_Mirabello_YachtB_v2_LOD1/_LOD2`: tratti neri sullo strallo/genoa visti a 20-45 m (UV dei LOD da controllare).
      - [ ] (qa-tester) Sessione: barriere nuove di Mirabello, scala, passerella, ringhiera N, recinzione; auto colorate anche dopo riavvio dell'editor.
      - [x] (utente) Pontile_087 e yacht senza collisione: **accettato**, restano senza collisione (decisione 2026-11-20).
      - [ ] (utente) Foto di Mirabello: arrivo del ponte (scala e passerella), fronte del multipiano, pavimentazione del quai.
      - [ ] (utente) Foto laterale del ponte (inclinazione pennoni, n. stralli, profilo), dettaglio dell'imbocco e del concio apribile.
- [x] (geo-scout) Schede per la grafica di palme e banchina (2026-11-19): `ref/palme.md`, `ref/banchina.md`, `ref/asset_fonti.md`
      Specie: filari a prevalenza Phoenix dactylifera (tag OSM) con possibile P. canariensis (Comune, 2014): certezza media.
      Restano [S]: passo delle palme (9 m, coerente con il conteggio comunale), altezze, materiali del ciglio, bitte, scalette, lastre.
      Servono le foto elencate in fondo a `palme.md` e `banchina.md`
- [ ] (blender-artist) Kit banchina: modulo dritto 4 m, testata, bitta, scaletta (scheda `ref/banchina.md`)
      Da QA 2026-11-18: ciglio del molo continuo (oggi "a denti" X 1020 → 900 → 800) e parapetti del ponte svasati
      all'imbocco (oggi spigoli verticali di 1,1 m a Y 0)
      - [x] v1 2026-11-19 (in Blender, da importare): `SM_Banchina_Mod4m` (276 / 138 / 40 tri), `SM_Banchina_Bitta`
            (970 / 484 / 144), `SM_Banchina_Scaletta` (736 / 368 / 110), con UCX; FBX in `exports/banchina/` (LOD in file
            `_LOD1`/`_LOD2` separati). Texture 2048 `T_Banchina_Ciglio/Paramento/Ghisa_D/N/ORM` da Poly Haven CC0.
            Sorgente `blender/arte_banchina_palme.blend`; render `docs/qa/arte_banchina_v1.png`, `arte_contesto_v1.png`
      - [x] v2 2026-11-19: texture del ciglio e del colore del paramento dalle foto dell'utente, stessi FBX ri-esportati
            (geometria invariata). Render `docs/qa/arte_banchina_v2.png`, `arte_contesto_v2.png`. Copia v1: `blender/arte_banchina_palme_v1.blend`
      - [x] (blender-artist) testata/angolo e raccordo col molo; modulo con nicchia per la scaletta — banchina v2 del 2026-11-20 (vedi sotto)
      - [x] (blender-artist) **Banchina v2, 2026-11-20** (in Blender ed esportata, DA IMPORTARE): `blender/arte_banchina_v2.blend`,
            script `blender/scripts/morin_banchina_v2.py`, FBX in `exports/banchina_v2/` (LOD in file `_LOD1/_LOD2` con rotazione nei vertici),
            posizioni UE `exports/banchina_v2/banchina_posizioni_v2.csv` (83 righe, formato a 6 colonne). Tri LOD0/1/2:
            `SM_Banchina_Mod4m_v2` 164/92/12 (ciglio a 3 grandi blocchi bianchi, toro r 0,15) · `SM_Banchina_Mod4m_Nicchia` 234/146/58 ·
            `SM_Banchina_Scaletta_v2` 448/202/82 (a filo nella nicchia, UV puliti) · `SM_Banchina_Bitta_v2` 970/484/144 (UV degeneri corretti) ·
            `SM_Banchina_Testata` 845/473/39 (smusso 45° + ciglio est del molo fino a Y 62) · `SM_Banchina_Testata_Fine` 67/39/19 ·
            `SM_Morin_AncoraMonumento` 1506/662/258 (2,70 × 3,16 × 2,72 m, X 226 Y 83). Texture `blender/textures/banchina_v2/T_Banchina_Blocchi_*`.
            Confronti `docs/qa/arte_banchina_v3_confronto_ciglio.png`, `_ancora.png`. Scelte e [S] in `docs/decisioni.md` (2026-11-20).
      - [x] (uefn-builder, 2026-11-20 ~05:10-05:25) import della banchina v2 (`docs/uefn_arte.md` §21): 7 mesh in `LaSpezia/Arte/Banchina`
            (tri LOD0/1/2 come da Blender, UCX 1/1/3/1/3/1/4 convessi, Nanite off, Simple-as-Complex, MinLOD L/M 2), `T_Banchina_Blocchi_D/N/ORM`
            2048 (LODBias 0) + `MI_Banchina_Blocchi`; Ghisa/Paramento riusano le MI v1. HISM nuovi `Arte_Banchina_Moduli_v2` (54),
            `_Nicchie` (4), `_Scalette_v2` (4), `_Bitte_v2` (**6**, solo X ≤ 90 m: decisione dell'utente, zona d'imbarco), attori
            `Arte_Banchina_Testata`, `_Testata_Fine`, `_AncoraMonumento`. **Nascosti, non cancellati:** `Arte_Banchina_Moduli`, `_Bitte`, `_Scalette`.
            Line trace: ciglio continuo X 19,0-251,4 m (testata/Mod_00 senza buchi), scalette nelle nicchie con collisione, ancora solida.
            Render `docs/qa/uefn_banchina_v2.png`. Validazione 393/393, 0 errori.
      - [x] (utente, 2026-11-20) DECISO: l'ancora resta dov'è, deroga alla corsia di 8 m in `docs/decisioni.md` (gioco rimandato).
            L'ancora monumentale (Y 81,8-84,9 m) occupa 3,2 m dei 9 m del camminamento e lo divide:
            1,8 m lato mare e 4,1 m lato palme, sotto gli 8 m di corsia libera (§3) per ~2,7 m di lunghezza. Nella foto
            `banchina_vista_montagne_verso_ponte.jpg` sta davvero sul camminamento: accettare la deroga o spostarla verso la fascia palme.
      - [x] (orchestratore + utente) quota dell'acqua: DECISO 2026-11-19, acqua a −1,0 m. Applicato da uefn-builder: device
            Acqua V2 da Z −534 a −484, superficie Z −100, fondo −484, barriere (base −700) invariate, nessun buco sotto il ponte né a Mirabello
      - [x] (uefn-builder) import, materiali con ORM, LOD — 2026-11-19, dettagli in `docs/uefn_arte.md`.
            `LaSpezia/Arte/Banchina`: Mod4m 276/138/40 tri, 400×55×300 uu, 1 convesso; Bitta 970/484/144, 40×40×46,6, 1 convesso;
            Scaletta 736/368/110, 55×50,5×333,7, 3 convessi (= UCX). Texture 2048 (D embedded, N/ORM da `blender/textures/`).
            MI su master `M_Morin_Master_PBR` (ORM R/G/B = AO/Rough/Metal). Nanite off, collisione Simple-as-Complex.
            Posa HISM: `Arte_Banchina_Moduli` 58 moduli X 1920..25120 sulla retta del ciglio del blockout (+8 cm verso il mare, Z +2,5),
            `Arte_Banchina_Bitte` 18 (ogni 12 m, X 26-230 m), `Arte_Banchina_Scalette` 4 (X 44/92/140/188 m).
            Nota: `import_lod` ignora la rotazione −90° del nodo → LOD importati con un giro (vedi doc). Render `docs/qa/uefn_arte_v2_*.png`
      - [x] (blender-artist) pulire normali/tangenti degeneri di Bitta e Scaletta (avvisi all'import); LOD esportati con la rotazione
            applicata ai vertici; pezzo testata/angolo (estremità a vista a X 19,2 m e 251 m) — fatto nella banchina v2 (2026-11-20)
      - [ ] (qa-tester) verifica in sessione: bitte e moduli solidi, risalita dalle scalette, nuoto con l'acqua a −1 m
- [ ] (blender-artist) Palma A + 2 varianti: schede `ref/palme.md` e `ref/asset_fonti.md`
      Dalle foto dell'utente: PalmaA = **P. canariensis**; le varianti B/C = dactylifera slanciate
      - [x] v1 `SM_Morin_PalmaA` 2026-11-19 (in Blender, da importare): 7.536 / 3.660 / 904 tri, UCX sul tronco, bbox
            9,2 × 9,5 × 11,6 m; FBX in `exports/palme/`. Fronde su card (atlas procedurale 2048 con alfa, two-sided),
            tronco a rombi procedurale + Poly Haven CC0. Render `docs/qa/arte_palmaA_v1.png`
      - [x] v2 2026-11-19: 8.480 / 3.588 / 1.000 tri, bbox 10,0 × 10,1 × 12,0 m; tronco Ø 0,8 m con piede svasato,
            ananas Ø ~1,3 m con squame più grandi, chioma asimmetrica e ricadente, 6 fronde secche; texture di tronco e
            colori delle fronde dalle foto dell'utente. Render `docs/qa/arte_palmaA_v2.png`
      - [ ] PalmaB / PalmaC (dactylifera)
      - [x] (uefn-builder) import, materiale masked two-sided, LOD, sostituzione delle 53 palme segnaposto — 2026-11-19
            `LaSpezia/Arte/Palme/SM_Morin_PalmaA` 8.480/3.588/1.000 tri, 1002×1010×1200 uu, 1 convesso solo sul tronco (nessun impatto
            nella chioma). Fronde su `M_Morin_Master_PBR_Masked` (masked, two-sided, alfa della diffusa). Nanite off.
            `Arte_Palme_PalmaA` (HISM, 53 istanze alle posizioni CSV, yaw casuale, scala 0,9-1,1). Segnaposto `Blockout_Palme_HISM`
            nascosto (Z −10000, cartella `Blockout/Sostituiti`), non cancellato. Linea di vista sulle antenne libera (chioma più vicina a 6,7 m)
      - [ ] (qa-tester) palme HISM visibili e solide in sessione
- [ ] (blender-artist) Kit pavimentazione e cordoli
      - [x] texture 2048 pronte (2026-11-19, dalle foto dell'utente): `T_Pav_Lastre_*` (tile 3,2 m, lastre 0,4 × 0,6-0,8 m,
            lati lunghi trasversali alla passeggiata), `T_Pav_Cubetti_*` (tile 3,2 m, coda di pavone), `T_Pav_Fascia_*`
            (tile 1 m, pietra chiara). Materiali `M_Pav_*` nel .blend; nessuna mesh ancora
      - [x] (uefn-builder) texture importate in `LaSpezia/Arte/Pavimentazione` e istanze `MI_Pav_Lastre`/`_Cubetti` (tile 3,2 m),
            `MI_Pav_Fascia` (1 m) su `M_Morin_Master_Pav`, che proietta in coordinate mondo (le UV del blockout sono nulle).
            `MI_Pav_Lastre` messo come override sull'attore `Blockout_Passeggiata` (slot Pietra), asset invariato. La fascia palme mostra
            lastre finché non arriva la mesh. 2026-11-19
      - [x] mesh v1 2026-11-19 (in Blender, da importare): sorgente `blender/arte_pavimentazione.blend` (script
            `blender/scripts/morin_pav_kit.py`), FBX in `exports/pavimentazione/`, posizioni UE in `pav_posizioni.csv`.
            `SM_Pav_Camminamento_4m` 2 tri (4 × 8,16 m, stesse trasformazioni dei 58 moduli banchina, Z 0),
            `SM_Pav_Cordolo_9m` 76/26/18 tri (striscia tattile + cordolo chiaro a +3 cm), `SM_Pav_FasciaPalme_9m` 50 tri
            (cubetti + fasce chiare 0,25 m, 27 istanze a X 975 + 900k uu), `SM_Pav_Aiuola` 64/26/18 (2,2 m, 53 alle palme),
            `SM_Morin_Panchina` 240/104/32 (2,2 × 0,5 × 0,45 m, 4 istanze X 34,5-61,5 m). LOD esportati con rotazione nei vertici
            (`morin_export.py`, nuova opzione `bake_rotation`). Texture nuova `T_Pav_Terra_*` (procedurale). Blockout
            ribassato `exports/blockout/SM_Blockout_Passeggiata_Pav.fbx` (128 tri, 17 UCX). Render `docs/qa/arte_pav_v1_corsia.png`,
            `arte_pav_v1_alto.png`. [S]: cordolo quasi a raso (OSM dice 20 cm), misure di aiuole, fasce e panchine stimate dalle foto
      - [x] (uefn-builder) 2026-11-19: kit importato in `LaSpezia/Arte/Pavimentazione` (senza texture/materiali duplicati), Nanite off,
            Simple-as-Complex, convessi = UCX (blockout: 13, come gli oggetti UCX dell'FBX, non 17). LOD di cordolo/aiuola/panchina
            via asset temporanei (`import_lod` li ruota ancora di +90°). `MI_Pav_Terra` (tile 2 m). Posa HISM in `Arte/Pavimentazione`:
            58 camminamento, 27 fascia, 27 cordolo, 53 aiuole, 4 panchine. Banchina −2,5 cm (moduli Z 0, bitte −1,2, scalette −1,3).
            `Blockout_Passeggiata` → `SM_Blockout_Passeggiata_Pav`. Tinta lastre (0,60; 0,56; 0,48) verso il grigio-bruno delle foto.
            Trace: nessun buco, cordolo +3, aiuole +4,5, panchine +45; linea di vista invariata; validazione pulita; sessione cotta,
            download 12,1 MiB. Dettagli e problemi aperti in `docs/uefn_arte.md` §11
      - [ ] (qa-tester) prova in sessione di cordolo, aiuole, panchine e raccordo ciglio; (utente) colore dei cubetti, cordolo +3 cm [S]
      - [x] v2 fascia palme + arredi 2026-11-19 (in Blender, da importare; dati [V-utente] in `ref/sezione.md` §6): filari allineati,
            fascia a **Z +0,15** con cordolo a gradino di 15 cm, strisce sul bordo aiuole lato corridoio + trasversale a metà fra due palme.
            Ri-esportati con lo stesso nome: `SM_Pav_Cordolo_9m` 74/24/20, `SM_Pav_FasciaPalme_9m` 36, `SM_Pav_Aiuola` 64/26/18 (3,6 × 3,0 m),
            `SM_Morin_Panchina` 306/134/42 (2,8 × 0,5 × 0,45 m, 3 piedi). Nuovi in `exports/arredi/`: `SM_Morin_Lampione` 2.400/1.078/294
            (1,48 × 0,38 × 4,82 m, 2 UCX), `SM_Morin_Tombino` 20/4/4 (1,76 × 0,60 m, 1 UCX), `SM_Morin_Gazebo` 2.522/1.344/574
            (4,0 × 3,46 × 4,25 m, 16 UCX). Posizioni `exports/pavimentazione/pav_posizioni_v2.csv` (194 istanze) e `palme_posizioni_v2.csv`
            (53 palme, Z 15). Copia v1: `blender/arte_pavimentazione_v1.blend`. Render `docs/qa/arte_pav_v2_*.png`
      - [x] (uefn-builder) v2 + v3 in UEFN 2026-11-19 (11:27-11:45 UTC; il primo tentativo delle 11:16 si era fermato per una finestra
            modale): import da zero in `LaSpezia/_Temp` con `ImportFile` e copia nell'asset esistente di LOD0/1/2 e collisione (metodo e cosa
            NON usare in `docs/uefn_arte.md` §12). Cordolo 74/24/20 (2 UCX), fascia 36 (1), aiuola 64/26/18 (1), panchina 306/134/42 (1),
            lampione 2.400/1.078/294 (2), tombino 20/4/4 (1), gazebo v3 2.570/1.392/432 (16): bbox di ogni LOD verificate, Nanite off,
            Simple-as-Complex. MI nuove `MI_Morin_Ghisa/Globo/Tombino/Gazebo_Fregio` (+ master `M_Morin_Master_Emissivo`), texture tombino
            1024 e fregio 2048×512; tinta `MI_Pav_Cubetti` (0,62; 0,58; 0,52). Posa: 54 aiuole, 13 panchine, 54 palme (Z 15), HISM
            `Arte_Arredi_Lampioni` 7 e `Arte_Arredi_Tombini` 8, `Arte_Arredi_Gazebo` a (2550, −9300, 15). Trace: gradino cordolo 15 cm,
            fascia da X 9,75, lampioni solidi solo nel fusto, tombini a raso, gazebo senza incastri (3 varchi liberi), 54/54 tronchi,
            linea di vista invariata. Validazione 68/68, push v6: download 13,0 MiB. 33 temporanei in `_Temp` (non cancellati, elenco nel doc).
            Render `docs/qa/uefn_pav_v3_*.png`
      - [ ] (utente) conferma misure [S]: aiuola 3,6 × 3,0, spostamento panchina 0,5 m verso il mare, pensilina Ø 3,2 m (dalle foto coincide con OSM)
      - [x] v3 gazebo e posizioni 2026-11-19 (in Blender, da importare; correzioni [V-utente]): tetto a piramide esagonale con falde
            a ~30°, lanternino e pinnacolo, h 5,12 m; `SM_Morin_Gazebo` **2.570 / 1.392 / 432 tri** (4,0 × 3,46 × 5,12 m, 16 UCX, tetto = 1 convesso)
            in `exports/arredi/gazebo_v3/` (stessi nomi file). Un solo gazebo a **X 25,5, Y 93** (UE 2550, −9300, 15), fra la 2ª e la 3ª palma;
            torna Palma_F1_04 (X 39) con l'aiuola: **54 palme**. CSV `pav_posizioni_v3.csv` (195 istanze) e `palme_posizioni_v3.csv` (54),
            controllo impronte 0 conflitti. Rispetto alla v2 cambiano solo: Gazebo_00 (X 4000 → 2550), + Aiuola_F1_04 e + Palma_F1_04 (3900, −9260, 15).
            Copia v2: `blender/arte_pavimentazione_v2.blend`. Render `docs/qa/arte_pav_v3_gazebo.png`, `arte_pav_v3_dalponte.png`
      - [x] (uefn-builder) v3 applicata insieme alla v2 (vedi sopra): gazebo da `gazebo_v3/`, 54 palme e 54 aiuole
      - [ ] (qa-tester) prova in sessione della v3: cordolo, gazebo (ingresso dai varchi), panchine, lampioni; (utente) tinta cubetti e globi;
            (temporanei di `LaSpezia/_Temp` cancellati il 2026-11-20, `docs/uefn_arte.md` §41)
- [~] (blender-artist) Arredi: lampione, panchina, cestino, parapetto
      2026-11-19: lampione, panchina v2, tombino e pensilina fatti (vedi kit pavimentazione v2). Restano cestino, rastrelliere, parapetto
      2026-11-20: cestino (252/126/37 tri), rastrelliera (768/346/114) e parabordo (58/28/8) fatti in `exports/imbarco/` (vedi sotto). Resta il parapetto
- [x] (blender-artist) Battello turistico stilizzato, senza marchi reali — imbarco v1 2026-11-20, in Blender (da importare)
      `blender/arte_imbarco.blend`, `blender/scripts/morin_imbarco.py`, texture `blender/textures/imbarco/` (atlante + legno 2048),
      FBX `exports/imbarco/` (LOD0 con UCX, LOD1/2 con rotazione nei vertici), CSV `exports/imbarco/imbarco_posizioni_v1.csv` (22 righe).
      `SM_Morin_Battello` 3.351/1.675/501 tri, 32,0 × 7,5 × 8,3 m, origine sulla linea di galleggiamento (Z −100), 19 UCX;
      `SM_Morin_PontileImbarco` 1.240/620/185 tri, 7,1 × 28,6 m, 18 UCX; `SM_Morin_Biglietteria` 324/162/48 tri, 3,4 × 2,6 × 3,1 m.
      Confronto `docs/qa/arte_imbarco_v1_confronto.png`
      - [x] (uefn-builder) import e posa da CSV 2026-11-20 (`docs/uefn_arte.md` §22): 6 mesh in `LaSpezia/Arte/Imbarco` (LOD 3, tri e UCX
            come da Blender), 6 texture 2048 LODBias 0, `MI_Morin_Imbarco` + `MI_Morin_Imbarco_Legno`; Outliner `Arte/Imbarco`: battello, pontile,
            biglietteria singoli + HISM cestini (9), rastrelliere (3), parabordi (7). **Battello spostato a X 6656 (CSV 6670, −14 cm)**: i parabordi
            del battello entravano 9-12 cm nel bottazzo del pontile. Line trace ok (varco di poppa, ponti, pontile, scalette libere, acqua). Render
            `docs/qa/uefn_imbarco_v1.png`
      - [ ] (blender-artist) allineare `BATT_POS` a X 66,56 in `morin_imbarco.py` e nel CSV (o ridurre parabordi/bottazzo)
      - [ ] (qa-tester) in sessione: salita a bordo dal varco (fessura 40-55 cm sull'acqua fra pontile e scafo), rampa del pontile, scala di poppa
      - [ ] (utente) conferma [S]: dimensioni del battello, quota impalcato −0,34, pali e non galleggianti, posizione della biglietteria
- [~] (blender-artist) **Imbarco v2 e ingresso della marina dalle foto nuove** 2026-11-20 (in Blender, **da importare**). Scheda
      `ref/foto_nuove_2026-11-20.md` §7-§8. Script `blender/scripts/morin_imbarco_v2.py`, `morin_marina_ingresso.py`, `morin_atlas_v2.py`;
      .blend `blender/arte_imbarco.blend` (backup `arte_imbarco_pre_v2.blend`), `blender/arte_marina.blend` (backup `arte_marina_pre_ingresso.blend`).
      Confronti `docs/qa/arte_biglietteria_v2_confronto.png`, `docs/qa/arte_marina_ingresso_confronto.png`. LOD con bbox entro lo 0,1 %, normali con
      ray test (0 facce rovesciate, tranne 5 impatti radenti fra le scossaline doppie della biglietteria).
      | Asset | Tri LOD0/1/2 | Dimensioni (m) | UCX |
      |---|---|---|---|
      | `SM_Morin_Biglietteria_v2` | 1.268 / 1.116 / 860 | 8,30 × 8,90 × 8,15 (pennone 8 m) | 16 |
      | `SM_Morin_PontileImbarco_v2` | 3.436 / 1.916 / 1.048 | 8,59 × 28,21 × 5,14 (pali a −4) | 13 |
      | `SM_Morin_Traghetto_v2` | 4.452 / 3.324 / 1.286 | 28,0 × 7,14 × 10,12 | 19 |
      | `SM_Morin_Marina_Ufficio` | 3.407 / 2.001 / 591 | 11,48 × 7,85 × 6,33 (catene in acqua) | 7 |
      | `SM_Morin_Marina_Portale` | 1.542 / 671 / 591 | 3,30 × 1,82 × 3,00 | 9 |
      | `SM_Morin_Marina_Passerella_v2` | 260 / 180 / 84 | 4,30 × 2,80 × 1,72 | 3 |
      | `SM_Banchina_Bitta_Ruggine` | 336 / 252 / 88 | 0,40 × 0,40 × 0,71 | 1 |
      Texture nuove: `blender/textures/imbarco_v2/` (atlante 2048, righe 1024, legno 2048, rete 512 con alfa, schermo 1024×512) e
      `blender/textures/marina_ingresso/` (atlante 2048, doghe 1024, lamiera blu 1024, ruggine 512×1024); fonti in `docs/CREDITS.md` ([SV]).
      - [x] (uefn-builder, 2026-11-20 ~22:00-22:20, `docs/uefn_arte.md` §43) **Fatto**: 7 mesh (tri e UCX = tabella), 24 texture, 9 MI
            (rete masked two-sided, schermo su `M_Morin_Master_PBR_Emissive` intensità 2), posa da CSV; nascosti battello/pontile/biglietteria v1,
            circolo e 3 passerelle v1; `Bitta_04` → X 7700. Cancello → pontile → testa percorribile (asse X 7150, luce ~1,1 m); varco di poppa
            del traghetto ~1 m con fessura 50 cm e gradino 39 cm. Passerelle L_Gamba e NE ok. **Problema: il portale della marina non si
            attraversa** (varco libero ~0,5 m per gli UCX delle ante) → blender-artist. Catture `docs/qa/uefn_biglietteria_v2.png`, `uefn_marina_ingresso.png`.
      - [x] (blender-artist, 2026-11-20 ~23:00) **`SM_Morin_Marina_Portale_v2`** (`exports/marina/SM_Morin_Marina_Portale_v2{,_LOD1,_LOD2}.fbx`):
            nella v1 l'anta +X era modellata **chiusa** (cerniera al centro, x 0..0,9) e la −X aperta di 70°: luce reale 0,61 m. v2: **entrambe le
            ante aperte di 90° verso il mare** (cerniere 3,5 cm dentro i montanti, ante a x ±0,855..0,915), UCX delle ante = convessi con le
            stesse matrici della mesh, niente UCX dell'anta chiusa. **Test capsula in Blender** (r 0,34, alta 1,76, spinta città → mare,
            `morin_marina_ingresso.capsule_test`): v1 **bloccata a ogni X**; v2 **passa con i centri da −0,51 a +0,51 m = luce 1,70 m** per
            tutta l'altezza (limitata dalle ante, UCX 07/08). Tri **1.542 / 671 / 230**, 9 UCX, 3,30 × 1,82 × 3,00 m, bbox LOD = LOD0 (0 %),
            stessa origine e bbox UE della v1 (X −175..155, Y −20..162, Z 0..300); sagoma dei LOD controllata in vista solid.
            Backup `blender/arte_marina_pre_portale_v2.blend`.
      - [x] (uefn-builder, 2026-11-20 ~22:40-22:52, `docs/uefn_arte.md` §44) **Fatto**: `SM_Morin_Marina_Portale_v2` in `Arte/Marina`, tri
            1.542/671/230, 9 convessi, bbox = v1, sezioni dei LOD rimappate per slot, MI della v1; assegnato ad `Arte_Marina_Portale` (posa
            invariata, nessun override). **Capsula r 34 / hh 88 a Z 93/95/120: centri liberi X 15049-15151 → luce 1,70 m**; percorso
            camminamento → portale → passerella Spina → pontile (Z 0 → −45) senza blocchi, gradino max 2,5 cm, architrave fuori portata.
            Cattura `docs/qa/uefn_marina_portale_v2.png`.
      - [x] ~~(uefn-builder) **Sostituire il portale**: importare `SM_Morin_Marina_Portale_v2` in `Arte/Marina` (LOD0 con UCX, LOD1/2 come LOD,~~
            sezioni rimappate per slot; slot e MI come la v1: `MI_Morin_Marina_Ingresso`, `MI_Morin_Marina_LamieraBlu`), poi assegnarlo
            all'attore `Arte_Marina_Portale` (posa invariata (15100, −8120, 0), yaw 0). La v1 resta nel content browser. Verifica: capsula r 34 /
            hh 88 lungo Y da −8300 a −7950 a X 15050-15150 (luce attesa X ≈ 15015-15185) e passerella Spina oltre il portale.
      - [x] ~~(uefn-builder) Import in `LaSpezia/Arte/Imbarco` e `LaSpezia/Arte/Marina` (LOD0 con UCX, LOD1/2 come LOD), posa da~~
            `exports/imbarco/imbarco_posizioni_v2.csv` (3 righe) e `exports/marina/marina_ingresso_v1.csv` (6 righe). Materiali:
            `M_Morin_Bigl_Rete` **masked a doppia faccia** (alfa nella D); `M_Morin_Bigl_Schermo`: D collegata anche all'**emissive** (~2);
            `M_Morin_Imbarco_Legno` delle passerelle v2 = MI esistente `MI_Morin_Imbarco_Legno`.
            **Nascondere, non cancellare:** gli attori v1 di battello, pontile e biglietteria (`docs/uefn_arte.md` §22),
            l'attore `SM_Morin_Marina_Circolo` (circolo Vento Contrario) e le 3 passerelle `SM_Morin_Marina_Passerella` (Spina, L_Gamba, NE).
            Controllare: istanza `Bitta_04` delle bitte v2 della banchina (X 7400): cade 0,5 m davanti alla casetta est, sotto la tenda
            (eventualmente spostarla a X 7700).
            Line trace: piastra → cancello aperto (luce 1,1 m) → tettoia → rampa → testa; varco di poppa del traghetto (lato pontile) verso la
            testa del pontile (Y 52-54); passerella Spina oltre l'anta aperta del portale; memoria dopo l'import.
      - [ ] (utente) confermare: righe da 18 cm (13 per facciata); anta del cancello della biglietteria aperta (passaggio 1,1 m) e anta del
            portale della marina aperta; retro dell'ufficio (finestre e porta inventate, D4).
- [~] (blender-artist) **Dettagli della radice dalle foto nuove** 2026-11-20 (in Blender, **da importare**): dehors fila A, cestino v2, cartelli
      d'inizio passeggiata e new jersey in plastica, Sirena, 3 pescherecci, pontiletto OSM. Scheda `ref/foto_nuove_2026-11-20.md` §2-§6.
      Script `blender/scripts/morin_dettagli_radice.py`; .blend `blender/arte_dettagli_radice.blend` (copia di `arte_molo.blend` con le
      collezioni `DETT_Kit` e `DETT_Contesto`). FBX in `exports/dettagli/` (19 asset × LOD0/1/2). Posa `exports/dettagli/dettagli_posizioni_v1.csv`
      (119 righe, coordinate UE), sostituzione cestini `exports/dettagli/dettagli_cestini_sostituzione_v1.csv` (9 righe).
      Confronti `docs/qa/arte_dettagli_{dehors,cestino,cartelli,pescherecci,sirena}.png` (render Cycles CPU: **la vista OpenGL di Blender su
      questa macchina disegna solo strisce**, anche su file riaperto; i render Cycles sono corretti). LOD con bbox entro il 2 % (max 1,97 %),
      ray test dall'esterno: 0 facce rovesciate sugli asset chiusi; impatti residui solo radenti (telo doppio degli ombrelloni 0,5 %, sotto la
      chioma delle fioriere 1 %, labbro della bocca del cestino 1,2 %).
      | Asset | Tri LOD0/1/2 | Dimensioni (m) | UCX |
      |---|---|---|---|
      | `SM_Molo_Ombrellone3x3` | 362 / 202 / 134 | 3,01 × 3,01 × 3,00 | 2 |
      | `SM_Molo_Ombrellone4x4` | 362 / 202 / 134 | 4,01 × 4,01 × 3,15 | 2 |
      | `SM_Molo_TavoloNero` | 70 / 62 / 44 | 0,70 × 0,70 × 0,75 | 3 |
      | `SM_Molo_SediaNera` | 128 / 72 / 56 | 0,55 × 0,44 × 0,86 | 2 |
      | `SM_Molo_FiorieraAntracite` | 280 / 156 / 72 | 1,24 × 0,77 × 1,45 (vaso 1,0 × 0,45 × 0,45) | 2 |
      | `SM_Molo_Lavagna` | 104 / 104 / 104 | 0,45 × 0,56 × 1,06 | 1 |
      | `SM_Molo_CavallettoPescheria` | 104 / 104 / 104 | 0,45 × 0,62 × 1,08 | 1 |
      | `SM_Molo_Insegna_PescatoriPigri` | 100 / 68 / 52 | 1,00 × 0,04 × 1,20 | 1 |
      | `SM_Molo_Insegna_RetiBucate` | 12 / 12 / 12 | 1,30 × 0,03 × 0,38 | 1 |
      | `SM_Morin_Cestino_v2` | 534 / 298 / 172 | 0,50 × 0,41 × 0,95 | 2 |
      | `SM_Morin_PaloCartelli` | 126 / 102 / 66 | 1,23 × 0,08 × 3,23 | 2 |
      | `SM_Morin_NJPlastica_Blu` / `_Bianca` | 86 / 86 / 54 | 1,20 × 0,45 × 0,75 | 2 |
      | `SM_Molo_Sirena` | 914 / 612 / 376 | 1,40 × 1,01 × 2,10 (+0,15 di posa) | 3 |
      | `SM_Molo_Peschereccio14` | 1.665 / 1.115 / 519 | 14,0 × 4,85 × 6,92 | 0 (barca) |
      | `SM_Molo_Peschereccio11` | 1.561 / 1.035 / 483 | 11,0 × 4,25 × 5,57 | 0 (barca) |
      | `SM_Molo_GozzoTuga` | 1.319 / 865 / 425 | 8,5 × 3,03 × 3,60 | 0 (barca) |
      | `SM_Molo_Pontiletto_Nord` | 308 / 212 / 96 | 2,59 × 35,2 × 2,09 (Y 0 → 35) | 1 |
      | `SM_Molo_Pontiletto_Sud` | 564 / 372 / 152 | 3,56 × 78,0 × 2,09 (Y −77,8 → 0) | 1 |
      Texture `blender/textures/dettagli/`: atlante `T_Molo_Dettagli` 2048 (pannelli vettoriali + porzioni [SV]), `T_Molo_Arbusto` 1024 (opaca,
      [SV] da R2), `T_Molo_Arbusto_Card` 512 con alfa; legno del pontiletto = `M_Morin_Imbarco_Legno` esistente.
      - [x] (uefn-builder, 2026-11-20 ~22:00-22:20, `docs/uefn_arte.md` §43) **Fatto**: 19 mesh in `Arte/Dettagli` (tri e UCX = tabella),
            9 texture, 3 MI (`MI_Molo_Arbusto_Card` masked two-sided); 119 righe posate (HISM: 53 sedie, 18 tavoli, 16 fioriere, 7 ombrelloni 3x3,
            9 cestini v2, 2+2 new jersey; pescherecci Custom/No Collision, 0 colpi su 198 trace); `Arte_Imbarco_Cestini` (9 v1) nascosto.
            Pontiletto Sud lontano 3,7 m dal ponte, nessuna intersezione: **lasciato visibile**. Insegne 1,4-7 cm davanti alla collisione della
            facciata, nessuno sfarfallio in cattura. **Corsia**: lavagna (X 5,4-6,0) e cavalletto pescheria (X 4,8-5,3) posati dal CSV stanno
            dentro X 4,2-9,55 → da spostare nel CSV o confermare. Corridoio verso il ponte: nessun oggetto nuovo. Catture `docs/qa/uefn_dehors.png`,
            `uefn_sirena.png`, `uefn_cartelli.png`, `uefn_pescherecci.png`.
      - [x] (blender-artist, 2026-11-20 ~23:00) **Lavagna e cavalletto fuori dalla corsia** in `exports/dettagli/dettagli_posizioni_v2.csv`
            (119 righe; la v1 resta intatta): `Lavagna_00` (570, −9280, yaw −55) → **(375, −9070, 1, yaw 0)**, ingombro X 3,52-3,98 m fra le
            fioriere A3 di Y 86,4 e 91,8; `Cavalletto_RistoLischeria` (510, −10040, yaw −45) → **(330, −9860, 1, yaw 0)**, ingombro X 3,07-3,53 m
            in fila con le fioriere A2, 29 cm prima della prima. Fronte verso la corsia. `check_layout` v2: nessun nuovo conflitto (restano solo le
            sedie infilate sotto i tavoli, come nella v1). Le 16 righe delle fioriere puntano a `SM_Molo_FiorieraAntracite_v2` (pose invariate).
      - [x] (blender-artist, 2026-11-20 ~23:10) **`SM_Molo_FiorieraAntracite_v2`** (`exports/dettagli/SM_Molo_FiorieraAntracite_v2{,_LOD1,_LOD2}.fbx`):
            la chioma v1 era un ellissoide unico (una palla). v2: siepe di **5 cupole sfalsate** (cime 1,10-1,40 m) appoggiate sulla terra, massa al
            90 % e **210 card piccole** (0,13-0,22 m contro 0,32-0,46 della v1: foglie circa dimezzate con la stessa texture), inclinate a caso e
            sporgenti → profilo irregolare. Tri **936 / 430 / 174**, 2 UCX (uguali alla v1), 1,24 × 0,77 × 1,42 m, bbox LOD 0 / 0,7 %; stessi
            materiali e texture (`M_Molo_Dettagli`, `M_Molo_Arbusto`, `M_Molo_Arbusto_Card`). Render Cycles CPU v1/v2/LOD1/LOD2 controllato.
            Backup `blender/arte_dettagli_radice_pre_fioriera_v2.blend`.
      - [x] (uefn-builder, 2026-11-20 ~22:40-22:52, `docs/uefn_arte.md` §44) **Fatto**: `SM_Molo_FiorieraAntracite_v2` in `Arte/Dettagli`
            (936/430/174 tri, 2 convessi, MI v1, card su `MI_Molo_Arbusto_Card` masked two-sided) assegnata all'HISM `Arte_Dettagli_Fioriere`
            (16 istanze = CSV v2, scarto 0). Lavagna (375, −9070, 1) e cavalletto (330, −9860, 1) yaw 0, nessuna sovrapposizione.
            **Corsia X 4,2-9,55 / Y 62-108** (2.310 trace a Z 15/60/100/150/190 nei due versi + capsule a 7 X): libera, salvo la palma in vaso
            del ristorante C (X 746-854, Y −6740..−6660) già nota; il cordolo `Arte_Pav_AngoloMolo` è toccato solo a X 955 (bordo corsia).
            Cattura `docs/qa/uefn_dehors_v2.png`.
      - [x] ~~(uefn-builder) **Fioriera v2 e spostamento delle due istanze**: importare~~ `SM_Molo_FiorieraAntracite_v2` in `Arte/Dettagli` (LOD0
            con UCX, LOD1/2 come LOD, sezioni rimappate per slot; MI `MI_Molo_Dettagli`, `MI_Molo_Arbusto`, `MI_Molo_Arbusto_Card`) e assegnarla
            all'HISM `Arte_Dettagli_Fioriere` (16 istanze, pose invariate). Spostare `Arte_Dettagli_Lavagna_00` a (375, −9070, 1) yaw 0 e
            `Arte_Dettagli_Cavalletto_RistoLischeria` a (330, −9860, 1) yaw 0 (righe del CSV v2). Verifica: trace sulla corsia X 420-955,
            Y −10800..−6200: nessun oggetto nuovo; catture del dehors da confrontare con `docs/qa/uefn_dehors.png`.
      - [ ] (qa-tester) In sessione: salita sul traghetto v2, cancello biglietteria, pontiletti (gradino 35 cm), insegne, barche senza collisione.
      - [x] ~~(uefn-builder) Import in `LaSpezia/Arte/Dettagli` (LOD0 con UCX, LOD1/2 come LOD, metodo §12 di `docs/uefn_arte.md`); posa da~~
            `dettagli_posizioni_v1.csv` (asset ripetuti come HISM: 53 sedie, 18 tavoli, 16 fioriere, 8 ombrelloni, 9 cestini). Materiali:
            `M_Molo_Arbusto_Card` **masked a doppia faccia** (alfa nella D); `M_Morin_Imbarco_Legno` = MI esistente `MI_Morin_Imbarco_Legno`.
            Pescherecci **senza collisione** (come le barche della marina). Pontiletto: due pezzi in coordinate mondo, posa (0,0,0); se il pezzo
            Sud tocca qualcosa del ponte o della rampa, nasconderlo e segnalarlo.
            **Nascondere, non cancellare:** i 9 cestini `Cestino_00..08` (`SM_Morin_Cestino`, CSV di sostituzione). Controllare che nella fascia
            X 0-4,2 / Y 62-108 (dehors) e attorno a (13,8; 91,9) (Sirena) e (16-22; 78-81,5) (cartelli e new jersey) non ci siano altri arredi
            (nei CSV esportati non ne risultano). Le due insegne si sovrappongono alle facciate di `SM_Molo_Edificio_A1A2` (scudo generico e
            pannello liscio dell'atlante facciate restano sotto, coperti): verificare in gioco che non ci sia z-fighting.
            Line trace: corsia X 4,2-9,55 libera fra Y 62 e 108; salita sul pontiletto dal molo (gradino 0,35 m); memoria dopo l'import.
      - [ ] (utente) confermare [S]: orientamento della Sirena (guarda la strada, −X), verso dei cartelli (rivolti al molo, az ≈ 300°),
            posizione delle 4 new jersey (D2), pontiletto calpestabile a Z −0,35 largo 1,8 m lungo tutto il ciglio OSM.
- [~] (blender-artist) Pini, oleandri, aiuole della fascia verde (2026-11-19: oleandri ad alberello e panchina lunga fatti, vedi Giardini a Mare v1; pino domestico nel kit molo)
- [x] (geo-scout) Scheda del fondale `ref/fondale.md` + dati `ref/dem/` (2026-11-19): Copernicus DEM GLO-30 (licenza verificata),
      griglia locale 30 m ±10 km, profili d'orizzonte da 4 punti, cime OSM, copertura CORINE per azimut, edifici OSM entro 1,2 km,
      grafico `docs/qa/fondale_profilo.png`, proposta tecnica (anelli, ≤ 55k tri, 8 settori, texture 1024). Crediti in `docs/CREDITS.md`.
      Restano [S]: nomi dei crinali lontani, colle del centro, limiti di distanza in UEFN, colori da tarare
- [x] (blender-artist) Fondale: sagome di edifici e colline (dalla scheda `ref/fondale.md` §7)
      2026-11-19, `blender/arte_fondale.blend` + `blender/scripts/morin_fondale.py` (parametrico; build e export ripetibili).
      Terreno RTIN dal DEM 30 m (filtro binomiale 3x3, errore ammesso 1 m < 1,5 km, 2 m a 1,5-5 km, 3 m + 2,5 m/km oltre, x4 sulle
      celle non visibili dalla partenza; creste dei 4 profili forzate; costa raffinata e gonna a Z -10), 8 settori da 45° dalla
      partenza `SM_Fondale_Colline_<N..NO>` = **47 887 tri LOD0** (1 389-7 656 per settore), LOD1 26 067 (54 %), LOD2 7 184 (15 %);
      tenda dei crinali oltre 9,75 km `SM_Fondale_Tenda` a 13 km (412/210/106 tri, dal GeoTIFF + profili). Totale terreno 48 299.
      Città (anello A 0,25-1,5 km): 2 249 edifici OSM estrusi (piani OSM o DSM) in 12 blocchi `SM_Fondale_Citta_<settore>_NN`
      ≤ 5k tri, 33 728 / 16 947 / 6 143 tri; facciata generica `T_Fondale_Facciata_D` × colore vertice. Texture 1024 per settore
      in UV polari (CORINE + quota + case dipinte), `blender/textures/fondale/`. 63 FBX in `exports/fondale/`, posizioni UE in
      `exports/fondale/fondale_posizioni.csv` (pivot al centro della bbox, yaw 0, Z 0). Nessuna collisione.
      Verifica silhouette (raycast sulle mesh) contro i profili: dalla partenza scarto medio +0,04°, RMS 0,21° (picchi: Santa Croce
      10,16° vs 10,3°, Parodi 9,65° vs 9,7°, Castellana 6,8° vs 6,7°); dall'imbocco RMS 0,15°. Render `docs/qa/arte_fondale_v1_*.png`.
      Blockout fondale **integrato, non sostituito** (escluso il suo rettangolo X -166..332, Y -305..302)
- [x] (uefn-builder) Import e posa del fondale da `exports/fondale/` (vedi `fondale_posizioni.csv` e note in `docs/decisioni.md` 2026-11-19
      "Fondale"): ImportFile, Nanite off, cull 0, niente collisione, Is Spatially Loaded = NO, materiale facciate × VertexColor
      2026-11-19, dettagli in `docs/uefn_fondale.md` §8: 21 asset in `LaSpezia/Arte/Fondale` (LOD0 82 025 tri: terreno+tenda 48 297,
      città 33 728/16 947/6 143 con LOD; colline e tenda solo LOD0, motivato), bbox = CSV, nessuna collisione, Nanite off. Colore vertice
      della città reimportato con FbxFactory esplicita (ImportFile lo scarta). Master `M_Morin_Master_Fondale` + 10 MI. 21 attori
      `Arte_Fondale_*` (Outliner `Arte/Fondale`): NoCollision, Spatially Loaded NO, HLOD NO, cull 0, ombre solo sulla città.
      Barriere nuove `Barriera_Acqua_LatoMare` e `Barriera_Acqua_LatoMenoX` sui lati aperti del volume d'acqua. Validazione 0 errori;
      Project Size v7 21,4 MiB in download (era 13,0). Render `docs/qa/uefn_fondale_v1_*.png`. 60 temporanei in `_Temp`
      - [ ] (qa-tester) sessione: fondale senza pop-in, barriere d'acqua, nebbia alle 18, giunzione col mare
      - [ ] (utente) colline più chiare/gialle delle foto e facciate molto chiare: tarare `Tinta` delle MI o l'albedo in Blender?
- [x] (uefn-builder) Verificare la distanza massima di rendering/posizionamento in UEFN (fondale fino a ~10 km = 1 000 000 uu) e la nebbia
      2026-11-19, sola lettura, dettagli in `docs/uefn_fondale.md`: cubi in memoria a 1,5-15 km disegnati (LWC attivo, cull 0,
      piano lontano infinito); tetto = cupola del cielo a ~36 km → scala reale fino a 15 km, nessuna omotetia. Streaming World
      Partition oggi spento (se attivato: raggio 256 m → fondale con Is Spatially Loaded = NO). Nebbia del template troppo uniforme:
      proposta *Override nebbia* sul device (densità 0,003-0,004, diminuzione 0,01, opacità 1,0). Acqua V2 max 512 m per device:
      non allungabile all'orizzonte, oltre resta la mesh del cielo. Render `docs/qa/uefn_fondale_*.png`
- [x] (uefn-builder, dopo il fondale) Applicare *Override nebbia* su `Luce_OraDelGiorno` e tararla col fondale vero (`docs/uefn_fondale.md` §4)
      2026-11-19 (§8.4): densità 0,004, diminuzione 0,02 (0,01 ingrigiva il cielo), opacità 1,0, colore (0,30; 0,38; 0,52), seconda nebbia 0.
      Sole, cielo, ora 18 e priorità invariati. Antenne leggibili contro il Castellana; render prima/dopo `uefn_fondale_v1_nebbiaPrima_*`
- [ ] (utente) Decidere se serve un anello di mare solo visivo oltre l'acqua di gioco (deroga a CLAUDE.md §4, `docs/uefn_fondale.md` §5)
      2026-11-19: con il fondale e la nebbia nuova, dai render (135°) nessuna fascia scura alla giunzione: per ora sembra non servire
- [~] (uefn-builder) Sostituzione progressiva del blockout; palme e arredi come istanze
      2026-11-19: sostituiti ciglio (kit banchina), palme (PalmaA) e aspetto del camminamento (override lastre). Restano ponte, fondale,
      arredi. Pavimentazione come mesh posata il 2026-11-19 (§11 di `docs/uefn_arte.md`). Memoria: Project Size dopo la sessione
      delle 10:21 UTC = 12,1 MiB in download (era 531 KB col solo blockout); stima texture ≈ 99 MiB a piena risoluzione su 300 MiB
      di limite di pubblicazione (calcolo esatto dal pannello Memoria, utente).
      Per `GetCost` serve il percorso del Mali Offline Compiler (preferenze dell'editor, utente)
- [~] (uefn-builder) Luce del tardo pomeriggio, cielo, nebbia leggera sul golfo (v1 applicata il 2026-11-20, §36; da confermare in sessione)
- [ ] (uefn-builder) Audio ambientale: gabbiani, acqua, sartie
- [ ] (qa-tester) Dopo ogni sostituzione importante: collisioni e percorrenza invariati
- [~] **Marina: pontili e barche** (richiesta dell'utente: "c'è da fare al blocco uno il pontile con le barchette").
      Sequenza geo-scout → blender-artist → uefn-builder. Scheda `ref/marina_blocco1.md`.
      - [x] (geo-scout, 2026-11-20) Dati OSM di tutti i pontili X 75-316 (spina 373,7 m con 8 fingers da 65-110 m, pontile a L 50,7 + 17,3
            + 17,4 m, pontile largo 34,7 m, pontile NE 86,3 m, pontile esterno 2 163,5 m), stime dalle foto, layout di riempimento.
            CSV `exports/marina/marina_pontili_v1.csv` (73 righe: 22 `SM_Mirabello_Pontile`, 46 `SM_Morin_Marina_Pontile12`,
            3 passerelle, pontile largo, circolo) e `exports/marina/marina_barche_v1.csv` (475 barche: 159 motoscafi, 103 gozzi,
            70 gommoni, 70 vele 9 m, 40 `YachtB_v2`, 33 `YachtA`). Generatore `exports/marina/gen_marina_v1.py`.
      - [x] (utente, 2026-11-20) Pontili e passerelle calpestabili con UCX semplici; barche senza collisione (scenografia).
      - [x] (blender-artist, 2026-11-20) **Asset della marina v1** (`blender/arte_marina.blend`, `blender/scripts/morin_marina.py`,
            atlante unico `blender/textures/marina/T_Morin_Marina_D/N/ORM` 2048, materiale `M_Morin_Marina`). 68 FBX in `exports/marina/`:
            barche (LOD0/1/2, nessun UCX, origine al galleggiamento, +X prua, 3 varianti = stessa geometria con UV spostate nell'atlante,
            nomi scherzosi sullo specchio/murata): `SM_Morin_Barca_Gommone_{Grigio,Nero,Rosso}[_Prua]` 980/488/222 tri, 5,86 × 2,20 × 1,62 m;
            `_Gozzo_{FasciaAzzurra,FasciaVerde,Legno}[_Prua]` 718/454/200, 6,44 × 2,29 × 2,22; `_Motoscafo_{TelaBlu,TelaBeige,Blu}`
            1134/660/272, 8,31 × 2,70 × 2,59; `_Vela9_{CoprirandaBlu,CoprirandaGrigio,Blu}` 974/488/192, 9,43 × 3,00 × 13,40 (misure con
            le cime d'ormeggio). `_Prua` = cime verso prua (ormeggio di prua). Pontili (con UCX): `SM_Morin_Marina_Pontile12` 246/98/58
            (12 × 3,01 × 0,67, 1 UCX), `_Passerella` 204/188/92 (4,3 × 2,8 × 1,62, rampa nella mesh, 3 UCX: rampa + 2 corrimano),
            `_Colonnina` 66/58/46 (0,32 × 0,29 × 1,16, 1 UCX), `SM_Mirabello_Pontile_Col` 248/248/48 (48 × 2,96 × 1,55, UCX calpestio +
            5 colonnine), `_PontileLargo` 998 (34,7 × 5 × 2,58, 1 UCX), `_Circolo` 862 (17 × 14,5 × 9,2, "CIRCOLO NAUTICO VENTO
            CONTRARIO", 5 UCX). Bbox LOD1/2 entro l'1 % del LOD0; ray test normali dall'esterno ok (solo colpi radenti isolati).
            CSV v2: `exports/marina/marina_pontili_v2.csv` (101 righe: 22 `Pontile_Col`, 46 `Pontile12`, 28 colonnine, 3 passerelle
            pitch 0, largo, circolo) e `marina_barche_v2.csv` (544 barche: 194 motoscafi, 111 gozzi, 82 gommoni, 74 Vela9, 45 `YachtB_v2`,
            38 `YachtA`; 57 di prua). Verifiche: distanza minima barca-pontile 0,40 m, barca-barca 0,32 m, verso +X corretto 544/544,
            0 barche nelle zone libere (battello, scalette, circolo, rotte). Catture `docs/qa/arte_marina_v1_*.png`.
      - [x] (uefn-builder, 2026-11-20) **Import e posa della marina v1** (`docs/uefn_arte.md` §39): 24 mesh in `LaSpezia/Arte/Marina`
            (LOD1/2 da 44 temporanei `_Temp/TMPMA_*` con `set_lod_from_static_mesh`, sezioni ok, Nanite off, Simple as Complex, MinLOD L/M 2;
            barche 0 convessi, pontili con i loro UCX), atlante `T_Morin_Marina_D/N/ORM` importato **una volta sola** (LODBias 0, GetSize 2048)
            + `MI_Morin_Marina`; pontili e circolo usano le MI esistenti `MI_Morin_Imbarco(_Legno)`. Nessuna copia di texture/materiali.
            Posa: 27 attori in `Arte/Marina/{Pontili,Arredi,Circolo,Barche,Yacht}`: **101 pezzi dei pontili + 544 barche** (461 nuove + 38 YachtA
            + 45 YachtB_v2) dai CSV v2, barche a **Z −103** (scelta: a −100 la linea rossa emergerebbe di più), No Collision.
            **+10 raccordi** (`Arte_Marina_Pontili_Raccordi`, Pontile12 scalato in X, Z −46) per buchi del layout: radici F1-F5 (17-57 cm dalla
            spina), 4 gomiti (spina ×2, pontile esterno 2 ×2: lì la capsula cadeva in acqua), angolo del pontile a L. Verifiche: percorribile da
            banchina a fondo di ogni finger, 0 cadute di capsula, gradini ≤ 3 cm, corsie ±60 cm libere; barche 0 colpi; scalette e battello liberi;
            barriere invariate (perimetro a Y 30800). Validazione 856/856, 0 errori. Catture `docs/qa/uefn_marina_{banchina,finger,alto}.png`.
      - [x] (blender-artist, 2026-11-20) **Layout pontili v3** (`exports/marina/marina_pontili_v3.csv`, 111 righe: 22 `Pontile_Col`,
            50 `Pontile12`, **7 `SM_Morin_Marina_Raccordo`**, 27 colonnine, 3 passerelle, largo, circolo; v2 intatta). Generatore
            `morin_marina.pontili_rows_v3()` / `write_csv_v3()`: radici dei rami sul bordo reale della spina (F1-F5 spostate di 59/49/40/26/22 cm,
            F7/F8 di 81 cm), segmenti coperti fino in fondo, raccordo tondo nei 7 gomiti/nodi, angolo della L chiuso; quote −0,45/−0,455/−0,46/−0,47
            (log decisioni). Asset nuovo `SM_Morin_Marina_Raccordo` (galleggiante 16-gono Ø 3,0 m con bottazzo, apotema 1,42 m, Z −0,55..0)
            **110 / 78 / 22 tri**, 1 UCX convesso, FBX `exports/marina/SM_Morin_Marina_Raccordo{,_LOD1,_LOD2}.fbx`, slot `M_Morin_Imbarco` /
            `M_Morin_Imbarco_Legno`. **Ray test** (griglia 10 cm, 426.425 punti dalla passerella alle punte di tutti i 15 pontili + largo):
            UCX 0 buchi, 0 gradini > 5 cm (max 2,2 cm); calpestio visibile 0 buchi, max 2,5 cm (gli unici 2 "buchi" sono campioni esattamente sul
            bordo delle punte NE e L_Ramo, a 5 mm dentro c'è calpestio). Stesso test sul CSV v2: 1.462 buchi. Barche v2: 544/544 uguali, distanza
            minima dai pezzi v3 0,40 m. `CAM_Mar_Banchina` a X 300.
      - [x] (uefn-builder, 2026-11-20 ~18:35-18:50, `docs/uefn_arte.md` §40) **Posa dei pontili v3**: `SM_Morin_Marina_Raccordo` in
            `Arte/Marina` (110/78/22 tri, bbox ±150 × ±150 × −55..0 su tutti i LOD, 1 convesso, Nanite off, Simple as Complex, MinLOD L/M 2;
            sezione 1 dei LOD1/2 rimappata sullo slot Legno), temporanei `_Temp/TMPMA_SM_Morin_Marina_Raccordo_LOD1/2`; slot su
            `MI_Morin_Imbarco(_Legno)`. HISM `PontileCol` 22, `Pontile12` 50, `Colonnine` 27 e nuovo **`Arte_Marina_Pontili_Raccordo` 7** = CSV v3
            (svuotati e riempiti dal CSV); passerelle, largo e circolo già uguali al CSV. **`Arte_Marina_Pontili_Raccordi` nascosto** (non cancellato,
            metodo §14). Verifiche: line trace a 10 cm su 370.944 punti + dischi dei raccordi: **0 buchi veri** (233 campioni su linee di giunzione
            a larghezza 0, tutti con calpestio a 1 cm), gradino max **3,2 cm** (piede della passerella), raccordi 2,0 cm; **0 cadute** di capsula su
            10.951 prove (le uniche cadute sono oltre le 15 testate); barche No Collision, 0 punti barca sopra un pontile. **Barche nuove a Z −110**
            (461; yacht invariati a −100): a −103 il rosso emergeva ~10 cm. Salvato, 0 pacchetti sporchi, validazione 860/860, 0 errori, 80 avvisi noti.
            Catture `docs/qa/uefn_marina_finger_v3.png`, `uefn_marina_alto_v3.png`.
      - [x] (utente) Conferma per cancellare `Arte_Marina_Pontili_Raccordi` (nascosto) e i temporanei `_Temp/TMPMA_*` (44 + 2). Fatto: cancellati il 2026-11-20 con conferma dell'utente (`docs/uefn_arte.md` §41).
      - [ ] (blender-artist) Allineare `marina_barche_v2.csv` alla quota di posa −110 delle 4 famiglie nuove (oggi −103 nel CSV).
      - [ ] (qa-tester) Marina in sessione: passerelle, radici e gomiti raccordati, colonnine sui pontili, barche senza collisione.
      - [ ] (geo-scout) Dati [S] da confermare con foto (§7 della scheda): larghezze, galleggianti/fissi, verso delle barche, circolo.

**Cancello 3:** nessun volume grigio visibile nel Blocco 1; il ponte è riconoscibile dalla partenza.

---

- [x] (blender-artist, 2026-11-20) **Texture v2, passaggio realismo** (`docs/texture_v2.md`, script `blender/scripts/morin_texture_v2.py`):
      18 set D/N/ORM in `blender/textures/v2/` con nomi nuovi (`_v2`, auto `_v3`) da sorgenti Poly Haven CC0 + `T_Morin_MacroVar` (32 m).
      4096: lastre (`Tile_m` 4,8, lastre 40 × 60), cubetti (porfido reale, `Tile_m` 2,8, cubetto ~9 cm), asfalti, cemento Molo Italia, legno e
      acciaio del ponte; 2048: fascia (`Tile_m` 2), blocchi, paramento, prato, scogliera, corten, New Jersey, palma, pino, chioma latifoglie, auto.
      Bianchi ≤ 0,75 sRGB, pietre grigio-calde, roughness variata e tarata (acciaio 0,32, vernice auto 0,13). Render prima/dopo dei 6 materiali
      più visibili: `docs/qa/arte_texture_v2_confronto.png` (`blender/arte_texture_v2.blend`). Nessun import in UEFN, nessun commit.
- [x] (uefn-builder, 2026-11-20) **Import texture v2**: 54 texture in `Arte/Texture_v2` (una alla volta, GetSize > 32; D sRGB senza alfa salvo
      chioma, N Normalmap, ORM/MacroVar Masks; LODBias 0), 20 MI ricollegate (valori vecchi in `docs/uefn_arte.md` §38.A), `Tile_m` 4,8/2,8/2,0,
      acciaio `Roughness_Mult` 0,9, `Tinta` di lastre/cubetti a bianco. `Macro_Int` (default 0) + `T_Morin_MacroVar` (mondo, 32 m) nei master PBR e
      Pav: 213 → 225 istruzioni pixel, +1 campione. Catture `docs/qa/realismo_tex_00..09.png` (+ 3 extra) e `realismo_tex_confronto.png`.
      0 sporchi, validazione 784/784 (57 avvisi mesh noti), stima runtime +~416 MiB di texture se tutte residenti (informativa). §38.
      Giudizio: cubetti, fascia, cemento, scogliera, corten, asfalto migliorano; lastre ancora a scacchiera leggera e ora fredde/chiare;
      macchie d'olio non lucide; prato meno lime ma uniforme da lontano; cubetti lilla in ombra; legno del ponte quasi invariato.
      Ritocco `Tinta`: lastre (0,95; 0,92; 0,86), cubetti (0,97; 0,94; 0,90), catture `realismo_tex_01b/_03b`: lastre appena più calde,
      il freddo in ombra e il lilla dei cubetti vengono dalla luce cielo (§36), non dall'albedo. §38.G.
      Luce cielo: colore (1,0; 0,92; 0,84), intensità 0,8 → 1,0 (`realismo_tex_01c/_03c/_05c`): ombre neutro-calde, niente lilla. §36.C, §38.H.
- [ ] (utente) Dopo l'import: giudizio sulle catture (variazione per lastra, tinta dei cubetti, verde del prato).
- [x] (blender-artist, 2026-11-20) **Texture v3** (`docs/texture_v3.md`, script `blender/scripts/morin_texture_v3.py`, `blender/textures/v3/`, 13 PNG):
      `T_Ponte_Legno_v3` 4096 (doghe **trasversali** come in foto, 2 file di borchie, usura al centro, tinta grigio-bruna più neutra);
      `T_Viale_Segnaletica_v2` 2048 su 2 m (vernice consumata e screpolata, asfalto che traspare); `T_Pav_Cubetti_v3` 4096 su **5,6 m**
      (2 × 2 ventagli deformati, tinta per cubetto); `T_Morin_Prato_v3` 4096 su **8 m** (zone fitte/rade, chiazze) + `T_Morin_Prato_MacroVar`
      (seconda macro, solo prato). Render `docs/qa/arte_texture_v3_confronto.png` (`blender/arte_texture_v3.blend`). Nessun import, nessun commit.
- [x] (uefn-builder, 2026-11-20 ~20:00) **Import texture v3** fatto (`docs/uefn_arte.md` §42.A-D, valori vecchi in §42.A): 13 texture in
      `Arte/Texture_v3` (GetSize ok, LODBias 0, nessun "no miplevels"), 5 MI ricollegate coi valori della tabella. Doghe del ponte **trasversali**
      (UV corrette). Catture `docs/qa/uefn_texture_v3_{ponte,cubetti,prato,strisce}.png`. Saldo memoria texture stimato ≈ +45 MiB (informativo).
      Testo originale del task:
      (uefn-builder) **Import texture v3** e MI secondo `docs/texture_v3.md` ("Cosa fare in UEFN"): `MI_Ponte_Legno` (macro 0,15),
      `MI_Viale_Segnaletica` (`UV_Tiling` 0,5), `MI_Pav_Cubetti` (`Tile_m` 5,6, macro 0,35), `MI_Morin_Prato`/`_Mondo` (`UV_Tiling` 0,5 / `Tile_m` 8,
      `MacroVar` = `T_Morin_Prato_MacroVar`, macro 0,6). Annotare prima i valori attuali; catture agli stessi punti del §35.D.
- [x] (uefn-builder, 2026-11-21 ~00:30) **NPC: prova di fattibilità** (`docs/uefn_arte.md` §46). Piazzati in Outliner `NPC`, **spenti/nascosti in gioco**:
      `NPC_Prova_00` (dispositivo Personaggio, (300, −9700, 1) sui masselli del dehors, yaw 90 verso il mare, costume MATCH POINT, idle animato
      Standing_A, inizio casuale) e `NPC_Prova_Generatore_00` (Generatore di PNG a (700, −9700, 1), disabilitato, solo per leggerne le opzioni).
      Senza Verse: 18 idle animati in loop (in piedi A/B, appoggiato A/B, seduto A/B, seduto al banco che beve A/B/C, in piedi al banco, seduto per terra,
      in attesa, richiamo, applauso…), un idle per device, 12 emote singole da evento (saluta, cenno della testa, indica, telefono…), 1316 costumi
      (tutti stilizzati Fortnite; credibili: tennista, bagnino, golfista, cuoco). In editor l'idle **non si anima** (catture identiche): movimento solo in gioco.
      Passanti che camminano: Generatore di PNG + asset NPC Character Definition + Percorso di pattuglia o `npc_behavior` in Verse.
      Anomalia: `PlaceDevice` non rispetta lo yaw (155 / −180 invece di 90), corretto a mano. 0 sporchi, validazione 622/622 (43 avvisi noti). Attori 381.
- [ ] (utente) Decidere: tenere i personaggi fermi-animati (idle) e quanti/dove; provare i passanti (serve verse-dev); scegliere i costumi.
      Fino ad allora `NPC_Prova_00` e `NPC_Prova_Generatore_00` restano nascosti/spenti (non cancellati).
- [ ] (qa-tester) In sessione: accendere `NPC_Prova_00` (`VisibleDuringGame` SÌ), verificare che Standing_A si muova, provare 2-3 idle
      (StandingLeaning, SeatedCounterDrinking su una sedia del dehors), memoria del costume. Verificare se c'è navmesh sul camminamento:
      i 133 HISM hanno `CanEverAffectNavigation = false` (§46.E), rischio per i passanti.
- [x] (uefn-builder, 2026-11-21) **Prova di combattimento, TEST reversibile** (`docs/uefn_arte.md` §47; la modalità resta rimandata).
      Outliner `Test_Combattimento`, 8 attori `Test_*`, sul primo braccio del **Molo Italia** (suolo `Arte_B3_Suolo`, attore singolo con navigazione):
      forziere classico (bottino casuale) + 4 generatori (fucile d'assalto raro, pompa non comune, pistola rara con munizioni di riserva, medikit),
      Generatore di guardie (4 Ombre, infinite, ogni 5 s, squadra Animali selvatici e creature, senza Verse) a 61 m dalle armi, coppia di teletrasporti
      spawn ↔ molo (lo spawn dista ~340 m a piedi). Isola: `DropAllItemsOverride` ForceDrop → **ForceKeep** (unico cambio). Costruzione non toccata.
      Rimossi solo attori creati dallo stesso task (galleria di 17 forzieri del playset). 0 sporchi, validazione ok, attori 389.
- [ ] (utente) Provare in sessione la zona di combattimento (§47.G): guardie che vedono, inseguono e sparano? navmesh sul molo? rinascita con le armi?
      Poi decidere se tenere, regolare o spegnere/cancellare `Test_Combattimento` (§47.E) e riportare `DropAllItemsOverride` a ForceDrop.
- [x] (uefn-builder, 2026-11-21 ~01:40) **Sandbox con combattimento facoltativo** (`docs/uefn_arte.md` §48, richiesta dell'utente). Attori 389 → 423.
      - **NPC di popolamento** (`NPC/Popolamento`): 8 Personaggi senza collisione, idle animati con inizio casuale: 3 seduti al dehors (OPAL, BIRDIE,
        MISS VOLÉE), 1 al bancone del Gabbiano Ingordo (MAESTRO DI SUSHI), 2 appoggiati al parapetto in cima al ponte, 2 a chiacchierare davanti alla
        biglietteria. `NPC_Prova_00` era già visibile in gioco: spostato nella stessa cartella.
      - **Casse** (`Combattimento/Casse`): 8 forzieri + 3 casse di munizioni (palme, dietro il chiosco, radice del molo, punta del pontile largo della
        marina, Mirabello, piazzale di fine passeggiata, testata del Molo Italia, terrazza dei Piccioni).
      - **Guardie** (`Combattimento/Nemici`): 4 generatori × 3 = 12 guardie (Blocco 1, Blocco 2, Mirabello, Molo Italia = `Test_Nemici_Guardie` spostato),
        pattuglia 200 m e vista 250 m (massimi), percorso di pattuglia di 10 nodi dalla X 60 m al primo braccio del Molo Italia per i Blocchi 1-2.
        Senza Verse non ti "cacciano" se non ti hanno visto: per questo serve un `npc_behavior` (verse-dev).
      - **Navigazione:** `CanEverAffectNavigation` acceso su 19 HISM del suolo (elenco reversibile in §48.D); ostacoli lasciati spenti.
      - **Spawn:** 3 pedane sul piazzale in cubetti fra la Sirena e la prima coppia di palme (X 17 m), sguardo verso Sirena e antenne
        (`docs/qa/spawn_vista.png`); `Test_Teletrasporto_Spawn` spostato accanto. 0 sporchi, validazione ok.
- [ ] (utente) Provare in sessione (§48.G): vista allo spawn, NPC animati e seduti bene, casse, guardie che camminano su camminamento e pontili,
      inseguono, non si incastrano e non arrivano allo spawn troppo presto.
- [ ] (verse-dev, se l'utente lo vuole) `npc_behavior` "cacciatore" per le guardie (inseguimento del giocatore su tutta la mappa).

## Fase 4 — Ottimizzazione
- [ ] (blender-artist) Collisioni UCX_ su tutti gli asset; verifica budget triangoli
- [ ] (uefn-builder) Controllo "Dimensioni del progetto" e calcolo della memoria
  - [x] (uefn-builder, 2026-11-20) Memoria reale letta dallo Spatial Profiler (sorgente "Pubblica", cook 09:38, prima di ponte e Mirabello):
        **10,16 MiB su 300 (3,4 %)**; mesh 6,49 · blueprint 1,08 · texture 1,08 · materiali 0,71 MiB. I mip in streaming non contano:
        la stima a mano di 236 MiB e la soglia di 245 non sono il limite di Epic. Streaming WP non attivo. Da rileggere dopo la prossima
        sessione dell'utente; elenco per asset solo dal pannello. `docs/uefn_arte.md` §30.
        Nuovo limite di progetto: 300 MiB statici di pubblicazione, allarme 85 % ("Budget memoria mappa", sorgente "Pubblica").
  - [x] (uefn-builder, 2026-11-20) LODBias 0 su tutte le 138 texture (49 portate da 1), una alla volta con GetSize > 32; 0 "no miplevels",
        0 pacchetti sporchi, validazione 538/538 (37 avvisi mesh già noti). Render `docs/qa/uefn_lodbias0_parcheggio.png`. §31.
  - [x] (uefn-builder, 2026-11-20 ~22:20) Riletto "Budget memoria mappa" (sorgente "Pubblica", cook delle 20:55 con la sessione dell'utente):
        **13.660.160 byte = 4,34 %** di 314.572.800 (mesh 9,06 MB, texture 1,34 MB, Blueprint 1,13 MB). Comprende il ristorante C v2,
        non imbarco v2 / marina ingresso / dettagli (§43): rileggere dopo la prossima sessione.
- [ ] (qa-tester) Profilazione con unreal-insights; elenco dei 5 asset più pesanti
- [ ] (blender-artist) Riduzione degli asset segnalati

**Cancello 4:** memoria dentro i limiti di UEFN con margine per i blocchi 2 e 3.

---

## Fase 5 — Rilascio del Blocco 1
- [ ] (orchestratore) `docs/CREDITS.md` completo (OSM, Poly Haven, autori CC-BY)
- [ ] (orchestratore) Controllo finale: nessun dato Google, nessun marchio reale, nessun volto nelle texture
- [ ] (utente) Caricamento in versione privata e prova con amici
- [ ] (utente) Decisione: pubblicare o proseguire con i blocchi successivi
- **Rifiuto della moderazione Epic (2026-11-24)**, release 2347-2467-8118, regola 1.15.4 (alcol), asset `T_Morin_ChioscoOtt_v3_D`.
  Report e allegati: `docs/qa/moderazione_2026-11-24.md`, `docs/qa/moderazione_2026-11-24/`.
  - [x] (orchestratore) Fase 1, inventario in sola lettura: 222 texture e 94 materiali; 84 texture colore esportate da UEFN, identiche
    alle sorgenti e controllate a vista; 3 atlanti con alcol (chiosco ottagonale, Chiosco del Golfo, ristorante C) e 4 casi dubbi.
  - [x] (utente) Decisioni: restano BOLLICINA, FORZA AQUILE, stemma del Comune, targa della Sirena; GRANITE/CAFFÈ e bottiglie → barattoli ok.
  - [x] (blender-artist) `T_Morin_ChioscoOtt_v4`, `T_Morin_Chiosco_v2`, `T_Molo_RistoranteC_v2` (D/N/ORM 2048), script solo-texture
    `morin_chiosco_ott_v4_tex.py`, `morin_chiosco_v2_tex.py`, `morin_ristorante_c_v2_tex.py`; differenze solo nelle regioni corrette.
  - [x] (uefn-builder) Import con le impostazioni delle originali (LODBias 0), ripuntati `MI_Morin_ChioscoOtt_v3`, `MI_Morin_Chiosco`,
    `MI_Molo_RistoranteC`; catture `post_*.png`; validazione 631 asset, 0 errori, 43 avvisi noti.
  - [x] (orchestratore, conferma dell'utente) Eliminate da UEFN le 9 texture vecchie (gruppo A); restano gli orfani puliti B-E (scelta dell'utente).
  - [x] (qa-tester) Ripetizione della Fase 1 sul risultato (report §7): 0 riferimenti rotti su 1138 pacchetti, validazione 0 errori /
    43 avvisi noti, ricerca per nome pulita, 84 texture colore ricontrollate a vista. **Esito: nessun riferimento ad alcol/tabacco/marchi.**
  - [ ] (utente) Ricontrollare titolo, descrizione, tag e immagini della pagina di rilascio nel Creator Portal; 11 attori del livello
    risultano modificati e non salvati (8 Acqua V2, 3 Spawn Pad), non toccati in questa correzione: decidere in UEFN. Ripubblicazione: utente.

---

## Dopo l'MVP
- [ ] Blocco 2: tratto centrale e imbarco battelli (ripetere Fasi 0-4 sul nuovo blocco)
      Elementi confermati dall'utente il 2026-11-19 (foto in `ref/foto/arredi/` e `ref/foto/pavimentazione/`):
      cannone antico su affusto e scultura "REDAMARE" (lettere in corten) sul ciglio **a metà dell'intera passeggiata (~275 m dal ponte)**;
      scritta "PASSEGGIATA MORIN" in pietre bianche nei cubetti all'inizio lato città (~550 m)
      - [x] (geo-scout, 2026-11-20) Scheda **`ref/blocco2.md`** (X 251 → 560): sezione (invariata, più il vialetto Y 118 e i varchi X 275-301 / 437-506),
            ritmo degli arredi, elementi con posizione OSM, raccordi, 21 elementi con kit/asset, memoria texture **≈ 2,9-5,6 MiB**, 10 foto da chiedere.
            Estratto OSM nuovo `ref/osm/morin_blocchi23.osm` (il vecchio non copre X > ~330). **Correzione:** cannoni OSM a X 249,0 e 259,3,
            REDAMARE **fra i due** (X ≈ 250,5-258, articolo 2022), non a ~275 m; ancora 2 a X 279,9.
      - [ ] (utente) Foto F1-F10 di `ref/blocco2.md` §10; soprattutto F7, il passo delle palme: le panchine OSM sono ogni ~16 m, quindi il passo potrebbe essere 8 m.
            (2026-11-20: F9 coperta, F4 e F8 in parte; per B2.4 manca il chiosco visto dal viale.)
      - [x] (geo-scout, 2026-11-20) `ref/blocco2.md` §4.5 aggiornato con le foto del raccordo: smusso a blocchi fino a ~Y 47, poi lunetta del monumento
            e scogliera; 3 aste portabandiera, monumento con busto, cartello e fioriere; nuovi elementi 22-24 nella tabella di produzione.
      - [ ] (blender-artist → uefn-builder) B2.1 Banchina X 251,4-548,7 (kit v2 + nicchie ogni ~50 m, niente bitte finché F4 non lo dice),
            `SM_Banchina_Angolo_MoloItalia`, pavimentazione e cordolo fino a X 560, suolo/blockout; nascondere `Arte_Banchina_Testata_Fine`,
            spostare `Barriera_FineBlocco` a X ≈ 560.
      - [ ] (blender-artist → uefn-builder) B2.2 Palme, panchine, lampioni, tombini sulla stessa griglia del Blocco 1 (solo CSV + HISM esistenti).
      - [ ] (blender-artist) B2.3 `SM_Morin_Cannone` (×2), `SM_Morin_Redamare` (corten 1024, ≈ 2,7 MiB), ancora 2 con `SM_Morin_AncoraMonumento`;
            deroga della corsia come l'ancora 1.
      - [ ] (blender-artist) B2.4 `SM_Pav_Scritta_Morin` (geometria, `M_Pav_Fascia`) e `SM_Morin_ChioscoOttagonale` (atlante chiosco) a fine passeggiata.
      - [ ] (blender-artist → uefn-builder) B2.5 Giardini a Mare: `SM_Morin_Prato_Giardini_B2` con i varchi, oleandri e panchina lunga da
            `exports/giardini/giardini_posizioni_v1_blocco2.csv`, vialetti.
      - [ ] (blender-artist → uefn-builder) B2.6 Viale Italia X 326-560 (moduli e incroci X 506/520, isola X 396-483), cortina con `SM_Fondale_Palazzo_A/B/C`, traffico finto allungato.
      - [ ] (blender-artist) B2.7 Dettagli: aiuole di rose, agave (facoltativa, ≈ 2,7 MiB), panchina curva, memoriale Aviatori, pannelli, fontanella.
      - [x] (blender-artist, 2026-11-20) **Blocco 2 v1 in Blender** (B2.1-B2.6 lato Blender; sorgente `blender/arte_blocco2.blend`, script
            `blender/scripts/morin_blocco2.py`, kit dei Blocchi 1 collegati in sola lettura). Asset nuovi in `exports/blocco2/` (tri LOD0/1/2, UCX):
            `SM_Morin_Cannone` 1208/840/280, 2 UCX · `SM_Morin_Redamare` 612/540/468, 2 UCX, corten 1024 nuovo `T_Morin_Corten_*` (Poly Haven
            rusty_metal_02, CC0) · `SM_Banchina_Angolo_MoloItalia` 1311/731/31, 2 UCX (smusso fino a Y 47) · `SM_Morin_ChioscoOttagonale` 138/122/106,
            2 UCX (atlanti chiosco/dehors esistenti) · `SM_Morin_AstaBandiera` 140/112/70 ×3 (senza bandiere) · pezzi unici a (0,0,0):
            `SM_Pav_Camminamento_4m_B2` 2 (modulo, fino a 9,40 m dal ciglio), `SM_Pav_FasciaPalme_Fine` 36, `SM_Morin_Prato_Giardini_B2` 105 (3 UCX),
            `SM_Pav_Vialetti_B2` 26 (9 UCX), `SM_Pav_Piazzetta_Chiosco_B2` 18, `SM_Pav_Piazzale_Fine_B2` 10 (3 UCX), `SM_Pav_Scritta_Morin` 265;
            blockout in `exports/blockout/`: `SM_Blockout_Passeggiata_B2` 19 (X 250-559, Z −0,15), `SM_Blockout_Fondale_B2_Terreno` 10 (X 330-580, Y 120,85-300).
            CSV UE in `exports/blocco2/blocco2_{banchina,pav,palme,arredi,giardini,viale,fondale,chiosco,nuovi}_v1.csv` (654 righe, colonna `scala`).
            Catture `docs/qa/arte_blocco2_v1_{redamare,infilata,fine,chiosco}.png`. Decisioni in `docs/decisioni.md` (2026-11-20, 8 voci).
      - [x] (uefn-builder, 2026-11-20) **Import Blocco 2 v1 in UEFN** (`docs/uefn_arte.md` §32): 12 mesh nuove in `Arte/Blocco2` + 2 blockout,
            `T_Morin_Corten_D/N/ORM` (1024, LODBias 0), `MI_Morin_Corten`, `MI_Morin_Cannone_Legno`; 620 istanze in 45 attori nuovi (`Arte/Blocco2/<gruppo>`,
            HISM nuovi, Blocco 1 non toccato); `Arte_Banchina_Testata_Fine` nascosto. Barriere: `Barriera_FineBlocco` a X 56700; `Barriera_LatoCitta_B2`
            **50** × 0,5 e `Barriera_Acqua_LatoMare_B2` **60** × 0,5 (51 e 56 non sono valori ammessi dal device), perimetro continuo (passo 4 uu).
            Acqua: secondo device `Acqua_Golfo_Device_B2` X 34100..57652, bordo comune senza fessura. Traffico: 34 auto statiche non posate;
            `LS_Viale_Traffico` portata a 90 s e X −150 ↔ +573 m, 21 auto (+7). Line trace: suolo continuo X 248-566, raccordo B1/B2 senza salti,
            gradini ≤ 15 cm, prop con collisione. Validazione 567/567, 0 errori; nessun pacchetto sporco. Catture `docs/qa/uefn_blocco2_{redamare,infilata,fine}.png`.
            Aperti: tangenti degeneri di `SM_Morin_ChioscoOttagonale` (blender-artist); prova in sessione di traffico, barriere e acqua (qa-tester);
            10 temporanei `_Temp/TMPB2_*` da eliminare con conferma.
      - [ ] (utente) Foto F7 (passo delle palme 8 o 9 m). ~~Conferma della forma di REDAMARE~~: sostituita da "LA SPEZIA" (decisione 2026-11-20).
      - [x] (blender-artist, 2026-11-20) **Blocco 2 v2 in Blender** (script `blender/scripts/morin_blocco2_v2.py`, backup
            `blender/arte_blocco2_pre_v2_laspezia.blend` e `morin_blocco2_pre_v2_laspezia.py.bak`). Asset nuovi in `exports/blocco2/` (tri LOD0/1/2):
            `SM_Morin_ScrittaLaSpezia` 420/364/296, 2 UCX, 8,0 × 0,6 × 1,35 m, `T_Morin_Corten` riusato · `SM_Morin_Bandiera_Italia/_Comune/_Aquile`
            96/24/4 ciascuna, 2,34 × 1,7 m, card two-sided masked, atlante nuovo `T_Morin_Bandiere_D/N/ORM` 2048 (`M_Morin_Bandiere`), origine alla base
            dell'asta (stessa posizione dell'asta, yaw −70), senza UCX (a 10 m d'altezza) · `SM_Morin_ChioscoOttagonale_v2` 138/138/106, 2 UCX,
            7,39 × 7,39 × 3,12 m, tettoia bianca a padiglione con mantovana, **0 triangoli a UV nulla** (la v1 ne aveva 118: avviso tangenti)
            · `SM_Pav_Piazzale_Fine_B2_v2` 10 tri, 3 UCX (la v1 ha 3 triangoli rovesciati sopra il camminamento).
            CSV `exports/blocco2/blocco2_nuovi_v2.csv` (18 righe; v1 intatta). Catture `docs/qa/arte_blocco2_v2_{laspezia,bandiere,chiosco}.png`.
      - [x] (uefn-builder, 2026-11-20 ~14:00-14:20, `docs/uefn_arte.md` §33 A) **Blocco 2 v2 in UEFN**: 6 mesh in `Arte/Blocco2` (tri e UCX come in Blender),
            `T_Morin_Bandiere_D/N/ORM` 2048 (LODBias 0), `MI_Morin_Bandiere` (master masked two-sided delle chiome). Sostituzioni per cambio di mesh, nessuna
            cancellazione: `Arte_B2_Redamare` → `SM_Morin_ScrittaLaSpezia` (attore rinominato `Arte_B2_ScrittaLaSpezia`, REDAMARE non più in scena),
            `Arte_B2_ChioscoOttagonale` → `_v2` (nessun avviso di tangenti), `Arte_B2_Pav_Piazzale_Fine_B2` → `_v2`. 3 bandiere `Arte_B2_Bandiera_*`
            sulle aste, yaw −70, No Collision. Cattura `docs/qa/uefn_blocco2_v2_laspezia.png`.
      - [x] (blender-artist, 2026-11-20) Raccordo B2/B3 fatto nel Blocco 3 v1 (lunetta, scogliera, Largo Fiorillo, bandiere). Restano: fioriere nere,
            cartello ZTL, botti-tavolo del dehors, strisce pedonali su Viale Italia (X 300,7 / 506,4 / 520).
- [ ] Blocco 1, dettagli da fare: ~~ancora monumentale~~ e ~~ciglio a grandi blocchi bianchi~~ fatti in Blender il 2026-11-20 (banchina v2,
      da importare; l'ancora è all'OSM X 226, non all'imbocco del ponte); fascia longitudinale di lastre a ~1/3 del camminamento dal mare [S];
      Giardini a Mare (prato, aiuole di rose bordate in metallo, agavi, panchine bianche a schienale curvo); ponte con le foto in `ref/foto/ponte/`.
      Aiuole delle palme: terra (confermato dall'utente)
- [ ] Blocco 3: Molo Italia e faro rosso come finale esteso
      - [x] (geo-scout, 2026-11-20) Scheda **`ref/molo_italia.md`**:
            - geometria OSM: ramo 1 largo 16,5-17,5 m e lungo 285 m; ramo 2 largo 15,4 m e lungo 161 m, a 136,5°; due moli a dito di ~50 m sul lato est;
            - ristorante galleggiante = chiatta "I Gabbiani" (`building=houseboat`), 19,5 × 10,3 m, lato est a (583,9; −51,5), passerella e cancello, 2 livelli;
            - faro: torre tonda rossa di ~8 m con ballatoio e lanterna, Fl R 4 s (1+3), a (678,6; −327,1);
            - memoria texture ≈ 0-2,7 MiB; 10 foto da chiedere.
      - [x] (utente, 2026-11-20) 17 foto in `ref/foto/vista/` (molo, faro, ristorante, Capitaneria, raccordo, chiosco 2): 16 catture
            Street View (texture ammesse con marca [SV]) + 1 vista satellitare Google Maps (solo riferimento). Coprono M1, M5, M7-M10, F9 e in parte M2-M4, M6, F4, F8.
      - [x] (geo-scout, 2026-11-20) Schede aggiornate con le foto ([F]): `ref/molo_italia.md` (sezione del molo: ciglio d'ormeggio + carreggiata
            in asfalto ~10 m + marciapiede ~4 m + **scogliera** sul lato esterno, non banchina; lampioni a pastorale a un globo; New Jersey e
            ringhiere solo verso la testata; ristorante = chiatta blu e gialla con terrazza bianca e **2 accessi**; faro ~8 m con proporzioni
            misurate; Capitaneria 2 piani + edificio a 4 piani in mattoni; chioschetti info point a facce piane, non tondi; rimorchiatori,
            navi da crociera e gru come fondale) e `ref/blocco2.md` §4.5 (piazzale in cubetti, 3 aste h ~11-12 m, monumento con busto
            nella lunetta ~(553; 46), lampioni a pastorale nel raccordo, chiosco con tetto in lamiera e tende crema, dehors).
      - [ ] (utente) Integrazioni di `ref/molo_italia.md` §10 (8 richieste, prima il chiosco dal lato del viale per B2.4 e la sezione del molo a passi).
      - [x] (blender-artist, 2026-11-20) **Molo Italia v1 in Blender** (B3.1-B3.5 lato Blender): `blender/arte_molo_italia.blend`, script
            `blender/scripts/morin_molo_italia.py`, kit dei Blocchi 1-2 collegati in sola lettura. 23 asset nuovi in `exports/molo_italia/` (65 FBX,
            tri LOD0/1/2): `SM_MoloItalia_Suolo` 66 (4 UCX, rami + gomito + testata, sezione §2.2) · `SM_MoloItalia_Suolo_Radice` 104 (4 UCX, Largo
            Fiorillo + calata + parcheggio X 555-640, Y 1,3-120,85) · `SM_Molo_Scogliera_A/B/C` ~1,3-1,4k/~340/182, 1 UCX a cuneo · `SM_MoloItalia_Dito`
            142/142/14 (×2) · `SM_MoloItalia_Faro` 2144/1316/432, 4 UCX, lanterna `M_MoloItalia_FaroLuce` emissiva · `SM_MoloItalia_RistorantePiccioni`
            1748/1508/208, 11 UCX (calpestabile: coperta, terrazza, scala, rampa blu, passerella ad arco) · `SM_MoloItalia_Capitaneria` 998/766/98,
            3 UCX (scritta GUARDIA COSTIERA, giardino) · `SM_MoloItalia_Edificio4P` 266/266/34 · `SM_MoloItalia_EdificioEst` 50 · `SM_MoloItalia_InfoPoint_Blu/_Rosso` 38
            · `SM_Morin_LampionePastorale` 768/508/160, 2 UCX · `SM_MoloItalia_RinghieraModulo` 132/100/56 · `SM_MoloItalia_Monumento` 465/423/333, 13 UCX
            · `SM_MoloItalia_MonumentoAlpini` 72 [S] · `SM_MoloItalia_Rimorchiatore_Tiramolla/_Spingitutto/_Ostinato` ~2,0k/1,5k/124, 2 UCX
            · `SM_MoloItalia_Motovedetta` 1388/1340/72, 2 UCX · fondale senza UCX: `SM_MoloItalia_NaveCrociera` 1126, `SM_MoloItalia_GruPortuale` 92.
            Texture nuove (`blender/textures/molo_italia/`): `T_MoloItalia_Tinte` 1024, `T_MoloItalia_Facciata` 1024, `T_Molo_Scogliera` 1024,
            `T_MoloItalia_Cemento` 2048. CSV UE `exports/molo_italia/molo_italia_posizioni_v1.csv` (315 righe, colonna `gruppo`).
            Catture `docs/qa/arte_moloitalia_v1_{faro,ristorante,infilata_ramo1,infilata_ramo2,radice,raccordo_b2,alto}.png`.
      - [x] (uefn-builder, 2026-11-20 ~14:05-15:25, `docs/uefn_arte.md` §33 B) **Import Molo Italia v1**: 23 mesh in `Arte/MoloItalia` (tri e UCX come
            in Blender, Nanite off, LOD 3 tranne i due suoli), 12 texture (LODBias 0, regola §29), MI `MI_MoloItalia_{Tinte,Cemento,Facciata}`, `MI_Molo_Scogliera`;
            **315 istanze** in 40 attori (`Arte/MoloItalia/<gruppo>`, HISM per i ripetuti; nave e gru No Collision).
            **Faro Fl R 4 s senza Verse:** master nuovo `M_Morin_Master_Lampeggio` (Time, fmod, If) e `MI_MoloItalia_FaroLuce` (1 s acceso, 3 s spento,
            verificato con render in sequenza) + Point Light rossa `Luce_Faro_MoloItalia` con light function `M_MoloItalia_FaroLampo_LF` (stesso ritmo).
            **Barriere:** `Barriera_FineBlocco` spostata a X 64000..64256 (profondità 20: Y −12213..−1973), nuove `Barriera_LatoCitta_B3` (Y −12085),
            `Barriera_Acqua_{RadiceEst,LatoPiuX,LatoMare,Raccordo}_B3`; perimetro continuo (passo 4 uu, 0 punti scoperti; flood fill senza fughe).
            **Acqua:** `Acqua_Golfo_Device_B3` (X 57652..72500, Y −130..35198) e `_B3_Nord` (X 53812..57652, Y 31054..35198), bordi senza fessure.
            Verifiche: suolo continuo dal piazzale B2 al faro, gradini ≤ 15,3 cm (marciapiede 12 cm), collisioni su faro, edifici, lampioni, monumenti
            e auto, navi da fondale senza collisione; 0 pacchetti sporchi; validazione 671/671, 0 errori. Catture `docs/qa/uefn_moloitalia_{faro,ristorante,infilata,alto}.png`.
            Aperti: **terrazza del ristorante non raggiungibile** (la scala sbatte contro la soletta, Z 275: blender-artist); LOD2 bassi di Edificio4P,
            Capitaneria, rimorchiatori, motovedetta (blender-artist); in sessione lampo e luce del faro, bordo dell'acqua a ~20-25 m oltre il faro,
            macchie verdi sotto l'acqua del bacino (fondale NE?) (qa-tester); 52 temporanei `_Temp/TMPB3_*`, `TMPB2V2_*` da eliminare con conferma.
      - [x] (blender-artist, 2026-11-20) **Molo Italia v2 in Blender** (correzioni del §33; backup `blender/arte_molo_italia_pre_v2.blend`,
            `blender/scripts/morin_molo_italia_pre_v2.py.bak`, `blender/arte_fondale_pre_colline_ne_v2.blend`; in `morin_molo_italia.py` il dizionario
            `VER` aggiunge `_v2` ai nomi; le v1 restano nel .blend e in `exports/`).
            **Ristorante:** vano scala nella soletta (X −9,35..−2,55, Y −4,80..−2,95 locali), soletta e UCX in 4 lastre attorno al vano, ringhiera zincata
            sui lati N e O del vano (UCX), parapetto sud continuo, palo della copertura spostato fuori dal vano; scala = rampa UCX continua per il centro
            delle pedate (scarto ≤ 10 cm, alzata 0,20 m) + mezza pedata piana in cima. Ray test sulle UCX molo → passerella → coperta → scala → terrazza:
            v1 "soffitto a 2,00 m" a X −7,4 (il blocco riportato); v2 percorso continuo fino a Z 3,00, salto massimo 2,4 cm, altezza libera ≥ 2 m.
            **LOD:** test della bbox LOD1/LOD2 contro LOD0 sugli FBX di `exports/molo_italia/` e `exports/blocco2/`; corretti (stessa bbox entro 2 %,
            verificato sugli FBX v2): Edificio4P e Capitaneria (antenne in tutti i LOD), rimorchiatori (albero, crocetta, parabordi), motovedetta (albero),
            faro (parafulmine), dito (pilastri d'angolo), ristorante (asta e bandierina), lampione a pastorale (globo a 8 lati), scogliera A/B/C (LOD1/2
            riportati sulla bbox del LOD0). Già in regola: EdificioEst, InfoPoint, Monumento, MonumentoAlpini, RinghieraModulo, GruPortuale, NaveCrociera
            (0,9 %), Blocco 2 nuovi `ScrittaLaSpezia`, `ChioscoOttagonale_v2`. Tollerate (solo spessore, ≤ 6 cm): `SM_Morin_Bandiera_*` (21,9 % su 0,27 m).
            **Macchie verdi del bacino:** causa `SM_Fondale_Colline_NE` (non `SM_Fondale_Citta_NE_01`, che nel bacino non ha facce): riga di costa
            della griglia 30 m a Y 0 con Z −0,21..−0,80 (sopra l'acqua −1,03) e fondo −10 solo a Y −30 → 0-3 m di terreno chiaro sotto la superficie.
            `SM_Fondale_Colline_NE_v2`: tagli a Y 1,3 (bordo dell'Acqua V2 B3), X 560 e X 726; vertici di costa X 560-726 con Y < 1,3 portati a Z −10.
            Restano < 2 m di profondità solo gli ultimi 0,8 m prima del bordo dell'acqua (Y 0,5-1,3).
      - [x] (uefn-builder) **Import Molo Italia v2** (`exports/molo_italia/`, `exports/fondale/`; LOD0 + `_LOD1` + `_LOD2` per ognuno, metodo §32/§33,
            materiali come le v1, stessi slot): **cambio di mesh sugli attori, stesse trasformazioni**, le v1 restano nel Content Browser.
            `SM_MoloItalia_RistorantePiccioni_v2` → `Arte_B3_RistorantePiccioni` (17 UCX); `SM_MoloItalia_Edificio4P_v2` → `Arte_B3_Edificio4P`;
            `SM_MoloItalia_Capitaneria_v2` → `Arte_B3_Capitaneria`; `SM_MoloItalia_Faro_v2` → `Arte_B3_Faro` (resta `MI_MoloItalia_FaroLuce` sullo slot luce);
            `SM_MoloItalia_Rimorchiatore_{Tiramolla,Spingitutto,Ostinato}_v2` → `Arte_B3_Rimorchiatore_{…}`; `SM_MoloItalia_Motovedetta_v2` → HISM
            `Arte_B3_barche_Motovedetta`; `SM_MoloItalia_Dito_v2` → HISM `Arte_B3_dita_Dito`; `SM_Morin_LampionePastorale_v2` → HISM
            `Arte_B3_arredi_LampionePastorale`; `SM_Molo_Scogliera_{A,B,C}_v2` → HISM `Arte_B3_scogliera_Scogliera_{A,B,C}`;
            `SM_Fondale_Colline_NE_v2` (no collisione, `MI_Fondale_Colline_NE`, solo LOD0 come le altre colline se i LOD danno problemi) → attore del fondale che oggi usa `SM_Fondale_Colline_NE`.
            Poi: salire in sessione sulla terrazza del ristorante dalla passerella sud; verificare da lontano le sagome (antenne, alberi) e il bacino X 640-720.
      - [x] (uefn-builder, 2026-11-20 ~15:40-15:55, `docs/uefn_arte.md` §34) **Molo Italia v2 in UEFN + acqua oltre il faro.** 14 mesh `_v2` importate
            (13 con LOD0/1/2 via `TMPB3V2_*`, colline solo LOD0 senza collisione), slot e MI come le v1 (faro: `MI_MoloItalia_FaroLuce` sullo slot luce),
            Nanite off, MinLOD come v1; cambio di mesh su 7 attori, 6 HISM (78 istanze, trasformazioni identiche) e `Arte_Fondale_Colline_NE`.
            Tri LOD0 invariati salvo ristorante 1884 (17 UCX); LOD2 nuovi: Edificio4P 82, Capitaneria 114, rimorchiatori 160, motovedetta 80, faro 440.
            Bbox LOD1/2 entro il 2 % del LOD0 (max 1,37 % motovedetta). **Acqua:** 3 device Acqua V2 nuovi (`Acqua_Golfo_Device_B3_Mare`, `_B3_Est`,
            `_B2_Mare`): acqua fino a X 971 m e Y 557 m (230 m oltre il faro verso il mare aperto, 292 m verso est), nave da crociera ora sull'acqua;
            `_B3_Est` parte da Y 60 m per non allagare i blocchi del fondale del porto. Barriere invariate, flood fill: nessuna via verso l'acqua nuova.
            Verifiche: sweep di capsula molo → passerella → scala → terrazza continuo (0 blocchi, salto max 4,8 cm, altezza libera ≥ 2,35 m); bacino
            X 640-720 senza macchie verdi. 0 pacchetti sporchi; validazione 711/711, 0 errori, 57 avvisi noti. Catture
            `docs/qa/uefn_moloitalia_v2_{terrazza,bacino,testata}.png`. Aperti: 26 temporanei `_Temp/TMPB3V2_*` e le 14 mesh v1 non più usate
            (cancellazione con conferma dell'utente); in sessione terrazza, bordo dell'acqua nuova, avviso timeline dei device copiati (qa-tester).
      - [x] (uefn-builder, 2026-11-20 ~16:00-16:30, `docs/uefn_arte.md` §35) **Diagnosi difetti segnalati + audit realismo** (nessuna modifica).
            Forme verdi sull'acqua B2 = `Arte_Fondale_Colline_NE` (`SM_Fondale_Colline_NE_v2`) sopra la superficie a X 340-380 m (Y Blender 60-80,
            ~440 m², Z −0,80) e X 519-580 m (Y Blender −20..80, ~2.830 m², Z −0,55..−1,0). Chiosco ottagonale v2: normali di pareti e bancone
            verso l'interno e piano del bancone verso il basso in tutti i LOD, materiale non two-sided (v1 non in scena). Nave: 250 × 32 m, 52 m
            sull'acqua (più piccola del tipico), ma ~180 m dal faro in acqua aperta: è la posizione a farla sembrare enorme. 10 catture
            `docs/qa/realismo_00..09.png` con materiali peggiori; luce: Day Sequence a orario fisso 18, nebbia 0,004, nessun post-process.
      - [x] (blender-artist, 2026-11-20 ~17:00) **Chiosco ottagonale v3, nave da crociera v2, colline NE v3** (Blender, nessun import).
            **Chiosco** (`blender/scripts/morin_chiosco_ott_v3.py`, `arte_blocco2.blend`): causa del difetto v1/v2 = corpo a guscio aperto di quad
            singoli + `recalc_face_normals` globale → pareti, fondi e bancone orientati verso l'interno (ray test: 8/8 lati IN, FBX reimportato
            identico) e 5 lati senza vetro. v3 a solidi chiusi con avvolgimento per costruzione: 8 lati (3 banconi vetrati verso il mare con
            montanti, porta di servizio verso il viale, 2 lati con locandina/menu, 2 pannellati), interni (piano di lavoro, scaffali, frigo, macchina
            del caffè), tettoia bianca a padiglione con mantovana col nome, insegna bifacciale "IL GABBIANO INGORDO" sul colmo. Tri 428/376/218,
            bbox 7,11 × 7,11 × 3,84 m (LOD1/2 0 %), 4 UCX (corpo, tettoia, bancone, insegna). QA LOD0/1/2 e FBX reimportati: 0 facce rovesce
            (ray test 16 direzioni × 8 quote + dall'alto), 0 coincidenti, 0 aree o UV degeneri, slot `M_Morin_ChioscoOtt_v3` +
            `M_Morin_ChioscoOtt_v3_Vetro`. Texture 2048 + vetro 512 in `blender/textures/blocco2/`. Cattura `docs/qa/arte_chiosco_ottagonale_v3.png`.
            **Nave** (`morin_nave_v2.py`, `arte_molo_italia.blend`): v1 250 × 32,3 m, 52 m sull'acqua, a (900; −260) yaw 74 → v2 300 × 39,2 m
            (scafo 38 + alette), 61 m sull'acqua, ormeggiata sul fianco ovest del Molo Garibaldi (OSM coastline 137121074 + nodo 3701128402) a
            (1094,7; −353,2), rotZ −137,3 (prua verso la testata come in `faro_2`). Tri 2170/1350/1281, 2 UCX, atlante 2048 (oblò, balconi, piscine,
            scialuppe, livrea inventata, nome PICCIONISSIMA). Confronto con `faro_2`: `docs/qa/arte_nave_crociera_v2.png`.
            **Colline** (`morin_fondale_colline_v3.py`, `arte_fondale.blend`): tagli lungo la costa dei volumi Acqua V2 (banchina, smusso, X 555,
            Y 1,3, X 725, Y −60,1, X 971) + secondo taglio 0,5 m dentro terra; lato mare a min(z, −5). Griglia 2 m sul lato mare (110.785 punti):
            superficie max −5,00 m in LOD0/1/2; vertici a terra invariati (scarto 0,1 mm). Tri 7652/4082/1457 (v2 7005/3571/1084).
      - [x] (uefn-builder, 2026-11-20 ~16:40-16:55, `docs/uefn_arte.md` §37) **Fatto:** chiosco v3 (428/376/218 tri, 4 UCX, sezioni LOD rimappate,
            MI opaca + MI vetro traslucida non two-sided su `M_Morin_Master_Vetro`, opacità 0,28 scalare: la alpha della texture non è campionata),
            8 pareti visibili da fuori e interni dietro i vetri (`docs/qa/uefn_chiosco_ott_v3_*.png`); nave v2 (2170/1350/1281, UCX rimossi) su
            `Arte_B3_NaveCrociera` alla posa del CSV (`docs/qa/uefn_nave_v2_faro.png`); nuovo `Acqua_Golfo_Device_B3_Garibaldi` X 97076..131380 ·
            Y 6014..55678 a filo con `_B3_Est`/`_B3_Mare` (esteso a 1314 m per chiudere il bacino del Molo Garibaldi), barriere invariate; colline NE v3
            (7652/4082/1457): macchie verdi del Blocco 2 sparite (`docs/qa/uefn_b2_acqua_fix*.png`). Salvato (0 sporchi), 730/730 validi, 57 avvisi noti.
      - [ ] (blender-artist) Conflitto acqua/fondale: un blocco di `Arte_Fondale_Citta_E_01` a X 1000-1014 m, Y Blender −478..−492 m sta sulla scarpata
            a mare con la base sotto −1 m, dentro il nuovo volume Acqua V2 (non ritagliabile: lì serve acqua fino a X ~1008 m). Spostarlo/ritagliarlo o
            alzare la terra sotto (§37).
      - [ ] (facoltativo) Opacità del vetro del chiosco dalla texture: serve un parametro texture in `M_Morin_Master_Vetro` (tocca anche `MI_Molo_Vetro`).
      - [ ] (qa-tester) In sessione: vetro del chiosco v3, nave e bordo dell'acqua a X 1314 m visti dal faro.
      - [x] (uefn-builder) ~~Import chiosco v3, nave v2, colline NE v3~~ (brief originale):
            1. `exports/blocco2/SM_Morin_ChioscoOttagonale_v3{,_LOD1,_LOD2}.fbx` (4 UCX nel LOD0): cambio di mesh su `Arte_B2_ChioscoOttagonale`
               (stessa trasformazione, `exports/blocco2/blocco2_chiosco_ott_v3.csv`: 55206, −10872, 15, yaw 0). Slot 0 atlante opaco, slot 1 **vetro
               traslucido** (MI traslucida, opacità dalla alpha di `T_Morin_ChioscoOtt_v3_Vetro_D`, ~0,2-0,35); **non** two-sided. Verificare da fuori
               che tutte le 8 pareti si vedano e che dietro i vetri si vedano gli interni.
            2. `exports/molo_italia/SM_MoloItalia_NaveCrociera_v2{,_LOD1,_LOD2}.fbx` (2 UCX, si può importare senza collisione: è fondale):
               attore `MI_NaveCrociera` → mesh v2 e trasformazione da `exports/molo_italia/molo_italia_posizioni_v2.csv`
               (109466,41; 35323,52; −103; yaw 137,3163). **Acqua:** la nave occupa X 984..1205 m, Y Blender −455..−251 (UE X 98400..120500,
               Y 25150..45490), tutta **oltre il bordo est attuale dei volumi (X 971 m)**: aggiungere un device Acqua V2 (copia di `_B3_Est`,
               stesse opzioni) circa X 97076..124000 · Y 6014..55678, senza fessure con `_B3_Est`/`_B3_Mare`; controllare che le barriere restino
               chiuse. Il Molo Garibaldi non è modellato: la nave resta su acqua aperta alla posizione reale (vedi log decisioni).
            3. `exports/fondale/SM_Fondale_Colline_NE_v3{,_LOD1,_LOD2}.fbx` (no collisione, come la v2): cambio di mesh su `Arte_Fondale_Colline_NE`,
               stessa trasformazione (518000, 48000, 0). Verificare dalla scritta LA SPEZIA e dal bacino X 640-720 che le macchie verdi siano sparite.
      - [x] (geo-scout → uefn-builder) Posizione reale di ormeggio della nave da crociera: fatta da blender-artist (vedi sopra), resta l'import.
      - [x] (uefn-builder, 2026-11-20 ~16:40, `docs/uefn_arte.md` §36) **Luce e atmosfera v1** su `Luce_OraDelGiorno` (valori prima/dopo nel §36):
            ore 18,5, sole override 8 (1; 0,86; 0,70) da ~241° a 23° (deroga: con 250°/15-20° le palme oscuravano tutto il camminamento),
            luce cielo 0,8, nebbia 0,007 (0,45; 0,52; 0,62) diminuzione 0,04 opacità 0,9, nuvole 0,3. Esposizione/colore non esposti dal device.
            Catture `docs/qa/realismo_luce_00..09.png` + `realismo_luce_confronto.png`. Salvato, 0 pacchetti sporchi, validazione ok.
      - [ ] (utente) In sessione: controllare la luce v1 (esposizione automatica, ombre del camminamento, viste in ombra 05/08 scure, antenne del ponte dalla partenza).
      - [ ] (blender-artist) B3.6 Mancano: fontana del Palio, terminal crociere con scultura, circoli nautici, pilotine, casetta a lamelle e pontile di D1,
            bidoni della differenziata, cartelli; texture [SV] ritagliate dalle foto (mattoni, giallo della chiatta) se le tinte non bastano.
      - [ ] (utente) Memoria: con B2 + B3 la stima sale a 242-244 MiB su 245. Decidere se usare le alternative a 0 MiB (agave, ristorante)
            o liberare memoria prima. **Superata (2026-11-20, §30):** la soglia 245 non è il limite di Epic; il budget reale di
            pubblicazione è al 3,4 % di 300 MiB. Da ricontrollare solo "Budget memoria mappa" dopo ogni sessione.
- [ ] Modalità aggiuntive: nascondino tra i giardini, gara a squadre

---

## Piazza Garibaldi (zona a teletrasporto)
Decisione dell'utente 2026-11-25: zona separata, raggiungibile **solo con teletrasporto**, costruita a 1-2 km dalla passeggiata e
racchiusa dalle facciate (non nella posizione reale, che sarebbe X 137 / Y 1017 m di progetto). Andata: **"strisce magiche"** che si
illuminano vicino allo spawn con la scritta a terra "VAI VERSO PIAZZA GARIBALDI"; ritorno: teletrasporto in piazza.
- [x] (geo-scout, 2026-11-25) Scheda `ref/piazza_garibaldi.md` + dati grezzi `ref/piazza_garibaldi/` (GeoJSON in terna locale di progetto
      con origine al centro della fontana, CSV di impronte, vie e punti) + `ref/osm/piazza_garibaldi.osm`. Misure: area pedonale 2150 m² [V],
      spazio aperto ~88 × 22-37 m, Fontana del Dialogo Ø 12,85 m [V OSM] (vasca ~9,5 m, bordo-sedile ~0,50 m, scultura a due vele ~4 m [S]),
      8 fronti (A-H) di 5-6 piani, 19-23 m; 6 sbocchi (Fiume 12,1 · Torino 10,8 · Viale Garibaldi 29,2 · Prione 9,2 · D'Isengard 7,2 ·
      Spallanzani 17,5 m); nomi-parodia senza alcol/tabacco; perimetro con fondali prospettici; arrivo (−2; −31) verso la fontana;
      ritorno sulle strisce di Viale Garibaldi. **Strisce d'andata:** attraversamento di Viale Italia X 14,0-16,5 / Y 121,25-137,65
      (`SM_Viale_Italia_Incrocio_v3`, HISM `Arte_Viale_Incrocio`), **oltre** `Barriera_LatoCitta_SO` (Y 118,0-120,6) e senza collisione:
      due soluzioni in scheda §12.
- [x] (utente, 2026-11-25) Decisioni: andata con **soluzione (b)** (varco 2,5 m nelle barriere fino a Y ~123, box di collisione sotto le
      prime barre: si cammina sulle strisce); **ritorno dall'imbocco di Via del Prione** (scheda §11 proposta B, ~(−9; −65)); **niente mercato**
      (piazza libera come nelle catture SV); **palazzo A bianco**.
- [x] (utente, 2026-11-25) 10 foto web della fontana in `ref/foto/piazza_garibaldi/` (W1-W10), utilizzabili anche per le texture
      per dichiarazione dell'utente (marca **[WEB]** in `docs/CREDITS.md`; W3 ha la filigrana Dreamstime, W1 metadati "idealista.it").
- [x] (geo-scout, 2026-11-25) **Fontana del Dialogo misurata dalle foto**: scheda `ref/piazza_garibaldi.md` **§5** (5.1-5.8, con pianta e
      sezione quotate e ricetta della scultura) e §8 (righe W1-W10). Principali [F]: piattaforma Ø 12,85 [V] h 0,16; bordo-sedile Ø 9,8,
      **h 0,78** (Z 0,94), piano 0,60 m, muro a lastre 0,25 × 0,48; acqua Ø 7,9, Z 0,70; disco-basamento Ø 3,0; scultura **2,50 m** sul basamento
      (cima Z 3,22), 2,20 (X) × 2,45 (Y), guscio 0,30, **fessura lungo Y**, metà ruotate ±12,5° (X con perno a 0,65), cuore 0,75 × 1,2;
      gorgogliatore alla base, faretti a pavimento, faro caldo nel cuore. Correzioni: bordo 0,50 → 0,78 m, scultura ~4 → 3,22 m dal pavimento.
      Restano [S]: numero dei faretti, profondità della vasca, pannello scuro. **Getto in cima: spento** (decisione dell'utente 2026-11-25).
- [x] (utente, 2026-11-25) **Lampioni: assenti in piazza** (non si modellano). Foto degli arredi del fronte A: `ref/foto/piazza_garibaldi/oggetti.png` [SV].
- [ ] (utente) Facoltative: fronti C, D, del Prione e fondali di D'Isengard/Spallanzani (altrimenti si stimano dalle
      foto esistenti).
- [x] (blender-artist, 2026-11-25) **Guscio v1** in `blender/piazza_garibaldi.blend` (script `blender/scripts/garibaldi_dati.py`,
      `_tex.py`, `_facciate.py`, `_suolo.py`, `_fondali.py`, `_export.py`), 93 FBX in `exports/piazza_garibaldi/` (31 asset × LOD0/1/2,
      tutti con origine (0,0,0) della terna locale: in UEFN solo traslazione, yaw 0). `SM_Garibaldi_Suolo` (lastre, disco di cubetti r 11 m
      con piano semplice al posto della fontana, asfalto, marciapiedi +12 cm, strisce; 2420 tri; UCX box), 24 `SM_Garibaldi_Facciata_*`
      (fronti A-H divisi per lato + case di contorno delle vie, 685-2428 tri, UCX box per lato, insegne-parodia §9 in testo geometrico),
      6 `SM_Garibaldi_Fondale_*` (case generate oltre i fondali, Prione con luminarie e torre; 1744-4878 tri). Texture procedurali in
      `blender/textures/garibaldi/` (tinte [SV] campionate, D/ORM JPG, N PNG DirectX), in CREDITS. Render `docs/qa/blender_garibaldi_v1_*.png`.
      Aperti: fontana (attesa foto), arredi/dehors/alberi del Viale, materiali UEFN da comporre a mano (FBX senza N/ORM collegati, come i kit
      precedenti), fondale di Spallanzani spostato in (38,3; −5,0) per allinearlo alla via [S].
      2026-11-25 (orchestratore, conferma dell'utente): cancellati i 22 PNG D/ORM non compressi inutilizzati (~100 MB) da
      `blender/textures/garibaldi/` e dal .blend (0 utenti); restano JPG D/ORM e PNG N.
- [x] (blender-artist, 2026-11-25) **Fontana del Dialogo e arredi (v2)** in `blender/piazza_garibaldi.blend` (copia di sicurezza
      `piazza_garibaldi_pre_fontana.blend`; script `garibaldi_fontana.py`, `_fontana_tex.py`, `_arredi.py`, `_v2_render.py`), FBX in
      `exports/piazza_garibaldi/`, origine (0,0,0) = centro della fontana:
      `SM_Garibaldi_Fontana` 15 565 / 7 593 / 2 958 tri (13,25 × 12,86 × 3,24 m; 21 UCX convessi: piattaforma, fondo vasca, 16 settori
      muro+bordo calpestabili, basamento, 2 metà della scultura) e `SM_Garibaldi_Fontana_Acqua` 756 / 392 / 168 tri (mesh piatta, deroga in
      `docs/decisioni.md`). Piattaforma Ø 12,85 h 0,16 con cordolo antracite, cubetti di marmo ad archi, 2 chiusini, 4 faretti [S n.], caditoia;
      muro a 120 lastre; bordo a toro in 16 conci (seduta Z 0,94); faccia interna, anello beige, fondo Z 0,35 [S], 2 bocchette, pannello bruno;
      basamento Ø 3,0 con velo; scultura cava a due metà **±6°** (non 12,5°: vedi decisioni) con cuore, Λ alla base, gorgogliatore; getto in cima spento.
      14 arredi nuovi `SM_Garibaldi_*` (LOD0 56-1451 tri, LOD1 ~50 %, LOD2 ~15 %, UCX box): Panchina, Cestino, PaloSegnaletica, Targhe_A
      (kit a muro: targhe PIAZZA GARIBALDI / QUARTIERE DEL PRIONE, lapide, civici 23/24), Bicicletta, Lanterna, Totem, Fittone, Scooter, Moto,
      Monopattino, Rastrelliera, CassettaPostale, Intarsio. CSV di posa **`exports/piazza_garibaldi/garibaldi_arredi.csv`** (119 istanze,
      metri e yaw locali + colonne UE già convertite, scala 0,7 per gli alberi) che riusa anche `SM_Molo_Ombrellone3x3`, `SM_Molo_TavoloNero`,
      `SM_Molo_SediaNera`, `SM_Morin_Tavolino`, `SM_Morin_Sedia`, `SM_Morin_Fioriera/B/C`, `SM_Molo_CavallettoMenu`, `SM_Albero_LatifogliaA/B`.
      Fronte A corretto (piano terra in bugnato crema, insegne spostate) e riesportato. Texture nuove (2048): Marmo, MarmoLastre, CubettiMarmo,
      PietraScura, FontanaDettagli [WEB], Acqua, Bugnato_Crema [SV] (CREDITS). Render `docs/qa/blender_garibaldi_v2_*.png` (+ `_confronto`).
      Aperti: arco del 24 senza cancello dorato e del 23 senza serranda (celle del guscio v1); niente distributori automatici (marchi);
      auto in sosta in Via Spallanzani/Torino non posate; posizioni [S] di lanterne, fittoni, monopattini, alberi, intarsio, totem.
- [x] (utente, 2026-11-25) Confermati: metà della scultura a **±6°** e **acqua della fontana come mesh piatta** (deroga) — `docs/decisioni.md`.
- [x] (blender-artist, 2026-11-25) **Correzioni v3** dal confronto con le foto (copia di sicurezza `blender/piazza_garibaldi_pre_v3.blend`;
      render `docs/qa/blender_garibaldi_v3_{fontana_9m,fronte_A,arrivo}[_confronto].png`). **Fontana:** il muro grigio-verde e la piattaforma
      scura liscia erano un **bug di UV** (l'unione della scultura creava un secondo layer `Float2`, attivo al render, a zero su tutto il resto):
      ora un solo `UVMap`; muro a lastre bianco-grigio con patina leggera al piede, cubetti chiari leggibili, cordolo grigio (non nero), bordo
      bianco-grigio caldo satinato, **scultura con materiale proprio avorio-beige** `M_Garibaldi_MarmoScultura`. `SM_Garibaldi_Fontana`
      15 565 / 7 593 / 2 958 tri (13,25 × 12,86 × 3,24 m, 21 UCX invariati, 6 materiali). Acqua invariata (non riesportata).
      **Fronte A:** archi 2,0 m con cornice in marmo in rilievo, imposte, chiave e mensola fino al fascione, basamento grigio h 0,70, civico 23
      lunetta in ferro battuto + serranda, civico 24 cancello dorato + vetro scuro (`M_Garibaldi_ArchiA`), bugnato liscio a corsi da 0,40 m
      (`T_Garibaldi_BugnatoLiscio_N/ORM`): `SM_Garibaldi_Facciata_A_Piazza` 1765 / 1218 / 234 tri, `_A_Spallanzani` 1858 / 1323 / 232 tri.
      **Palo segnaletica:** pannello unico 0,62 × 0,80 grigio-azzurro a 4 righe (icone + frecce, `M_Garibaldi_Segnaletica`, grafica inventata)
      e disco blu info/QR: `SM_Garibaldi_PaloSegnaletica` 841 / 404 / 134 tri (0,85 × 0,10 × 3,43 m). `SM_Garibaldi_Targhe_A` riposizionate
      sulle nuove cornici: 606 / 293 / 60 tri. CSV `garibaldi_arredi.csv` riscritto (cestino, palo e bici +0,4-0,55 m lungo il fronte).
      **Per uefn-builder:** materiali nuovi da comporre (`M_Garibaldi_MarmoScultura`, `M_Garibaldi_ArchiA`, `M_Garibaldi_Segnaletica`,
      N/ORM nuovi di `M_Garibaldi_Bugnato_Crema`); la fontana ha ora 6 slot materiale (prima 5).
      Residui: pilastro fra 23 e 24 largo 1,27 m (in foto ~3 m) per non spostare gli assi delle finestre [S]; cubetti della piattaforma un po'
      più grandi e contrastati che in W6; anello beige a filo d'acqua più chiaro che in W6; basamento grigio poco contrastato sotto il sole.
- [x] ~~(blender-artist) Resto del kit della piazza (ordine dell'utente 2026-11-25: fontana e arredi, poi import unico in UEFN): fontana
      (piattaforma, vasca con bordo-sedile, scultura a due vele cava, **getto in cima spento**, acqua come mesh piatta solo se l'Acqua V2 non
      va in una vasca), arredi (dehors, ombrelloni, fioriere, tende, lanterne, totem, panchina, cestini, monopattini, moto, alberi del
      Viale); lampioni quando arrivano le foto. Texture anche dalle foto web W1-W10 [WEB] (senza filigrane, persone, targhe).
      Coordinate dalla GeoJSON locale; **fontana e scultura dallo schizzo quotato di `ref/piazza_garibaldi.md` §5.8** (misure §5.3-5.7).~~ (fatto: voce sopra)
- [x] (uefn-builder, 2026-11-26) **Piazza in UEFN** (`docs/uefn_arte.md` §49): terna locale traslata a **T = (27500, −150000, 30000) uu**
      (1,4 km verso la città e 300 m in quota, fuori dalle mesh del fondale; draw distance 400 m su tutto: invisibile dalla passeggiata,
      catture di controllo). 47 mesh in `LaSpezia/Garibaldi/` con LOD1/2 dagli FBX (75 758 / 42 326 / 13 137 tri), 119 arredi dal CSV
      (9 attori + 16 HISM), 62 texture, 31 MI + 3 master nuovi (Ringhiere con lampadine emissive, Acqua translucida con normal in panner,
      StrisceMagiche pulsanti). Outliner `Garibaldi/*`, 82 attori nuovi (407 → 489). Barriere: 6 davanti ai fondi delle vie, 5 pavimenti
      invisibili in fondo alle vie (i fondali hanno collisione solo sui muri laterali), soffitto a +27 m; prova di riempimento: 0 fughe.
      Andata (b): varco X 14,0-16,5 (SO 10 → 9 unità e spostata, RaccordoSO e Parcheggio spostate, nuova `Garibaldi_Varco_Fondo` a Y 123,1),
      2 teletrasporti sulle barre, 16 strisce dorate pulsanti, scritta "VAI VERSO / PIAZZA GARIBALDI" leggibile dallo spawn. Arrivo (−2; −31)
      verso la fontana. Ritorno: 3 teletrasporti + strisce azzurre + "TORNA ALLA / PASSEGGIATA MORIN" all'imbocco del Prione → passeggiata
      (15,25; 112) verso il mare. Memoria 22,26 → **26,58 MB (8,45 %)**. Validazione 147/147, salvato. Catture `docs/qa/uefn_garibaldi_*.png`.
      Aperti: accensione da trigger non fatta (pulsano sempre); temporanei `_Temp/TMPG_Garibaldi_*` (95) da eliminare con conferma;
      prova in sessione dell'utente (§49.I).
- [x] (utente, 2026-11-26) Prova in sessione: **il teletrasporto funziona bene**. La scritta/strisce non pulsano (bassa priorità, da
      rivedere più avanti). Osservazione: le vie della piazza **non devono finire a vicolo cieco** (nella realtà proseguono): si devono
      vedere le vie che continuano, con palazzi solo in lontananza.
- [x] (blender-artist + uefn-builder) **Vie aperte**: togliere le case trasversali che chiudono le 6 vie, prolungare le vie in prospettiva
      (facciate a dettaglio decrescente fino a 150-300 m, palazzi lontani), barriera invisibile al limite giocabile.
      **Provato e approvato dall'utente in sessione (2026-11-26).** Pulizia con conferma dell'utente: eliminati i 113 temporanei
      `_Temp/TMPG_Garibaldi_*` e `TMPG_Font_Scritte` in UEFN (0 referencer verificati) e le 47 cartelle `exports/piazza_garibaldi/*.fbm`.
      Aperto: un albero del CSV in fondo al Viale Garibaldi sembra in mezzo alla carreggiata (da verificare con OSM/foto).
  - [x] (blender-artist, 2026-11-26) **Fondali v4** in `blender/piazza_garibaldi.blend` (copia `piazza_garibaldi_pre_v4.blend`), script
        `blender/scripts/garibaldi_vie_aperte.py` (il v1 `garibaldi_fondali.py` resta per gli aiuti). Vie sul tracciato OSM reale (nuovo estratto
        `ref/osm/piazza_garibaldi_vie.osm` → `ref/piazza_garibaldi/vie_estese_locale.json`): filo delle facciate da raggi contro le impronte ogni
        3 m, rientri con muri di testata dove ci sono traverse/slarghi, dettaglio decrescente (generatore delle facciate: livello 1 vicino allo
        sbocco, 2 fino al limite giocabile + 25 m, 3 oltre). Chiusure solo lontane: **Prione** curva reale + fila di case a 229 m e torre a 252 m,
        luminarie fino a 150 m; **Fiume** curva a 143-185 m, case a gradoni 236 m, palazzo alto 250 m, collina 258 m; **Torino** rettilinea, case a
        gradoni 258 m e collina 272 m (come la foto 4); **Viale** filari + case a gradoni 276 m + collina 284 m; **Spallanzani** muro con il portale
        della Galleria Spallanzani e il colle a 99 m (reale); **D'Isengard** incrocio con Via Leonardi a 49-60 m (reale) con testate lungo la
        traversa, palazzo di 4 piani oltre l'incrocio a 62 m e colle a 150 m. Tratto giocabile identico al v1 (facciate laterali, quote, UCX solo lì):
        barriere e pavimenti invisibili di §49 restano dove sono. Triangoli LOD0/LOD1/LOD2: Prione 7458/3042/910 · Fiume 6926/2586/914 ·
        Torino 6010/1722/458 · Viale 6192/1956/634 · D'Isengard 2490/1324/172 · Spallanzani 3641/1507/257 (deroga >5k in `docs/decisioni.md`).
        18 FBX riesportati con gli stessi nomi in `exports/piazza_garibaldi/` (origine (0,0,0) locale, 2 UCX per fondale). Nuovo CSV
        **`exports/piazza_garibaldi/garibaldi_vie_aperte.csv`**: 32 alberi del Viale oltre il limite giocabile (filari OSM, `SM_Albero_LatifogliaA/B`
        scala 0,7, No Collision). Render `docs/qa/blender_garibaldi_v4_via_{prione,prione_interno,viale,fiume,torino,spallanzani,isengard,arrivo}.png`.
  - [ ] (uefn-builder) Reimport dei 6 fondali sopra i vecchi (LOD1/2 dai `_LOD*.fbx`), **slot materiale cambiati**: nuovo `M_Garibaldi_Collina`
        (MI da `M_Morin_Master_PBR` con `T_Fondale_Colline_N_D` già importata, o `MI_Fondale_Colline_N`), `M_Garibaldi_Bugnato_Grigio` anche nei
        fondali; posa del CSV `garibaldi_vie_aperte.csv` + T; draw distance 400 m sui nuovi componenti; controllo che le barriere di fondo e i
        pavimenti invisibili non abbiano fughe (le facciate laterali del tratto giocabile non sono cambiate).
        **2026-11-26 (~05:00): tentativo interrotto da un crash di UEFN** (EXCEPTION_ACCESS_VIOLATION durante una cattura in modalità
        `VisualizeSkyLightIlluminance`: non usarla più). Prima del crash, in editor e **non salvato**: 18 temporanei
        `_Temp/TMPG_Garibaldi_Fondale_<Via>_v4_LOD0/1/2`, contenuto dei 6 `SM_Garibaldi_Fondale_*` sostituito (tri e bbox corretti, sezioni sugli
        slot giusti, 2 UCX), nuova `MI_Garibaldi_Collina` (da `M_Morin_Master_Fondale`, `T_Fondale_Colline_N_D`, Tinta 1, Roughness 0,95).
        Da rifare dopo la riapertura (nessun attore toccato). Diagnosi luce già fatta: BaseColor corretto (lastre grigie, fontana bianca), la
        tinta sabbia e le ombre nere vengono dalla luce globale (sole basso arancio, cielo/indiretta debole nella cattura), non dai materiali.
  - [x] (uefn-builder, 2026-11-26 ~05:30-06:00 locale) **Rifatto dopo il crash** — dettagli in `docs/uefn_arte.md` §49.J. Stato dopo la
        riapertura pulito (489 attori, 0 pacchetti sporchi, nessun temporaneo v4 né MI recuperati). 6 fondali sostituiti col metodo §12
        (18 temporanei `_Temp/TMPG_Garibaldi_Fondale_<Via>_v4_LOD0/1/2`), tri = attesi, 2 UCX, 0 sezioni su slot sbagliati, 0 slot senza MI,
        salvato dopo ogni fondale. **`MI_Garibaldi_Collina`** (`M_Morin_Master_Fondale`, `T_Fondale_Colline_N_D`, Roughness 0,95, **Tinta
        (0,85; 0,76; 0,78)**: con 1 il verde era piatto e saturo). **Alberi:** `Garibaldi_Arredi_Albero_VieAperte_A/_B` (16 + 15, senza collisione,
        400 m; saltato il doppione `_29`) + 2 nel filare nord del Viale (x −51 B, −59 A) negli HISM con collisione. **Fittoni:**
        `Garibaldi_Arredi_Fittone_FondoVie`, 50 (Fiume 7, Torino 6, Viale 18, Prione 5, Isengard 4, Spallanzani 10; passo 1,43-1,59 m), tenuti
        anche sul Prione. Catture `docs/qa/uefn_garibaldi_v4_{arrivo,prione,viale,fiume,torino}.png`. Attori 489 → **492**. Memoria
        26.580.901 → **26.545.980 byte (8,44 %)**. `ValidateAssets` 148/148, 0 avvisi. Salvato, 0 pacchetti sporchi.
- [~] (geo-scout → blender-artist → uefn-builder) **Lato città davanti alle strisce d'andata** (Viale Italia): ciò che si vede dalle strisce
      del teletrasporto — padiglione del "Pin" nei Giardini pubblici, siepe rossa e recinzione, semafori, portali dell'attraversamento,
      spartitraffico — dalle foto `ref/foto/vista/pin*.png`, `giardini*.png`, `giostre*.png`, `attraversamento_pedonale_*`, `viale armando diaz.png`.
  - [x] (geo-scout, 2026-11-26) Scheda **`ref/viale_lato_citta_pin.md`** + `ref/osm/viale_lato_citta_pin.osm` (API OSM 2026-11-26) e
        `ref/osm/pin_205843492_history.xml`. Dalle strisce si guarda dentro l'imbocco di **Viale Diaz** (asse X ≈ 9,5, senso unico verso la
        città, tunnel di platani) [V]; a destra il **Parco Salvador Allende** recintato (X 17,6-168,6, Y 147,4-191,9 [V]) con il **Pin**:
        il poligono OSM attuale (71 × 41 m) è un ritocco del 2025, si usa l'impronta 2013 **X 24,85-50,16, Y 150,1-162,9** (+ corpo
        posteriore) [V]; un piano, gronda ~5,0 m, tetto a padiglione grigio (colmo ~6,7), intonaco salmone, vetrate a due ordini con
        telai bianchi [F/S]; annesso basso a tetto piano X ~50-58 [S]. Fronte città: aiuola con siepe bassa e magnolie, ciclabile 2,5 m
        (Y 140,15-142,65 [V]), marciapiede, recinzione a barre con ogive + fotinia rossa a Y 147,4. Semafori [V] con palo a sbraccio e
        lanterna pedonale [F]. **Portali e isola in cubetti rossi sono all'attraversamento zebrato di X 300,7**, non qui (domanda D2).
        Nel progetto: `Fondale_EdificioVetrate_00` sbagliato (posizione, altezza, tetto, materiali), 4 platani mal posti (uno in mezzo
        a Diaz), prato vuoto, mancano Diaz, recinzione, siepi, magnolie, lampioni, pini dietro il Pin. Proposta asset e posa nella scheda §6;
        nomi-parodia "LA PUNTINA" e "TERRAZZA OLIVONA".
  - [x] (utente, 2026-11-26) Domande D1-D7: "stima tutto dalle foto" → stime [S] in `docs/decisioni.md` (gronda 5,0; muro "a vela" sul
        fianco Diaz verso il viale; tetto in lamiera grigia; telai bianchi; sosta solo su Diaz; cerchio = vernice). **D2 resta aperta** (sotto).
  - [x] (blender-artist, 2026-11-26) Kit P1 + parte di P2 in **`blender/viale_lato_citta.blend`** (script `blender/scripts/viale_lato_citta.py`,
        contesto collegato da `arte_incrocio.blend`/`arte_molo.blend`): 16 asset `SM_Viale_*` in `exports/viale_lato_citta/` (LOD1/LOD2 per i 14
        ripetuti, Diaz e dehors pezzi unici), texture 2048/1024 in `blender/textures/viale_lato_citta/` ([SV] in CREDITS), CSV di posa
        **`exports/viale_lato_citta/viale_lato_citta.csv`** (233 istanze, progetto + UE). Padiglione "LA PUNTINA" 565 tri, annesso "TERRAZZA
        OLIVONA" 78, magnolia 5 219, recinzione a ogive 8, siepi 142, fascia 34, Diaz 215, semaforo a sbraccio 200. Render
        `docs/qa/blender_pin_v1_{spawn,strisce,pin,incrocio}.png` + `_pin_confronto`, `_incrocio_confronto`.
  - [x] (uefn-builder, 2026-11-26 ~06:35-07:15 locale) **Posa del CSV in UEFN** — dettagli in `docs/uefn_arte.md` §50.
        16 asset in `LaSpezia/Arte/VialeLatoCitta` (metodo §12, 28 temporanei `_Temp/TMPV_*`; tri LOD0 = Blender, kit 6 919 tri), 24 texture
        (LODBias 0), 8 MI nuove (Recinzione e Magnolia_Chioma su `M_Morin_Master_PBR_Masked`) + riuso `MI_Molo_Asfalto/Masselli`, `MI_Pav_Terra/Fascia`.
        **233/233 istanze** (20 attori singoli + 14 HISM, Outliner `Arte/VialeLatoCitta`), tutto **No Collision**. Nascosto
        `Fondale_EdificioVetrate_00` (= `Arte_Incrocio_EdificioVetrate`); `Semaforo_01` è l'istanza 1 dell'HISM `Arte_Incrocio_Semafori`:
        **spostata a Z −100000** (non rimossa; originale (1700; −13910; 15) yaw −180). Tolti i platani `_03`, `_05`, `_07` (PlataniB) e `_06`
        (PlataniA), trasformazioni nel §50.A. `Viale_DiazFondo_*` posati (nessun isolato del blockout a Y 306). Lampione d'angolo =
        `SM_Morin_LampionePastorale_v2`. Varco d'andata intatto (verificato). Catture `docs/qa/uefn_pin_v1_{spawn,strisce,pin,pin_basecolor}.png`:
        coincidono con Blender; Pin scuro in Lit per la luce globale (BaseColor corretto). `ValidateAssets` 49/49, 0 avvisi. Attori 492 → **526**.
        **Memory Calculation 27.050.665 byte (8,60 %)**, +504.685. Durante `StartSession` UEFN è andato in **crash per RAM/file di paging
        esauriti** dopo il cook (nulla perso: tutto salvato prima; stato ricontrollato dopo il riavvio). **Da ora gli agenti non avviano mai sessioni di gioco/test.**
  - [ ] (blender-artist, P2/P3 rimasti) cancello carraio e cancelletto, teli a foglie (X 64-80), lampioni del viale (palo dritto 9 m e
        ricurvi), cartello "pericolo semaforo", area giochi (torrette, altalene), pergole; scooter sotto i platani di Diaz.
  - [ ] (D2, utente) Portali a bandiera, isola in cubetti rossi zebrata e "passaggio obbligatorio a destra" all'attraversamento di **X 300,7**
        (Blocco 2): da modellare come kit in un task a parte se l'utente conferma.
- [x] (uefn-builder, 2026-11-26 ~08:45-09:05 locale) **Video luce attuale vs schiarita** — dettagli in `docs/uefn_arte.md` §51. 4 percorsi
      (a giro fontana, b arrivo → fontana, c spawn → strisce, d panoramica strisce → Pin/Viale), 90 fotogrammi 1280 × 720 a 15 fps, in
      `docs/video/luce/` (ignorata da git): `luce_attuale_*`, `luce_schiarita_*`, `luce_confronto_*`. Schiarita = solo per i video: luce cielo
      2,5 (da 1,0) e colore (1,0; 0,88; 0,76); poi **ripristinati i valori originali** (62 opzioni rilette identiche), salvato solo il device con
      i valori originali, 0 pacchetti sporchi. **Scoperta:** le SceneCapture senza `always_persist_rendering_state` non calcolano Lumen: il "Pin
      e chiome neri" dei §49.J/§50 era in gran parte un artefatto della cattura; con Lumen la luce attuale è già leggibile.
  - [x] (utente) Guardati i video: **luce schiarita approvata** (2026-11-26).
- [x] (uefn-builder, 2026-11-26 ~09:15-09:30 locale, autorizzato dall'utente) **Luce schiarita definitiva, pulizia, cartello di precedenza** —
      dettagli in `docs/uefn_arte.md` §51.F e §50.I-J.
      Luce: `Luce_OraDelGiorno` luce cielo **2,5** e colore **(1,0; 0,88; 0,76)**, unico cambiamento (rilette le 62 opzioni), salvato; catture Lit
      con Lumen `docs/qa/uefn_luce_schiarita_{pin,piazza}.png` = fotogrammi dei video `luce_schiarita_d` (f 63) e `_b` (f 90).
      Pulizia: **cancellati i 28 `_Temp/TMPV_SM_Viale_*`** (0 referencer); **rimossa l'istanza `Semaforo_01`** (era a Z −100000) dall'HISM
      `Arte_Incrocio_Semafori` (ora 3 istanze). Cartello: triangolo con le facce a **avvolgimento invertito** nella mesh (faccia rossa rivolta
      verso la città, retro grigio verso la passeggiata; in Blender non si vedeva perché il backface culling è spento) → override
      `MI_Incrocio_Props_DueFacce` (two-sided) sull'HISM `Arte_Incrocio_CartelliPrecedenza`; catture `docs/qa/uefn_cartello_precedenza_{prima,dopo}.png`.
      Validazione 5/5 + 3 attori VALID, attori 526, 0 pacchetti sporchi. Nessuna sessione di gioco.
  - [x] (blender-artist, 2026-11-26) Avvolgimento corretto in `build_cartello_precedenza` (ordine invertito solo nelle facce `tri`/`back`,
        bordi invariati): fronte verso −X locale (lato opposto al palo), retro verso +X. Controllati con le normali tutti i cartelli
        (raycast sugli FBX esportati + render con Backface Culling `docs/qa/blender_fix_cartelli.png`): girati anche il **disco di
        `SM_Morin_CartelloDivieto`** (`_panel_disc` in `morin_parcheggio.py`: il controllo `f.normal.x` leggeva una normale nulla, ora
        `normal_update()`) e i **bordi** del disco del divieto e di `SM_Morin_CartelloObbligoDestra` (rivolti verso l'interno). Corretti
        e riesportati: `exports/incrocio/SM_Morin_CartelloPrecedenza{,_LOD1,_LOD2}.fbx` (56/50/14 tri),
        `exports/incrocio/SM_Morin_CartelloObbligoDestra{,_LOD1,_LOD2}.fbx` (100/70/28), `exports/parcheggio/SM_Morin_CartelloDivieto{,_LOD1,_LOD2}.fbx`
        (154/94/48). Già corretti: `SM_Morin_CartelloP`, cartelli e pannelli di `viale_lato_citta`, `SM_Morin_PaloCartelli`, insegne del molo,
        `SM_Garibaldi_PaloSegnaletica`. Backup `blender/arte_incrocio_pre_fix_facce.blend`, `blender/arte_parcheggio_pre_fix_facce.blend`.
  - [x] (uefn-builder, 2026-11-26, `docs/uefn_arte.md` §53) Reimportati `SM_Morin_CartelloPrecedenza` 56/50/14, `SM_Morin_CartelloObbligoDestra`
        100/70/28, `SM_Morin_CartelloDivieto` 154/94/48 sugli asset esistenti; **override `MI_Incrocio_Props_DueFacce` tolto** (slot 0 torna
        `MI_Incrocio_Props`; l'MI è stata poi cancellata con conferma, §53.G). Catture `docs/qa/uefn_fix_cartello_{fronte,retro}.png`,
        `uefn_fix_cartelli_altri.png`: fronti corretti, retro grigi.
- [x] (uefn-builder, 2026-11-26) **Schermo verde sui Giardini pubblici a SO di Viale Diaz** — dettagli in `docs/uefn_arte.md` §52.
      Nascoste le 4 auto "a pettine" a X −3,2 m (attore `Arte_Viale_DiazAuto_19` hidden; `Arte_VialeLC_Auto_B_v2_Argento` i4 e
      `Arte_VialeLC_Auto_C_v2_BluScuro` i0/i1 a Z −100000, originali nel §52.B). Nuova cartella `Arte/GiardiniPubblici`, 5 HISM No Collision,
      125 istanze: siepe verde a Y 145,4 da X −110 a 0,2 + risvolto a X 0,2 fino a Y ~200 (h 1,9-2,2 m) con fascia di arbusti alta dietro
      (h 2,6-3,7 m), 28 magnolie, 6 + 3 latifoglie, 2 pini. Catture `docs/qa/uefn_giardini_{prima,dopo}_{strisce,sinistra,spawn}.png`: a sinistra
      solo verde. Attori 526 → 531, validazione ok, 0 pacchetti sporchi.
  - [x] (blender-artist, 2026-11-26) Tolta da `SM_Viale_Diaz_Imbocco` la piazzola in ghiaietto X −9…0,6, Y 145-172 con i suoi tre bordi
        (`build_diaz`; resto identico, stesso pivot e UCX; sparisce lo slot materiale `M_Pav_Terra`): 215 → **207 tri**,
        `exports/viale_lato_citta/SM_Viale_Diaz_Imbocco.fbx` (80,0 × 164,25 × 0,35 m). Tolte dal CSV (e dal generatore) le 4 righe
        `Viale_DiazAuto_17-20` a X −3,2. Backup `blender/viale_lato_citta_pre_diaz_giardini.blend`.
  - [x] (uefn-builder, 2026-11-26, §53) Reimportato `SM_Viale_Diaz_Imbocco` (207 tri, 4 slot: `MI_Molo_Asfalto`, `MI_Molo_Masselli`,
        `MI_Pav_Fascia`, `MI_Viale_LatoCitta_Atlas`; slot `M_Pav_Terra` rimosso, nessuno slot vuoto). Cattura `docs/qa/uefn_fix_diaz.png`.
  - [x] (utente) Conferma per rimuovere le 4 auto nascoste (§52.B). Fatto il 2026-11-26 con conferma dell'utente (`docs/uefn_arte.md` §53.G):
        cancellato l'attore `Arte_Viale_DiazAuto_19`, rimosse l'istanza a (−320; −15300; −100000) di `Arte_VialeLC_Auto_B_v2_Argento`
        (ora 4 istanze) e le due di `Arte_VialeLC_Auto_C_v2_BluScuro` (HISM ora vuoto, attore lasciato). Attori 531 → 530.
- [x] (blender-artist, 2026-11-26) **Totem "ESTATE IN PIAZZA" senza sfarfallio** (`garibaldi_arredi.py`): strati a 6 mm (box 0,150 → blu
      0,156 → giallo 0,162 → testo 0,168; prima blu e giallo complanari a 0,151 e testo a ~1,5 mm). Trovato anche che il **pannello blu era
      rivolto verso l'interno** (il ricalcolo delle normali girava i quad isolati): `_fix_normals` ora rimette l'orientamento costruito alle
      isole piane. LOD1 del totem non più decimato (la decimazione rompeva scritte e cappello): 880 / 716 / 44 tri. Stesso schema (≤ 3 mm)
      corretto anche in `SM_Garibaldi_PaloSegnaletica` (grafica e scritte 2 → 6 mm, disco info 1,5 → 6 mm), `SM_Garibaldi_Targhe_A`
      (righe della lapide 2 → 6 mm, testo 4 → 6 mm), `SM_Garibaldi_Intarsio` (3 mm sul suolo e 1-1,5 mm fra gli strati → 6/12/18 mm),
      `SM_Garibaldi_Bicicletta` (borsa 2,5 mm sopra il portapacchi → sotto), mozzi di `Scooter`/`Moto`/`Monopattino` (3 → 8 mm; parafango
      dello scooter allargato a 0,15). Riesportati LOD0-2 in `exports/piazza_garibaldi/`; render `docs/qa/blender_fix_totem.png`.
      Backup `blender/piazza_garibaldi_pre_fix_facce.blend`.
  - [x] (uefn-builder, 2026-11-26, §53) Reimportati gli 8 arredi Garibaldi sugli asset esistenti (tri = Blender, sezioni sugli slot giusti);
        totem nitido in `docs/qa/uefn_fix_totem_{vicino,lontano}.png`.
  - [x] (utente) Conferma per cancellare i 34 temporanei `_Temp/TMPFIX53_*` e `MI_Incrocio_Props_DueFacce`. Fatto il 2026-11-26 con
        conferma dell'utente (0 referencer, `docs/uefn_arte.md` §53.G).
- [x] (uefn-builder, 2026-11-26, autorizzato dall'utente) **Chat vocale di prossimità**: `IslandSettings0` → "Attenua voce"
      (`bIsProximityChatEnabled`) **ABILITATO**, volume pieno **5 m**, smorzamento aggiuntivo **25 m** (35 → 25; passi da 5 m: silenzio a 30 m
      invece di 28). §52.E. Da provare in gioco dall'utente.
- [x] (uefn-builder, 2026-11-26, `docs/uefn_arte.md` §54) **Sessione multiplayer aperta** (hangout, niente fine partita): `IslandSettings0`
      → `JoinInProgressBehavior` GENERAZIONE DURANTE NUOVO ROUND → **GENERAZIONE IMMEDIATA**, `Teams` TUTTI CONTRO TUTTI → **COOPERATIVA**
      (squadra unica, fuoco amico NO = niente danni fra giocatori), `AutoStart` 0 → **1 s**. Già a posto e lasciati: giocatori max 16
      (max ammesso 100), minimo 1, riempimento SMM e ingresso social ABILITATI, privacy SOLO PUBBLICHE, 1 round, nessun limite di tempo né
      condizione di fine, respawn illimitato 1 s sulle pedane. Nessun device di fine partita nel livello. Salvato, 0 pacchetti sporchi.
  - [ ] (utente) Provare sull'isola **pubblicata** con due account (il matchmaking fra sconosciuti non funziona in modifica/versione privata).
  - [x] (utente → uefn-builder, 2026-11-27) Giocatori max **16 → 32**; `Player 2 Spawn Pad` classe **CLASSE 4 → QUALSIASI** (pad 1 e 3 erano
        già QUALSIASI). §54.F.
- [x] (uefn-builder, 2026-11-27, decisione dell'utente: **PvP sì**, `docs/uefn_arte.md` §54.E) `IslandSettings0` → `Teams` COOPERATIVA →
      **TUTTI CONTRO TUTTI** (`(TeamType=FreeForAll,TeamIndex=1)`); nient'altro cambiato (287 opzioni rilette: unica differenza `Teams`).
      Invincibilità NO, danni del piccone GIOCATORI E GUARDIE, fuoco amico NO (irrilevante senza compagni): nulla impedisce il PvP.
      Salvato, 0 pacchetti sporchi, validazione 1/1, attori 530.
  - [x] (utente → uefn-builder, 2026-11-27) "Inizia con un piccone" (`Enabled`) **NO → SÌ**; danni del piccone restano GIOCATORI E GUARDIE. §54.F.
  - [ ] (utente) Provare il PvP in gioco con due giocatori.
- [x] (uefn-builder, 2026-11-27, `docs/uefn_arte.md` §54.F e §55) **Impostazioni PvP e casse**: `IslandSettings0` piccone SÌ e giocatori max 32
      (nessun conflitto: squadre TUTTI CONTRO TUTTI, dimensione DINAMICA, minimo 1, target supplementare 1, inizio forzato al massimo SÌ);
      pedana 2 QUALSIASI. **27 attori nuovi** in Outliner `Gioco/Casse`: 8 forzieri `Tiered_Chest_Athena_C` + 16 casse di munizioni
      `Tiered_Ammo_Athena_C` (duplicati di quelli del §48) su passeggiata, spawn, testate del ponte, Mirabello, imbarco, Molo Italia, Piazza
      Garibaldi; 3 Generatori oggetti con munizioni medie/cartucce/leggere accanto alle armi del §47. Totale nel livello: 17 forzieri
      (incluso `Test_Forziere`) e 19 casse di munizioni. Ogni punto: trace verticale, 9 trace di planarità, box di ingombro, distanze.
      Catture `docs/qa/uefn_casse_{passeggiata,piazza,molo}.png`. Validazione 29/29 VALID, mappa 1/1, 0 pacchetti sporchi, attori 530 → **557**.
  - [ ] (utente) In gioco: si aprono tutte le casse? Il forziere sul pontile dell'imbarco (Z −34) e quelli in piazza sono raggiungibili?
        Con 32 giocatori le prestazioni reggono (livello denso, non misurabile da qui)? Con 3 pedane i giocatori nascono sovrapposti/sparsi bene?
- [ ] (verse-dev, facoltativo, bassa priorità) strisce magiche che pulsano davvero / si accendono all'avvicinarsi (oggi non pulsano in gioco).
- [x] (uefn-builder, 2026-11-27, `docs/uefn_arte.md` §56) **Passanti, guardie, benvenuto, inventario veicoli.** Attori 557 → **583** (+26),
      nessun attore preesistente toccato. **5 passanti** (`NPC/Passanti`, Generatore di PNG + 5 `NPCDef_Passante_*` in `LaSpezia/NPC/`: tipo
      Personalizzato, comportamento predefinito, invulnerabili, squadra Neutra, niente armi): 2 nella fascia palme (X 122 e 320 m), 2 intorno alla
      fontana di Piazza Garibaldi, 1 a Mirabello. 18 nodi di pattuglia `NPC_Percorso_*` posati ma **non usati** (il percorso non è ammesso per il tipo
      Personalizzato: validazione). **2 generatori di guardie** (`Gioco/Nemici`): Molo Italia primo braccio (3) e braccio del faro (2), Ombre,
      ostili a tutti, sostituzione ogni 90 s, pattuglia 20/12 m, vista 40 m, precisione moderata. **Popup di benvenuto** `UI_Benvenuto_Popup`
      (`Device/UI`): AVVIO DEL GIOCO (anche a chi entra dopo, non a ogni rinascita), OK, timeout 10 s. **Veicoli: solo inventario e proposte**
      (golfo per motoscafo, strada del Molo Italia per auto/quad, camminamento per driftboard/moto, niente Viale Italia; niente bici/monopattini nel
      catalogo). Catture `docs/qa/uefn_npc_*.png` (6). Validazione mappa + definizioni 6/6, attori 26/26 VALID, 0 pacchetti sporchi.
  - [ ] (utente) In gioco: popup una sola volta; i passanti camminano e restano in zona (raggio non controllabile senza Verse); guardie del Molo.
  - [x] (utente → uefn-builder, 2026-11-27, §56.H) **Veicoli piazzati** in `Gioco/Veicoli` (attori 583 → **591**): 3 motoscafi
        (`PID_Device_Boat_SpawnerV2`, X 400/452/500 m, 25 m dal ciglio davanti alle scalette B2, razzi disattivati, rigenerazione 30 s),
        3 tavole da surf (`PID_Device_Surfboard_SpawnerV2`, X 304/352/404 m, 4,5 m dal ciglio, 15 s), 2 moto da cross (`PID_CP_Devices_DirtBike`,
        camminamento X 80 e 95 m, 30 s); tutti a yaw 0 lungo la passeggiata, basi invisibili in gioco. Niente moto a Mirabello (piazzale troppo
        piccolo). Trace/sweep: nessuna mesh sotto o attorno. Catture `docs/qa/uefn_veicoli_*.png` (3). 8/8 VALID, mappa 1/1, 0 pacchetti sporchi.
  - [ ] (utente) In gioco: motoscafi e surf raggiungibili dalle scalette, moto sul camminamento; un mezzo abbandonato non torna da solo (solo se distrutto).
  - [ ] (utente) Decidere se tenere o cancellare i 18 nodi `NPC_Percorso_*`.
- [x] (uefn-builder, 2026-11-27 sera, `docs/uefn_arte.md` §57) **Correzioni dopo la prova dell'utente.** Attori 591 → **598**.
      - 3 motoscafi e 3 surf **spostati** vicino allo spawn: specchio libero fra molo d'accesso e imbarco (X 26-56 m, 17 m dal ciglio per i
        motoscafi, 4,8 m per i surf), scaletta a X 44 m; sweep: nessuna mesh attorno o sotto.
      - **Guardie ferme** [diagnosi ERRATA, vedi §57.G]: dal registro del client della prova la sessione è rimasta in **pre-partita** per tutto il tempo (scene
        `UIScene_Minigame_Pregame`/`Warmup` dalle 18:09 all'uscita): l'avvio automatico vale solo sull'isola pubblicata, in sessione UEFN la
        partita va avviata dal menu. Navmesh, collisioni, squadra e percezione controllati: nessun difetto trovato nel livello. Dubbio residuo
        sui volumi d'acqua sotto la terraferma (test: passanti di Garibaldi vs passeggiata).
      - Passanti in Piazza Garibaldi **2 → 7** (5 nuove definizioni `NPCDef_Passante_Garibaldi_3..7`); guardie **5 → 11** (Molo 4, Faro 3, nuovo
        `Nemici_Guardie_Mirabello` 4 a (−800, 20200, 0), pattuglia 12 m).
      - **Fondale del mare** `Arte_Mare_Fondale` (`SM_Morin_FondaleMare`, 8 lastre = 8 volumi d'acqua, top Z −490, 8 box di collisione,
        `MI_Morin_FondaleMare` fango scuro, niente navigazione): 0 buchi, 0 sporgenze all'asciutto.
      - Catture `docs/qa/uefn_fix2_*.png` (6). Validazione 8/8 asset, 22/22 attori, 0 pacchetti sporchi.
  - [x] (uefn-builder, §57.F) ~~Diagnosi "pre-partita"~~ **ERRATA**: lo screenshot dell'utente mostra "Termina partita", la partita era avviata (§57.G).
  - [x] (uefn-builder, 2026-11-27 ~21:00, §57.G) **Guardie che non compaiono: causa = timer di generazione 90 s** (il device crea una guardia per
        volta, una ogni `SpawnTimer`; predefinito 3 s): nelle prove di 3-4 min ne arrivavano 0-2. `SpawnTimer` **90 → 10 s** sui 3 generatori.
        I "PNG immobili che non muoiono" sono quasi certamente i 9 dispositivi Personaggio del §48 (statue animate). Passanti fermi: causa non
        certa (il comportamento predefinito del tipo Personalizzato probabilmente non passeggia; Epic fornisce a parte `CharacterDefinition_RandomMovement`).
  - [x] (utente) Prova col timer a 10 s: le guardie compaiono, ma quelle del Molo finivano in mare.
  - [x] (uefn-builder, 2026-11-27, §57.H) Generatori del Molo **spostati a metà passeggiata** e rinominati: `Nemici_Guardie_Passeggiata_A`
        (26500, −10550, 8) 4 guardie e `_B` (31000, −10550, 8) 3 guardie, sul prato dei Giardini a Mare; comparsa 3 m, pattuglia 10 m (prima 20/12 m:
        il cerchio di pattuglia del Molo era per il 45 % sopra il mare). Cerchio di 11 m: 377/377 punti sulla terraferma, 25 m dal ciglio, 13,8 m dalla
        barriera. Mirabello verificato (tutto terraferma), invariato. Cattura `docs/qa/uefn_guardie_passeggiata.png`.
  - [ ] (utente) Provare a metà passeggiata (X 265-310 m): 7 guardie in ~40 s, restano sulla terra, si muovono, sparano, muoiono?
  - [ ] (utente) Approvare una prova per far camminare i passanti: definizione basata su `CharacterDefinition_RandomMovement` su un passante, o Verse.
  - [ ] (verse-dev, se servisse) `npc_behavior` per i passanti: passeggiata fra i nodi già posati (gruppi 21, 22, 23, 25).

---

- [x] (blender-artist, 2026-11-30) **Gazebo del mercato per i ripari dell'arena (Task 7, Step 1)**: `SM_Garibaldi_Gazebo_Mercato` (3,34 x 3,30 x 2,93 m, 444/222/92 tri) e `_Lungo` (5,34 x 3,30 x 2,93 m, 572/286/130 tri), tetto a falde in tela, 4 pali, bancone a L alto 1,1 m (lati -Y e -X), 7 UCX box/convesso; 2 materiali a colore piatto (`M_Garibaldi_Tela`, `M_Garibaldi_GazeboLegno`), nessuna texture. `blender/piazza_garibaldi.blend` (collezione `GARIBALDI_Ripari`, script `blender/scripts/garibaldi_ripari.py`), FBX in `exports/piazza_garibaldi/`. Posa in UEFN (Step 2) da fare.
## Prossima zona a teletrasporto (scelta)
- [x] (geo-scout, 2026-11-28) Confronto di 9 candidate in `ref/candidate_prossima_zona.md` (OSM, DB Geotopografico NC5 Regione Liguria
      CC BY 4.0 con **altezze in gronda reali** per il 97-100 % degli edifici, Commons, Panoramax, Wikipedia; foto dell'utente escluse dal
      punteggio). Raccomandazione: **1ª Piazza Verdi** (archi di Buren, Poste), **alternativa Via del Prione** (403 foto Panoramax, si attacca a
      Garibaldi), terza Piazza Europa + Cristo Re.
- [x] (utente, 2026-11-28) Zona scelta: **Piazza Verdi**. Archi di Buren **fedeli** (responsabilità dell'utente, da ricontrollare prima
      della pubblicazione: `docs/CREDITS.md`).
- [x] (geo-scout, 2026-11-28) Scheda `ref/piazza_verdi.md` + dati in `ref/piazza_verdi/` (OSM in terna locale allineata al progetto, origine
      al centroide della piazza; **altezze NC5 in gronda per tutti i 39 edifici entro 40 m**, 4,8-30,3 m; Poste 14,7 m, torre 22,2 m),
      24 foto libere in `ref/foto/piazza_verdi/web/` (`fonti.md`). Piazza 190,3 × 43,4 m, 8883 m², asse a az 41°. Portali di Buren
      **[F] 3,2 × 2,8 m, sezione 0,40, passo ~3,8 m, 8-10 per filare** (O giallo/blu, E verde/arancio, specchi, fianchi a righe B/N).
      Collocazione proposta **T = (−50000, 130000, 30000) uu** sopra il golfo (da verificare con i vertici del fondale).
- [x] (utente, 2026-11-28) 16 catture Google Maps / Street View in `ref/foto/piazza verdi/` (cartella con lo spazio), deroga [SV].
- [x] (geo-scout, 2026-11-28) **Foto dell'utente U1-U16 analizzate** (scheda §10b: punto di presa, direzione, contenuto, ritagli per
      texture [SV]; U16 = vista 3D aerea, solo riferimento). **Portali di Buren (§5.2-5.6) [F]:** tre tipi (colorato, a specchio, nero a
      righe); **10 per filare** + **4 neri a righe** agli attraversamenti X −40 e +35,5 (ruotati di 90°, verso le vie laterali) = **24**;
      filare E dalla cavea: facce interne S S S S A V A V S S, facce esterne colorate (i 4 centrali bicolori A/V, i 2 di testata specchio
      dentro e colore fuori) [F U1, U11, U15, C5]; filare O speculare (B-G-B-G-B dalla testata, 2 specchi di testata) [F U2, U5, U9, U13; 4
      specchi lato cavea S]. Misure con scala dalla riga di Buren (5 righe × 8,7 cm sul fianco): **3,27 × 2,85 m, sezione 0,435, luce
      2,40 × 2,415, passo ~5,8 m** (misurato 5,3-6,8; il vecchio 3,8 m da C5 è superato): i filari riempiono i settori (E X +41…+93,2,
      O X −44…−96,2). Colonne di testa bianche microforate ~0,47 m × ~5,3 m (E X +37, O X −40); colonne della vasca centrale bianche a
      righe verdi ~7 m, ≥ 2; vasca centrale ~17 × 2,8 m; cavea a 2 gradoni [F]. **Correzioni alla scheda:** tinte A/C (rosso-salmone)
      e F/G (Liberty grigio) anche in §4 e `fonti.md` (C1, C4, C5); **C1 guarda a SW**, la collina grande è oltre Via Chiodo (§3, §10, §13);
      **E senza mansarda né torrette** (le torrette sono di G); D crema-avorio, I beige-sabbia, L con basamento rosso e grande arco, M
      Liberty ocra con mansarda, O salmone; corridoio in pietra grigia a toni variati (non scura), settore E a prati con aranci (~18-20),
      settore O a vasche con cascatelle, fioriere, piattaforme e panchine in alluminio; bus ancora in servizio; nebulizzatori assenti.
      Parodie dei nomi visti in §11; §16 ridotta a 7 domande. **Modifiche alla tranche 1 per blender-artist:** vedi la riga sotto.
- [x] (blender-artist, 2026-11-28, fatto: vedi la riga "tranche 2" qui sotto) **Piazza Verdi, correzioni della tranche 1 dalle foto U1-U16** (scheda §4, §8, §13; prima dell'import in UEFN):
      1. `SM_Verdi_Facciata_E`: togliere **mansarda e torrette** (tetto a padiglione in coppi, cornicione a mensole; U7, U12, U16) — torna
         anche sotto la deroga di 8k tri; pasticceria con **tende rosse** "PASTICCERIA BIGNÈ DI BUREN" invece del pannello bordeaux (U7, U12).
      2. `SM_Verdi_Facciata_G`: aggiungere **mansarda in ardesia ad abbaini e due torrette d'angolo** (C1, U13).
      3. `SM_Verdi_Facciata_D`: tinta **crema-avorio chiaro** (non paglierino), timpani al 1° piano, PT a bugnato, persiane marroni (U12, U13).
      4. `SM_Verdi_Facciata_I`: tinta **beige-sabbia calda** invece di `BugnatoLiscio_Bruno`; ingresso con portale e scalinata di 5-6
         gradini al centro del fronte sulla piazza (U8, U15).
      5. `SM_Verdi_Facciata_L`: basamento **rosso-salmone con un grande arco** a piano terra verso la piazza, piani alti crema-rosati
         (U5, U13; [S] se l'arco non è del risvolto di F); `SM_Verdi_Facciata_M`: Liberty ocra **con mansarda ad abbaini** (U13).
      6. `SM_Verdi_Fondale_Chiodo`: **togliere l'arco in asse**: in fondo la via scende libera e sale la collina grande (C1, U13, U14).
      7. `T_Verdi_LastreScure` (corridoio e asse): **più chiara e a toni variati** (grigio-azzurro e grigio medio con ~15-20 % di lastre
         beige/rosate; base ~(125, 125, 128) invece di (92, 96, 102)); striscia tattile **beige** (U1, U2, U5, U10).
      8. `SM_Verdi_Suolo_Est`: ai lati del corridoio **prati** con fasce pavimentate trasversali invece dei campi di graniglia (U10, U16);
         `SM_Verdi_Suolo_Ovest`: lasciare (o ricavare) le due **vasche** ai lati del corridoio, ribassate ~0,15 m verso il corridoio con
         muro di ~0,5 m verso i marciapiedi (U2, U3, U9) — oppure rimandare alla tranche 2 se le vasche saranno mesh a parte.
      9. `SM_Verdi_Facciata_A/C/F` già corrette nella tranche 1 (A/C rossi, F Liberty con archi a piano terra): **confermate** da U4, U9, U13.
- [ ] (utente) Domande residue della scheda §16 (filare O visto dalla cavea, una misura col metro o i passi fra due portali, colonne della
      vasca, Poste di fronte e fontana di giorno, vasche, arco di testata).
- [x] (blender-artist, 2026-11-28) **Piazza Verdi, tranche 1** (senza portali né colonne di Buren) in `blender/piazza_verdi.blend`, script
      `blender/scripts/verdi_dati.py`, `_tex.py`, `_facciate.py` (riusa il generatore Garibaldi), `_suolo.py`, `_poste.py`, `_fondali.py`,
      `_export.py`. **87 FBX** in `exports/piazza_verdi/` (29 asset × LOD0/1/2; LOD0 con UCX ed Embed Textures, LOD1/2 con rotazione cotta),
      tutti con origine (0,0,0) della terna locale → in UEFN tutti nel punto T (CSV `exports/piazza_verdi/verdi_posizioni.csv`: metri,
      uu relativi a T e assoluti con T = (−50000, 130000, 30000), yaw 0). Triangoli LOD0 / LOD1 / LOD2:
      `SM_Verdi_Poste` 2667 / 2433 / 771 (66,4 × 34,8 × 24,4 m; torre gronda Z 22,88 NC5, orologio, feritoia, 3 finestre ad arco per lato,
      9 nicchie con arcata e finestra, fascia in mattoni, gradinata di 10 alzate fino a Z 1,6, scalinata angolare E fino a Z 3,2 [S], gradoni
      O [S], 2 pennoni 18 m; 22 UCX + rampa convessa). Facciate `SM_Verdi_Facciata_<A…G, I, L…O>` (12, con B corpo basso): A 3255, B 112,
      C 3334, D 7136, **E 10368** (93 m di fronte con risvolti, mansarda e 2 torrette), F 5614, G 5618, I 4580, L 4950, M 6112, N 3224, O 4149
      (LOD1 ~60-70 %, LOD2 ~8-12 %); gronde reali NC5, zoccolo dove il piede è sopra la piazza (F/G +0,23, I +0,91, N +0,28). Suolo per
      settori `SM_Verdi_Suolo_Ovest/Centro/Est/TestataO/TestataE` (304/418/346/140/182 tri; cavea −0,90 con gradone a −0,45 e rampe in asse
      [S], corsie bus, canalette, sedute-cordolo h 0,45, attraversamenti in cubetti X −40 e in lastre X +35,5, zebre OSM, marciapiedi +12 cm
      sulle vie di testata; UCX a box + 2 rampe convesse). Fondali `SM_Verdi_Fondale_*` (11, 1334-3700 tri): Chiodo (arco del portico),
      Veneto (sagoma della collina), TommaseoN/S, XXSettembreN/S, Azeglio, Micca (obelisco), Torretto (Scalinata Fillia [S]), Colli,
      RetroPoste (Grattacielo Bibbiani 41 m e due palazzi di seconda linea, quote NC5). Texture nuove procedurali in
      `blender/textures/piazza_verdi/` (CREDITS). Render `docs/qa/arte_verdi_{generale,arrivo,poste,c1,c4}.png` e confronti foto/render
      `arte_verdi_{poste,c1,c4}_confronto.png`. **Correzione della scheda §4:** rosso-salmone su A/C, Liberty grigio su F/G (vedi log).
      **Per uefn-builder:** materiali nuovi `M_Verdi_*` (14) + riuso dei `M_Garibaldi_*` già in UEFN; verificare il limite di memoria.
- [x] (blender-artist, 2026-11-28) **Piazza Verdi, ritocchi prima dell'import** (copia di sicurezza `blender/piazza_verdi_pre_ritocchi.blend`;
      FBX sovrascritti, stessi nomi). `SM_Verdi_Poste` v2 **4063 / 2763 / 1129 tri** (66,5 × 34,9 × 24,8 m): piloni con lesene fra nicchie
      profonde 0,60, arcate con spallette 0,45 e ghiera, finestre strombate, cornice marcapiano a due ordini e cornicione a tre, davanzale
      continuo nella fascia in mattoni; torre con cornice di cella, archi con ghiera, orologio a 12 tacche romboidali **senza quadrante**
      [F C10], feritoia incorniciata, tetto in coppi; tetti a padiglione con sporto, frontalino, colmi e 3 comignoli; scalinata E a cascata con
      fioriere; **nessuna insegna** (in C10 non c'è; bancomat giallo generico). Texture `T_Verdi_TravertinoConci` (miele, conci di tinte
      diverse, colature nere) e `T_Verdi_Mattoni` (più bruni) rigenerate. Fondali con **terreno reale dal DEM Copernicus** e texture del
      fondale dell'isola (materiali `M_Fondale_Colline_N/NE/SO/O` già in UEFN): `SM_Verdi_Fondale_Veneto` 4362 / 2910 / 1160 (via
      prolungata fino a X 390 con case semplici e chiusura bassa; cresta reale a 4,2-4,7 km, 2,5-4,5°) e `SM_Verdi_Fondale_Chiodo`
      3579 / 1679 / 983 (Monte Parodi/Biassa a 3-4 km, 8-10°). `SM_Verdi_Fondale_RetroPoste` 2178 / 1554 / **42** (LOD2 = soli volumi).
      **Nota:** la "collina grande" di C1 e C4 è verso SW (Via Chiodo), non verso Via Veneto: C1 guarda a SW (EXIF az 225 corretto),
      la scheda §10 la dava verso NE. Render `docs/qa/arte_verdi_poste.png`, `_poste_confronto.png`, `_generale.png` rifatti.
- [x] (uefn-builder, 2026-11-28, ripreso e chiuso: vedi la riga "Import e posa ... tranche 1 corretta + tranche 2" sotto) **Import e posa di Piazza Verdi tranche 1 in UEFN**. Il 2026-11-28 è stato **sospeso prima dell'import** per la memoria.
      Stato dell'editor: 659 attori, 0 pacchetti sporchi, nessun asset Verdi presente. Memoria privata dell'editor **18,3 GB** (picco 19,8),
      impegno di sistema libero **2,0 GB su 39,6**, RAM fisica libera 2,0 GB (Blender aperto con 3,2 GB): è lo stesso quadro del crash per
      file di paging esaurito del 26/11. Fatto solo il controllo di T = (−50000, 130000, 30000): nessun triangolo di `SM_Fondale_Tenda` né di
      `_Colline_S/_SE/_SO` sopra il quadrato di ±400 m (il vertice più vicino è a 651 m, su `Colline_S`) e nessun altro attore entro 400 m,
      quindi **T è valido**. Da riprendere dopo il riavvio di UEFN (ed eventualmente la chiusura di Blender).
- [x] (uefn-builder, 2026-11-28) **Import e posa di Piazza Verdi in UEFN (tranche 1 corretta + tranche 2 Buren)** in T = (−50000, 130000,
      30000). Dettagli in `docs/uefn_arte.md` §59. 35 asset × 3 LOD (**102 074 / 58 855 / 14 165 tri**, uguali ai numeri qui sopra) in
      `LaSpezia/Arte/PiazzaVerdi/*`, UCX = convessi, 0 sezioni su slot sbagliati; 48 texture (44 + 4 costanti 8 px per le tinte piene),
      **27 MI nuove** `MI_Verdi_*` (portali: Specchio, Profilo, Arancio, Verde, Giallo, Blu, NeroOpaco, Bianco, VetroVerde, Righe,
      Microforata), riusate `MI_Garibaldi_*` (acqua delle vasche = `MI_Garibaldi_Acqua`), `MI_Fondale_Colline_*`, `MI_Morin_Prato`,
      `MI_Albero_Platano_Corteccia`. Attori **659 → 719**: 29 in T, 24 portali singoli con materiali per istanza dal CSV, 4 colonne, vasca,
      2 HISM aranci (10 + 10), Outliner `Arte/PiazzaVerdi/*`, `LDMaxDrawDistance` 40000. **Nanite escluso sui componenti**
      (`disallow_nanite`): con Nanite la distanza di taglio era ignorata e la piazza si vedeva in cielo dallo spawn; ora dallo spawn solo cielo.
      **`Verdi_Fondale_Veneto` e `_Chiodo` nascosti in gioco** (terreno DEM fino a 5,9 km: sfera d'ingombro di 3,5 km, non nascondibili con la
      distanza). Verifiche: cavea −0,90, gradone −0,45, vasche O collisione −0,30, portali con luce libera e collisione su montanti/architrave.
      Validazione 111/111 asset + 60/60 attori, 0 pacchetti sporchi. Catture `docs/qa/uefn_verdi_{generale,buren,poste}.png`. Memoria di
      sistema libera 7,22 GB → 5,31 GB (minimo 4,87). Temporanei: 70 `_Temp/TMPV_*` senza referencer (eliminabili con conferma).
      Nessun device/teletrasporto creato (sblocco non deciso). **Aperti:** (blender-artist) fondali Veneto/Chiodo da separare in mesh compatte;
      fessure suolo/facciata D 0,21-0,80 m, I 0,65, F 0,40, E 0,30; 10 sbocchi delle vie senza pavimento né fondo (barriere come Garibaldi
      quando si decide lo sblocco, o UCX nei fondali); specchi "cromati" nelle catture (da verificare in gioco con Lumen); Memory Calculation
      da leggere dopo un avvio dell'utente.
- [x] (blender-artist, 2026-11-28) **Piazza Verdi, correzioni della tranche 1 + tranche 2 (opera di Buren, vasche, prati, aranci)**.
      Copia di sicurezza `blender/piazza_verdi_pre_tranche2.blend`; FBX sovrascritti con gli stessi nomi + 18 nuovi (6 asset × LOD0/1/2) in
      `exports/piazza_verdi/`, preset CLAUDE.md §4 (morin_export, LOD0 con UCX ed Embed Textures). Script nuovi `verdi_buren.py`,
      `verdi_verde.py`; aggiornati `verdi_dati/_tex/_facciate/_suolo/_fondali/_export.py` e `garibaldi_facciate.py` (chiave opzionale
      `pt_big`, Garibaldi invariato). Triangoli LOD0 / LOD1 / LOD2 e misure:
      **Correzioni:** `Facciata_E` 10354 / 6986 / 764 (56,0 × 29,0 × 26,3 m): senza mansarda né torrette, pasticceria con 3 tende rosse
      "PASTICCERIA" / "PASTICCERIA BIGNÈ DI BUREN"; **resta sopra gli 8k** (le tende con testo valgono ~1,1k, gli archi del PT ~1,3k: deroga
      confermata nel log). `Facciata_G` 5804 / 3876 / 542 (26,4 × 14,6 × 39,3 m): mansarda in ardesia ad abbaini + 2 torrette a padiglione.
      `Facciata_D` 7205 / 4903 / 556: crema-avorio (`M_Garibaldi_Intonaco_Avorio`), timpani al 1° piano, PT a bugnato crema, persiane marroni.
      `Facciata_I` 4724 / 3260 / 312 (53,7 × 21,4 × 25,8 m): bugnato beige-sabbia (`M_Verdi_BugnatoLiscio_Sabbia`), portone 2,8 × 4,7 m al
      centro del fronte con paraste bugnate e trabeazione, **scalinata di 6 gradini** 9 × 2,0 m fino al piede NC5 (+0,91), UCX a cuneo.
      `Facciata_L` 5067 / 3281 / 415: piani alti crema-rosati (`M_Verdi_Intonaco_CremaRosa`), basamento rosso-salmone ad archi con il
      **grande arco 4,2 × 5,4 m** sul fronte verso la piazza vicino a Via Chiodo (lasciato su L come in scheda §4: in U13 è sulla casa di
      testata a destra dell'asse; [S] se fosse il risvolto di F), niente mansarda. `Facciata_M` 6232 / 4040 / 520: giallo, mansarda ad
      abbaini. `Facciata_A` 3407 (+ "ELEGANZA IN PIAZZA") e `_F` 5843 (+ "LA FARFALLA DI PIAZZA VERDI") riesportate per le insegne.
      `Fondale_Chiodo` 3540 / 1652 / 956: **niente arco in asse**, case di testata ribassate di 6 m (la via "scende") e collina DEM libera.
      `T_Verdi_LastreScure` rigenerata (base (125,125,128), grigio-azzurro / grigio medio + ~18 % beige e rosate), striscia tattile beige
      rigata `M_Verdi_Tattile` (nuova). `Suolo_Ovest` 1092 / 736 / 504: **due vasche** ai lati del corridoio (acqua −0,15 `M_Garibaldi_Acqua`,
      fondo −0,45, fascia di sfioro a raso verso il corridoio, muro-seduta in travertino h 0,50 verso le corsie con 10 cascatelle a lama,
      3 piattaforme trasversali in lastre larghe 3 m, 12 fioriere tonde Ø 1,8 con prato, UCX 37). `Suolo_Est` 334 / 204 / 156: **prati**
      (`M_Morin_Prato`) ai lati del corridoio con 5 fasce trasversali in lastre (2,4 m, fra i portali 1-2, 3-4, ...), cordoli h 0,12 verso le
      corsie, niente sedute-cordolo. `Suolo_Centro` 418 / 244 / 224 (solo striscia tattile).
      **Buren [BUREN]:** `SM_Verdi_Buren_Portale` **56 / 32 / 24** (0,435 × 3,27 × 2,85 m, luce 2,40 × 2,415, a terra; slot 0 `M_Verdi_Buren_FacciaA`
      = faccia −X locale, 1 `_FacciaB` = +X, 2 `_Righe` = fianchi/sommità/intradosso a 5 righe B/N da 8,7 cm, 3 `_Profilo` = smusso metallico
      di 2 cm sul bordo delle facce, solo LOD0; UCX 3 box). Varianti = materiali sugli slot 0/1: `M_Verdi_Buren_Specchio` (metallic 1,
      roughness 0,03), `_Arancio` (225,70,35), `_Verde` (40,165,50), `_Giallo` (245,205,30), `_Blu` (30,140,215) (roughness 0,22),
      `_NeroOpaco` (14,14,15; roughness 0,75, specular 0,1). `SM_Verdi_Buren_Colonna` 74 / 42 / 10 (0,47 × 0,47 × 5,3 m; bande microforate
      incassate 15 mm, `M_Verdi_Buren_Bianco` + `_Microforata`). `SM_Verdi_Buren_ColonnaVasca` 74 / 42 / 10 (0,65 × 0,65 × 7,0 m; travertino +
      2 righe `M_Verdi_Buren_VetroVerde` per faccia). `SM_Verdi_Vasca_Centrale` 28 / 28 / 18 (17,0 × 2,8 × 0,12 m, acqua piatta a +0,06, UCX
      4 box). **Aranci** `SM_Verdi_AranciaA/B` 1974 / 958 / 286 (≈ 4,2 × 3,8 × 4,0 e 3,9 × 3,8 × 3,8 m; card masked, `M_Verdi_Arancio_Chioma`
      + `M_Albero_Platano_Corteccia`; UCX tronco). **Posa:** `exports/piazza_verdi/verdi_buren_posizioni.csv` (49 righe: 24 portali con
      materiale per slot, 2 + 2 colonne, vasca, 20 aranci; metri, uu relativi a T e assoluti con T = (−50000, 130000, 30000), yaw UE =
      −yaw locale; i 4 neri yaw locale 90 → UE −90). Filare E: X +41,0…+93,2, faccia A = interna (verso la cavea); filare O: X −44,0…−96,2,
      faccia **B** = interna. Sequenze come scheda §5.3. `verdi_posizioni.csv` riscritto senza questi prop (restano gli asset nel punto T).
      **Render:** `docs/qa/arte_verdi_buren_confronto.png` (U1 | render), `arte_verdi_u13_confronto.png` (D, A/C, M con mansarda, G con
      torrette, L con l'arco, vasca e colonna), `arte_verdi_u15_confronto.png` (Liceo e facce esterne del filare E), `arte_verdi_u12_confronto.png`
      (portale nero, pasticceria, D), `arte_verdi_generale.png` aggiornato.
      **Per uefn-builder:** materiali nuovi `M_Verdi_Buren_*` a tinta piena (parametri nelle custom property `verdi_srgb/roughness/metallic`
      del .blend, ripetuti qui sopra), `M_Verdi_Tattile`, `M_Verdi_Arancio_Chioma` (masked, two-sided), `M_Verdi_BugnatoLiscio_Sabbia`,
      `M_Verdi_Intonaco_CremaRosa`; riusi `M_Morin_Prato`, `M_Garibaldi_Acqua`, `M_Albero_Platano_Corteccia`. Gli slot 0/1 del portale si
      sovrascrivono per istanza (override dei materiali dell'attore) secondo il CSV.
- [ ] (blender-artist) Piazza Verdi, resto della tranche 2: magnolie (aiuole ai lati della cavea), alberelli caducifogli nelle fioriere O
      (posizioni = centri delle fioriere, `verdi_suolo.fioriere_pos()`), panchine (alluminio sulle piattaforme O, verdi e panche nei prati E:
      riuso kit Morin/Garibaldi), lampioni bianchi 8-9 m, griglie di sfioro in ghisa, faretti incassati dei portali, fili del filobus,
      pensiline, cono gelato, fioriere corten, fontana futurista (ancora senza foto di giorno), seconda scalinata del Liceo verso Via XX
      Settembre, terza colonna della vasca (se esiste, §16).
- [ ] (opzionale) Correggere le altezze di Garibaldi D, E, F con NC5 (scheda candidate §1).

---

## Progressione: ancore d'oro, reputazione, noleggio, quest, boss
Decisioni e piano in `docs/design_progressione.md`. Una tappa alla volta, ognuna provata dall'utente.

- [~] **Tappa 1 — Pila (valuta) e reputazione** (verse-dev, 2026-11-27)
  - [x] Verse `Content/Progressione/`: `progression_data.verse` (record persistente `weak_map(player, progression_data)`, costanti),
        `progression_hud.verse` (pannello a schermo), `progression_manager.verse` (device e API). Build 0 errori.
  - [x] Device `Progressione_Manager` in `Gioco/Progressione` (2500, −11000, 15), collegato a `Nemici_Guardie_Passeggiata_A/B` e
        `Nemici_Guardie_Mirabello`. Mappa e 4 attori validi, salvato.
  - [x] (utente) Prima prova: il totale restava fermo a 10/25.
  - [x] (verse-dev) Correzione 1: il costruttore di copia `MakeProgressionData` riscriveva il record con i valori vecchi; ora
        `BuildProgressionData` imposta tutti i campi, `WriteAndVerify` rilegge e controlla la weak_map, e ogni eliminazione scrive un
        log `[Progressione]` (dettagli in `docs/design_progressione.md`, "Correzione 1"). Build 0 errori, salvato.
  - [x] (verse-dev) Avvisi animati (richiesta dell'utente): "+10 PILA / +25 rep" grande al centro con comparsa, sosta e salita
        in dissolvenza, cumulativo per uccisioni ravvicinate; barra oro verso il livello successivo nel pannello, animata, che al salto si
        riempie, si svuota e riparte; "NUOVO LIVELLO: X!" animato. Tolta la riga piccola di guadagno. Build 0 errori, salvato.
  - [x] (verse-dev) Valuta rinominata **"Pila"** (in spezzino, i soldi) in tutti i testi a schermo: pannello "Pila: N", avviso "+10 PILA",
        spesa "-N PILA". Campo persistente `Anchors` e nomi delle funzioni invariati. Build 0 errori, salvato.
  - [x] (utente) Seconda prova: tutto a 0, registro "ERRORE rilettura: nessun record dopo la scrittura".
  - [x] (verse-dev) Correzione 2: `if (not SetProgressionData[...])` annullava la scrittura (`not` annulla sempre gli effetti del suo
        operando). Ora la scrittura è in un `if` diretto. Era la causa vera anche del primo sintomo (fermo a 10/25). Build 0 errori, salvato.
  - [x] (verse-dev) Titolo "GUARDIA ELIMINATA!" (bianco) sopra "+10 PILA / +25 rep" nell'avviso centrale, con "x2", "x3" per uccisioni
        ravvicinate; titolo come parametro per quest e boss (`AddRewardWithTitle`). Build 0 errori, salvato.
  - [ ] (utente) Riprova: pannello in alto a sinistra, "Pila: N" e +10 PILA/+25 rep per guardia, "Nuovo livello" a 500, dati conservati al rientro e
        con un secondo giocatore in corso (elenco in `docs/design_progressione.md`, "Da provare").
  - [ ] (utente) Verificare il salvataggio tra partite sulla versione privata.
- [~] **Tappa 2 — noleggio veicoli** (verse-dev, 2026-11-27)
  - [x] `vehicle_rental.verse` + `Noleggio_Manager` e 3 pulsanti con cartelloni in `Gioco/Noleggio`; 8 spawner collegati, rigenerazione automatica NO.
        Prezzi surf 20, moto 40, motoscafo 80 PILA; pagamento → mezzo e guida; fine noleggio a mezzo distrutto, 45 s senza noleggiatore o uscita;
        un noleggio per tipo per giocatore. Build 0 errori, 15 attori validi, salvato. Dettagli in `docs/design_progressione.md` "Tappa 2".
  - [x] (utente) Prova del noleggio: mezzi prendibili senza pagare; punti d'interazione incomprensibili e "incastrati nel terreno".
  - [x] (verse-dev, 2026-11-28) **Revisione:** gli unici veicoli guidabili sono gli 8 spawner di `Gioco/Veicoli` (tutti del noleggio; auto e
        traffico di Viale Italia sono mesh statiche). Spawner con fase **NESSUNA** (prima SEMPRE: il mezzo compariva da solo a inizio partita);
        Verse: chi sale su un mezzo non suo viene fatto scendere (`fort_vehicle.RemoveAgent`), passeggeri solo col noleggiatore a bordo e mai
        alla guida, PILA restituita se il mezzo non compare. Punti noleggio: pannello `SM_Viale_PannelloParco` + cartellone blu pieno
        "NOLEGGIO MOTOSCAFI - 80 PILA" / "SURF - 20" / "MOTO - 40" + pulsante invisibile ai piedi; surf spostato a X 47 m (scaletta a X 44 m).
        Build 0 errori, salvato, attori 628 → 631. Dettagli `docs/design_progressione.md` "Tappa 2 - revisione".
  - [ ] (utente) Prova della revisione (elenco "Da provare" della revisione): nessun mezzo all'avvio, cartelli leggibili su una riga,
        noleggio che parte (se esce "NOLEGGIO NON RIUSCITO" rimettere la fase SEMPRE sugli 8 spawner), secondo giocatore fatto scendere.
- [x] (verse-dev, 2026-11-27) Livello finale "Spezzino Vero"; popup di benvenuto riscritto (339/350 caratteri, 20 s); NPC informatori Gino e
      Nonna Pina in `NPC/Informatori` (Personaggio + Popup + Cartellone). Dettagli in `docs/design_progressione.md`.
  - [ ] (utente) Provare popup, nomi sopra la testa e dialoghi dei due NPC.
- [ ] **Tappa 3 — quest degli NPC** (usa `CompleteQuest`; Garibaldi non si sblocca più con una quest)
- [~] **Tappa 4 — boss del faro** (verse-dev, 2026-11-27); dettagli in `docs/design_progressione.md` "Tappa 4"
  - [x] `boss_faro.verse` (device `boss_faro_device`, costanti in cima: 500 PILA, 500 rep, ricomparsa 300 s, salute 4000 + scudo 1000);
        campo persistente nuovo `BossDefeats:int = 0` (solo aggiunto), `BuildProgressionData` e chiamate aggiornate, `UnlockGaribaldi` → `logic`,
        `RecordBossDefeat`, campo `GuardSpawnerBossEscort` nel `Progressione_Manager`. Build 0 errori, 0 avvisi.
  - [x] `Boss_Faro_Generatore` (67227, 31573, 0) e `Boss_Faro_Scorta` (66692, 31008, 0) sul ramo 2 del Molo Italia, 13 e 21 m prima del faro:
        boss Mida Ombra, pattuglia NO, precisione molto elevata, barra della salute; scorta 3 Ombre, raggio 2 m, pattuglia 2,5 m. Trace: cerchi di
        7 m e 7,5 m tutti sulla terraferma (613/613, 709/709), molo largo 15,5 m.
  - [x] Premio a tutti i danneggiatori della vita del boss (una volta), + fucile d'assalto epico (`Boss_Faro_Premio`, TIENI TUTTO), sblocco di Garibaldi.
  - [x] Varco di Garibaldi per giocatore: `Garibaldi_Teletrasporto_Andata_0/_1` fasi NESSUNA (non cancellati), `Garibaldi_Varco_Volume` sulle
        fenditure → teletrasporto verso l'arrivo solo se sbloccata, altrimenti "STRADA CHIUSA" (ogni 5 s al massimo). Ritorno invariato.
  - [x] Salvato; crash di UEFN subito dopo il salvataggio (memoria video/sistema esaurita): verificato dopo la riapertura, nulla perso. Mappa valida. Attori 612 → 617.
  - [x] (utente) Prova della tappa 4: funziona (riferito dall'orchestratore, 2026-11-27).
- [~] **Tappa 5 — guardiano del faro e boss di Piazza Garibaldi** (verse-dev, 2026-11-27); dettagli in `docs/design_progressione.md` "Tappa 5"
  - [x] `faro_keeper.verse` (device `faro_keeper_device`): **Baciccia il guardiano** (`NPC_Faro_Baciccia`, costume Lupo di mare) compare accanto al
        faro (68300, 32400, 0) quando il Capo delle Ombre è sconfitto e si nasconde quando ritorna; parlandogli: popup con l'indicazione per Piazza
        Garibaldi (chi l'ha sbloccata) o l'invito a sconfiggere prima il Capo (gli altri). 5,4 m dal faro, 13,5 m dal boss, 21 m dalla scorta; cerchio di 2 m sul suolo.
  - [x] `boss_encounter.verse` (device riusabile `boss_encounter_device`, tutto @editable): **IL SIGNORE DELLE OMBRE** in Piazza Garibaldi,
        salute 10000 + scudo 1000, scorta 5 Ombre da 300 + 150, precisione molto elevata per tutti, premio 1000 PILA + 1000 rep + fucile d'assalto
        **leggendario** (`WID_Assault_Auto_Athena_SR_Ore_T03`), ricomparsa 300 s. `boss_faro.verse` non toccato.
  - [x] `Boss_Garibaldi_Generatore` (28100, −151800, 30000) e `_Scorta` (27500, −151600, 30000) davanti ai portici del palazzo G: cerchi di 8 m e 7 m
        tutti sulla pavimentazione libera (797/797, 613/613), 49,6 m dall'arrivo del teletrasporto e 84 m dal ritorno. Campo nuovo
        `GuardSpawnerGaribaldiEscort` nel `Progressione_Manager`. Nessun campo persistente nuovo.
  - [x] Build 0 errori, 0 avvisi; salvato (0 pacchetti sporchi). Attori 617 → 626, nessuno cancellato.
  - [ ] (utente) Prova (elenco "Da provare" della tappa 5).
- [x] (uefn-builder, 2026-11-28) **"Scrivanie" vicino al parcheggio = i 5 device Verse** (`Progressione_Manager`, `Noleggio_Manager`,
      `Boss_Faro_Manager`, `NPC_Faro_Baciccia_Manager`, `Boss_Garibaldi_Manager`, UE X 2500-3100, Y −11000/−11300) con "Visibile in gioco" ABILITATO:
      portato a **DISABILITATO** su tutti e 5 (riletto), nient'altro cambiato. Dettagli `docs/uefn_arte.md` §58.A.
- [x] (uefn-builder, 2026-11-28) **Distributori automatici** in `Gioco/Distributori`, lato nord del ristorante d'angolo (A1A2), spalle al muro:
      `Distributore_Armi` (−500, −10780, 1) pistola/pompa/assalto non comuni a 20 legno/30 pietra/40 metallo; `Distributore_Munizioni` (−300, −10780, 1)
      leggere 60/cartucce 15/medie 60 a 10 legno/pietra/metallo. Suolo e ingombri verificati, passaggio libero 3 m, 7/7 VALID, salvato. §58.B.
  - [ ] (utente) Prova (§58.C): scrivanie sparite, logica Verse invariata, acquisti, quantità di munizioni.
  - [ ] **Economia da decidere (utente):** il device costa minimo 1 legno/pietra/metallo/oro e nella mappa non c'è nulla da raccogliere col piccone
        (materiali forse solo dai forzieri). Proposte: (a) **negozio a PILA** in Verse (verse-dev): pulsante "Compra - N PILA" accanto a ogni
        distributore → `SpendAnchors` → `vending_machine_device.SpawnItem()` (eroga l'oggetto mostrato; costi del device restano come riserva);
        (b) impostazione dell'isola `bInfiniteBuildingResources` SÌ (costruzione già NESSUNO): distributori di fatto gratuiti;
        (c) `GoldSiphonValue` > 0 e prezzi in oro: si paga con le eliminazioni. → **Scelta (a) in variante**, vedi riga seguente.
- [x] (verse-dev, 2026-11-28) **Negozio a PILA** (`pila_shop.verse`, device `pila_shop_device` = `Negozio_Manager`): 6 articoli = pulsante invisibile +
      concessore + cartello sul muro nord del ristorante d'angolo, ai lati della porta di servizio (armi a sinistra X −700, munizioni a destra X −355).
      Prezzi approvati: pistola 50, pompa 100, assalto 150, leggere 15 (×60), cartucce 15 (×15), medie 20 (×60). Distributori nativi **disabilitati e
      spostati a Z −1000** (non cancellati, reversibile). Build 0 errori, 21/21 VALID, salvato. Attori 631 → 650. Dettagli in `docs/design_progressione.md`
      "Negozio a PILA (2026-11-28)".
  - [ ] (utente) Prova (elenco "Da provare" del negozio): leggibilità dei cartelli, scelta dell'articolo guardandolo, pagamento, quantità.
- [x] (verse-dev, 2026-11-28) **Segnalini degli informatori**: Indicatore mappa con icona CHAT turchese sopra Gino, Nonna Pina e Baciccia (quello di
      Baciccia si accende/spegne col personaggio da `faro_keeper.verse`); i 3 cartelloni del nome in fase NESSUNA (non cancellati). L'indicatore mappa
      compare solo su minimappa/mappa, non nel mondo. Attori 650 → 653. Dettagli in `docs/design_progressione.md` "Segnalini degli informatori".
  - [ ] (utente) Prova: icone sulla minimappa; quella di Baciccia solo dopo la sconfitta del Capo delle Ombre; nomi sopra la testa spariti.
- [x] (uefn-builder, 2026-11-28) **Negozio a PILA spostato allo spawn**: due cartelloni affiancati ("NEGOZIO - ARMI" / "NEGOZIO - MUNIZIONI",
      `SM_Viale_PannelloParco` scala Z 1,5, sfondo blu notte, 3 righe ciascuno a 55 cm) a destra delle pedane guardando il mare, sul bordo del piazzale
      verso la strada del molo, centro (1070, −9175), yaw 65, fronte verso le pedane; pulsanti spostati davanti alle righe (raggio 0,26 m). Muro nord vuoto,
      distributori invariati (Z −1000, disabilitati). 13 collegamenti di `Negozio_Manager` riletti. 25/25 VALID, salvato, attori 653 → 659.
      Dettagli in `docs/design_progressione.md` "Negozio a PILA - spostato allo spawn (2026-11-28)".
  - [ ] (utente) Prova: negozio visibile appena si compare, righe leggibili su una riga, pulsante giusto guardando ogni riga, acquisto.
  - [x] (uefn-builder, 2026-11-28) Su richiesta dell'utente spostato **dietro lo spawn, parallelo al primo albero**: fila lungo X centrata in (1650, −10550),
        yaw 180, faccia verso le pedane, fra il lampione e il bordo del parcheggio, all'altezza della prima palma del filare lato città. ≥ 3 m davanti,
        13 collegamenti riletti, 27/27 VALID, salvato. Cattura `docs/qa/uefn_negozio_dietro_spawn.png`.
- [x] (uefn-builder, 2026-11-28) **Nomi degli informatori riaccesi e riorientati**: `NPC_Info_NonnaPina_Nome` yaw −85 (verso le pedane),
      `NPC_Info_Gino_Nome` yaw −90 (verso spawn e camminamento lato ponte), `NPC_Faro_Baciccia_Nome` yaw −44 (verso la radice del ramo 2); fase SEMPRE,
      abbassati (scritta a ~2,4 m dal suolo invece di ~3,6 m); `NPC_Faro_Baciccia_Manager.ShowNameBoard` = true (nome con il personaggio). Segnalini invariati.
  - [ ] (utente) Prova: nomi leggibili dritti arrivando dallo spawn / dal molo; quello di Baciccia solo quando c'è lui.

- [x] (verse-dev, 2026-11-28) **Passanti che camminano e non bersagliati**: nuovo `passante_behavior.verse` (`npc_behavior`: passeggia fra punti a caso
      entro 12 m in Piazza Garibaldi / 6 m su fascia palme e Mirabello, soste 2,5-7 s, a volte 15 s; `SetVulnerability(false)`), assegnato come
      override del comportamento ai 10 `NPC_Passante_*`; squadra delle 10 `NPCDef_Passante_*` **Neutra → Animali selvatici e creature** (la stessa delle
      Ombre: alleati, non si sparano). Navmesh: suoli con `CanEverAffectNavigation` SÌ (trace). Dettagli in `docs/design_progressione.md` "Passanti".
  - [ ] (utente) Prova: i passanti camminano e si fermano; le Ombre non li attaccano; i giocatori non li eliminano.
- [x] (verse-dev, 2026-11-28) **Avvisi leggibili**: `progression_hud.verse` con coda (niente sovrapposizioni), sosta 2 s + 0,06 s/carattere (4-10 s),
      entrata 0,35 s / uscita 0,6 s, fondo scuro semitrasparente, righe lunghe a capo; popup Benvenuto e Baciccia sbloccato 20 → 25 s.
  - [ ] (utente) Prova: ogni avviso si legge con calma, uno alla volta.
- [x] (verse-dev, 2026-11-28) **Piazza Verdi sbloccabile + Nando del Prione**: campo persistente `VerdiUnlocked` (aggiunto in fondo, predefinito false);
      `Boss_Garibaldi_Manager.UnlocksVerdi` = true; informatore `NPC_Garibaldi_Nando` (+ nome, 2 popup, segnalino, `zone_informant_device`) in Piazza
      Garibaldi dopo il Signore delle Ombre; varco `zone_gate_device` (`Verdi_Varco_Manager`): strisce dorate + "VAI VERSO / PIAZZA VERDI" sul piazzale
      di fine passeggiata (X 563 m) verso Viale Italia, arrivo in Verdi davanti alle Poste, ritorno dalle strisce di Via Chiodo; 11 barriere + soffitto
      + 5 pavimenti invisibili in Verdi (prova di riempimento: 0 fughe dopo le correzioni, salvo l'ultima lastra non ricontrollata). Attori +~40.
  - [ ] (utente) Prova completa: vedi `docs/design_progressione.md` "Piazza Verdi sbloccabile" → Da provare.
  - [x] (verse-dev, 2026-11-28) Cattura dall'alto del varco d'andata `docs/qa/uefn_verdi_varco_alto.png` (piazzale di fine passeggiata, scritta
        "VAI VERSO / PIAZZA VERDI", Viale Italia, Largo Fiorillo, Giardini). Le strisce magiche nella cattura fuori schermo risultano **bianco-crema**, non oro.
- [x] (verse-dev, 2026-11-28) **Tappa 6 - "LA REGINA DEGLI SPECCHI" a Piazza Verdi** (`docs/design_progressione.md` "Tappa 6"): `boss_encounter_device`
      riusato (nuove opzioni `EscortSpawner2`/`UseEscortSpawner2`, `AnnounceZone`; Garibaldi invariato), boss CROMO nella cavea (−22; 0) con 10000 + 3000,
      due scorte da 3 Ombre (350 + 200) fra i portali O03-O04 ed E04-E05, vista 25 m; premio **1500 PILA + 1500 rep** + fucile d'assalto pesante
      leggendario (`WID_Assault_Heavy_Athena_SR_Ore_T03`). `zone_informant_device` con modalità nuova `VisibleWhileBossAlive`: **Gegia la fioraia** avvisa
      mentre la Regina c'è, **Carlin dele Poste** ringrazia dopo la sconfitta ("la prossima zona arriverà presto"). 8 fioriere in pietra (prop Sungold)
      come ripari. Attori 781 → **804**. Build 0 errori; 26/26 VALID; salvato. Cattura `docs/qa/uefn_verdi_boss_arena.png`.
  - [ ] (utente) Prova: vedi `docs/design_progressione.md` "Tappa 6" → Da provare.
  - [ ] (uefn-builder) I ripari del faro e le fioriere di Verdi hanno `is_invulnerable` = **False** dopo il salvataggio (il valore impostato via Python
        non resta); sulle fioriere è rimasto `can_be_damaged` = False. Verificare in gioco se si distruggono; se sì, impostare l'invulnerabilità dal
        pannello Dettagli.
- [x] (verse-dev, 2026-11-28) **Negozio: cartelloni nascosti, nuovo "Er Baracchin de Gianni"**: causa del bug = i device Cartellone spostati via Python
      tengono i sotto-componenti alla posizione vecchia (in gioco restavano a (1070, −9175)), le tavole `SM_Viale_PannelloParco` invece si spostano: in gioco
      tavole "PARCO SALVADOR ALLENDE" scoperte da una parte e cartelli blu dall'altra. Tutti i `Negozio_Pannello/Sfondo/Titolo/Cartello/Pulsante_*`
      nascosti in gioco e spenti (non cancellati). Nuovo `gianni_shop.verse` (`Negozio_Gianni_Manager`) + `NPC_Gianni_Bottegaio` provvisorio a (1650, −10350):
      "Parla con Gianni" apre il menu con 6 articoli, saldo, COMPRA / "Ti mancano N", CHIUDI.
  - [x] (uefn-builder, 2026-11-28) `NPC_Gianni_Bottegaio` spostato a (2505, −7605, −30) yaw −90 dietro il banco, componenti riallineati e verificati;
        interazione raggiungibile dal punto (2505, −7810, −30). Nuovi `NPC_Gianni_Nome` ("Gianni", yaw −10) e `NPC_Gianni_Segnalino` (icona SHOPPING oro).
        Dettagli `docs/uefn_arte.md` §60.B.
  - [ ] (utente) Prova del menu: apertura, acquisto, PILA insufficiente, chiusura (CHIUDI, allontanandosi, 60 s).
- [x] (blender-artist, 2026-11-28) **Baracchino del pescatore su pontone v1** ("ER BARACCHIN DE GIANNI", scheda `ref/baracchino.md` §7):
      `blender/arte_baracchino.blend`, `blender/scripts/morin_baracchino.py`, 8 asset × 3 LOD in `exports/baracchino/` (24 FBX, UCX nei LOD0),
      posa `exports/baracchino/baracchino_posizioni.csv` (10 attori + 2 righe di riferimento per Personaggio e interazione).
      Tri LOD0/1/2 · misure (m): `SM_Morin_Pontone` 1082/540/360 · 6,5 × 6,2 × 4,1 (con pali, puntoni e cima) · 3 UCX;
      `SM_Morin_Baracchino` 380/190/56 · 3,1 × 3,3 × 3,5 · 9 UCX; `SM_Morin_Passerella` 262/131/50 · 1,4 × 2,3 × 1,36 · 3 UCX
      (kit **1.724 tri** LOD0, budget 10k); prop `SM_Morin_CassettaPesce_Munizioni` 120/68/18, `SM_Morin_CassaArmi` 112/56/46,
      `SM_Morin_ReteSugheri` 860/358/92, `SM_Morin_Lanterna` 312/202/162, `SM_Morin_Salvagente` 576/384/64 (1 UCX ciascuno).
      Texture procedurali 2048: `T_Morin_Baracchino` (atlante) e `T_Morin_Baracchino_Tavole`; legno del piano = `M_Morin_Imbarco_Legno` (già in UEFN).
      Pontone X 21-27, Y 75-79, piano Z −0,30 (UE −30), passerella X 22,5-23,9 dal ciglio; linea di vista spawn → antenne libera (32 raggi, ≥ 13,6°).
      Render `docs/qa/arte_baracchino.png`, `docs/qa/arte_baracchino_spawn.png`.
  - [x] (uefn-builder, 2026-11-28) Import e posa (`docs/uefn_arte.md` §60.B): 8 mesh × 3 LOD in `Arte/Baracchino`, `MI_Morin_Baracchino`/`_Tavole` +
        6 texture 2048, `MI_Morin_Imbarco_Legno` riusata; 10 attori in `Arte/Baracchino`. Piano −30, new jersey a 20 cm dalla passerella (non spostati),
        corsia e linea di vista spawn → antenne libere, 33/33 attori e 17/17 asset VALID. Deroga: passerella a Z −2 (vedi sotto).
        Catture `docs/qa/uefn_baracchino.png`, `uefn_baracchino_spawn.png`.
  - [x] (blender-artist, 2026-11-28 sera) UCX della rampa fino al piano −30: **`SM_Morin_Passerella_v2`** (stessa mesh 262/131/50 tri, 3 UCX; rampa
        che arriva a Z −0,30 0,25 m oltre l'appoggio). FBX nuovi `exports/baracchino/SM_Morin_Passerella_v2(_LOD1/_LOD2).fbx`, riga nel CSV del noleggio.
    - [ ] (uefn-builder) Importare `_v2` e sostituire la mesh di `Baracchino_Passerella`, posata a **Z 0** (togliere la deroga a Z −2).
  - [x] (blender-artist, 2026-11-28 sera) Gradini di collisione sulla scaletta: **`SM_Morin_Pontone_v2`** (stessa mesh 1082/540/360 tri, 5 UCX: i 3
        di prima + 2 gradini davanti alla scaletta ovest, piani a −0,65 e −1,00 assoluti con la posa a −0,30, alzate 0,35 m).
    - [ ] (uefn-builder) Importare `_v2` e sostituire la mesh di `Baracchino_Pontone` (stessa posa (2400, −7700, −30)).
- [x] (blender-artist, 2026-11-28 sera) **Baracchino del noleggio di Gino** ("ER NOLEGGIO DE GINO", scheda `ref/baracchino.md` §8-§9):
      `blender/arte_baracchino.blend` (copia `arte_baracchino_pre_noleggio.blend`), script `blender/scripts/morin_baracchino_noleggio.py`,
      6 asset × 3 LOD in `exports/baracchino/` (18 FBX, UCX nei LOD0), posa `exports/baracchino/baracchino_noleggio_posizioni.csv` (8 attori +
      2 righe `_v2` + Personaggio e interazione). **Posizione: fascia palme, varco fra le aiuole F1_01 e F1_02**, casotto centrato in (24,4; 92,95)
      = UE (2440, −9295, 15), yaw 180, banco verso il camminamento (unico varco libero fra X 18 e 70 m; in acqua le zone dei mezzi a noleggio).
      Tri LOD0/1/2 · misure (m): `SM_Morin_BaracchinoNoleggio` 380/190/56 · 3,1 × 3,3 × 3,5 · 9 UCX; `SM_Morin_Casco` 206/134/74 · 0,30 × 0,35 × 0,29;
      `SM_Morin_TavolaSurf` 113/56/36 · 2,10 × 0,54 × 0,19; `SM_Morin_Tanica` 56/28/52 · 0,35 × 0,18 × 0,46; `SM_Morin_PannelloChiavi` 90/44/10 ·
      0,60 × 0,04 × 0,40; `SM_Morin_CimaRotolo` 576/240/144 · 0,50 × 0,50 × 0,16 (1 UCX ciascuno); riuso `SM_Morin_Salvagente`.
      Texture procedurali 2048 `T_Morin_BaracchinoNoleggio` (atlante) e `_Tavole` (perlinato bianco-verde). Linea di vista spawn → antenne:
      162 raggi, 0 colpiti; corsia intatta. **Gino: UE (2485, −9300, 15) yaw 90; interazione (2485, −9080, 15) yaw −90.**
      Render `docs/qa/arte_baracchino_noleggio.png`, `docs/qa/arte_baracchino_noleggio_gianni.png`.
  - [ ] (uefn-builder) Import (materiali `MI_Morin_BaracchinoNoleggio`/`_Tavole`), posa dal CSV, spostare `NPC_Info_Gino` (+ nome, dialogo) dietro il banco.
  - [x] (verse-dev) Menu del noleggio su Gino come quello di Gianni; nascondere i 3 pulsanti/cartelloni del noleggio (fatto il 2026-11-28 sera, vedi sotto).
  - [ ] (utente) In gioco: si scende dalla passerella, si parla con Gianni al banco, si risale dalla scaletta del pontone dopo un tuffo.
- [x] (blender-artist, 2026-11-28) **Rimorchiatore "Ostinato" → "Testardo"**: `SM_MoloItalia_Rimorchiatore_Testardo` (+LOD1/LOD2) in
      `exports/molo_italia/`, tri 2504/1960/160, 30,0 × 10,8 × 16,1 m, 2 UCX (come l'Ostinato v2); nome a centro nave, leggibile per intero.
      FBX dell'Ostinato intatti. Posa `exports/molo_italia/molo_italia_posizioni_v3_testardo.csv` = trasformazione di `Arte_B3_Rimorchiatore_Ostinato`.
  - [x] (uefn-builder, 2026-11-28) Testardo importato (2504/1960/160 tri, 2 UCX, `MI_MoloItalia_Tinte`) e posato come `Arte_B3_Rimorchiatore_Testardo`;
        `Arte_B3_Rimorchiatore_Ostinato` nascosto in gioco e in editor, collisione spenta, non cancellato. Nessun'altra mesh/texture con "NATO".
        Cattura `docs/qa/uefn_testardo.png`. Dettagli `docs/uefn_arte.md` §60.C.
- [x] (uefn-builder, 2026-11-28) **Bug dei componenti dei device spostati via Python**: il `BoundingBoxComponent` dei device non è nell'elenco dei figli
      della radice e resta indietro (anche con `SetActorTransform` dell'MCP). Controllato tutto il livello: disallineati solo i 2 distributori (corretti).
      Regola di spostamento (nudge dei componenti + verifica) in `docs/uefn_arte.md` §60.A.
- [x] (uefn-builder, 2026-11-28) **Faro: più ripari e più casse** (richiesta dell'utente): 12 ripari in 10 gruppi (container, cassonetti, barriere in
      calcestruzzo, casse di legno, new jersey) lungo il ramo 2 e attorno all'arena del Capo delle Ombre, invulnerabili; 4 forzieri come `Forziere_07`.
      Passaggio libero ≥ 5,8 m ovunque, linee di tiro verificate. Cattura `docs/qa/uefn_faro_ripari.png`. Dettagli `docs/uefn_arte.md` §60.D.
  - [ ] (utente) Prova in gioco: ripari utili, nessun incastro, guardie non bloccate, bottino dei forzieri nuovi.
- [x] (verse-dev, 2026-11-28 sera) **Correzioni dopo la prova del 28/11** (`docs/design_progressione.md` "Correzioni dopo la prova del 28/11 sera"):
      - Cartelli allo spawn: **causa = tavole `Negozio_Pannello_*` mai salvate** (modificate via Python senza `modify()`: pacchetto non sporco, OFPA
        su disco fermo alle 03:27 con le tavole accanto alle pedane, visibili). 18 attori `Negozio_Pannello/Sfondo/Titolo/Cartello/Pulsante_*` spostati
        a Z − 5000 con la regola §60.A, nascosti, tavole senza collisione; 122 componenti sotto Z −4000; **OFPA verificati su disco** dopo il salvataggio.
        Nessun'altra differenza disco/editor nei 107 attori entro 40 m dallo spawn.
      - Ombre contro PNG: squadre verificate (guardie e `NPCDef_Passante_*` "Animali selvatici e creature", salvate); nessuna opzione "solo giocatori"
        né API per far ignorare un bersaglio. Nuovo `guard_watch.verse` (`Ombre_Sorveglianza_Manager`, 10 generatori): legge la squadra reale delle
        guardie e i passanti vi entrano con `AddToTeam` (`passante_behavior.verse`); registra ogni allerta su un PNG con l'atteggiamento di squadra.
        Build 0 errori (8 avvisi di deprecazione noti), 19/19 VALID, salvato, `.verse` copiati in `verse/Progressione/`.
  - [ ] (utente) Terminare e riavviare la sessione, poi provare: niente cartelli allo spawn; Ombre che non sparano ai passanti; riportare le righe
        `[Ombre] ...` e `[Passante] ...` del registro Verse.
  - [ ] (verse-dev, se il registro dice che la squadra delle Ombre non è nella collezione) Provare guardie + passanti su un INDICE SQUADRA alto
        (prima con una guardia) oppure allontanare i passanti dalle guardie (> 40-50 m).
- [x] (uefn-builder, 2026-11-28 sera) **Audit editor/disco di tutti gli OFPA** (`docs/uefn_arte.md` §61): copia dei 794 file, risalvataggio di tutti gli
      805 attori con `modify()` su attore e componenti, confronto proprietà per proprietà. Posizioni: 0 discrepanze. Lavoro del 27-28/11 già su disco
      (Nanite escluso e fondali nascosti di Verdi, Ostinato, Testardo, baracchino, cartelloni, segnalini, Gianni, distributori, device Verse invisibili).
      Erano solo in memoria e ora sono salvati: campi `EscortSpawner2` di `Boss_Garibaldi_Manager`, minimappa spenta dei segnalini di Gegia e Carlin,
      piante delle fioriere di Verdi. Ripari del faro: `is_invulnerable` non si salva (valore calcolato) → **`can_be_damaged = NO`** sugli 8 prop, verificato
      su disco. Regola "sempre `modify()` + verifica su disco" in §61.C.
  - [ ] (utente) In gioco: i ripari del faro non si rompono a colpi; la seconda scorta di Garibaldi resta spenta (`UseEscortSpawner2` NO).
- [x] (uefn-builder, 2026-11-28 sera) **Piazza Verdi "sospesa"**: catture `docs/qa/uefn_verdi_sospesa_*.png`. Dalla passeggiata (spawn, fine passeggiata,
      faro) la piazza **non si vede**. Da dentro: Via Chiodo e Via Veneto finiscono contro il cielo (fondali nascosti in gioco), dal fondo delle vie e
      dall'alto si vedono golfo e colline 300 m sotto; XX Settembre e Tommaseo chiuse dai fondali.
  - [x] (blender-artist, 2026-11-28 sera) **Verdi non più sospesa** (`blender/piazza_verdi.blend`, copia `piazza_verdi_pre_anello.blend`; script
        `blender/scripts/verdi_anello.py`). 49 asset × 3 LOD = **147 FBX** nuovi in `exports/piazza_verdi/`, tutti in T, yaw 0; CSV
        `exports/piazza_verdi/verdi_anello_posizioni.csv` con **`LDMaxDrawDistance` consigliata per pezzo**. Tri totali **47 766 / 33 289 / 23 447**.
        a) `SM_Verdi_Fondale_Chiodo_Case` 2900/1460/876 (67 × 29 × 33 m, UCX dei fondali, taglio 350 m) e `_Veneto_Case` 3722/2718/1080
           (257 × 29 × 27 m, taglio 450 m) = i vecchi fondali senza il terreno DEM (i vecchi FBX restano, da non usare più).
        b) `SM_Verdi_CittaBassa_<A..F><1..6>` (22 tessere da 150 m, raggio 400 m): 26 744 / 21 911 / 18 611 tri (max 1890 per tessera), edifici OSM
           reali (298 entro 400 m, ~260 posati, 15 ristretti vicino a vie/facciate), suolo dal DEM raccordato a Z −0,15 vicino alla piazza, asfalto,
           prati OSM (Giardini pubblici) con 616 alberi bassi, mare dipinto; taglio 250-550 m. Nessuna collisione.
        c) `SM_Verdi_Colline_01..25` (settori di 10° verso la passeggiata, 20° altrove): terreno reale fino a 9 km compresso fra 400 m e r_out
           (800 m, 500 m nella direzione della Morin), profilo d'orizzonte conservato, gonne interna ed esterna; 800/400/160 tri, taglio 550-800 m.
        Verifica geometrica: dai punti Morin (spawn, fine passeggiata, faro, griglia della zona giocabile X −10…570 m, Molo Italia, antenne,
        Garibaldi) ogni pezzo è oltre la propria distanza di taglio (distanza dal bordo della sfera d'ingombro): **margine minimo 126 m**
        (Colline verso la passeggiata), Città ≥ 212 m, Case ≥ 584 m; da ogni punto della piazza (anche a +32 m) ogni pezzo è entro la distanza di
        taglio (misurata al centro). Render `docs/qa/arte_verdi_anello_{dentro_chiodo,dentro_veneto,alto_sud,alto_ovest,bordo_chiodo,aereo}.png`.
  - [x] (uefn-builder, 2026-11-28 sera) **Anello importato e posato** (`docs/uefn_arte.md` §62.B): 49 asset in `Arte/PiazzaVerdi/Anello` (tri = CSV,
        colore vertice con FbxFactory), 49 attori in T con `disallow_nanite`, città/colline NoCollision, `_Case` visibili (fondali vecchi ancora nascosti).
        **Scarto:** in Fortnite la distanza di taglio si moltiplica per la Distanza visiva (Bassa 1,0, Media 1,33, Alta/Epica 2,0): con le LD del CSV
        colline e palazzi apparivano nel cielo dalla passeggiata; 28 LD ridotte a (dist. Morin meno raggio)/2 − 20 m. Catture `docs/qa/uefn_verdi_anello_*.png`:
        dalla passeggiata solo cielo, da dentro vie chiuse e tetti/colline al posto del vuoto.
  - [ ] (blender-artist) Colline verso la Morin con rapporto distanza Morin / distanza massima dalla piazza ≥ 2 (oggi 1,30), così l'anello resta completo
        anche con Distanza visiva Bassa/Media; LD del CSV calcolate per scala 2,0.
  - [ ] (utente) Prova in gioco a Verdi e dalla passeggiata anche con Distanza visiva Bassa e Media.
- [x] (uefn-builder, 2026-11-28 sera) **"Er Noleggio de Gino" e v2 di Gianni** (§62.C): 8 mesh + 6 texture + 2 MI in `Arte/Baracchino`, 8 attori in
      `Arte/Baracchino/Noleggio`, `Arte_Baracchino_Pontone_v2`/`_Passerella_v2` posati, v1 nascosti (non cancellati). Passerella v2 a **Z −2** (piastra
      2 cm alta: con Z 0 gradino 2,5 cm sul ciglio; a −2 salto max 0,5 cm, rampa raccordata al pontone). Gino (+ nome yaw 170, segnalino) spostato con §60.A
      a (2485, −9300, 15) yaw 90; capsula d'interazione raggiunta oltre il banco da (2485, −9080). Corsia libera, linea di vista sulle antenne libera.
  - [ ] (blender-artist) UCX della piastra di `SM_Morin_Passerella_v2` −2 cm (poi posa a Z 0); LOD2 di `SM_Morin_Tanica` (52 tri) > LOD1 (28).
  - [x] (verse-dev, 2026-11-28 sera) Menu del noleggio su Gino (`gino_rental.verse`, device `Noleggio_Gino_Manager`): parlando con Gino si apre un menu
        per giocatore con motoscafo 80, surf 20, moto da cross 40 PILA (prezzi del Verse esistente = lavagna). Pagamento e spawn restano in
        `vehicle_rental.verse` (nuova funzione pubblica `RentFor`, nessuna logica duplicata). I 9 attori `Noleggio_Pannello/Cartello/Pulsante_*` nascosti,
        collisione spenta, pulsanti spenti all'avvio (opzione e Verse), cartelloni fase NESSUNA, tutti a Z − 5000 (§60.A); non cancellati. Tolto il
        collegamento Gino → popup `NPC_Info_Gino_Dialogo`. Build 0 errori; attori 864 → 865. Dettagli in `docs/design_progressione.md` "Er Noleggio de Gino".
  - [ ] (utente) Prova in gioco del menu di Gino (vedi "Da provare" nella stessa sezione).
  - [x] (uefn-builder, 2026-11-28 sera) Cartellone **"PIAZZA VERDI"** sul varco (`Verdi_Varco_Cartello`, (56300, −11990, 140) yaw 60, scala 2, testo a ~3 m,
        visibile a distanza infinita, stile dei nomi NPC). Dettagli `docs/uefn_arte.md` §63.A.
  - [x] (uefn-builder, 2026-11-28 sera) **Mappa incompleta**: nessun controller della mappa → Fortnite catturava un quadrato di 7 km sull'origine a 3,4 m/px
        (golfo vuoto azzurro, Verdi/Garibaldi non caricati al momento della cattura). Messi 3 controller (`Device/Mappa`): principale 973 m automatico
        (0,47 m/px), Verdi 804 m e Garibaldi 681 m "in zona" con priorità 10; acqua + fondale nel golfo vuoto a sud di Mirabello. Attori 865 → 872. §63.
  - [ ] (utente) Provare minimappa/mappa (passeggiata, faro, Mirabello, dentro Verdi e Garibaldi), cartello del varco, acqua nuova: §63.F.
  - [ ] (verse-dev, solo se la prova lo chiede) Attivare `Mappa_Controller_PiazzaVerdi`/`_PiazzaGaribaldi` da Verse 2 s dopo il teletrasporto: §63.E.
  - [x] (uefn-builder, 2026-11-28 sera) **Verde su Viale Italia**: era `Arte_Fondale_Colline_NE` (DEM verde) fino a 15 cm sopra asfalto e marciapiede lato
        città a X 420-575 m (~1.400 m² + z-fighting). Collina inclinata (Z +159,2, pitch 0,0229°: −30 cm sul viale, 0 al Molo Garibaldi): viale pulito,
        nessuna terra sommersa, macchie verdi sull'acqua del §35.A sparite. Catture `docs/qa/uefn_viale_verde_{prima,dopo}_*`. `docs/uefn_arte.md` §64.
  - [ ] (blender-artist) Correzione definitiva in `SM_Fondale_Colline_NE_v3`: vertici X 330-600 m · Y Blender 100-170 m a Z ≤ −0,40 m (o facce sotto il
        terreno del Blocco 2 eliminate), tutti i LOD; poi attore di nuovo a Z 0 e pitch 0. §64.E.
  - [ ] (utente) Provare Viale Italia del Blocco 2, colline verso il Molo Garibaldi, acqua vicino al Molo Italia: §64.F.
  - [x] (verse-dev, 2026-11-30) **Menu col popup, modulo comune** (correzioni console, Task 2): `popup_menu.verse` (`popup_menu_device`,
        `popup_page`, `popup_menu_handler`, `PopupListPage`), riserva di 32 popup `Menu_Popup_01..32` + `Menu_Popup_Manager` in `Gioco/Menu`
        (Visibile in gioco no, `Popups` e `Progression` collegati). Build 0 errori; attori 1012 → 1045. Dettagli in `docs/design_progressione.md`
        "Menu col popup" → "Modulo comune". Gino, missioni, negozio e modalità prova passano al popup nei Task 3-6.
  - [ ] (utente) Dopo i Task 3-6: col controller, Indietro chiude il menu; timeout 60 s; due giocatori aprono menu insieme senza scambiarsi i popup.
---

## Log decisioni
| Data | Decisione | Motivo |
|---|---|---|
| 2026-11-18 | Soggetto: Passeggiata Morin invece di Piazza Verdi | Scelta dell'utente |
| 2026-11-18 | Primo blocco: ponte + ~250 m | Tratto più riconoscibile, dimensione gestibile |
| 2026-11-18 | Stile Fortnite stilizzato, niente fotogrammetria | Licenze, prestazioni, coerenza visiva |
| 2026-11-18 | Export FBX con `FBX_SCALE_NONE` + `bake_space_transform=True` | Unico preset che dà 1 m = 100 uu con l'import MCP (test di scala, giro 2) |
| 2026-11-18 | Blockout: scala di Mirabello sostituita da rampa al 7 %, quote ponte [S], varchi nei giardini | Pilastro 3; dettagli in `docs/decisioni.md` |
| 2026-11-19 | Acqua a −1,0 m; grafica v2 di banchina e palme importata in UEFN (HISM), segnaposto nascosti | Scelta dell'utente; dettagli in `docs/uefn_arte.md` e `docs/decisioni.md` |
| 2026-11-19 | Pavimentazione v2: filari allineati, cordolo a gradino di 15 cm (fascia palme a Z +0,15), panchine/lampioni/tombini/pensilina | Dati confermati dall'utente; dettagli e stime [S] in `docs/decisioni.md` |
| 2026-11-19 | Pavimentazione v3: gazebo con tetto a piramide (h 5,12 m), uno solo a X 25,5 fra la 2ª e la 3ª palma; torna la palma F1_04 (54 palme) | Correzioni dell'utente; dettagli in `docs/decisioni.md` |
| 2026-11-19 | v2/v3 in UEFN: asset aggiornati copiando LOD e collisione da temporanei importati da zero (mai reimport); master emissivo per i globi; tinta cubetti (0,62; 0,58; 0,52) | Evita la finestra modale e la rotazione di Interchange; dettagli in `docs/uefn_arte.md` §12 e `docs/decisioni.md` |
| 2026-11-20 | Blocco 2 in UEFN: barriere B2 larghe 50 e 60 unità (non 51/56), secondo device Acqua V2, traffico finto a 90 s con 21 auto fino a X 573 m | Il device Barriera accetta solo larghezze fisse; Acqua V2 max 512 m; 723 m di corsa non stanno in 60 s; dettagli in `docs/uefn_arte.md` §32 |
| 2026-11-20 | Molo Italia in UEFN: 6 barriere (FineBlocco spostata a X 64000 con profondità 20 + striscia RadiceEst che occupa 1,28 m dell'angolo est della radice), 2 device Acqua V2 nuovi, faro lampeggiante con materiale a tempo (niente Verse) e Point Light con light function | Il device Barriera non accetta 24 unità; Acqua V2 max 512 m e nessuna sovrapposizione; Fl R 4 s richiesto senza Verse; dettagli in `docs/uefn_arte.md` §33 |
| 2026-11-20 | Acqua scenografica oltre il faro: 3 device Acqua V2 fuori dalle barriere (fino a X 971 m, Y 557 m); `_B3_Est` da Y 60 m, non da −1,3 m | Niente vuoto dalla testata, perimetro giocabile invariato; più a sud l'acqua allagava le basi dei blocchi del fondale del porto (Z −1,3..−2,9 m); dettagli in `docs/uefn_arte.md` §34 |
| 2026-11-20 | Layout palme v5: passo 8 m, prima coppia a X 20,4, 136 palme; testa della fascia senza palme; gazebo a X 40,4 (OSM) | Tre fonti concordi (OSM, conteggio dell'utente, panchine OSM); decisione dell'utente sul gazebo; dettagli in `docs/decisioni.md` |
| 2026-11-21 | Prova di combattimento (TEST) sul Molo Italia: forziere + generatori di armi, Generatore di guardie senza Verse, teletrasporti spawn ↔ molo, `DropAllItemsOverride` ForceKeep | Richiesta dell'utente per capire il combattimento; reversibile (cartella `Test_Combattimento`), la modalità resta rimandata; dettagli in `docs/uefn_arte.md` §47 |
| 2026-11-21 | L'isola diventa una **sandbox di esplorazione con combattimento facoltativo**: NPC di popolamento, casse sparse, 12 guardie distribuite con percorso di pattuglia, spawn all'inizio della passeggiata (X 17 m) verso Sirena e ponte | Richiesta dell'utente dopo la prova del §47; la corsa a tempo (CLAUDE.md §1) resta rimandata; CLAUDE.md non modificato; dettagli in `docs/uefn_arte.md` §48 |
| 2026-11-25 | **Piazza Garibaldi** come zona separata a teletrasporto (strisce magiche "VAI VERSO PIAZZA GARIBALDI" vicino allo spawn, ritorno dalla piazza), a 1-2 km dalla passeggiata, racchiusa dalle facciate; terna locale con origine al centro della fontana e assi come il progetto (X az 41,3°) | Decisione dell'utente; scheda `ref/piazza_garibaldi.md` (geo-scout); dettagli in `docs/decisioni.md` |
| 2026-11-26 | Piazza Garibaldi in UEFN a T = (27500, −150000, 30000) uu (1,4 km verso la città, +300 m), draw distance 400 m; varco d'andata ottenuto spostando/ridimensionando 3 barriere esistenti; strisce magiche sempre pulsanti (niente trigger) | Fuori dalle mesh del fondale e invisibile dalla passeggiata; nessuna cancellazione; i device classici non accendono un materiale; dettagli in `docs/uefn_arte.md` §49 e `docs/decisioni.md` |
| 2026-11-26 | Isola come **sessione aperta senza fine partita**: ingresso in corso con generazione immediata, squadra unica COOPERATIVA (niente danni fra giocatori), avvio automatico 1 s, 16 giocatori | Richiesta dell'utente (hangout esplorativo, si entra dove ci sono già altri senza fare il gruppo); dettagli in `docs/uefn_arte.md` §54 |
| 2026-11-27 | **PvP sì**: `Teams` torna TUTTI CONTRO TUTTI (resto del §54 invariato: generazione immediata, avvio 1 s, 16 giocatori, niente fine partita) | Decisione dell'utente; dettagli in `docs/uefn_arte.md` §54.E |
| 2026-11-27 | Si nasce **col piccone**, giocatori max **32** (scelta prudente, non 100), pedana 2 QUALSIASI, **+8 forzieri e +16 casse di munizioni** in tutta la mappa (`Gioco/Casse`) | Decisione dell'utente ("sì a tutto"); dettagli in `docs/uefn_arte.md` §54.F e §55 |
| 2026-11-27 | **NPC e nemici, pochi**: 5 passanti invulnerabili e neutrali (fascia palme, Piazza Garibaldi, Mirabello) e 5 guardie Ombre solo sul Molo Italia (sostituzione ogni 90 s); popup di benvenuto all'ingresso (non a ogni rinascita); veicoli solo proposti | Richieste dell'utente; dettagli in `docs/uefn_arte.md` §56 |
| 2026-11-27 | **Veicoli**: 3 motoscafi a 25 m dal ciglio del Blocco 2 (non a Y 120-300 m: stessa acqua libera, raggiungibili dalle scalette), razzi del motoscafo spenti; 3 tavole da surf al ciglio; 2 moto da cross sul camminamento a X 80-95 m; niente moto a Mirabello | Scelta dell'utente sulle proposte; dettagli in `docs/uefn_arte.md` §56.H |
| 2026-11-27 | Mezzi d'acqua **vicino allo spawn** (X 26-56 m davanti al Blocco 1); **guardie 11** (Molo 4, Faro 3, Mirabello 4) e **7 passanti in piazza**; **fondale del mare** a Z −4,9 m sotto tutta l'acqua; diagnosi guardie ferme: prova fatta in pre-partita (partita mai avviata in sessione) | Feedback dell'utente dopo la prova; dettagli in `docs/uefn_arte.md` §57 |
| 2026-11-27 | Generatori di guardie: `SpawnTimer` **90 → 10 s** (con 90 s le guardie arrivavano una ogni 90 s e nelle prove brevi non comparivano); la diagnosi "partita in pre-partita" del §57.B/F era errata | Screenshot e registri delle prove dell'utente; dettagli in `docs/uefn_arte.md` §57.G |
| 2026-11-27 | Guardie del Molo Italia **spostate a metà passeggiata** (prato dei Giardini a Mare, X 265 e 310 m), comparsa 3 m e pattuglia 10 m; generatori rinominati `Nemici_Guardie_Passeggiata_A/B` | Richiesta dell'utente (finivano in mare: la pattuglia di 20/12 m copriva l'acqua); dettagli in `docs/uefn_arte.md` §57.H |
| 2026-11-27 | **Progressione, tappa 1**: ancore e reputazione persistenti in Verse (`weak_map` di una classe `persistable` con `Version`), pannello Verse in alto a sinistra, +10 ancore/+25 rep per guardia eliminata; device `Progressione_Manager` con 3 campi singoli per i generatori (non un array) | Decisioni dell'utente in `docs/design_progressione.md`; lo strumento MCP non scrive array di riferimenti a device; dettagli in `docs/design_progressione.md` "Tappa 1 - implementazione" |
| 2026-11-27 | Progressione, correzione 1: record persistente costruito con tutti i campi espliciti (`BuildProgressionData`), niente costruttore di copia `<constructor>` con campi sovrascritti; scrittura riletta e verificata, log `[Progressione]` a ogni eliminazione | Con il costruttore di copia il record veniva riscritto con i valori vecchi (totale fermo a 10/25); dettagli in `docs/design_progressione.md` "Correzione 1" |
| 2026-11-27 | La valuta si chiama **"Pila"** (in spezzino "la pila" = i soldi), non "ancore d'oro": cambiati solo testi a schermo e documentazione; campo persistente `Anchors` e funzioni `*Anchors` invariati | Richiesta dell'utente; rinominare un campo `persistable` renderebbe illeggibili i salvataggi; dettagli in `docs/design_progressione.md` |
| 2026-11-27 | Progressione, correzione 2: mai scritture dentro `not` in Verse (`not` annulla sempre gli effetti del suo operando); `WriteAndVerify` scrive con `if (SetProgressionData[...]) then true else false` | Registro della prova dell'utente ("nessun record dopo la scrittura"); era la causa vera anche del totale fermo a 10/25; dettagli in `docs/design_progressione.md` "Correzione 2" |
| 2026-11-27 | Testi e meccaniche secondo le regole di pubblicazione Epic (linguaggio per tutte le età, like/segui chiesti ma mai premiati, PILA mai legata a soldi veri, niente alcol/tabacco/azzardo/politica/religione); obiettivo "liberare la città dalle Ombre e diventare Spezzino Vero"; ultimo livello "Spezzino Vero"; Piazza Garibaldi si sbloccherà sconfiggendo il boss del faro (non con una quest) | Decisioni dell'utente; il teletrasporto resta aperto finché il boss non esiste; dettagli in `docs/design_progressione.md` |
| 2026-11-27 | Tappa 2: noleggio con pulsanti per tipo (non tramite Gino), pagamento → `Enable` + `AssignDriver`; fine noleggio dopo 45 s senza noleggiatore; rigenerazione automatica degli spawner NO | L'API non permette di riservare un mezzo; i pulsanti sono il punto di interazione più robusto; dettagli in `docs/design_progressione.md` "Tappa 2" |
| 2026-11-27 | Tappa 4: boss del faro con premio a tutti i giocatori che lo hanno danneggiato (non solo al colpo finale), salute 4000 + scudo 1000 (non il massimo 10000), arma epica col Concessore in TIENI TUTTO; sblocco di Garibaldi per giocatore con un volume sulle fenditure e `Teleport` verso l'arrivo, teletrasporti d'andata disabilitati (fasi NESSUNA, non cancellati); generatore del boss non collegato al `Progressione_Manager` (niente premio da guardia in doppio), scorta sì | Richiesta dell'orchestratore; l'API del teletrasporto non filtra per giocatore, il volume più `IsGaribaldiUnlocked` sì; dettagli in `docs/design_progressione.md` "Tappa 4" |
| 2026-11-27 | Tappa 5: il guardiano del faro (Baciccia) esce solo mentre il Capo delle Ombre è sconfitto (si nasconde quando il boss ritorna), con due popup scelti per giocatore; boss di Garibaldi con un device nuovo riusabile (`boss_encounter_device`, tutto configurabile in editor) invece di modificare `boss_faro.verse`; nessun campo persistente nuovo | Il personaggio è visibile a tutti (non per giocatore) e così non sta mai accanto a un boss attivo; generalizzare il device del faro avrebbe rischiato i collegamenti già provati; dettagli in `docs/design_progressione.md` "Tappa 5" |
| 2026-11-28 | Noleggio senza mezzi gratis: spawner con fase NESSUNA, `RemoveAgent` per chi sale su un mezzo non suo (passeggeri solo col noleggiatore a bordo), rimborso se il mezzo non compare; punti noleggio = pannello del viale + cartellone a fondo pieno + pulsante invisibile | Richiesta dell'utente dopo la prova; con la fase SEMPRE il mezzo esisteva prima che il Verse lo spegnesse; la piastrina del pulsante non si capiva; dettagli in `docs/design_progressione.md` "Tappa 2 - revisione" |
| 2026-11-28 | Device Verse con "Visibile in gioco" DISABILITATO (erano le "scrivanie" viste dall'utente vicino al parcheggio); distributori automatici nel vicolo nord del ristorante d'angolo con prezzi in materiali (20/30/40 armi, 10 munizioni) in attesa di decidere l'economia | Il modello del device Verse è visibile in gioco per impostazione predefinita; il distributore nativo non accetta la PILA e non ha costo zero; dettagli in `docs/uefn_arte.md` §58 |
| 2026-11-28 | Negozio a PILA (pulsante + concessore per articolo, `pila_shop.verse`) al posto dei distributori nativi, che restano nel livello disabilitati e spostati sotto il suolo (Z −1000) | Ogni acquisto si paga in PILA (decisione dell'utente); il distributore nativo accetta solo materiali; il muro nord del ristorante è corto (3,7 m + 1,2 m, con una porta di servizio in mezzo) e i distributori lo occupavano |
| 2026-11-28 | Nomi degli informatori: Indicatore mappa (icona CHAT, turchese) al posto dei cartelloni, che restano in fase NESSUNA | Richiesta dell'utente; i cartelloni piatti erano orientati male; l'indicatore mappa non ha resa nel mondo né distanza massima |
| 2026-11-28 | **Piazza Verdi: archi (portali) e colonne di Daniel Buren riprodotti fedelmente**, non in versione ispirata | Decisione dell'utente (via orchestratore): se ne assume la responsabilità come per le texture [SV]; nota in `docs/CREDITS.md` (marca [BUREN]), da ricontrollare prima di qualsiasi pubblicazione |
| 2026-11-28 | Piazza Verdi: terna locale con origine al centroide della piazza (OSM way 514984616, lat 44.1062178 lon 9.8258703), Z 0 = 2,00 m s.l.m., assi del progetto (la piazza è già allineata a az 41°); altezze degli edifici dal DB NC5 Regione Liguria (CC BY 4.0) | Stessa convenzione di Garibaldi; NC5 dà gronda e piede per ogni edificio (`ref/piazza_verdi.md` §1, §4) |
| 2026-11-28 | Piazza Verdi: **Palazzo delle Poste pezzo unico** `SM_Verdi_Poste` con budget fino a 25k tri (deroga ai 5k del fondale; LOD0 attuale 2667 tri) | Landmark della piazza (scheda §6.3); torre, scalinate e pennoni in un solo asset come ponte e faro |
| 2026-11-28 | Piazza Verdi: facciata `SM_Verdi_Facciata_E` a 10,4k tri (oltre gli 8k della deroga facciate) | Un solo asset per 93 m di fronti (lato piazza + due risvolti) con mansarda e torrette Liberty: ~110 tri/m come le altre facciate |
| 2026-11-28 | Piazza Verdi: **tinte dei fronti A/C e F/G invertite rispetto alla scheda §4** (rosso-salmone con cantonali ocra su A/C, Liberty grigio-bianco su F/G) | In C4 (sguardo verso SW) corsia bus e marciapiede con i negozi sono a destra, quindi la sinistra (rossa) è il lato SE; i piani tornano (A/C PT+5, G PT+7). Da confermare al sopralluogo |
| 2026-11-28 | Piazza Verdi: suolo piano a Z 0 (niente pendenza NW di 0,2-0,9 m), cavea a −0,90 con gradone intermedio e rampe in asse [S]; facciate con gronda NC5 reale e zoccolo dove il piede è più alto | Leggibilità e flusso (pilastro 3); quote assolute delle gronde conservate |
| 2026-11-28 | Piazza Verdi: **confermata dalle foto dell'utente** la correzione delle tinte A/C (rosso-salmone) e F/G (Liberty grigio); scheda §4 e `fonti.md` allineate | U4, U9, U13 (geo-scout) |
| 2026-11-28 | Piazza Verdi: **C1 guarda a SW**; la collina grande è oltre Via Chiodo, in fondo a Via Veneto solo colline basse; il grande arco non è in asse a Via Chiodo ma sul fronte di testata a destra (L/F) | C1, U5, U11, U13, U14; scheda §3, §10, §13 |
| 2026-11-28 | Piazza Verdi: **E senza mansarda né torrette** (erano di G): la deroga a 10,4k tri di `SM_Verdi_Facciata_E` va rivista dopo la correzione | U7, U12, U16, C1 |
| 2026-11-28 | Piazza Verdi: **portali di Buren** = 10 per filare + 4 neri a righe agli attraversamenti (24), 3,27 × 2,85 m, sezione 0,435 m, passo ~5,8 m, sequenze in scheda §5.3 [F ±10 %]; sostituiscono le stime 3,2 × 2,8 / passo 3,8 / 8-10 per filare | Scala dalla riga di Buren (5 × 8,7 cm) e geometria della prospettiva in U1, U2; conteggi U1, U2, U5, U9, U11, U13, U15 |
| 2026-11-28 | Piazza Verdi: `SM_Verdi_Facciata_E` resta a 10,4k tri anche senza mansarda/torrette (tende rosse con testo e archi del PT): deroga confermata | Qualità prima della memoria (preferenza dell'utente); 93 m di fronte, ~110 tri/m come le altre facciate |
| 2026-11-28 | Piazza Verdi: portale di Buren con **4 slot** (FacciaA, FacciaB, Righe, Profilo) e materiali segnaposto distinti per le due facce; varianti solo con override dei materiali in UEFN | Con lo stesso materiale sulle due facce l'FBX fonderebbe gli slot; un solo mesh per 24 istanze |
| 2026-11-28 | Piazza Verdi: grande arco a piano terra modellato su **L** (fronte verso la piazza, vicino a Via Chiodo), non su F; `Fondale_Chiodo` senza arco e con case di testata ribassate di 6 m | Scheda §4 (L, con dubbio) e U13; da confermare con la foto richiesta in §16 (6) |
| 2026-11-28 | Piazza Verdi: settore O con vasche e settore E con prati **dentro** `SM_Verdi_Suolo_Ovest/Est` (acqua come mesh piatta `M_Garibaldi_Acqua`, deroga di Garibaldi); collisione dell'acqua a −0,30 (si guada) | Scheda §5.5, §7; flusso senza punti morti |
| 2026-11-28 | Passanti nella squadra **Animali selvatici e creature** (come le Ombre) invece di Neutra | Le guardie Ombre sparavano ai Neutri (cattura dell'utente); stessa squadra = alleati. Restano invulnerabili. Effetto collaterale: per i giocatori risultano "ostili" (mirino rosso) ma non danneggiabili |
| 2026-11-28 | Varco di Piazza Verdi sul **piazzale di fine passeggiata verso Viale Italia** (strisce magiche disegnate sul viale, oltre la barriera), non sulle strisce reali di Largo Fiorillo | Le uniche strisce reali a fine passeggiata (X 567-575 m) portano verso il Molo Italia: un varco lì teletrasporterebbe chi va al faro. Nel livello Viale Italia a X 506/520 non ha strisce disegnate |
| 2026-11-28 | Negozio: cartelloni sostituiti da un NPC bottegaio con menu Verse ("Er Baracchin de Gianni") | Decisione dell'utente; cartelloni nascosti e spenti, non cancellati |
| 2026-11-28 | Rimorchiatore "Ostinato" sostituito da **"Testardo"** (nuovo asset, nome a centro nave) | Decisione dell'utente: la scritta parzialmente coperta si leggeva "NATO"; dettagli in `docs/decisioni.md` |
| 2026-11-28 | Baracchino: pontone a X 21-27 / Y 75-79, piano Z −0,30, passerella X 22,5-23,9 (non X 8-20 della scheda); insegna "ER BARACCHIN DE GIANNI" | Testata del molo fino a X 19,2, linea di vista spawn → antenne a X 12-15, new jersey sul ciglio a X 16,5-22,3; nome deciso dall'utente |
| 2026-11-28 | Passerella del baracchino posata a **Z −2** invece di 0 (deroga provvisoria) | L'UCX della rampa finisce 4,1 cm sopra il piano del pontone; con −2 cm i salti scendono a 0,5 e 2,1 cm. Torna a Z 0 quando blender-artist corregge l'UCX |
| 2026-11-28 | Ripari del faro con prop di Fortnite (container, cassonetti, barriere, casse) resi **invulnerabili** + new jersey del progetto; forzieri nuovi = copie del `Forziere_07` | Richiesta dell'utente (più coperture e più casse al boss); coperture stabili, stesso bottino della zona; dettagli `docs/uefn_arte.md` §60.D |
| 2026-11-28 | Regina degli Specchi: premio 1500 PILA + 1500 rep (faro 500, Garibaldi 1000), scudo 3000 (Garibaldi 1000), scorta 6 × (350 + 200) (Garibaldi 5 × (300 + 150)), vista 25 m (Garibaldi 40) | Precisione già al massimo (MOLTO ELEVATA): il gradino in più viene da scudo e scorta. Vista ridotta perché l'arrivo del teletrasporto è a 30 m dal boss (a Garibaldi 50 m) |
| 2026-11-28 | Negozio vecchio (18 attori `Negozio_Pannello/Sfondo/Titolo/Cartello/Pulsante_*`) spostato a Z − 5000 e nascosto, non cancellato | Le tavole nascoste via Python non erano mai state salvate e in gioco restavano accanto allo spawn; sotto il suolo resta sicuro anche se un flag non arrivasse in gioco |
| 2026-11-28 | Tutti gli attori risalvati dallo stato dell'editor (modify + save, copia dei file prima); prop indistruttibili con `can_be_damaged = NO` invece di `is_invulnerable`; regola "sempre `modify()` + verifica su disco" | Audit editor/disco dopo la scoperta di verse-dev; `is_invulnerable` è un valore calcolato che il salvataggio azzera; dettagli `docs/uefn_arte.md` §61 |
| 2026-11-28 | Passanti allineati a runtime alla squadra reale delle Ombre (`guard_watch.verse` + `AddToTeam`); squadra di menu invariata | Il generatore di guardie non ha un'opzione "solo giocatori" e il digest non offre un modo per far ignorare un bersaglio; l'opzione di menu "Animali selvatici e creature" non garantisce la stessa squadra |
| 2026-11-28 | Piazza Verdi: anello di città bassa (OSM reale, 400 m) e di colline compresse (DEM fino a 9 km in 400-800 m, 500 m verso la Morin) con distanza di taglio per pezzo, invece di spostare T | Nulla visibile dalla passeggiata (margine ≥ 126 m oltre il taglio) e orizzonte reale da dentro; spostare T avrebbe richiesto di rifare la posa di Verdi e i teletrasporti |
| 2026-11-28 | Baracchino del noleggio di Gino **a terra nella fascia palme** (varco X 22,2-26,6, di fronte a Gianni oltre il camminamento), non su un secondo pontone | Unico varco libero della fascia fra X 18 e 70 m; l'acqua X 20-60 è delle zone di comparsa dei mezzi; tinta verde e posizione a terra lo distinguono da Gianni |
| 2026-11-28 | Noleggio solo dal menu di Gino; i punti noleggio vecchi spenti e nascosti (non cancellati); popup di Gino scollegato | Un solo punto di noleggio, come il negozio di Gianni; il popup e il menu insieme si sarebbero sovrapposti; logica di pagamento/spawn unica in `vehicle_rental.verse` |
| 2026-11-28 | Minimappa: 3 controller della mappa (principale 973 m automatico; Verdi e Garibaldi attivati entrando nella zona, priorità 10) invece della cattura predefinita di Fortnite | Senza controller la mappa era un quadrato di 7 km a 3,4 m/px con golfo vuoto e zone a teletrasporto non catturate (log del client); §63 |
| 2026-11-28 | Golfo a sud di Mirabello (X −171..341 · Y 310..557 m) riempito con un device Acqua V2 e un fondale semplice (cubo di motore scalato) | Vuoto azzurro sulla mappa e dal piazzale di Mirabello; zona oltre le barriere, solo visiva |
| 2026-11-28 | Colline NE **inclinate** (pitch 0,0229°, Z +159,2) invece che abbassate in blocco, in attesa della correzione della mesh | Abbassare di 25 cm avrebbe sommerso ~2,4 ha di terra al Molo Garibaldi; l'inclinazione toglie 25-35 cm sul viale e 0 a X 1200 m; §64 |
| 2026-11-28 | Cartello del varco Verdi: una riga "PIAZZA VERDI" senza frecce | Il cartellone non accetta a capo ed è a due lati (una freccia laterale si invertirebbe dal retro) |
