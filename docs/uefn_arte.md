# Arte v2 in UEFN (banchina, palme, pavimentazione)

Data: 2026-11-19 · Agente: uefn-builder · Livello: `/705655d7-c848-4957-8e94-8a1c399ddeea/LasPezia_Island` (salvato)
Coordinate in XYZ nativo Unreal (X avanti, Y destra, Z su). L'editor mostra LUF: Left = −Y, Up = Z, Forward = X.
Regola Blender → UE: UE = (B_X·100, −B_Y·100, B_Z·100), yaw UE = −rotZ Blender (`docs/scala.md`).
Stato del blockout, dell'acqua e dei device: `docs/uefn_blockout.md`.

## 1. Asset importati

Radice contenuti: `/705655d7-c848-4957-8e94-8a1c399ddeea/LaSpezia/Arte/` (Esplora contenuti: `LaSpezia/Arte`).
Import con `StaticMeshToolset.ImportFile` (`bCombineMeshes=true`, materiali e texture embedded attivi).

| Asset | Cartella | Tri LOD0 / LOD1 / LOD2 | Bbox locale (uu) | Convessi (= UCX) | Slot materiali |
|---|---|---|---|---|---|
| `SM_Banchina_Mod4m` | `Arte/Banchina` | 276 / 138 / 40 | X 0..400 · Y −55..0 · Z −300..0,19 → **400 × 55 × 300** | 1 (1 UCX) | `MI_Banchina_Ciglio`, `MI_Banchina_Paramento` |
| `SM_Banchina_Bitta` | `Arte/Banchina` | 970 / 484 / 144 | X ±20 · Y ±20 · Z −1,2..45,4 → **40 × 40 × 46,6** | 1 (1 UCX) | `MI_Banchina_Ghisa` |
| `SM_Banchina_Scaletta` | `Arte/Banchina` | 736 / 368 / 110 | X ±27,5 · Y −34,5..16 · Z −285..48,7 → **55 × 50,5 × 333,7** | 3 (3 UCX) | `MI_Banchina_Ghisa` |
| `SM_Morin_PalmaA` | `Arte/Palme` | 8.480 / 3.588 / 1.000 | X −458..544 · Y −490..520 · Z 0..1200 → **1002 × 1010 × 1200** | 1 (1 UCX, solo tronco) | `MI_Morin_PalmaA_Tronco`, `MI_Morin_PalmaA_Fronde` |

- Tutti i valori coincidono con quelli attesi entro 1 uu. Triangoli identici al report di blender-artist.
- Lato città del modulo = UE −Y (Blender +Y → UE −Y): verificato, il modulo va da Y origine a Y origine −55.
- La scaletta sporge 16 uu verso il mare (UE +Y) e ha i maniglioni 34,5 uu verso la città.
- Collisione: **Use Simple Collision As Complex** sui 4 asset (prima era Project Default). Così anche le query complesse
  (telecamera, proiettili) usano solo gli UCX: niente collisione per-poligono, chioma della palma senza collisione.
  Trace semplice e complessa danno risultati identici (vedi §4).
- Soglie LOD (screen size) 1,0 / 0,2 / 0,08, quelle di default dell'import. MinLOD 2 su Low e Medium (default UEFN), lasciato:
  sui preset bassi si vede il LOD2.
- **Nanite: spento su tutti e 4.** Motivi: banchina, bitta e scaletta hanno meno di 1k tri, quindi Nanite non porta vantaggi
  e i LOD scritti a mano funzionano meglio. La palma ha fronde masked su card, che con Nanite passano dal raster programmabile
  (overdraw costoso) e perderebbero i LOD fatti da blender-artist. Si rivaluta solo per il ponte (fino a 120k tri).

### LOD: problema di `import_lod` e soluzione
`StaticMeshEditorSubsystem.import_lod` (unico modo per importare un FBX come LOD di una mesh esistente) **non applica la Lcl Rotation −90°**
che `morin_export.py` scrive nei nodi. LOD1 e LOD2 arrivavano ruotati di 90° (LOD2 del modulo X 0..56 · Y 0..400 invece di
X 0..400 · Y −55..0): da lontano il ciglio appariva "a trattini" trasversali.
Soluzione applicata: ogni file `_LOD1`/`_LOD2` importato con `ImportFile` (che applica la rotazione) come asset temporaneo,
poi `set_lod_from_static_mesh(dest, lod, tmp, 0)`, rimappatura delle sezioni sugli slot originali (la copia aggiungeva slot
duplicati con WorldGridMaterial) e rimozione degli slot in più. Gli 8 asset temporanei (`LaSpezia/Arte/_TmpLOD`, creati in questo
task, nessun referencer) sono stati eliminati. Verificato: bbox di LOD0/1/2 coincidenti, sezioni dei LOD sugli slot giusti.
Il LOD2 del modulo sborda di 3 cm verso il mare e 4 cm verso la città (Y −59,4..+3,2): artefatto della decimazione, invisibile a distanza.

## 2. Texture

24 texture 2048 × 2048 (verificato con `GetSize`).

| Gruppo | Cartella | Origine | Impostazioni |
|---|---|---|---|
| `T_Banchina_{Ciglio,Paramento,Ghisa}_D`, `T_Morin_PalmaA_{Tronco,Fronde}_D` | Arte/Banchina, Arte/Palme | embedded negli FBX | sRGB, Default |
| `..._N` (stessi 5) | idem | `blender/textures/` (gli FBX contengono solo le diffuse) | **Normalmap**, sRGB off, nessun flip del verde (DirectX) |
| `..._ORM` (stessi 5) | idem | `blender/textures/` | **Masks**, sRGB off |
| `T_Pav_{Lastre,Cubetti,Fascia}_{D,N,ORM}` | Arte/Pavimentazione | `blender/textures/` | D sRGB; N Normalmap; ORM Masks |

`T_Morin_PalmaA_Fronde_D` è RGBA (alfa delle fronde, PNG color type 6): usato come opacity mask.

## 3. Materiali

Cartella `Arte/Materiali`: tre master con parametri, tutti con *Used with Instanced Static Meshes* e *Used with Nanite*.

| Master | Tipo | Grafo |
|---|---|---|
| `M_Morin_Master_PBR` | Opaco | UV0 × `UV_Tiling` → BaseColor × `Tinta`; Normal (tangente); ORM: R → AO, G × `Roughness_Mult` → Roughness, B → Metallic |
| `M_Morin_Master_PBR_Masked` | **Masked, Two Sided**, clip 0,33 | come sopra + alfa della BaseColor → Opacity Mask |
| `M_Morin_Master_Pav` | Opaco, normale in spazio mondo | UV in **coordinate mondo** / (`Tile_m` × 100): XY sulle facce orizzontali, (X+Y, Z) su quelle verticali; normal map applicata solo sulle facce orizzontali (sulle verticali la normale del vertice). Non dipende dalle UV della mesh |

Material instance (prefisso `MI_`, standard UE per le istanze; i master hanno `M_`):

| Istanza | Master | Texture | Parametri |
|---|---|---|---|
| `MI_Banchina_Ciglio` / `_Paramento` / `_Ghisa` | PBR | T_Banchina_*_D/N/ORM | — |
| `MI_Morin_PalmaA_Tronco` | PBR | T_Morin_PalmaA_Tronco_* | — |
| `MI_Morin_PalmaA_Fronde` | PBR_Masked | T_Morin_PalmaA_Fronde_* | — |
| `MI_Pav_Lastre` / `MI_Pav_Cubetti` | Pav | T_Pav_*_* | `Tile_m` 3,2 |
| `MI_Pav_Fascia` | Pav | T_Pav_Fascia_* | `Tile_m` 1,0 |

I materiali creati dall'import FBX (`M_Banchina_Ciglio`, `M_Banchina_Paramento`, `M_Banchina_Ghisa`, `M_Morin_PalmaA_Tronco`,
`M_Morin_PalmaA_Fronde`: solo diffusa) non sono più usati dalle mesh. Restano nel progetto: si possono eliminare con conferma.

**Costo.** `MaterialCostToolset.GetCost` non misura: manca il percorso del Mali Offline Compiler
(*Editor Preferences > Material Editor > Offline Shader Compilers*), azione dell'utente. Lo skill `MaterialCostOptimizationSkill`
restituisce istruzioni vuote. Ripiego: `MaterialToolset.GetStatistics` (piattaforma di valutazione ES3.1):

| Materiale | Istr. pixel | Istr. vertex | Campionatori | Campioni pixel |
|---|---|---|---|---|
| `M_Morin_Master_PBR` (e MI) | 213 | 289 | 3 | 3 |
| `M_Morin_Master_PBR_Masked` (e MI fronde) | 219 | 289 | 3 | 3 |
| `M_Morin_Master_Pav` (e MI) | 213 | 284 | 3 | 6 (conteggio del percorso mobile) |
| confronto: `M_Blockout_Pietra` | 186 | 284 | 0 | 3 |
| confronto: `M_Banchina_Ciglio` (dall'FBX, sola diffusa) | 189 | 289 | 1 | 1 |

Circa +15 % di istruzioni rispetto al blockout, per un PBR completo con 3 texture: costo contenuto. Una sola permutazione
per master, perché non ci sono static switch.

## 4. Attori posati (cartelle Outliner `Arte/Banchina`, `Arte/Palme`)

Ogni gruppo è un `Actor` con un `HierarchicalInstancedStaticMeshComponent` (Static, profilo `FortStaticMesh`), come le palme
segnaposto del blockout. Attori in (0,0,0).

**Retta del ciglio.** Il ciglio del blockout non è a Y −8000 fisso: segue la coastline OSM (Y 80,5 → 79,1 m).
Misurata con 30 line trace a Z −50: **Y = −8044,16 + 0,0021664·X** (yaw 0,1241°, residuo < 0,05 uu) da X ≈ 1920 a 25000.
Prima di X 1920 c'è lo smusso a 45° verso il molo del ponte. I moduli seguono questa retta **8 uu più verso il mare**
(Y = −8036,16 + 0,0021664·X): il paramento del modulo rientra di 6 cm sotto il ciglio, quindi così copre la faccia verticale grigia
del blockout (2 cm di margine). In questo tratto il ciglio sta tra Y −8032 e −7983, a non più di 3,6 cm dalla quota OSM.

**Quota.** La faccia superiore del modulo è inclinata e ha piccoli dislivelli fra i blocchi (da −2,7 a +0,2 cm). Per non
compenetrare il pavimento del blockout (Z 0) né fare z-fighting, i moduli stanno a **Z +2,5**. La collisione del ciglio è a Z 2,0,
quindi il gradino col pavimento è di 2 cm. Quando arriverà la mesh di pavimentazione l'offset va tolto.
**Aggiornamento 2026-11-19 (kit pavimentazione, §11):** offset tolto. Moduli a Z 0, bitte a Z −1,2, scalette a Z −1,3; collisione del ciglio a Z −0,5.

| Attore | Mesh | Istanze | Posizioni chiave |
|---|---|---|---|
| `Arte_Banchina_Moduli` | SM_Banchina_Mod4m | **58** | origine prima istanza (1920, −8032,0, 2,5), ultima (24720, −7982,6, 2,5), passo 400 lungo la retta, yaw 0,1241°. Copertura X 1920..25120 (l'ultimo modulo sporge 1,2 m oltre la fine del pavimento, dentro `Barriera_FineBlocco`, non raggiungibile) |
| `Arte_Banchina_Bitte` | SM_Banchina_Bitta | **18** | X 2600..23000 ogni 1200 (12 m), centro 30 uu dal ciglio verso la città (Y = retta − 30), Z 1,3, yaw 0,1241°. L'ultima bitta è a 7,5 m dagli spawn pad (X 23751) |
| `Arte_Banchina_Scalette` | SM_Banchina_Scaletta | **4** | X 4400, 9200, 14000, 18800 (passo 48 m, sempre a metà fra due bitte); Y −8026,6 / −8016,2 / −8005,8 / −7995,4; Z 1,2. La più vicina agli spawn pad è a 49,5 m |
| `Arte_Palme_PalmaA` | SM_Morin_PalmaA | **53** | posizioni di `exports/blockout/palme_posizioni.csv` (filari a Y −9260 e −9960), yaw casuale 0-360°, scala uniforme 0,9-1,1 (seme 20261119) |

Palme segnaposto: `Blockout_Palme_HISM` **non cancellato**. Spostato a Z −10000, *nascosto in gioco*, collisione disattivata,
cartella Outliner `Blockout/Sostituiti`.

### Verifiche con line trace (semplice e complessa identiche)
- Modulo: top a Z 2,0 (X 10000, Y −8030 e −8060); faccia lato mare a Z −50 su Y −8014,5 (X 10000), −7982,4 (X 24800), −8031,8 (X 2000),
  cioè sul ciglio.
- Bitta (X 5000): fianco a 16,8 uu dal centro, sommità Z 47,1. È alta 0,47 m, oltre il gradino massimo di 0,40 m:
  si salta, non si scavalca camminando (come previsto in `ref/banchina.md` §5).
- Scaletta (X 9200): pioli colpiti a Y −8000,2 da mare (Z −50), maniglione colpito a Z 30.
- Palma 0 (1200, −9260): tronco colpito a Z 100 (raggio 39 uu) e a Z 700; **nessun impatto a Z 1000 e 1100 nella chioma**.

## 5. Pavimentazione sul blockout

Le UV di `SM_Blockout_Passeggiata` sono tutte (0,0) (lette dalla mesh description): un materiale basato su UV non si può applicare.
Il master `M_Morin_Master_Pav` proietta invece in coordinate mondo. Provato a vista: sulle facce orizzontali nessuna deformazione,
con le lastre a scala corretta (lati lunghi trasversali alla passeggiata); sulle facce verticali (molo, cordolo) la proiezione
(X+Y, Z) evita le strisce stirate.

**Come è applicato (dal 2026-11-19, 06:14 UTC).** `MI_Pav_Lastre` è assegnato allo slot `M_Blockout_Pietra` (indice 1) di una **copia
dell'asset**, `LaSpezia/Blockout/SM_Blockout_Passeggiata_Arte` (duplicata da `SM_Blockout_Passeggiata`: stessa geometria, 121 tri,
bbox X −1230..25000 · Y −11800..8980 · Z −300..150, stessa collisione). L'attore `Blockout_Passeggiata` punta alla copia e **non ha più
override**. L'asset originale non è stato toccato: per tornare indietro basta ripuntare l'attore a `SM_Blockout_Passeggiata`.
Line trace semplici e complesse su corsia, fascia palme e molo: impatto a Z 0 su `Blockout_Passeggiata`, come prima.
Render: `docs/qa/uefn_arte_v2_lastre_asset.png`.
Limite noto: lo slot Pietra copre anche la fascia delle palme (Y −8900..−10200), che oggi mostra lastre invece dei cubetti.

### Problema risolto: lastre invisibili in sessione (grigio del blockout)
- **Sintomo** (prova dell'utente, sessione `@3` delle 06:04 UTC): in gioco il pavimento era il grigio di `M_Blockout_Pietra`; in editor si vedevano le lastre.
- **Causa:** l'override era **solo in memoria**. Il pacchetto OFPA dell'attore
  (`__ExternalActors__/LasPezia_Island/4/ZR/QVW7OHB54ZLHC2SCCL2SYW.uasset`) su disco era fermo al **18-11 22:19 UTC** e non conteneva
  né `MI_Pav_Lastre` né `OverrideMaterials`, mentre l'editor non lo segnava come modificato: il materiale era stato impostato con una
  chiamata che non marca il pacchetto come "dirty", quindi `save_dirty_packages` lo ha saltato. Sessioni e push cuociono i pacchetti
  salvati, quindi il client ha ricevuto l'attore senza override. Tutti gli altri attori toccati (moduli, bitte, scalette, palme, acqua,
  segnaposto) erano salvati alle 05:55: per questo in gioco funzionavano.
- **Escluso il materiale:** nel log del client delle sessioni `@3` e `@4` nessun errore o avviso `LogMaterial` sui contenuti del progetto
  (solo avvisi Nanite su materiali di Epic) e nessun materiale di default al loro posto. La libreria shader del progetto è passata da
  **47 shader** (`@3`, master Pav non referenziato da nessun pacchetto salvato, quindi non cotto) a **51** (`@4`, dopo la correzione).
- **Verifica del salvataggio:** dopo la correzione il pacchetto dell'attore è stato riscritto (06:13:59 UTC) e contiene il riferimento
  a `SM_Blockout_Passeggiata_Arte`; l'asset copia (06:13:38 UTC) contiene `MI_Pav_Lastre`. Nessun pacchetto rimasto da salvare.
- **Push:** `PushChanges` sulla sessione già aperta (nessuna nuova sessione). Cottura `@4` server e client "a success" alle 06:15 UTC.
- **Regola per il futuro:** dopo ogni modifica via Python a un attore fare `actor.modify()`/`component.modify()` (o una
  `ScopedEditorTransaction`) prima di cambiare proprietà, e controllare che il file `.uasset` del pacchetto OFPA abbia la data nuova.
`MI_Pav_Cubetti` e `MI_Pav_Fascia` sono pronti per le mesh di pavimentazione di blender-artist.

## 6. Acqua

Il device `Acqua_Golfo_Device` è stato spostato da Z −534 a **Z −484**; il `BP_FortWaterBodyCubeVolume_C` figlio lo segue.
- Superficie (`WaterSpline`) a **Z −100** (prima −150); fondo a Z −484; profondità invariata 384 uu (Altezza 1 unità). Pianta invariata
  (X −17100..34100, Y −11954..31054).
- Il ciglio è a 1,0 m sull'acqua (1,025 m con l'offset): coincide col modulo, che ha la fascia bagnata/alghe fra Z −1,6 e −0,7.
- Le barriere (base Z −700) restano sotto il fondo dell'acqua (Z −484). Paramenti del modulo e del blockout scendono fino a Z −300,
  sotto la superficie.
- Sotto il ponte e davanti alla testata di Mirabello l'acqua è continua: la pianta del volume non cambia e il render
  `uefn_arte_v2_acqua_mirabello.png` non mostra buchi.

## 7. Linea di vista e render

- Trace dalla partenza (24000, −8450, 180) alle due antenne a Z 1000/2000/3000: tutte colpiscono `Blockout_Ponte` a 18-65 uu
  dal bersaglio. Le fronde non hanno collisione, quindi è stato fatto anche un controllo geometrico: sfera di chioma
  r 5,2 m × scala a Z 10 m × scala per ognuna delle 53 palme. La chioma più vicina resta a **6,7 m** dalle linee di vista,
  perché la vista verso il ponte va verso il mare (+Y) mentre i filari sono dal lato città.
- Render 1024 px con ombre (`docs/qa/`):
  - `uefn_arte_v2_partenza.png`: dalla partenza verso il ponte (yaw 148), antenne visibili, bitte sul ciglio, lastre.
  - `uefn_arte_v2_ciglio.png`: dettaglio dal mare di ciglio, paramento, bitta e scaletta (X ≈ 9200) con le palme dietro.
  - `uefn_arte_v2_filare.png`: altezza occhi lungo la corsia verso il ponte, filare a destra.
  - `uefn_arte_v2_filare_alto.png`: vista alta dal mare sul filare e sul ciglio continuo (dopo la correzione dei LOD).
  - `uefn_arte_v2_ponte.png`: dalla corsia (X 9000) verso il ponte, bitta in primo piano.
  - `uefn_arte_v2_molo.png`: molo e facce verticali con la pavimentazione proiettata.
  - `uefn_arte_v2_acqua_mirabello.png`: acqua a −1 m sotto il ponte e davanti alla testata.

## 8. Memoria e dimensioni

- **Project Size** (`ValkyrieProjectSize.fetch_project_size_stats`): riporta l'**ultima versione cotta e inviata**, cioè solo il blockout,
  531 KB in download e 518 KB in upload. L'arte nuova entra nel conteggio solo dopo una sessione o un push, che in questo task non si
  potevano avviare. Limiti letti (`fetch_project_limits`): memoria di pubblicazione 314.572.800 byte (300 MiB), download 400 MiB,
  upload 2 GiB, 20.480 file.
- Su disco: `Content/LaSpezia/Arte` = **103 MB** (non cotto, comprende i dati sorgente delle texture). Tutto `Content` ≈ 104 MB.
- Stima della memoria texture a piena risoluzione: 8 normal BC5 da ~5,3 MiB, 7 diffuse BC1 da ~2,7 MiB più le fronde BC3 da ~5,3 MiB,
  8 ORM BC1 da ~2,7 MiB, tutte con i mip. Totale **≈ 88 MiB**, di cui ≈ 67 MiB referenziati dal livello (Cubetti e Fascia
  non sono ancora usati). Le mesh pesano poco: 4 asset, meno di 11k tri al LOD0.
  Da rileggere con Project Size e Memory Calculation dopo la prossima sessione.

## 9. Salvataggio, validazione, log
- `save_dirty_packages`: nessun pacchetto rimasto da salvare.
- `ValidateAssets` su 44 asset di `LaSpezia/Arte` + mappa: 45 controllati, 45 validi, 0 errori, 0 avvisi. `EditorValidatorSubsystem`
  sui 7 attori toccati: tutti VALID.
- Log: gli errori `AssetReferenceRestrictions` ("riferimento a un pacchetto non salvato") delle 05:49-05:50 erano transitori
  (texture appena importate e non ancora salvate); dopo il salvataggio la validazione è pulita. Gli avvisi "missing usage flag Nanite"
  sulle MI venivano dal render delle anteprime (nessuna mesh è Nanite): flag attivato sui master. Restano avvisi di geometria
  su Bitta e Scaletta (vedi §10).

## 10. Problemi aperti
1. **(blender-artist)** `SM_Banchina_Bitta` e `SM_Banchina_Scaletta`: "normali e bi-normali quasi nulle", e sulla scaletta anche
   "basi tangenti degeneri" (MikkTSpace). Probabili triangoli degeneri o vertici duplicati: da pulire in Blender.
2. **(blender-artist)** Per i LOD conviene esportare i file `_LOD1/_LOD2` con la rotazione −90° **applicata ai vertici** (senza
   Lcl Rotation nel nodo), così un futuro `import_lod` diretto funziona. Oggi c'è il giro con gli asset temporanei (§1).
3. **(blender-artist)** Testata/angolo del ciglio: a X 1920 l'estremità del primo modulo resta a vista verso lo smusso a 45°
   del blockout; a X 25120 l'ultimo modulo finisce nel vuoto (dietro la barriera). Serve il pezzo d'angolo già in PLAN.
4. ~~**(blender-artist)** Mesh di pavimentazione~~ → kit v1 posato il 2026-11-19 (§11). Testo originale: la fascia delle palme oggi mostra lastre (slot Pietra unico del blockout, ora sulla copia
   `SM_Blockout_Passeggiata_Arte`). Con la mesh dedicata si ripunta l'attore e si toglie l'offset Z +2,5 dei moduli.
5. **(utente)** Impostare il percorso del Mali Offline Compiler per avere `GetCost`.
6. **(qa-tester, in sessione)** Palme e bitte HISM visibili e solide in gioco; risalita dalle scalette; nuoto con l'acqua a −1 m;
   rilettura di Project Size e memoria dopo la cottura.
7. I materiali `M_Banchina_*`/`M_Morin_PalmaA_*` creati dall'import FBX non sono usati: si possono eliminare (serve conferma).

## 11. Kit pavimentazione v1 (2026-11-19, 10:10-10:25 UTC)

Sorgenti: `exports/pavimentazione/*.fbx`, posizioni `exports/pavimentazione/pav_posizioni.csv`, blockout `exports/blockout/SM_Blockout_Passeggiata_Pav.fbx`.

### Import
`StaticMeshToolset.ImportFile` con **materiali e texture disattivati** (`bImportMaterials=false`): gli slot arrivano col nome del materiale
Blender e WorldGridMaterial; **nessuna texture né materiale duplicato creato** (le 2048 incorporate negli FBX non sono state importate).
L'import genera 3 LOD automatici su ogni mesh: rimossi con `RemoveLods` prima di mettere quelli manuali.
Nanite spento (`nanite_settings.enabled = False`; nota: `IsNaniteMesh` risponde True anche sugli asset banchina, noti come non Nanite: non è affidabile).
**Use Simple Collision As Complex** su tutti.

| Asset | Cartella | Tri LOD0/1/2 | Bbox locale (uu) | Convessi | Slot → MI |
|---|---|---|---|---|---|
| `SM_Pav_Camminamento_4m` | Arte/Pavimentazione | 2 (nessun LOD, deroga) | X 0..400 · Y −870..−54 · Z 0 | 1 (Z −30..0) | Lastre → `MI_Pav_Lastre` |
| `SM_Pav_FasciaPalme_9m` | Arte/Pavimentazione | 50 (nessun LOD, deroga) | X 0..900 · Y −10200..−8915 · Z 0 | 1 (Z −30..0) | Cubetti → `MI_Pav_Cubetti`, Fascia → `MI_Pav_Fascia` |
| `SM_Pav_Cordolo_9m` | Arte/Pavimentazione | 76 / 26 / 18 | X 0..900 · Y −8915..−8845 · Z −15..3 | 2 (striscia Y −8885..−8845 top 1,2; cordolo Y −8915..−8885 top 3,0) | Fascia → `MI_Pav_Fascia` |
| `SM_Pav_Aiuola` | Arte/Pavimentazione | 64 / 26 / 18 | X ±110 · Y ±110 · Z −3..6 | 1 (top 4,5) | Fascia → `MI_Pav_Fascia`, Terra → `MI_Pav_Terra` |
| `SM_Morin_Panchina` | Arte/Pavimentazione | 240 / 104 / 32 | X ±110 · Y ±25 · Z 0..45 | 1 (top 45) | Fascia → `MI_Pav_Fascia` |
| `SM_Blockout_Passeggiata_Pav` | Blockout | 128 | X −1230..25000 · Y −11800..8980 · Z −300..150 | **13** (= 13 oggetti UCX nell'FBX) | Pietra → `MI_Pav_Lastre`, Verde → `M_Blockout_Verde` |

Triangoli e bbox coincidono col report di blender-artist. Soglie LOD 1,0 / 0,2 / 0,08 (come la banchina). MinLOD Low/Medium:
2 sui tre asset con LOD (default UEFN), **0** su camminamento, fascia e blockout (con un solo LOD il valore 2 dava un avviso di validazione).

**LOD.** `import_lod` diretto (file `_LOD1/_LOD2` con rotazione applicata ai vertici) ha dato LOD **ruotati di +90°**
(cordolo LOD1 X 8845..8915 · Y 0..900; panchina LOD1 X ±25 · Y ±110). La rotazione nei vertici non basta: `import_lod` non applica
la conversione d'assi di `ImportFile`. Corretto col metodo del §1: `ImportFile` in `Arte/_TmpLOD` + `set_lod_from_static_mesh(..., reuse_existing_material_slots=True)`
dopo aver messo sugli slot dei temporanei le stesse MI. Verificato: bbox dei LOD1/LOD2 identici al LOD0, vertici dei LOD contenuti
in quelli del LOD0 (cordolo LOD1 100 %), sezioni sugli slot giusti, nessuno slot in più. I 6 temporanei (creati in questo task,
nessun referencer) e la cartella `_TmpLOD` sono stati eliminati.

**Blockout, UCX.** Nell'FBX ci sono 13 oggetti `UCX_SM_Blockout_PassPav_*` (Aiuole 6, Lastra 4, Molo 2, SiepeLimite 1), non 17: in UEFN 13 convessi.
Il convesso del tratto X 1020..1920 resta con la faccia a **Z 0** anche dove la mesh è ribassata a −15 (X 975..1920, Y −8845..−10200):
innocuo, perché lì sopra ci sono fascia e cordolo con collisione a Z 0 / +1,2 / +3, ma è un'incoerenza da segnalare a blender-artist.
Avvisi di import su `SM_Blockout_Passeggiata_Pav`: "basi tangenti degeneri" e "normali/bi-normali quasi nulle" (MikkTSpace).

### Texture e materiali
- `T_Pav_Terra_D` (sRGB), `_N` (Normalmap, sRGB off, nessun flip), `_ORM` (Masks, sRGB off), 2048 × 2048, da `blender/textures/`.
- `MI_Pav_Terra` su `M_Morin_Master_Pav`, `Tile_m` 2,0.
- **Tinta lastre.** Il master ha già il parametro vettoriale `Tinta` (moltiplica la BaseColor): nessuna modifica al master.
  Misure (media sRGB, lette con Blender in background): texture `T_Pav_Lastre_D` 191/189/180 (albedo lineare 0,52/0,49/0,43);
  `passegiata_1.png` (zona del pavimento, cielo coperto) 194/189/182; `pav_1.png` (sera, ombra) 143/143/144.
  L'albedo era troppo alto per una pietra grigia e con la luce delle 18 virava al rosa/malva. `MI_Pav_Lastre.Tinta` = **(0,60; 0,56; 0,48)**:
  albedo medio ≈ 0,31/0,28/0,20 lineare, grigio-bruno. Provata prima (0,60; 0,60; 0,63): più scura ma ancora fredda/violacea.
  Confronto: `docs/qa/uefn_pav_v1_lastre_prima.png` / `uefn_pav_v1_lastre_dopo.png` (stessa camera, X 100 m).
  La tinta vale anche per il blockout (`SM_Blockout_Passeggiata_Pav`, slot Pietra), quindi per molo e tratto X < 9,75 m.

### Posa (cartella Outliner `Arte/Pavimentazione`)
Attori ottenuti duplicando `Arte_Banchina_Moduli` (stessa struttura: `Actor` + `HierarchicalInstancedStaticMeshComponent`, Static,
profilo `FortStaticMesh`), in (0,0,0), istanze dal CSV.

| Attore | Mesh | Istanze | Note |
|---|---|---|---|
| `Arte_Pav_Camminamento` | SM_Pav_Camminamento_4m | **58** | X 1920..24720, Y −8032,0..−7982,61, Z 0, yaw 0,1241° (come i moduli banchina) |
| `Arte_Pav_FasciaPalme` | SM_Pav_FasciaPalme_9m | **27** | X 975 + 900·k (ultima 24375, copre fino a 25275), Y 0, yaw 0 |
| `Arte_Pav_Cordolo` | SM_Pav_Cordolo_9m | **27** | come la fascia |
| `Arte_Pav_Aiuole` | SM_Pav_Aiuola | **53** | ai piedi delle 53 palme (Y −9260 e −9960) |
| `Arte_Pav_Panchine` | SM_Morin_Panchina | **4** | X 34,5 / 43,5 / 52,5 / 61,5 m, Y −9340 |

Contemporaneamente: `Arte_Banchina_Moduli` Z 2,5 → **0**, `Arte_Banchina_Bitte` 1,3 → **−1,2**, `Arte_Banchina_Scalette` 1,2 → **−1,3** (tutte le istanze).
`Blockout_Passeggiata` (FortStaticMeshActor) ora usa **`SM_Blockout_Passeggiata_Pav`**, nessun override; `SM_Blockout_Passeggiata` e `_Arte` restano nel progetto.
Ogni modifica preceduta da `modify()` su attore e componente dentro `ScopedEditorTransaction`. Nota: `unreal.Rotator(a, b, c)` è (roll, pitch, yaw):
la prima posa del camminamento aveva lo yaw finito nel pitch, corretta subito con argomenti nominati (verificato: roll 0, pitch 0, yaw 0,1241).

**Salvataggio.** 20 pacchetti salvati (6 mesh, MI e 3 texture, 9 pacchetti OFPA, 1 external object); tutti i `.uasset` OFPA degli attori toccati
hanno data 10:17:26-27 UTC; quello di `Blockout_Passeggiata` (`4/ZR/QVW7OHB54ZLHC2SCCL2SYW.uasset`) contiene il riferimento a
`SM_Blockout_Passeggiata_Pav`, quello del camminamento a `SM_Pav_Camminamento_4m`. Poi salvati `MI_Pav_Lastre` (tinta) e i MinLOD. Nessun pacchetto sporco.

### Verifiche
Line trace (semplice e complessa identiche):

| Punto | Impatto |
|---|---|
| Camminamento (X 100/200 m, Y −84/−85 m) | Z 0, `Arte_Pav_Camminamento` |
| Raccordo ciglio/lastre: retta−54,5 e retta−56 | Z 0, camminamento; ciglio (retta−30/−50) Z −0,5, `Arte_Banchina_Moduli` |
| Striscia tattile (Y −88,55) | Z +1,2; cordolo (Y −88,85/−89,05) **Z +3,0**, uguale da X 9,8 a 108 m |
| Fascia palme (Y −96/−101,5 e sul filare) | Z 0, `Arte_Pav_FasciaPalme` (anche a X 15 m e 251 m) |
| Aiuola (terra e bordo) | Z +4,5 (un solo UCX: la terra visiva è a +2,5/+4, il bordo a +6) |
| Panchina | Z +45 |
| Oltre Y 102 | Z +40, siepe del blockout (invariata) |

Scansione a griglia 100 × 25 uu da X 9,8 a 250 m, dal ciglio a Y −101,95 m (circa 21.000 trace): **nessun buco**, nessun impatto sotto Z −1,
il blockout ribassato a −15 non è mai il primo impatto; il blockout a Z 0 è colpito solo nel tratto previsto X < 19,2 m, Y > −88,45 m.
Z-fighting: al raccordo X 9,75 m il blockout passa da Z 0 a −15 esattamente a X 975 (vertici letti dalla mesh), dove iniziano fascia e cordolo;
a Y 102 fascia (Z 0) e giardino del blockout si toccano solo lungo lo spigolo, senza facce sovrapposte. Nei render nessuno sfarfallio.
Linea di vista dalla partenza (24000, −8450, 180) alle antenne (−220, 8040) e (−370, 12860) a Z 10/20/30 m: tutte su `Blockout_Ponte`
a 25-52 uu dal bersaglio, **invariata**.

Render 1024 px con ombre (`docs/qa/`): `uefn_pav_v1_partenza.png` (partenza verso il ponte), `uefn_pav_v1_aiuole_alto.png` (vista alta su aiuole,
fasce e panchina), `uefn_pav_v1_ciglio.png` (ciglio dal mare con bitta, lastre, cordolo), `uefn_pav_v1_cordolo.png` (striscia tattile e cordolo),
`uefn_pav_v1_lastre_prima.png` / `_dopo.png` (tinta).

Validazione: `ValidateAssets` su 55 asset (`LaSpezia/Arte` + blockout nuovo + mappa): 55 validi, 0 errori, 0 avvisi (dopo la correzione dei MinLOD).
`EditorValidatorSubsystem` sui 10 attori Arte_* e `Blockout_Passeggiata`: VALID. Log dell'editor: nessun errore nuovo legato al progetto
(solo avvisi di import su tangenti del blockout e "LOD pattern mismatch" di Interchange sui nomi `_LOD1/_LOD2`, innocuo).

### Sessione e memoria
Sessione avviata (`StartSession`, Connected, cottura 10:21 UTC, lasciata aperta). Libreria shader del progetto: **51 shader** (come prima: nessun master nuovo).
Client: nessun avviso `LogMaterial` sui materiali del progetto.
**Project Size** (ultima versione cotta, v5 del 10:21:24): download **12.688.568 byte (12,1 MiB)**, upload 122.023.684 byte (116 MiB),
di cui texture 10,8 MB in download. Pavimentazione in download: texture circa 4,9 MB, mesh 44 KB, blockout nuovo 28 KB.
Limiti: memoria di pubblicazione 300 MiB, download 400 MiB. Project Size non dà la memoria; stima texture a piena risoluzione
con i mip: circa 99 MiB (88 + 10,7 delle 3 Terra), ora tutte referenziate dal livello. Il calcolo di memoria esatto resta da fare dal pannello dell'utente.

### Problemi aperti (pavimentazione)
1. **(blender-artist)** `import_lod` continua a ruotare i LOD di +90° anche con `bake_rotation`: o si accetta il metodo dei temporanei
   (funziona, documentato), o va provato un export dei LOD senza la rotazione −90°. Non bloccante.
2. **(blender-artist)** `SM_Blockout_Passeggiata_Pav`: UCX del tratto X 10,2-19,2 m non ribassato (vedi sopra); tangenti degeneri e normali quasi nulle.
   Nel brief si parlava di 17 UCX, nell'FBX sono 13.
3. **(blender-artist/utente)** Fascia e cordolo arrivano a X 252,75 m, 2,75 m oltre la fine del blockout (X 250): come l'ultimo modulo banchina,
   finiscono nella zona della `Barriera_FineBlocco`.
4. **(utente)** `MI_Pav_Cubetti` nei render appare violaceo/rosato come le lastre prima della correzione: da confrontare con le foto
   (stesso parametro `Tinta`). Non toccato perché fuori dal task.
5. Cordolo a +3 cm lasciato come richiesto ([S], in attesa di conferma dell'utente).
6. **(qa-tester)** Prova in sessione: percorrenza su cordolo, aiuole (+4,5) e panchine; nessun inciampo al raccordo ciglio (−0,5 cm).

## 12. Pavimentazione v2/v3 e arredi (2026-11-19, 11:27-11:45 UTC)

Sorgenti: `exports/pavimentazione/` (cordolo, fascia, aiuola, panchina), `exports/arredi/` (lampione, tombino),
**`exports/arredi/gazebo_v3/`** (gazebo; quello in `exports/arredi/` è la v2 superata). Posizioni `pav_posizioni_v3.csv` e `palme_posizioni_v3.csv`.
Ripresa del tentativo interrotto alle 11:16 UTC (finestra modale): nessun asset né attore cancellato.

### Metodo di import che funziona (sostituire il contenuto di un asset esistente)
1. **Import da zero con nome nuovo** in `LaSpezia/_Temp` con `StaticMeshToolset.ImportFile` (`bImportMaterials/bImportTextures=false`,
   `bCombineMeshes=true`): passa da `FbxFactory`, applica la conversione d'assi e porta gli UCX. Un file per LOD0, `_LOD1`, `_LOD2`.
   Controllo bbox e convessi su ogni temporaneo prima di usarlo.
2. Sugli slot dei temporanei e dell'asset di destinazione si mettono **le stesse MI** (stesso nome di slot).
3. Sull'asset esistente (stesso percorso, quindi HISM e riferimenti restano validi): `StaticMeshEditorSubsystem.remove_lods`, poi
   `set_lod_from_static_mesh(dest, i, tmp_i, 0, reuse_existing_material_slots=True)` per i = 0, 1, 2 (funziona anche sul LOD0).
4. Collisione: `dest.body_setup.set_editor_property('agg_geom', tmp.body_setup.agg_geom)` + `collision_trace_flag = CTF_USE_SIMPLE_AS_COMPLEX`.
   Verificato con `export_text()` (identico al temporaneo) e con line trace in editor.
5. `nanite_settings.enabled = False`, `set_lod_screen_sizes([1.0, 0.2, 0.08])`. Tutto dentro `ScopedEditorTransaction` con `modify()`.

**Da NON usare:** `AssetImportTask` senza factory esplicita (passa da Interchange: ignora `FbxImportUI`, ruota di 90°, perde gli UCX, ha messo
Nanite on sulla panchina); reimport/sostituzione con `FbxFactory` o `replace_existing` (può aprire la finestra modale che blocca l'editor e
lascia comunque la mesh ruotata); `import_lod` (ruota i LOD di +90°). `ImportFile` rifiuta nomi esistenti: per questo il giro dei temporanei.
`StaticMesh.post_edit_change()` non esiste in Python: non serve, `set_editor_property` notifica da solo.

### Asset (verificati in editor; bbox per LOD letta con GeometryScript dalla mesh sorgente di ogni LOD)
| Asset | Cartella | Tri LOD0/1/2 | Bbox (uu) | Convessi = UCX | Slot → MI |
|---|---|---|---|---|---|
| `SM_Pav_Cordolo_9m` | Arte/Pavimentazione | 74 / 24 / 20 | X 0..900 · Y −8915..−8845 · Z −15..15 (tutti i LOD) | 2 | Fascia → `MI_Pav_Fascia` |
| `SM_Pav_FasciaPalme_9m` | Arte/Pavimentazione | 36 (nessun LOD) | X 0..900 · Y −10200..−8915 · Z −15..15 | 1 | Cubetti → `MI_Pav_Cubetti`, Fascia → `MI_Pav_Fascia` |
| `SM_Pav_Aiuola` | Arte/Pavimentazione | 64 / 26 / 18 | X ±180 · Y ±150 · Z −3..2 (tutti) | 1 | Fascia, Terra → `MI_Pav_Fascia`, `MI_Pav_Terra` |
| `SM_Morin_Panchina` | Arte/Pavimentazione | 306 / 134 / 42 | X ±140 · Y ±25 · Z 0..45 (tutti) | 1 | Fascia → `MI_Pav_Fascia` |
| `SM_Morin_Lampione` | Arte/Arredi | 2.400 / 1.078 / 294 | X ±74 · Y ±19 · Z 0..482 (LOD1 Y ±18,1, LOD2 Y ±16,5: globi decimati) | 2 (base + fusto) | Ghisa → `MI_Morin_Ghisa`, Globo → `MI_Morin_Globo` |
| `SM_Morin_Tombino` | Arte/Arredi | 20 / 4 / 4 | X ±88,2 · Y ±30,2 · Z −1..0,4 (LOD1/2: due quad a Z 0,4, X ±87 · Y ±29) | 1 (Z −5..0) | Tombino → `MI_Morin_Tombino` |
| `SM_Morin_Gazebo` (v3) | Arte/Arredi | 2.570 / 1.392 / 432 | X ±200 · Y ±173,2 · Z 0..512 (tutti) | 16 | Ghisa, Fregio, Fascia → `MI_Morin_Ghisa`, `MI_Morin_Gazebo_Fregio`, `MI_Pav_Fascia` |

Tutti: Nanite off, Use Simple Collision As Complex, soglie LOD 1,0 / 0,2 / 0,08 (fascia: solo 1,0), MinLOD Low/Medium 2 (fascia 0),
sezioni di ogni LOD sugli slot giusti, numero di slot invariato.

### Texture e materiali
- `T_Morin_Tombino_D/N/ORM` 1024 × 1024 e `T_Morin_Gazebo_Fregio_D/N/ORM` 2048 × 512 (alfa nella D) in `Arte/Arredi`, da `blender/textures/`;
  N = Normalmap senza flip, ORM = Masks, sRGB off.
- `MI_Morin_Ghisa`: `M_Morin_Master_PBR` con `T_Banchina_Ghisa_*`, Tinta (0,42; 0,50; 0,60).
- `MI_Morin_Tombino`: `M_Morin_Master_PBR` con `T_Morin_Tombino_*`.
- `MI_Morin_Gazebo_Fregio`: `M_Morin_Master_PBR_Masked` (two-sided, clip 0,33) con `T_Morin_Gazebo_Fregio_*`.
- `MI_Morin_Globo`: **nuovo master `Arte/Materiali/M_Morin_Master_Emissivo`** (opaco; `Colore` → BaseColor, `Roughness`, `Colore × Emissivo` → Emissive;
  usage ISM e Nanite), perché i master PBR non hanno emissivo. MI: Colore (0,85; 0,85; 0,82), Emissivo 0,5, Roughness 0,3.
  Libreria shader del progetto in sessione: 51 → **55 shader**.
- **`MI_Pav_Cubetti.Tinta`** (1; 1; 1) → **(0,62; 0,58; 0,52)**. Misure (Blender in background, valori sRGB): `pav_palme.png` cubetti al sole
  181/166/157 e 190/178/171 (grigio-bruno caldo, R > G > B), texture `T_Pav_Cubetti_D` 92/93/95 (neutra, appena fredda): con la luce
  delle 18 il render virava al malva. Provata (0,80; 0,74; 0,58): troppo beige-arancio. Render `uefn_pav_v3_cubetti_prima.png` / `_dopo.png` (stessa camera).

### Posa (Outliner: `Arte/Pavimentazione`, `Arte/Palme`, nuova `Arte/Arredi`)
| Attore | Mesh | Istanze | Note |
|---|---|---|---|
| `Arte_Pav_Cordolo`, `Arte_Pav_FasciaPalme` | cordolo, fascia | 27 + 27 | posizioni invariate (X 975 + 900·k) |
| `Arte_Pav_Aiuole` | SM_Pav_Aiuola | **54** | dal CSV v3, Z 15 |
| `Arte_Pav_Panchine` | SM_Morin_Panchina | **13** | X 1650 + 1800·k, Y −9210, Z 15 |
| `Arte_Palme_PalmaA` | SM_Morin_PalmaA | **54** | `palme_posizioni_v3.csv`, Z 15; yaw/scala con `random.Random(20261119)` in ordine di CSV (`uniform(0,360)`, poi `uniform(0.9,1.1)`): stesso generatore di prima (prima palma −74,13° / 1,041) |
| `Arte_Arredi_Lampioni` (nuovo HISM) | SM_Morin_Lampione | **7** | X 1680 + 3600·k, Y −9285, Z 15 |
| `Arte_Arredi_Tombini` (nuovo HISM) | SM_Morin_Tombino | **8** | dal CSV, yaw 0 / −180 |
| `Arte_Arredi_Gazebo` (FortStaticMeshActor) | SM_Morin_Gazebo | 1 | (2550, −9300, 15), yaw 0 |

Nuovi HISM ottenuti duplicando `Arte_Banchina_Moduli` (Actor + HISM, profilo `FortStaticMesh`, attore in 0,0,0). Mobilità dei componenti di
aiuole e panchine portata da **Movable a Static** (come palme, moduli e arredi nuovi). Camminamento e banchina non toccati.

### Verifiche (line trace e sweep in editor, semplice = complessa)
- Cordolo a X 10/20/50/120/200/249 m: lastre Z 0 → striscia tattile +1,2 → cordolo **+15** → fascia +15: gradino 15 cm ovunque (< 40 cm).
- Inizio fascia: X 9,70 m blockout Z 0; X 9,80 m fascia +15 e striscia +1,2 (testata a X 9,75).
- Bordo Y 102: fascia +15 fino a Y −101,9; oltre, siepe del blockout a +40 (gradino 25 cm) o varchi dei giardini a Z 0 (gradino 15 cm in discesa).
- Aiuola: bordo e terra +17 (UCX top +2), fuori impronta fascia +15. Panchine +60 (top 45 + 15), larghezza ±25 verificata.
- Lampioni: fusto colpito a Z 100, 353 e 393 (UCX del fusto fino in cima); trace verticali a ±55 cm dal fusto (bracci e globi) colpiscono la fascia:
  **globi e bracci senza collisione**.
- Tombini a raso: UCX Z −5..0 locale, cioè a filo della fascia (+15); il trace vede la fascia.
- Gazebo: 6 colonne colpite a Z 150 (r ≈ 1,73 m) e plinti a Z 40 (r ≈ 1,80 m); 3 panchine interne +60; tetto da sopra Z 487 (convesso unico, Z mondo 303..487).
  Sweep di capsula r 32 / hh 75: giro attorno a r 2,3 / 2,6 / 3,0 m **nessun impatto** (la gronda è sopra la capsula); a r 3,3 m tocca le aiuole vicine
  (distanza netta 0,7 m, come da Blender). Entrata verso il centro **libera dai tre varchi a 30°, 150°, 270°**; dagli altri tre lati le panchine
  fermano la capsula a r 1,62 m, verso le colonne a r 2,12 m. Uscita dal centro libera dagli stessi tre varchi. Nessuna sovrapposizione iniziale
  in 6 punti interni; salto al centro fermato dal tetto con la testa a Z 303, nessun incastro.
- Palme: tronco colpito a Z 100, 400 e 700 su **54 / 54** (ventaglio di trace su ±3 m); chioma senza collisione (Z 1050 nessun impatto).
- Linea di vista dalla partenza (24000, −8450, 180) alle antenne a Z 10/20/30 m: `Blockout_Ponte` a 25-52 uu dal bersaglio, **invariata**.
  Distanza minima delle linee da lampioni e gazebo 11 m; margine minimo delle chiome (sfere r 5,2 m × scala) 6,85 m.
- Z-fighting: nessuna faccia complanare a vista (aiuole +0,8/+2 cm, tombino +0,4 cm; i 72 vertici del gazebo a Z 0 sono fondi di plinti e panchine,
  facce rivolte in basso). Nei render nessuno sfarfallio.

### Render (1024 px, ombre, `docs/qa/`)
`uefn_pav_v3_occhi.png` (altezza occhi dalle lastre verso panchina e lampione, confronto con `113500`), `uefn_pav_v3_alto.png` (vista alta della fascia),
`uefn_pav_v3_gazebo.png` (confronto `gazzebo2.png`), `uefn_pav_v3_dalponte.png` (dal molo del ponte: prime palme e gazebo), `uefn_pav_v3_partenza.png`
(antenne visibili), `uefn_pav_v3_cubetti_prima.png` / `_dopo.png`.

### Salvataggio, validazione, sessione
- Alle 11:35:50 UTC un `InternalPromptForCheckoutAndSave` non lanciato da questo agente (probabilmente "Salva tutto" dall'editor) ha salvato i pacchetti
  sporchi di quel momento (mesh già corrette, MI, texture, temporanei). Il resto (tinta cubetti, 7 pacchetti OFPA, 1 external object) è stato salvato con
  `save_dirty_packages` alle 11:40:49 UTC. Date dei `.uasset` controllate su disco; **nessun pacchetto sporco** rimasto.
- `ValidateAssets` su `LaSpezia/Arte` + mappa: 68 controllati, 68 validi, 0 errori, 0 avvisi. `EditorValidatorSubsystem` sui 9 attori Arte_Pav/Arredi/Palme: VALID.
  Log: nessun errore o avviso nuovo sul progetto (solo deprecazioni Python e avvisi di rete/EOS).
- `PushChanges` sulla sessione aperta: cottura v6 server e client completata (11:43:32 UTC). **Project Size v6**: download **13.647.813 byte (13,0 MiB)**,
  upload 124.950.798 byte (119 MiB); texture 11,4 MB in download, mesh 1,45 MB. I temporanei di `_Temp` non sono referenziati e non entrano nella cottura.

### Temporanei in `LaSpezia/_Temp` (non cancellati, per regola dell'utente; nessun referencer)
- Di questo task (19): `TMP3_SM_Pav_Cordolo_9m` (+`_LOD1`, `_LOD2`), `TMP3_SM_Pav_FasciaPalme_9m`, `TMP3_SM_Pav_Aiuola` (+2), `TMP3_SM_Morin_Panchina` (+2),
  `TMP3_SM_Morin_Lampione` (+2), `TMP3_SM_Morin_Tombino` (+2), `TMP3_SM_Morin_Gazebo` (+2, da `gazebo_v3`).
- Del tentativo interrotto (14): `TMP_SM_Pav_Cordolo_9m_LOD1/2`, `TMP_SM_Pav_Aiuola_LOD1/2`, `TMP_SM_Morin_Panchina_LOD1/2`, `TMP_SM_Morin_Lampione_LOD1/2`,
  `TMP_SM_Morin_Tombino_LOD1/2`, `TMP_SM_Morin_Gazebo_LOD1/2` (gazebo v2), `TMP_Test_Panchina_FFX_0`, `TMP_Test_Panchina_FFX_1`.
Si possono eliminare in blocco quando l'utente lo conferma.

### Problemi aperti
1. **(qa-tester)** Prova in sessione: gradino del cordolo, ingresso nel gazebo dai tre varchi, panchine, lampioni, palme alle posizioni nuove.
2. **(utente)** Tinta dei cubetti (0,62; 0,58; 0,52) da confermare a occhio; idem `MI_Morin_Globo` (emissivo 0,5, all'ora 18 quasi invisibile).
3. **(utente)** Pulizia di `_Temp` (33 asset) e dei vecchi `M_Banchina_*`/`M_Morin_PalmaA_*` non usati: serve conferma.
4. Siepe del blockout a +40 dietro la fascia (+15): gradino di 25 cm, salibile; da sostituire con la fascia verde vera.

## 13. Radice del molo v2 (2026-11-19, 18:05-18:15 ora locale)

Sorgenti: `exports/molo/` (32 FBX), posizioni `exports/molo/molo_posizioni_v1.csv`, texture `blender/textures/molo/`.
Controllo iniziale: nessun asset né attore con questi nomi in UEFN. Nessun attore esistente spostato, nascosto o cancellato.

### Metodo (variante del §12 per asset nuovi)
- LOD0 importati **direttamente con il nome finale** (`StaticMeshToolset.ImportFile`, materiali/texture off, combine on): il nome non esiste,
  quindi niente temporaneo per il LOD0. LOD1/LOD2 come `LaSpezia/_Temp/TMPM_<asset>_LOD1/2`, poi `set_lod_from_static_mesh`.
- **Nuova insidia:** ogni mesh importata con `ImportFile` arriva con **3 LOD generati automaticamente** e **MinLOD Low/Medium = 2**.
  Sempre `remove_lods` (anche sui pezzi unici), poi `set_lod_from_static_mesh` per LOD1/2, e reimpostare il MinLOD: su una mesh a 1 LOD
  il MinLOD 2 fa scattare l'avviso del validatore "valore minimo di LOD di 2 per Low non rientra nell'intervallo 0..0".
- Gli UCX arrivano con `ImportFile` anche sugli asset nuovi (convessi presenti subito, nessuna copia di `agg_geom` necessaria).
- Texture con `TextureToolset.ImportFile`: subito dopo l'import `blueprint_get_size_x()` di N/ORM restituisce 32 (segnaposto durante la
  ricompressione), poi 2048/1024 corretti. Le texture risultano già salvate all'import; per sicurezza ri-salvate con `save_asset(..., False)`.
- Nessuna mesh del kit usa il colore vertice (`morin_molo.py`): `ImportFile` va bene ovunque.
- Attori singoli duplicando `Arte_Arredi_Gazebo` (FortStaticMeshActor, profilo `FortStaticMesh`, Static), HISM duplicando
  `Arte_Arredi_Tombini` + `clear_instances()`; tutto in `ScopedEditorTransaction` con `modify()`.
- `line_trace_multi` si ferma al primo impatto bloccante: per vedere cosa c'è sotto un blockout usare `line_trace_single` con
  `actors_to_ignore` (il primo giro di verifica sembrava "edifici senza collisione": erano solo coperti dal blockout).
- Camera Blender → UE (`morin_molo.cameras()`: `fwd = (sin az, cos az)`): **yaw UE = atan2(cos az, −sin az)**; F1 az 199,7° → yaw **109,7°**,
  F3 az 213,4° → yaw 123,4°. `RenderLevelPOVs` fa solo immagini quadrate con FOV orizzontale: si usa lo stesso FOV della camera Blender.

### Asset (verificati in editor)
| Asset | Cartella | Tri LOD0/1/2 | Bbox (uu) | Convessi | Slot → MI |
|---|---|---|---|---|---|
| `SM_Molo_Pav_Strada` | Arte/Molo | 32 | X 650..2400 · Y −12100..−8600 · Z −15..15 | 3 | Asfalto, Fascia → `MI_Molo_Asfalto`, `MI_Pav_Fascia` |
| `SM_Molo_Pav_Masselli_01` | Arte/Molo | 29 | X −810..1020 · Y −12100..−6200 · Z 1 | 10 | `MI_Molo_Masselli_Grigio` |
| `SM_Molo_Pav_Masselli_02` | Arte/Molo | 4 | X −1210..999 · Y −6200..−3100 · Z 1 | 2 | `MI_Molo_Masselli` |
| `SM_Molo_Pav_Masselli_03` | Arte/Molo | 4 | X −1216..929 · Y −3100..0 · Z 1 | 2 | `MI_Molo_Masselli` |
| `SM_Pav_AngoloMolo` | Arte/Molo | 92 | X 955..2000 · Y −10925..−8915 · Z −15..15 | 3 | Cubetti, Fascia → `MI_Pav_Cubetti`, `MI_Pav_Fascia` |
| `SM_Molo_Edificio_A1A2` | Arte/Molo | 412 / 220 / 52 | X −808..99 · Y −10782..−9862 · Z 0..465 | 3 | `MI_Molo_Facciate` |
| `SM_Molo_Edificio_A3` | Arte/Molo | 466 / 244 / 26 | X −627..146 · Y −9886..−6794 · Z 0..415 | 2 | `MI_Molo_Facciate` |
| `SM_Molo_Edificio_A4A5` | Arte/Molo | 2.558 / 1.458 / 334 | X −636..26 · Y −6806..−6194 · Z 0..497 | 1 | `MI_Molo_Facciate` |
| `SM_Molo_Edificio_C` | Arte/Molo | 430 / 236 / 90 | X −1218..−742 · Y −4228..−2472 · Z 0..462 | 1 | `MI_Molo_Facciate` |
| `SM_Molo_Tendone` | Arte/Molo | 128 / 108 / 84 | X −835..75 · Y −11696..−11115 · Z 0..314 | 7 | `MI_Molo_Facciate` |
| `SM_Molo_Lampione2Globi` | Arte/Molo | 1.880 / 988 / 268 | X ±45 · Y ±45 · Z −1..728 | 2 | Ghisa, Globo, Fascia → `MI_Morin_Ghisa`, `MI_Morin_Globo`, `MI_Pav_Fascia` |
| `SM_Albero_LatifogliaA` | Arte/Alberi | 7.540 / 3.701 / 1.179 | X −1101..990 · Y −958..859 · Z −1..2120 | 1 | `MI_Albero_Platano_Corteccia`, `MI_Albero_Latifoglia_Chioma` |
| `SM_Albero_LatifogliaB` | Arte/Alberi | 7.427 / 3.641 / 1.145 | X −846..807 · Y −904..871 · Z −3..1806 | 1 | idem |
| `SM_Morin_PinoDomestico` | Arte/Alberi | 3.388 / 1.659 / 673 | X −961..928 · Y −876..806 · Z −5..1754 | 1 | `MI_Morin_PinoDomestico_Corteccia`, `_Chioma` |

Bbox coerenti con la scheda (`ref/radice_molo.md` §10: asfalto Y 86-121, masselli 01/02/03 Y 62-121 / 31-62 / 0-31 a Z +0,01, angolo +0,15,
A3 Y 68-98,8, lampione 7,28 m): scala 1:1, nessuna rotazione di 90°. Bbox di LOD1/LOD2 uguali al LOD0 (temporanei controllati prima della copia).
Tutti: Nanite off, Use Simple Collision As Complex, soglie LOD 1,0 / 0,2 / 0,08 sui 9 asset con LOD; MinLOD Low/Medium 0 su suolo ed edifici,
2 su lampione e alberi (log decisioni).

Texture (21, da `blender/textures/molo/`): `Arte/Molo/T_Molo_{Masselli,Asfalto,Facciate}_{D,N,ORM}` 2048;
`Arte/Alberi/T_Albero_Latifoglia_Chioma_*`, `T_Morin_PinoDomestico_Chioma_*` 2048 (alfa nella D), `T_Albero_Platano_Corteccia_*`,
`T_Morin_PinoDomestico_Corteccia_*` 1024. N = Normalmap senza flip, ORM = Masks, sRGB off.
MI: `MI_Molo_Asfalto`, `MI_Molo_Masselli`, `MI_Molo_Masselli_Grigio` (Tinta 0,36/0,37/0,40), `MI_Molo_Facciate`, `MI_Albero_Platano_Corteccia`,
`MI_Morin_PinoDomestico_Corteccia` su `M_Morin_Master_PBR`; `MI_Albero_Latifoglia_Chioma`, `MI_Morin_PinoDomestico_Chioma` su
`M_Morin_Master_PBR_Masked` (two-sided, clip 0,33). Nessun master nuovo: libreria shader invariata.
Stima memoria delle texture nuove a piena risoluzione con i mip: circa 65 MiB (prima circa 99 MiB), totale stimato circa 165 MiB su 300.
Project Size non letto (nessuna sessione avviata in questo task).

### Posa (Outliner `Arte/Molo`, `Arte/Alberi`)
| Attore | Mesh | Trasformazione |
|---|---|---|
| `Arte_Molo_Pav_Strada`, `_Pav_Masselli_01/02/03`, `Arte_Pav_AngoloMolo`, `Arte_Molo_Edificio_A1A2/A3/A4A5/C`, `Arte_Molo_Tendone` | omonime | (0,0,0), yaw 0 (vertici in posizione mondo) |
| `Arte_Molo_Lampione2Globi_00` | SM_Molo_Lampione2Globi | (1300, −10600, 15), yaw 0 |
| `Arte_Alberi_PinoDomestico_00` | SM_Morin_PinoDomestico | (−1200, −11800, 0), yaw −40 |
| `Arte_Alberi_LatifogliaA` (HISM) | SM_Albero_LatifogliaA | 4 istanze dal CSV (Latifoglia_00/02/04/06) |
| `Arte_Alberi_LatifogliaB` (HISM) | SM_Albero_LatifogliaB | 3 istanze dal CSV (01/03/05) |

### Verifiche (line trace in editor)
- Griglia 100 × 200 uu su X −13..24 m, Y 0..122 m: suolo colpito sempre sulla nostra arte o sul blockout atteso; masselli a Z +1, angolo a +15.
- Collisioni: convessi letti da `agg_geom.export_text()` (es. A1A2 3 blocchi X −790..60, Z 0..380; A3 2 blocchi Z 0..340; C Z 0..387).
- Lampione: fusto colpito (r 24 uu), poggia sull'angolo a +15. Alberi: tronco colpito su 9/9 (r 40-52 uu); suolo Z 0 sul blockout del fondale.
- Mappa a caratteri della griglia (−30..24 m × 0..122 m): **gli edifici sono interamente dentro le scatole di `Blockout_Fondale`**
  (tetti delle scatole a Z 400/449/600/800), vedi problemi.

### Render (`docs/qa/`)
`uefn_molo_v2_F1.png` (camera F1, 1400 px quadrata, FOV 87°, ombre), da confrontare con `arte_molo_v2_F1.png`: lampione a 2 globi, angolo in cubetti,
asfalto e chiome delle latifoglie nella stessa posizione dell'inquadratura Blender; **i ristoranti non si vedono**, coperti dalla scatola bianca
del blockout; in primo piano la siepe verde del blockout del giardino (la camera a Y 118,4 sta dentro la fascia Y 116-118).
`uefn_molo_v2_F3.png` (camera F3): masselli chiari, edificio C con finestre e la scatola del blockout che sporge sopra il tetto.
`uefn_molo_v2_alto.png`: vista alta dal mare; masselli 01 grigi e 02/03 chiari, chiome dietro la scatola dei ristoranti.

### Salvataggio e validazione
`save_dirty_packages` alle 18:12:41 (40 pacchetti di contenuto + 16 della mappa/OFPA), date dei `.uasset` in `__ExternalActors__` controllate
(18:12:40); MinLOD corretti e risalvati, poi nessun pacchetto sporco. `validate_assets_with_settings` su `Arte/Molo` + `Arte/Alberi`:
**43 controllati, 43 validi, 0 avvisi**.

### Temporanei in `LaSpezia/_Temp` (non cancellati)
18 `TMPM_<asset>_LOD1/_LOD2` (edifici ×4, tendone, lampione, latifoglie A/B, pino). Nessun referencer; eliminabili con conferma dell'utente.

### Problemi aperti
1. **(utente/blender-artist)** `Blockout_Fondale` copre A1A2, A3, A4A5, C, tendone (scatole Z 4-8 m) e i tronchi di Latifoglia_02, _05, _06;
   `Blockout_Passeggiata` (siepe Y 116-118 a +40 e aiuole) copre asfalto e ramo verso il parcheggio (Y 112-121) e taglia la vista F1.
   Sono mesh uniche insieme al resto del blockout: o nuove versioni senza quelle scatole/siepe, o si nascondono gli attori interi. Serve conferma.
2. **(qa-tester)** Confronto F1 completo possibile solo dopo il punto 1; prova in sessione di cordolo dell'angolo (+15), lampione, tendone.
3. **(utente)** `MI_Molo_Masselli_Grigio` molto più scura dei masselli 02/03 nella vista alta: da confermare a occhio con F1/F2 dopo il punto 1.
4. Il primo `SM_Morin_Lampione` della pavimentazione a (16,8; 92,85) resta (scheda §10.4: in F1 non c'è); da togliere solo col layout palme v4.

## 14. Blockout ritagliati v2 (2026-11-19, 18:20-18:35 ora locale)

Sorgenti: `exports/blockout/SM_Blockout_Fondale_v2.fbx`, `exports/blockout/SM_Blockout_Passeggiata_Pav_v2.fbx` (blender-artist, PLAN.md voce 0).
Decisione dell'utente: **nessuna cancellazione**; attori nuovi accanto agli originali, originali nascosti in modo reversibile.

### Asset (`LaSpezia/Blockout`, import con `StaticMeshToolset.ImportFile`, nome nuovo, materiali/texture off, combine on)
| Asset | Tri | Bbox (uu) | Convessi | Slot → materiale |
|---|---|---|---|---|
| `SM_Blockout_Fondale_v2` | 557 (prima 517) | X −16388,3..33000 · Y −30000..30341,2 · Z −300..2130,9 | 57 (prima 53) | `M_Blockout_Fondale`, `M_Blockout_Verde` (come l'originale) |
| `SM_Blockout_Passeggiata_Pav_v2` | 128 | X −1230..25000 · Y −11800..8980 · Z −300..150 | 13 | Verde → `M_Blockout_Verde`, Pietra → `MI_Pav_Lastre` (come `_Pav`) |

- `ImportFile` ha aggiunto 3 LOD automatici e MinLOD Low/Medium 2: `RemoveLods` → **solo LOD0**, MinLOD Low/Medium **0**.
- Nanite off; collisione **Use Simple Collision As Complex** su entrambi (l'originale del fondale era "Project Default": portato al semplice
  come richiede CLAUDE.md §4, nessun per-poligono).
- Gli slot sono stati riconosciuti per nome dai materiali esistenti già all'import; sul Pav_v2 lo slot Pietra puntava a `M_Blockout_Pietra`
  ed è stato portato a `MI_Pav_Lastre`.
- Differenze dei convessi rispetto agli originali (lette da `agg_geom.export_text()`): tolte le scatole sopra C (X −1215..−752), A1A2/A3/A4A5
  (X −803..200, Y −10717..−6192) e tendone (X −809..53, Y −11681..−11157); scatole D/D3 spezzate con tacche ai tronchi; siepe (Y −11800..−11600,
  Z 0..150) da X 100 → **2000**, aiuola (Y −11600..−11100) da X 2000 → **2400**. Le lastre di suolo (Z 0) sono **identiche**: nessun buco.

### Attori (Outliner `Blockout`)
- `Blockout_Fondale_v2` → `SM_Blockout_Fondale_v2`, `Blockout_Passeggiata_v2` → `SM_Blockout_Passeggiata_Pav_v2`: duplicati degli originali
  (FortStaticMeshActor, profilo `FortStaticMesh`, Static, Query Only come gli originali), posa (0,0,0), yaw 0, scala 1, nessun override di materiale.
- **Originali nascosti, non cancellati né spostati**: `Blockout_Fondale`, `Blockout_Passeggiata` (mesh e materiali invariati, `.uasset` degli asset
  originali non toccati):
  - *Actor Hidden In Game* = sì;
  - componente mesh **Visible = falso** (nascosto in editor e in gioco, persistente);
  - componente **Collision Enabled = No Collision** e attore **Actor Enable Collision = no**.
- **Per riattivarli** (Details dell'attore, oppure Python in una transazione con `modify()`): `Visible` = vero sul componente
  `StaticMeshComponent0`, *Actor Hidden In Game* = no, *Collision Enabled* del componente = **Query Only** (com'era), *Actor Enable Collision* = sì.
  In quel caso nascondere allo stesso modo i due `_v2`, altrimenti le due versioni si sovrappongono.
- Le mesh originali restano referenziate dagli attori nascosti: restano nella cottura e nella memoria finché l'utente non conferma la cancellazione.

### Verifiche
- Line trace verticali (griglia 100 × 200 uu, X −30..24 m, Y 0..122 m): **0 impatti** sugli originali; gli edifici ora vengono colpiti
  sui loro tetti (A3 340, C 387, A1A2 380, A4A5 497, tendone 313); masselli +1, asfalto +1, angolo +15. I punti senza impatto sono solo
  mare (X > 9 m, Y 0..72 m), come prima (coperture del suolo identiche nei convessi).
- Trace ignorando edifici, tendone, alberi e lampione (X −12..3 m, Y 20..120 m, passo 1 m): **nessun buco**, suolo a Z 0 (`Blockout_Fondale_v2`,
  `Blockout_Passeggiata_v2`) o masselli a +1.
- Siepe residua (Z 150) solo da X 20 m e Y 116-118 m, fuori dall'asfalto (il ramo d'asfalto finisce a Y 113,75 + cordolo a 113,95).
- Primo piano di F1 (X 10-20 m, Y 114-118 m): è il poligono di suolo dello slot **Pietra** del Pav_v2 (Z 0, gruppo 1) con `MI_Pav_Lastre`:
  materiale e scala identici al camminamento (render zenitali di confronto senza ombre); l'ocra saturo della cattura F1 è la luce radente.
  Cosa ci sia davvero lì resta da decidere (PLAN.md).

### Render (`docs/qa/`, 1024 px, ombre)
- `uefn_molo_v2b_F1.png` (UE 1365, −11843, 284; pitch −2,92; yaw 109,7; FOV 87): ristoranti colorati visibili, niente scatola bianca né siepe.
- `uefn_molo_v2b_F3.png` (UE 445, −4640, 230; pitch −6,7; yaw 123,4; FOV 92,5): edificio C libero; la chioma della latifoglia in alto a destra
  poggia sul tetto della scatola D dietro.
- `uefn_molo_v2b_alto.png` (UE 1500, −4500, 1900; pitch −38; yaw −130; FOV 90): ristoranti, tendone e masselli liberi; **le chiome delle
  latifoglie entrano nei tetti delle scatole D/E** (Z 600-800) a sinistra. In F1 non si nota.

### Salvataggio e validazione
`save_dirty_packages` alle 18:34:29: 2 asset nuovi + 4 OFPA (`Blockout_Fondale`, `Blockout_Passeggiata`, i due `_v2`), date controllate su disco;
nessun pacchetto sporco. `validate_assets_with_settings` sui due v2: 2 controllati, 2 validi, **1 avviso atteso** (`ValkyrieValidator_StaticMesh`:
"mesh complessa con un solo LOD" su `SM_Blockout_Fondale_v2`, voluto: i blockout hanno solo LOD0). `EditorValidatorSubsystem` sui 4 attori: VALID.
Nessun `TMPM_*` toccato.

### Problemi aperti
1. **(utente)** Chiome basse delle latifoglie nei tetti delle scatole D/E del fondale (visibile in alto e F3).
2. **(utente/geo-scout)** Lastre del blockout in primo piano in F1 (Y 114-118 m): sostituirle con il suolo vero.
3. ~~**(utente)** Conferma per cancellare gli originali nascosti e le loro mesh.~~ Fatto, vedi §15.
4. **(qa-tester)** Prova in sessione: nessuna collisione invisibile nella zona ristoranti (gli originali ora non esistono più).

## 15. Pulizia di attori e asset superati (2026-11-19, ~20:05-20:10 ora locale, autorizzata dall'utente)

Metodo: per ogni asset, referencer letti subito prima della cancellazione (asset registry con riferimenti hard/soft/management e
`find_package_referencers_for_asset` con caricamento); cancellato solo se senza referencer o referenziato solo da altro in lista.
Cancellazione con `AssetToolset.Delete` (nessun force delete né replace references). Ricerca testuale nei `.uasset` del progetto
(281 file, OFPA inclusi) di `/_Temp/` e dei nomi v1: nessun riferimento esterno. Nessun file Verse nel progetto.

- **Attori:** `Blockout_Fondale` (OFPA `9/9Y/ZCPL2X6ABMHD8JEH00BQ5F`) e `Blockout_Passeggiata` (OFPA `4/ZR/QVW7OHB54ZLHC2SCCL2SYW`);
  nessun figlio né genitore, unico referencer la mappa. File OFPA rimossi dal disco al salvataggio. Attori nel livello: 84.
- **Mesh `LaSpezia/Blockout`:** `SM_Blockout_Fondale`, `SM_Blockout_Passeggiata_Pav` (referencer: solo i due attori sopra),
  `SM_Blockout_Passeggiata`, `SM_Blockout_Passeggiata_Arte` (nessun referencer). ~180 KB su disco.
- **`LaSpezia/_Temp`:** tutti i 130 asset (StaticMesh `TMP_*`, `TMP2_*`, `TMP3_*`, `TMPVC_*`, `TMPVC2_*`, `TMPTEST_*`, `TMP_Test_*`,
  18 `TMPM_*`), nessun referencer. 7,3 MB su disco. La cartella vuota resta per i prossimi import.
- **Materiali orfani:** `Arte/Banchina/M_Banchina_Ciglio`, `_Ghisa`, `_Paramento`, `Arte/Palme/M_Morin_PalmaA_Fronde`, `_Tronco`
  (dall'import FBX, sola diffusa, nessun referencer). Le loro texture `T_*_D` restano: le usano gli MI.
- **Tenuti:** `M_Blockout_Pietra` (usato da `SM_Blockout_Mirabello`, `SM_Blockout_PalmaSegnaposto`), `M_Blockout_Verde` e
  `M_Blockout_Fondale` (usati dai v2), `M_Blockout_Ponte`; attore `Blockout_Palme_HISM` e la sua mesh (non in lista).

Verifica: `save_dirty_packages`, nessun pacchetto sporco. Validazione di tutto `LaSpezia/`: 167 controllati, 167 validi, 0 errori,
10 avvisi già noti ("un solo LOD" su colline, `SM_Blockout_Fondale_v2`, `SM_Blockout_Ponte`). Log dalle 20:00: nessun
"Failed to load"/"missing" né errori legati agli asset cancellati. Render dall'alto della zona molo (ortografico, centro X 456,
Y −4380, larghezza 200 m): `docs/qa/uefn_pulizia_alto.png`, scena invariata (blockout v2, molo, alberi, palme presenti).

## 16. Chiosco-bar v2 e blockout passeggiata v3 (2026-11-19, 22:00-22:10 ora locale)

Sorgenti: `exports/chiosco/` (28 FBX), `exports/chiosco/chiosco_posizioni_v1.csv` (42 righe), texture `blender/textures/chiosco/`,
`exports/blockout/SM_Blockout_Passeggiata_Pav_v3.fbx`. Controllo iniziale: nessun asset né attore con questi nomi.
Metodo del §13 (LOD0 con il nome finale, LOD1/2 come `_Temp/TMPC_<asset>_LOD1/2` + `set_lod_from_static_mesh`, `remove_lods`, MinLOD,
Nanite off, Use Simple Collision As Complex, soglie 1,0 / 0,2 / 0,08). Nessun colore vertice nel kit (`morin_chiosco.py`).

### Asset (`LaSpezia/Arte/Chiosco`, salvo il blockout)
| Asset | Tri LOD0/1/2 | Bbox LOD0 (uu) | Convessi | Slot → MI | MinLOD Low/Med |
|---|---|---|---|---|---|
| `SM_Morin_Chiosco` | 2.776 / 1.288 / 100 | X ±270 · Y −270..295 · Z 0..368,1 (5,40 × 5,65 × 3,68 m) | 3 | `MI_Morin_Chiosco` | 2 |
| `SM_Morin_Ombrellone` | 910 / 304 / 126 | X ±250 · Y ±200 · Z 0..306 | 3 | `MI_Morin_Dehors` | 2 |
| `SM_Morin_Fioriera` | 222 / 116 / 50 | X −59..53 · Y −49..67 · Z 0..178 | 1 | Dehors, `MI_Albero_Latifoglia_Chioma`, `MI_Morin_PinoDomestico_Chioma` | 2 |
| `SM_Morin_FiorieraB` | 182 / 96 / 46 | X −67..62 · Y −67..61 · Z 0..162 | 1 | idem | 2 |
| `SM_Morin_FiorieraC` | 206 / 106 / 48 | X −57..65 · Y −42..58 · Z 0..180 | 1 | idem | 2 |
| `SM_Morin_TavoloSet` | 672 / 450 / 324 | X ±91 · Y ±91 · Z 0..88 | 1 | `MI_Morin_Dehors` | 2 |
| `SM_Morin_Tavolino` | 184 / 106 / 76 | X ±35 · Y ±35 · Z 0..75 | 1 | `MI_Morin_Dehors` | 2 |
| `SM_Morin_Sedia` | 122 / 86 / 62 | X ±21,5 · Y −27,7..22 · Z 0..88 | 1 | `MI_Morin_Dehors` | 2 |
| `SM_Morin_Sgabello` | 168 / 144 / 68 | X ±19 · Y ±19 · Z 0..76 | 1 | `MI_Morin_Dehors` | 2 |
| `SM_Pav_Chiosco` | 8 | X 9500..11700 · Y −11350..−10200 · Z −15..15 | 1 | `MI_Pav_Cubetti` | 0 |
| `Blockout/SM_Blockout_Passeggiata_Pav_v3` | 138 | X −1230..25000 · Y −11800..8980 · Z −300..150 (= v2) | 14 | Verde → `M_Blockout_Verde`, Pietra → `MI_Pav_Lastre` | 0 |

- Bbox dei LOD1/2 uguali al LOD0 per chiosco, ombrellone e arredi; nelle fioriere variano di qualche cm (card degli arbusti decimate).
- Texture `T_Morin_Chiosco_D/N/ORM`, `T_Morin_Dehors_D/N/ORM` 2048 (N = Normalmap senza flip, ORM = Masks, sRGB off).
  `MI_Morin_Chiosco`, `MI_Morin_Dehors` su `M_Morin_Master_PBR` (nessun master nuovo). Riusate `MI_Pav_Cubetti` e le chiome del molo.
- Insidie: lo slot Pietra del blockout v3 arriva su `M_Blockout_Pietra` (va riportato a `MI_Pav_Lastre`, come la v2);
  `set_material_instance_texture_parameter_value` restituisce False anche quando imposta il parametro (verificare con `texture_parameter_values`);
  `BodySetup.agg_geom` in Python solo con `get_editor_property('agg_geom')`. Avvisi d'import sul blockout v3: tangenti degeneri (blockout, innocuo).
- `SM_Morin_Tavolino` e `SM_Morin_Sedia` sono importati ma **non posati** (il CSV usa solo `SM_Morin_TavoloSet`).

### Posa (Outliner `Arte/Chiosco`, Static, profilo `FortStaticMesh`)
| Attore | Tipo | Mesh | Istanze / trasformazione |
|---|---|---|---|
| `Arte_Pav_Chiosco` | FortStaticMeshActor (dup. del gazebo) | SM_Pav_Chiosco | (0,0,0) |
| `Arte_Chiosco_Chiosco` | idem | SM_Morin_Chiosco | (10000, −10600, 15), yaw 0 |
| `Arte_Chiosco_Ombrelloni` | HISM (dup. dei tombini) | SM_Morin_Ombrellone | 4 |
| `Arte_Chiosco_TavoliSet` | HISM | SM_Morin_TavoloSet | 9 |
| `Arte_Chiosco_Sgabelli` | HISM | SM_Morin_Sgabello | 5 |
| `Arte_Chiosco_FiorieraA/B/C` | HISM | SM_Morin_Fioriera/B/C | 8 / 7 / 7 |
| `Blockout_Passeggiata_v3` (cartella `Blockout`) | FortStaticMeshActor (dup. della v2) | SM_Blockout_Passeggiata_Pav_v3 | (0,0,0) |

Tutte le posizioni e gli yaw dal CSV (Z 15). **`Blockout_Passeggiata_v2` nascosto, non cancellato** (stesso metodo del §14: Actor Hidden In Game,
componente Visible falso, No Collision, Actor Enable Collision no): la richiesta di cancellazione è arrivata dall'orchestratore, non direttamente
dall'utente, e CLAUDE.md §6 chiede una conferma esplicita. L'asset `SM_Blockout_Passeggiata_Pav_v2` resta referenziato dall'attore nascosto.
Attori nel livello: 93.

### Verifiche
- Line trace verticali (passo 50 uu, X 9500..11700, Y −11650..−10200), ignorando gli arredi: tassello `Arte_Pav_Chiosco` a +15 (1.012 punti),
  blockout v3 a Z 0 fuori dal tassello, fascia palme +15 a Y −10200; **nessuna superficie del blockout sopra Z 5 nel tassello**, nessun buco.
  Unica quota 150: la siepe esistente a Y −11650 (fuori dal tassello, come nella v2). Gradino tassello/lastre 15 cm.
- Primo impatto: chiosco, ombrelloni (le tele hanno collisione), tavoli e fioriere colpiti: collisioni semplici attive.
- Salvataggio `save_dirty_packages` 22:03:23 (38 asset + 10 OFPA + 1 external object), date su disco controllate, nessun pacchetto sporco.
- Validazione `LaSpezia/`: 204 controllati, 204 validi, 0 errori, 10 avvisi già noti ("un solo LOD" su colline, fondale v2, ponte).
  Log: nessun "Failed to load"/missing (solo gli avvisi EOS/libcurl ricorrenti).

### Render (`docs/qa/`, 1024 px, FOV 90, ombre)
`uefn_chiosco_v2.png` (UE 8850, −10050, 180; yaw −14; pitch −4): chiosco con insegna, sgabelli, aiuola verde del blockout in primo piano.
`uefn_chiosco_v2_b.png` (UE 8700, −9450, 180; yaw −24; pitch −5): inquadratura simile a `ref/foto/vista/chiosco_con_ombrelloni_e_tavolini.png`,
chiosco, ombrelloni e fioriere dietro il filare di palme.

### Temporanei
18 `LaSpezia/_Temp/TMPC_<asset>_LOD1/_LOD2`, nessun referencer; eliminabili con conferma dell'utente.

## 17. Giardini a Mare v2 e blockout passeggiata v4 (2026-11-19, 22:40-22:47 ora locale)

Sorgenti: `exports/giardini/` (9 FBX), posizioni **solo** `giardini_posizioni_v1.csv` (51 righe; il CSV `_blocco2` non è posato: oltre X 250 m
non c'è suolo), texture `blender/textures/giardini/`, `exports/blockout/SM_Blockout_Passeggiata_Pav_v4.fbx`.
Controllo iniziale: nessun asset né attore con questi nomi. Metodo del §13 (LOD0 col nome finale, LOD1/2 come `_Temp/TMPG_<asset>_LOD1/2`
+ `set_lod_from_static_mesh` dopo `remove_lods`; ImportFile aveva di nuovo messo 3 LOD automatici).

### Asset
| Asset | Cartella | Tri LOD0/1/2 | Bbox LOD0 (uu) | Convessi | Slot → MI | MinLOD Low/Med |
|---|---|---|---|---|---|---|
| `SM_Morin_OleandroAlberello_Bianco` | Arte/Giardini | 2.694 / 1.309 / 427 | X −190..182 · Y −191..146 · Z 0..413 | 1 (fusto) | Fusto, Chioma → `MI_Morin_Oleandro_Fusto`, `_Chioma` | 2 |
| `SM_Morin_OleandroAlberello_Rosa` | Arte/Giardini | 2.734 / 1.335 / 427 | X −173..148 · Y −166..169 · Z 0..404 | 1 (fusto) | idem | 2 |
| `SM_Morin_PanchinaLunga_Mod` | Arte/Giardini | 372 / 164 / 52 | X ±200 · Y ±22,5 · Z 0..45 | 1 (box) | `MI_Pav_Fascia` | 2 |
| `Blockout/SM_Blockout_Passeggiata_Pav_v4` | Blockout | 128 (solo LOD0) | X −1230..25000 · Y −11800..8980 · Z −300..40 | 13 | Verde → `M_Blockout_Verde`, Pietra → `MI_Pav_Lastre` (arrivava su `M_Blockout_Pietra`) | 0 |

Tutti: Nanite off, Use Simple Collision As Complex, soglie 1,0 / 0,2 / 0,08 (oleandri, panchina). Sezioni di ogni LOD sugli slot giusti.
Texture `T_Morin_Oleandro_{Chioma,Fusto}_{D,N,ORM}` in `Arte/Giardini` (N = Normalmap senza flip, ORM = Masks, sRGB off).
`MI_Morin_Oleandro_Chioma` su `M_Morin_Master_PBR_Masked` (come `MI_Albero_Latifoglia_Chioma`), `MI_Morin_Oleandro_Fusto` su `M_Morin_Master_PBR`.
Nessun master nuovo. Insidia: in Python `static_materials[i].material_interface = ...` non ha effetto (copia della struct): usare `mesh.set_material(i, mi)`.

### Posa
| Attore (Outliner) | Tipo | Mesh | Istanze |
|---|---|---|---|
| `Arte_Giardini_OleandriBianco` (`Arte/Giardini`) | HISM (dup. di `Arte_Chiosco_FiorieraA` + `clear_instances`) | Bianco | 11 (Y −11950, Z 0, yaw dal CSV) |
| `Arte_Giardini_OleandriRosa` | HISM | Rosa | 11 |
| `Arte_Giardini_Panchine` | HISM | PanchinaLunga_Mod | 29 (Y −10170, Z 15, yaw 0; tratti X 122-178 / 183-227 / 233-249 m) |
| `Blockout_Passeggiata_v4` (`Blockout`) | FortStaticMeshActor (dup. della v3) | Pav_v4 | (0,0,0), Query Only |

**`Blockout_Passeggiata_v3` nascosto, non cancellato** (metodo §14: Actor Hidden In Game, componente Visible falso, No Collision,
Actor Enable Collision no). Anche la v2 resta nascosta. Attori nel livello: 97.

### Verifiche (line trace in editor)
- Griglia 100 uu su X 11700..25000, Y −12000..−10100 ignorando oleandri e panchine: blockout v4 a +5 (prato provvisorio, 1.259 punti) e a 0,
  `Blockout_Fondale_v2` a 0 (fascia oleandri Y ≥ 118 m), fascia palme +15, aiuole +17. **Nessuna superficie sopra +20** (siepe sparita),
  unica eccezione il device `Luce_OraDelGiorno` a (24000, −10500), già esistente. Nessun buco: 16 punti senza impatto solo sul bordo X = 25000.
- Panchine: 174/174 trace sotto le impronte → fascia +15 (appoggiano); piano di seduta colpito a +60 su 29/29. Trace orizzontale a Z 35 lungo
  Y −10150/−10170/−10190: nessun ostacolo che le attraversi.
- Oleandri: suolo `Blockout_Fondale_v2` Z 0 sotto 22/22; fusto colpito a Z 100 su 22/22; chioma a Z 300 senza collisione (voluto).

### Salvataggio, validazione, render
`save_dirty_packages` 22:46:22 (18 asset + 5 OFPA + 1 external object), date `.uasset` controllate; nessun pacchetto sporco.
Validazione `LaSpezia/`: 222 controllati, 222 validi, 0 errori, 10 avvisi già noti. Log: solo tangenti degeneri del blockout v4 (innocuo),
EOS/audio e deprecazioni Python. Render 1024 px, FOV 90, ombre: `docs/qa/uefn_giardini_v2.png` (UE 15300, −9650, 180; yaw −90; pitch −3;
confronto con `ref/foto/vista/prato con alberelli.png`), `docs/qa/uefn_giardini_v2_b.png` (UE 13000, −9700, 180; yaw −72).

### Temporanei e problemi aperti
- 6 `LaSpezia/_Temp/TMPG_<asset>_LOD1/_LOD2`, nessun referencer; eliminabili con conferma dell'utente.
- Il prato provvisorio (`M_Blockout_Verde`) è verde menta chiarissimo: nel render stacca molto dagli oleandri; serve un materiale prato vero.
- Oltre il prato (Y > 121 m) non c'è ancora Viale Italia con auto: si vedono le scatole del fondale.

## 18. Vista città v1: prato, Viale Italia, palazzi, Giardini pubblici; blockout fondale v3 (2026-11-19, 23:14-23:22 ora locale)

Sorgenti: `exports/viale/` (25 FBX), `exports/viale/viale_posizioni_v1.csv` (107 righe), texture `blender/textures/viale/`,
`exports/blockout/SM_Blockout_Fondale_v3.fbx`. Controllo iniziale: nessun asset né attore con questi nomi. Metodo del §13
(LOD0 col nome finale, LOD1/2 come `_Temp/TMPV_<asset>_LOD1/2` + `set_lod_from_static_mesh` dopo `remove_lods`).

### Asset
| Asset | Cartella | Tri LOD0/1/2 | Bbox LOD0 (uu) | Convessi | Slot → MI | MinLOD L/M |
|---|---|---|---|---|---|---|
| `SM_Morin_Prato_Giardini` | Arte/Viale | 48 | X 0..13250 · Y −1895..0 · Z −5..8 | 1 (UCX) | `MI_Morin_Prato` | 0 |
| `SM_Morin_Aiuola_Bosso` | Arte/Viale | 76 / 40 / 28 | X ±600 · Y ±150 · Z −3..36 | 1 (UCX) | `MI_Morin_Bosso` | 2 |
| `SM_Viale_Italia_Strada` | Arte/Viale | 88 / 80 / 32 | X 0..1900 · Y −2415..0 · Z −5..15,5 | **0** | `MI_Molo_Asfalto`, `MI_Pav_Fascia`, `MI_Viale_Segnaletica` | 2 |
| `SM_Morin_Auto_A/B/C` | Arte/Viale | 324 / 204 / 124 | A X ±197,5 · Y ±88 · Z 0..150; B ±217,5 · ±92 · 0..164; C ±222,5 · ±89 · 0..145 | **0** | `MI_Morin_Auto` | 2 |
| `SM_Fondale_Palazzo_A` | Arte/Fondale/Palazzi | 2.264 / 878 / 22 | X ±1062 · Y −1862..62 · Z 0..2686 | **0** | `MI_Fondale_Palazzo_A` | 2 |
| `SM_Fondale_Palazzo_B` | Arte/Fondale/Palazzi | 2.740 / 1.186 / 22 | X ±1287 · Y −1862..95 · Z 0..2679 | **0** | `MI_Fondale_Palazzo_B` | 2 |
| `SM_Fondale_Palazzo_C` | Arte/Fondale/Palazzi | 1.940 / 754 / 22 | X ±1062 · Y −1662..62 · Z 0..2279 | **0** | `MI_Fondale_Palazzo_C` | 2 |
| `SM_Blockout_Fondale_v3` | Blockout | 417 (solo LOD0) | X −16388..33000 · Y −30000..30341 · Z −300..1949 | 43 | `M_Blockout_Fondale`, Verde → **`MI_Morin_Prato_Mondo`** | 0 |

- Tutti: Nanite off, Use Simple Collision As Complex, soglie 1,0 / 0,2 / 0,08 sugli asset con LOD; sezioni di ogni LOD sugli slot giusti.
- **Nuova insidia:** `ImportFile` genera **un convesso automatico** anche sugli FBX senza UCX (strada, auto, palazzi ne avevano 1):
  tolto con `remove_collisions`. Inoltre i componenti HISM di strada, auto, palazzi e alberi dei Giardini pubblici sono **No Collision**.
- Il bosso non è su card: master opaco `M_Morin_Master_PBR`. Nessun master nuovo.
- Texture (21): `Arte/Viale/T_Morin_Prato_*` 2048, `T_Morin_Bosso_*`, `T_Morin_Auto_*` 1024, `T_Viale_Segnaletica_*` 512;
  `Arte/Fondale/Palazzi/T_Fondale_Palazzo_{A,B,C}_*` 1024. N = Normalmap senza flip, ORM = Masks, sRGB off.
- MI su `M_Morin_Master_PBR`: `MI_Morin_Prato`, `MI_Morin_Bosso`, `MI_Viale_Segnaletica`, `MI_Morin_Auto`, `MI_Fondale_Palazzo_A/B/C`.
- **Prato sul blockout.** Le UV di `SM_Blockout_Fondale_v3` sono tutte (0,0) (area UV 0, letta con GeometryScript): `MI_Morin_Prato`
  lì darebbe un solo texel. Creato `Arte/Viale/MI_Morin_Prato_Mondo` su `M_Morin_Master_Pav` (proiezione in coordinate mondo, `Tile_m` 4,
  stesse texture del prato) e assegnato allo slot Verde **del solo asset** `SM_Blockout_Fondale_v3`. `M_Blockout_Verde` non toccato
  (resta su `SM_Blockout_Fondale_v2` e sul blockout della passeggiata). Nella vista alta (25 m) il tiling a 4 m non si nota: tenuto.

### Posa (Outliner `Arte/Viale`; HISM duplicati da `Arte_Arredi_Tombini` + `clear_instances`, attore singolo dal gazebo)
| Attore | Mesh | Istanze | Collisione componente |
|---|---|---|---|
| `Arte_Viale_Prato` (FortStaticMeshActor) | SM_Morin_Prato_Giardini | (11750, −10190, 0) | Query Only (come il template) |
| `Arte_Viale_AiuoleBosso` | SM_Morin_Aiuola_Bosso | 8 (Y −11000, Z 8) | Query Only |
| `Arte_Viale_Strada` | SM_Viale_Italia_Strada | 7 (X 11700..23100, Y −12085) | No Collision |
| `Arte_Viale_AutoA/B/C` | SM_Morin_Auto_A/B/C | 13 / 13 / 15 (Y −12207 e −13752, Z 2) | No Collision |
| `Arte_Viale_PalazzoA/B/C` | SM_Fondale_Palazzo_A/B/C | 5 / 4 / 4 (Y −20600..−26600) | No Collision |
| `Arte_Viale_GP_LatifogliaA/B` | `Arte/Alberi/SM_Albero_LatifogliaA/B` (esistenti) | 11 / 8 | No Collision |
| `Arte_Viale_GP_PinoDomestico` | `Arte/Alberi/SM_Morin_PinoDomestico` (esistente) | 5 | No Collision |
| `Arte_Viale_GP_PalmaA` | `Arte/Palme/SM_Morin_PalmaA` (esistente) | 13 | No Collision |
| `Blockout_Fondale_v3` (`Blockout`) | SM_Blockout_Fondale_v3 | (0,0,0), dup. della v2, Query Only | — |

Posizioni e yaw dal CSV, scala 1. **`Blockout_Fondale_v2` nascosto, non cancellato** (metodo §14). `Barriera_LatoCitta` occupa Y −118,0..−120,6 m:
tutto ciò che sta oltre è senza collisione.

### Verifiche (line trace in editor, semplice = complessa)
- Griglia 100 × 50 uu su X 11750..25000, Y −10200..−11800 (4.389 punti), ignorando oleandri, panchine, aiuole e `Luce_OraDelGiorno`:
  **prato +8** su 4.256 punti, fascia palme +15 a Y −10200; nessun buco, il blockout v4 (+5) non è mai il primo impatto.
- Trace verticali sui centri delle 41 auto, dei 7 moduli di strada, davanti ai 13 palazzi e su alberi/palme: primo impatto sempre
  `Blockout_Fondale_v3` a Z 0 (mai auto, strada, palazzi né alberi). Trace orizzontali a Z 80 lungo le due file di auto (X 115-250 m): nessun impatto.
- Oltre la barriera (X 118-250 m, Y −118,5..−146 m) suolo continuo `Blockout_Fondale_v3` a Z 0.
- **Senza suolo del blockout sotto:** Palazzo A a X 330 m, Palazzo B a X 357,5 m e una latifoglia a X 333 m (il Fondale_v3 finisce a X 330 m).

### Salvataggio, validazione, render
`save_dirty_packages` 23:20:16 (71 pacchetti), date dei 15 `.uasset` OFPA controllate (contengono i riferimenti nuovi; v2 risalvato nascosto),
`SM_Blockout_Fondale_v3` contiene `MI_Morin_Prato_Mondo`; nessun pacchetto sporco. Validazione `LaSpezia/` + mappa: 278 controllati,
278 validi, 0 errori, 11 avvisi (10 noti + "un solo LOD" su `SM_Blockout_Fondale_v3`, voluto). Log: solo tangenti degeneri su palazzi e
Fondale_v3 (import) ed EOS. Render `docs/qa/uefn_viale_v1.png` (UE 22180, −9340, 205; yaw −90; pitch −3; FOV 100, 1024 px, ombre):
stessa camera di `CAM_Viale_F1` (Z = cubetti +15 + 1,9 m).

### Memoria
Project Size non riletto (nessuna sessione). Stima delle texture nuove a piena risoluzione con i mip: prato 2048 ≈ 11-13 MiB,
cinque set 1024 ≈ 13-17 MiB, segnaletica ≈ 0,8 MiB: **≈ 25-31 MiB** in più. Mesh: < 20k tri complessivi.

### Temporanei
16 `LaSpezia/_Temp/TMPV_<asset>_LOD1/_LOD2`, nessun referencer; eliminabili con conferma dell'utente.

## 19. Parcheggio iniziale v1, viale v2, blockout fondale v4 e passeggiata v5 (2026-11-20, 04:28-04:40 ora locale)

Sorgenti: `exports/parcheggio/` (19 FBX), `exports/parcheggio/parcheggio_posizioni_v1.csv` (54 righe, coordinate UE), texture
`blender/textures/parcheggio/`, `exports/viale/viale_posizioni_v2.csv` (167 righe), `exports/blockout/SM_Blockout_Fondale_v4.fbx`,
`SM_Blockout_Passeggiata_Pav_v5.fbx`. Controllo iniziale: nessun asset né attore con questi nomi. Metodo del §13 (LOD0 col nome finale,
LOD1/2 come `_Temp/TMPP_<asset>_LOD1/2` + `set_lod_from_static_mesh` dopo `remove_lods`). Tutti gli FBX hanno UCX: niente `remove_collisions`.

### Asset
| Asset | Cartella | Tri LOD0/1/2 | Bbox LOD0 (uu) | Convessi | Slot → materiale | MinLOD L/M |
|---|---|---|---|---|---|---|
| `SM_Parcheggio_Asfalto` | Arte/Parcheggio | 153 | X 2000..10600 · Y −12085..−10200 · Z 2..15 | 6 | Asfalto, Segnaletica, Fascia, Terra → `MI_Parcheggio_Asfalto`, `MI_Viale_Segnaletica`, `MI_Pav_Fascia`, `MI_Pav_Terra` | 0 |
| `SM_Morin_CartelloP` | Arte/Parcheggio | 78 / 50 / 20 | X −5,5..3,6 · Y ±30 · Z 0..270 | 1 | `MI_Morin_Cartelli` | 2 |
| `SM_Morin_CartelloDivieto` | Arte/Parcheggio | 154 / 94 / 48 | idem | 1 | `MI_Morin_Cartelli` | 2 |
| `SM_Morin_NewJersey` | Arte/Parcheggio | 54 / 26 / 18 | X ±100 · Y ±30,5 · Z 0..81 | 1 | `MI_Morin_NewJersey` | 2 |
| `SM_Morin_Auto_A/B/C_Col` | Arte/Parcheggio | 324 / 204 / 124 | come `SM_Morin_Auto_A/B/C` | 2 | `MI_Morin_Auto` | 2 |
| `SM_Blockout_Fondale_v4` | Blockout | 397 (solo LOD0) | X −16388..33000 · Y −30000..30341 · Z −300..1948,5 | 41 | `M_Blockout_Fondale`, Verde → `MI_Morin_Prato_Mondo` (come v3) | 0 |
| `SM_Blockout_Passeggiata_Pav_v5` | Blockout | 98 (solo LOD0) | X −1230..25000 · Y −11800..8980 · Z −300..5 | 10 | Verde → `M_Blockout_Verde`, Pietra → `MI_Pav_Lastre` (arrivava su `M_Blockout_Pietra`) | 0 |

Tutti: Nanite off, Use Simple Collision As Complex, soglie 1,0 / 0,2 / 0,08 sugli asset con LOD. Texture (9, `Arte/Parcheggio`):
`T_Parcheggio_Asfalto_*` 2048 [SV], `T_Morin_Cartelli_*` 512, `T_Morin_NewJersey_*` 1024 (N = Normalmap senza flip, ORM = Masks, sRGB off).
MI nuove su `M_Morin_Master_PBR`: `MI_Parcheggio_Asfalto`, `MI_Morin_Cartelli`, `MI_Morin_NewJersey`. Nessun master nuovo.
Avvisi d'import: tangenti degeneri / bi-normali nulle su NewJersey, CartelloDivieto e sui due blockout (innocui).

### Posa (Outliner `Arte/Parcheggio`; HISM duplicati da `Arte_Arredi_Tombini` + `clear_instances`, attore singolo dal gazebo)
| Attore | Mesh | Istanze | Collisione |
|---|---|---|---|
| `Arte_Parcheggio_Asfalto` (FortStaticMeshActor) | SM_Parcheggio_Asfalto | (0,0,0) | Query Only |
| `Arte_Parcheggio_AutoA/B/C_Col` | SM_Morin_Auto_A/B/C_Col | 11 / 18 / 11 | Query Only (`FortStaticMesh`) |
| `Arte_Parcheggio_CartelliP` / `_CartelliDivieto` | CartelloP / CartelloDivieto | 2 / 2 | Query Only |
| `Arte_Parcheggio_NewJersey` | SM_Morin_NewJersey | 3 | Query Only |
| `Arte_Parcheggio_LatifogliaA/B` | `Arte/Alberi/SM_Albero_LatifogliaA/B` (esistenti) | 3 / 3 | Query Only (area giocabile) |

**Viale v2** (`Arte/Viale`, stessi HISM, confronto per posizione X/Y con tolleranza 1 uu): `Arte_Viale_Strada` +10 (17), `AutoA` +13 (26),
`AutoB` +21 (34), `AutoC` +16 (31), restano senza collisione; `Arte_Viale_PalazzoB` istanza Palazzo_06 Z 0 → **115,4**. Tutti gli altri HISM
del viale già uguali al CSV v2; nessuna istanza in più o duplicata.

**Blockout:** `Blockout_Fondale_v4` (dup. della v3) e `Blockout_Passeggiata_v5` (dup. della v4), posa (0,0,0), Query Only.
**`Blockout_Fondale_v3` e `Blockout_Passeggiata_v4` nascosti, non cancellati** (metodo §14). Attori nel livello: 122.

### Verifiche (line trace in editor)
- Griglia 50 uu su X 2000..9500, Y −11800..−10000 (5.587 punti), ignorando auto, cartelli, new jersey, alberi, palme, arredi:
  asfalto **+2** (3.925), aiuola degli alberi +14 (Y −11350..−11650), fascia palme +15 e aiuole +17 a Y > −10200, ramo del molo +1
  (X ≤ 2350), tassello del chiosco +15 a X 9500. **Nessun buco, nessuna superficie del blockout sopra il suolo, salto massimo 16 cm.**
- Trace dall'alto su tutte le 53 istanze: colpite **53/53** (auto, cartelli, new jersey, tronchi). Sotto le 21 auto a pettine (Y ≈ −11925..−11945)
  il suolo di collisione è `Blockout_Fondale_v4` a Z 0: gli UCX dell'asfalto finiscono a Y −11800 (voluto, barriera); la mesh visibile resta a +2.

### Salvataggio, validazione, render
`save_dirty_packages` 04:36:40 (21 asset + 19 pacchetti mappa/OFPA; 18 OFPA con data 04:36:40-41 su disco), nessun pacchetto sporco.
Validazione `LaSpezia/`: 310 controllati, 310 validi, 0 errori, 12 avvisi (11 noti + "un solo LOD" su `SM_Blockout_Fondale_v4`, voluto).
Log: solo tangenti degeneri, EOS, deprecazioni Python. Render `docs/qa/uefn_parcheggio_v1.png` (camera `CAM_Park_F1` di
`morin_parcheggio.py`: Blender (21,5; 106,6; 2,12) az 82°, pitch −6°, FOV 78° → UE (2150, −10660, 212), yaw **−8**, pitch −6, FOV 78, 1024 px, ombre).
Nota sulla conversione: per una camera Blender (rotX ~90°) la direzione di vista è (−sin rotZ, cos rotZ), quindi yaw UE = **−(rotZ + 90°)**
(rotZ = −82° → −8°); la regola "yaw = −rotZ" darebbe +82°, cioè la camera girata verso il mare.

### Temporanei e problemi aperti
- 12 `LaSpezia/_Temp/TMPP_<asset>_LOD1/_LOD2`, nessun referencer; eliminabili con conferma dell'utente.
- **Fila a pettine dentro la barriera:** `Barriera_LatoCitta` (volume Y −12058..−11802, X −35..272 m) copre le 21 auto a pettine
  (centri Y −11923..−11945) e l'asfalto oltre Y 118 m: in gioco la fila a pettine non è raggiungibile. Da decidere: spostare la barriera
  (es. a Y ≥ 121 m solo davanti al parcheggio) o accettarlo.
- **`NewJersey_00`** (6200, −8060) è sopra la bitta 3 di `Arte_Banchina_Bitte` (6200, −8052,7; alta 45 cm): la bitta sta dentro il new jersey.
  Da correggere nel CSV in Blender (spostare il new jersey di ~0,5-1 m lungo X) o togliere la bitta.

## 20. Auto v2, pini del parcheggio, new jersey, barriera lato città (2026-11-20, ~04:50-05:05 ora locale)

Sorgenti: `exports/auto/` (54 FBX), texture `blender/textures/auto/T_Morin_Auto_v2_D/N/ORM.png`, `exports/parcheggio/parcheggio_posizioni_v2.csv`
(55 righe, colonne `pitch,roll`), `exports/viale/viale_posizioni_v3.csv` (167 righe). Controllo iniziale: nessun asset né attore con questi nomi.
Metodo del §13: LOD0 col nome finale in `LaSpezia/Arte/Auto`, LOD1/2 come `_Temp/TMPA2_<asset>_LOD1/2`, `remove_lods` (ImportFile aveva messo
3 LOD automatici) + `set_lod_from_static_mesh(..., True)`; Nanite off, Use Simple Collision As Complex, soglie 1,0 / 0,2 / 0,08, MinLOD Low/Medium 2.

### Asset (`Arte/Auto`)
| Asset | Tri LOD0/1/2 | Bbox (uu) | Convessi |
|---|---|---|---|
| `SM_Morin_Auto_A_v2_{Bianco,Rosso,Azzurro}` / `_A_Col_v2_*` | 1.804 / 812 / 260 | X ±197,5 · Y ±106 · Z 0..150 | 0 / 2 |
| `SM_Morin_Auto_B_v2_{GrigioScuro,Argento,Arancio}` / `_B_Col_v2_*` | 1.844 / 840 / 260 | X ±217,5 · Y ±110 · Z 0..164 | 0 / 2 |
| `SM_Morin_Auto_C_v2_{Nero,BluScuro,BiancoPerla}` / `_C_Col_v2_*` | 1.844 / 840 / 276 | X ±222,5 · Y ±108 · Z 0..147 | 0 / 2 |

- Lunghezza e altezza come da brief. La larghezza della bbox (2,12 / 2,20 / 2,16 m) **include gli specchietti**: la scocca (UCX box) è ±87 uu = 1,74 m
  per la A, come da brief (PLAN: "2,12 con specchietti").
- `ImportFile` ha di nuovo creato **1 convesso automatico** sulle 9 mesh senza UCX: tolto con `remove_collisions` (0 convessi). Le `_Col` hanno i 2 UCX
  (scocca Z 12..94, abitacolo Z 94..147 per la A).
- **Texture una sola volta**: FBX importati con materiali e texture **off**; `T_Morin_Auto_v2_D/N/ORM` (2048, N = Normalmap senza flip, ORM = Masks,
  sRGB off) importate da `blender/textures/auto/`. `MI_Morin_Auto_v2` su `M_Morin_Master_PBR` (BaseColor/Normal/ORM), assegnata allo slot
  unico `M_Morin_Auto_v2` di tutte le 18 mesh e dei 36 temporanei. **Nessun duplicato** creato.

### Posa
| Attore (Outliner) | Mesh | Istanze | Collisione |
|---|---|---|---|
| `Arte_Parcheggio_Auto{A,B,C}_Col_v2_<Colore>` (9 HISM, `Arte/Parcheggio`, dup. di `Arte_Parcheggio_AutoA_Col`) | `_Col_v2` | 40 in tutto | Query Only (`FortStaticMesh`) |
| `Arte_Parcheggio_Pini` (HISM) | `Arte/Alberi/SM_Morin_PinoDomestico` | 7, `Rotator(roll, pitch, yaw)` dal CSV (pitch −3,8..−7,8°) | Query Only |
| `Arte_Viale_Auto{A,B,C}_v2_<Colore>` (9 HISM, `Arte/Viale`, dup. di `Arte_Viale_AutoA`) | `_v2` | 91 in tutto | No Collision |
| `Arte_Parcheggio_NewJersey` | invariato | istanza 0 → (6070, −8060, 0), yaw 0,37 | Query Only |

**Nascosti, non cancellati** (metodo §14): `Arte_Parcheggio_AutoA/B/C_Col`, `Arte_Parcheggio_LatifogliaA/B`, `Arte_Viale_AutoA/B/C`.
Il resto del CSV del parcheggio (asfalto, cartelli, new jersey 01/02) è uguale a quanto già posato. Attori nel livello: 144.

### Barriera lato città (`Device/Barriere`, device Barriera duplicati da `Barriera_LatoCitta`, stesse opzioni: Scatola, invisibile, sempre attiva,
altezza 10, blocca proiettili, collisione visuale NO, dissolvenza NO; larghezza/profondità con `SetClassicDeviceOption`, 1 unità = 512 uu)
Bordo dell'asfalto verificato: bbox di `SM_Parcheggio_Asfalto` Y min **−12085,0** (X 2000..10600). Fila a pettine: centri Y −11923..−11957, X 27,9-84,8 m.
| Label | Centro | Unità L × P | Ingombro (da `BarrierBounds`) |
|---|---|---|---|
| `Barriera_LatoCitta` (modificata) | (20864, −11930, −700) | 40 × 0,5 | X 10624..31104 · Y −12058..−11802 |
| `Barriera_LatoCitta_SO` (nuova) | (−950, −11930, −700) | 10 × 0,5 | X −3510..1610 · Y −12058..−11802 |
| `Barriera_LatoCitta_Parcheggio` (nuova) | (6144, −12313, −700) | 18 × 0,5 | X 1536..10752 · Y −12441..−12185 |
| `Barriera_LatoCitta_RaccordoSO` (nuova) | (1573, −12121, −700) | 0,5 × 1 | X 1445..1701 · Y −12377..−11865 |
| `Barriera_LatoCitta_RaccordoNE` (nuova) | (10688, −12121, −700) | 0,5 × 1 | X 10560..10816 · Y −12377..−11865 |

- Davanti al parcheggio la faccia lato terra è a **Y −12185** (1 m oltre l'asfalto); altrove resta a Y −11802 come prima. Il limite sinistro
  resta −3510 (sovrapposto a `Barriera_Molo_AreaMilitare`); il destro passa da 27210 a 31104 (fuori area, oltre `Barriera_FineBlocco`): innocuo.
- Il volume del segmento nuovo arriva a Y −12441, cioè ~1 m dentro la corsia di sosta/carreggiata del viale: è invisibile e non raggiungibile,
  il giocatore si ferma a −12185.
- **Verifica di continuità** sui bounds (passo 4 uu, X −3510..27210, con `Barriera_Molo_AreaMilitare` e `Barriera_FineBlocco`): ogni X è coperta e
  i tratti adiacenti si sovrappongono in Y di almeno 256 uu → **nessun varco**, neanche in diagonale ai raccordi.
- Line trace orizzontali a Z 100 (X −3500..27200 ogni 1 m, da Y −11700 a −12600): 249/308 senza impatto, il resto auto `_Col_v2` della fila
  a pettine, un pino, oleandri, collina a X −35 m. **Le barriere non hanno collisione in modalità Crea**: il trace non le vede, quindi la tenuta
  è verificata solo dai bounds. Da confermare in sessione (qa-tester).

### Verifiche (line trace in editor)
- Auto del parcheggio: trace dall'alto sulle 40 posizioni → **40/40** colpite (HISM `_Col_v2`), tetti a Z 146-163.
- Auto del viale: 91/91 trace verticali passano e colpiscono `Blockout_Fondale_v4` a Z 0 (**nessuna collisione**).
- Pini: tronco colpito a Z 112 su **7/7**; chioma a Z 1000 nessun impatto; suolo sotto = asfalto/aiuola del parcheggio.
- `NewJersey_00` colpito a Z 81 nella nuova posizione.

### Salvataggio, validazione, render
`save_dirty_packages` 05:03:12 (58 asset + 33 pacchetti mappa/OFPA; 91 `.uasset` con data successiva alle 05:02 su disco, 22 in `Arte/Auto`),
nessun pacchetto sporco. Validazione `LaSpezia/` (368 asset): 368 validi, 0 errori, 12 avvisi già noti (colline, blockout fondale/ponte "un solo LOD").
Log: nessun errore nuovo (solo audio/EOS). Render `docs/qa/uefn_parcheggio_v2.png` (UE 2150, −10660, 212; yaw −8; pitch −6; FOV 78; 1024 px; ombre).

### Temporanei e problemi aperti
- 36 `LaSpezia/_Temp/TMPA2_<asset>_LOD1/_LOD2`, nessun referencer; eliminabili con conferma dell'utente.
- Alle auto del viale in sosta davanti al parcheggio (Y ≈ −12207..−12223, X 17-87 m, senza collisione) il giocatore arriva fino a Y −12185:
  entra di ~0,7-0,9 m nel fianco delle auto. Da decidere: accettare, oppure usare le `_Col_v2` per quelle 13 auto.
- Nel render le auto v2 hanno tetti e cofani lattiginosi e la texture appare morbida (la miniatura dell'asset è corretta): probabile riflesso
  del cielo con la luce delle 18 e/o streaming delle mip nel render; da guardare in sessione, eventualmente `Roughness_Mult` di `MI_Morin_Auto_v2`.
- I pini sono inclinati (pitch fino a −7,8°) tutti verso lo stesso lato: è il CSV, da confermare con la foto.
- **Correzione (05:15 circa):** auto sfocate/lattiginose per **LODBias 1** su `T_Morin_Auto_v2_D/N/ORM` (default dell'import; sRGB, compressione e
  canali della MI erano già giusti, identici a `MI_Morin_Chiosco`) e mip non residenti nel render: LODBias → **0**, mip forzati prima della cattura;
  `uefn_parcheggio_v2.png` rifatta (texture nitide, vetri scuri, `Roughness_Mult` non toccato). Le 13 auto del viale in sosta davanti al
  parcheggio (Y −12207..−12223, X 17-86 m) spostate dagli HISM `Arte_Viale_Auto*_v2_*` agli HISM `Arte_Parcheggio_Auto*_Col_v2_*` dello stesso
  modello e colore (parcheggio 53 istanze, viale 78): trace dall'alto 13/13 sulle `_Col_v2`. Salvato, nessun pacchetto sporco, validazione 368/368, 0 errori.

## 21. Banchina v2 e stima LODBias delle texture vicine (2026-11-20, ~05:10-05:25 ora locale)

Sorgenti: `exports/banchina_v2/` (21 FBX), `exports/banchina_v2/banchina_posizioni_v2.csv` (83 righe), texture
`blender/textures/banchina_v2/T_Banchina_Blocchi_*`. Controllo iniziale: nessun asset né attore con questi nomi. Metodo del §13:
LOD0 col nome finale in `LaSpezia/Arte/Banchina`, LOD1/2 come `_Temp/TMPB2_<asset>_LOD1/2`, `remove_lods` (ImportFile aveva messo 3 LOD
automatici) + `set_lod_from_static_mesh(..., True)`. Tutti i LOD0 hanno UCX (verificato nei file FBX): niente `remove_collisions`.

### Asset (`Arte/Banchina`; Nanite off, Use Simple Collision As Complex, soglie 1,0 / 0,2 / 0,08, MinLOD Low/Medium 2 come la v1)
| Asset | Tri LOD0/1/2 | Bbox locale (uu) | Convessi | Slot → MI |
|---|---|---|---|---|
| `SM_Banchina_Mod4m_v2` | 164 / 92 / 12 | X 0..400 · Y −55..0 · Z −300..0,1 | 1 (top Z −0,5) | Blocchi, Paramento |
| `SM_Banchina_Mod4m_Nicchia` | 234 / 146 / 58 | come sopra; nicchia X 40..120, profonda 24 | 1 (scatola piena) | Blocchi, Paramento |
| `SM_Banchina_Scaletta_v2` | 448 / 202 / 82 | X ±27 · Y −42,6..−1,4 · Z −285..50,6 | 3 | Ghisa |
| `SM_Banchina_Bitta_v2` | 970 / 484 / 144 | X ±20 · Y ±20 · Z −1,2..45,4 | 1 | Ghisa |
| `SM_Banchina_Testata` | 845 / 473 / 39 | X −970..0 · Y −55..1832 · Z −300..0 | 3 | Blocchi, Paramento |
| `SM_Banchina_Testata_Fine` | 67 / 39 / 19 | X 0..25 · Y −55..0 · Z −300..0 | 1 | Blocchi, Paramento |
| `SM_Morin_AncoraMonumento` | 1.506 / 662 / 258 | X −199,5..70,7 · Y −42,2..274,2 · Z 0..272,3 | 4 | Ghisa, Blocchi |

Texture nuove `T_Banchina_Blocchi_D/N/ORM` 2048 (N = Normalmap senza flip, ORM = Masks, sRGB off), **LODBias 0** subito.
`MI_Banchina_Blocchi` su `M_Morin_Master_PBR`; Paramento e Ghisa riusano `MI_Banchina_Paramento` e `MI_Banchina_Ghisa` (come bitte/scalette v1).

### Posa (Outliner `Arte/Banchina`; HISM duplicati da `Arte_Arredi_Tombini` + `clear_instances`, singoli dal gazebo; profilo `FortStaticMesh`, Static)
| Attore | Mesh | Istanze / posa |
|---|---|---|
| `Arte_Banchina_Moduli_v2` | Mod4m_v2 | 54 (CSV, Z 0, yaw 0,1241) |
| `Arte_Banchina_Nicchie` | Mod4m_Nicchia | 4 (Mod_06/18/30/42) |
| `Arte_Banchina_Scalette_v2` | Scaletta_v2 | 4 (X 44/92/140/188 m, Z 0) |
| `Arte_Banchina_Bitte_v2` | Bitta_v2 | **6** (Bitta_00..05, X 26-86 m, Z −1,2): decisione dell'utente, solo zona d'imbarco (X ≤ 90 m); Bitta_06..17 non posate |
| `Arte_Banchina_Testata` | Testata | (1920, −8032, 0), yaw 0,1241 |
| `Arte_Banchina_Testata_Fine` | Testata_Fine | (25120, −7981,74, 0), yaw 0,1241 |
| `Arte_Banchina_AncoraMonumento` | AncoraMonumento | (22660, −8450, 0), yaw 0 |

**Nascosti, non cancellati** (metodo §14: Actor Hidden In Game, componente Visible = falso, No Collision, Actor Enable Collision = no):
`Arte_Banchina_Moduli` (58), `Arte_Banchina_Bitte` (18), `Arte_Banchina_Scalette` (4). Attori nel livello: 151.

### Verifiche (line trace in editor)
- **Ciglio continuo:** trace verticali ogni 5 cm a 5/30/50 cm dal bordo, X 19,0-251,4 m: sempre banchina v2 (top collisione Z −0,5, 5 mm sotto
  le lastre), nessun buco. Trace orizzontali dal mare a Z −20/−150/−280: faccia sempre a ±1,5 cm dalla retta del ciglio
  (Y = −8032 + 0,002166·(X−1920)), 0 anomalie. Giunto testata/Mod_00: testata fino a X 1920, modulo da 1924; smusso a 45° (X 1900 → Y −8012).
- **Scalette:** 4/4 dentro la nicchia (nicchia X 40..120 locale, scaletta X ±27,5 attorno a 80); UCX della scaletta (Y −24..+3, Z −285..−2 e
  corrimani Z −2..50) colpiti dal mare a Z −100 e dall'alto a Z 50. La collisione della nicchia è una scatola piena (24 cm, ininfluente).
- **Ancora:** 208/224 trace verticali sulla bbox colpiscono l'ancora; colpita anche orizzontalmente a Z 100 e 200. Nessuna panchina, lampione,
  aiuola o palma entro 4,5 m. Occupa Y 81,8-84,9 m sul camminamento (Y 80-89): restano 1,8 m lato mare e 4,1 m lato palme (vedi problemi).
- **Bitte:** 6 istanze, X max 8600 uu. `Bitta_03` (6200) a 10 cm dal `NewJersey_00` (X 5970..6170): nessuna compenetrazione.

### Render
`docs/qa/uefn_banchina_v2.png` (UE 25200, −7930, 175; yaw 184; pitch −6; FOV 75; 1024 px; ombre), da confrontare con
`ref/foto/vista/banchina_vista_montagne_verso_ponte.jpg`: grandi blocchi bianchi del ciglio, ancora sul camminamento, filare di palme.

### LODBias delle texture "vicine": stima, NON applicato (soglie 220/245 MiB superate: vedi §30, limite reale 300 MiB)
Regola del task: fermarsi se il totale stimato delle texture del progetto supera 220 MiB. Stima = larghezza × altezza × byte/px × 4/3 (mip),
÷ 4 per ogni passo di LODBias; byte/px: BC5 normal 1, DXT1 0,5, DXT5 (D con alfa) 1. Due casi: solo le D "masked" con alfa (chiome, fronde,
fregio) oppure tutte le D salvate RGBA nei PNG sorgente (UE potrebbe trattarle come DXT5).
- **Totale texture progetto (113):** oggi **110-133 MiB**, dopo **273-325 MiB** → oltre la soglia, nessuna modifica fatta.
- 60 texture da 1 a 0 (tutte le altre "vicine" sono già a 0: Blocchi v2, tombino, oleandro fusto, bosso, cartelli, new jersey, cortecce,
  segnaletica). Aumento per gruppo (MiB, caso basso-alto): Pavimentazione `T_Pav_Lastre/Cubetti/Fascia/Terra` 32-40 · Banchina v1
  `Ciglio/Paramento/Ghisa` 24-30 · Palme `PalmaA_Fronde/Tronco` 18-20 · Chiosco `Chiosco/Dehors` 16-20 · Giardini `Oleandro_Chioma` 10 ·
  Prato `T_Morin_Prato` 8-10 · Arredi `Gazebo_Fregio` (2048×512) 2,5 · Molo `Asfalto/Facciate/Masselli` 24-30 · Parcheggio `Asfalto` 8-10 ·
  Alberi `Latifoglia_Chioma`, `PinoDomestico_Chioma` 20. Ogni set 2048 D+N+ORM passa da ~2,7-3,3 a ~10,7-13,3 MiB.
- Note per la scelta: `T_Banchina_Ciglio_*` ora serve solo ai moduli v1 nascosti (resta in cottura finché non si cancellano);
  con ~110 MiB di margine sotto i 220 ci stanno circa 10-13 set 2048 (es. pavimentazione + Ghisa/Paramento + palme + chiosco ≈ 90-110 MiB).

### Salvataggio, validazione, log
`save_dirty_packages` 05:22:05 (25 asset + 10 OFPA: 7 attori nuovi + 3 nascosti, date 05:22:04 su disco). I 14 `TMPB2_*` con 1 LOD avevano
MinLOD 2 (avviso "non rientra nell'intervallo 0..0"): portati a 0 e risalvati. Nessun pacchetto sporco. Validazione `LaSpezia/`: **393/393 validi,
0 errori, 13 avvisi** (12 noti "un solo LOD" + `TMPB2_SM_Morin_AncoraMonumento_LOD1`, temporaneo non referenziato). Log: solo EOS.

### Temporanei e problemi aperti
- 14 `LaSpezia/_Temp/TMPB2_<asset>_LOD1/_LOD2`, nessun referencer; eliminabili con conferma dell'utente.
- ~~Ancora sul camminamento~~: **decisione dell'utente**, resta dov'è (deroga alla corsia di 8 m in `docs/decisioni.md`, gioco rimandato).
- Top della collisione dei moduli a Z −0,5 (UCX da Blender), visivo a 0..0,1: gradino di 5 mm, ininfluente.
- **(qa-tester)** In sessione: moduli e ancora solidi, nessun inciampo al giunto testata/modulo, bitte v1 davvero assenti.

### LODBias applicato: selezione dell'utente da ~100 MiB (05:25)
La stima "vicine" qui sopra era la prima proposta (non applicata). Applicata la selezione dell'utente:
- **A 0 (30 texture, D/N/ORM):** `T_Pav_Lastre/Cubetti/Fascia/Terra_*`, `T_Banchina_Ghisa_*`, `T_Banchina_Paramento_*`,
  `T_Morin_PalmaA_Fronde/Tronco_*`, `T_Morin_Chiosco_*`, `T_Morin_Dehors_*` (oltre a quelle già a 0).
- **Restano a 1 (30):** `T_Banchina_Ciglio_*` (solo moduli v1 nascosti), `T_Morin_Oleandro_Chioma_*`, `T_Morin_Prato_*`, `T_Morin_Gazebo_Fregio_*`,
  `T_Molo_Asfalto/Facciate/Masselli_*`, `T_Parcheggio_Asfalto_*`, `T_Albero_Latifoglia_Chioma_*`, `T_Morin_PinoDomestico_Chioma_*`.
- Stima ricalcolata prima di applicare: totale texture del progetto **192,3-232,7 MiB** (prima 110,3-132,7), sotto la soglia di 245 MiB.
- **Aggiornamento 2026-11-20 (§27):** dopo il ponte il totale era 313,7-391,5 MiB; con "Compress Without Alpha" su 47 D opache e LODBias 1 su Ponte_Acciaio, Auto_v2, Imbarco, Imbarco_Legno, Pav_Terra, Banchina_Paramento: **235,5-236,2 MiB**. Elenco nel §27.
- Transazione con `modify()`; `save_dirty_packages` 05:25:31 (30 texture), nessun pacchetto sporco; validazione `LaSpezia/` 393/393 validi,
  0 errori, 13 avvisi (gli stessi di sopra). Decisione in `docs/decisioni.md`.

## 22. Imbarco v1: battello, pontile, biglietteria, cestini, rastrelliere, parabordi (2026-11-20, ~09:20-09:35 ora locale)

Sorgenti: `exports/imbarco/` (18 FBX), texture `blender/textures/imbarco/`, `exports/imbarco/imbarco_posizioni_v1.csv` (22 righe).
Controllo iniziale: nessun asset né attore con questi nomi. Metodo del §13: LOD0 col nome finale in `LaSpezia/Arte/Imbarco` (`ImportFile`,
materiali/texture off), LOD1/2 come `_Temp/TMPI_<asset>_LOD1/2`, `remove_lods` (di nuovo 3 LOD automatici) + `set_lod_from_static_mesh(..., True)`.
Tutti i LOD0 hanno UCX e `ImportFile` non ha aggiunto convessi automatici: **niente `remove_collisions`**. Nanite off, Use Simple Collision As Complex,
soglie 1,0 / 0,2 / 0,08, MinLOD Low/Medium 2 (temporanei a 0).

### Asset (`Arte/Imbarco`)
| Asset | Tri LOD0/1/2 | Bbox locale (uu) | Convessi | Slot → MI |
|---|---|---|---|---|
| `SM_Morin_Battello` | 3.351 / 1.675 / 501 | X ±1600 · Y ±377 · Z −140..687 | 19 | `MI_Morin_Imbarco` |
| `SM_Morin_PontileImbarco` | 1.240 / 620 / 185 | X −160..550 · Y −12..2851 · Z −400..104 | 18 | `MI_Morin_Imbarco`, `MI_Morin_Imbarco_Legno` |
| `SM_Morin_Biglietteria` | 324 / 162 / 48 | X ±170 · Y −145..115 · Z 0..310 | 1 | `MI_Morin_Imbarco` |
| `SM_Morin_Cestino` | 252 / 126 / 37 | X ±22,5 · Y ±22,5 · Z 0..95 | 1 | `MI_Morin_Imbarco` |
| `SM_Morin_Rastrelliera` | 768 / 346 / 114 | X ±125 · Y ±27 · Z 0..82,5 | 2 | `MI_Morin_Imbarco` |
| `SM_Banchina_Parabordo` | 58 / 28 / 8 | X ±15 · Y 0..22,5 · Z −90..0 | 1 | `MI_Morin_Imbarco` |

- Battello 32,0 × 7,54 × 8,27 m (larghezza con i parabordi), pontile 7,1 × 28,6 m: come da brief.
- **Nuova insidia:** dopo `set_lod_from_static_mesh` le sezioni dei LOD1/2 del pontile puntavano entrambe allo slot 0 (legno perso):
  corretto con `StaticMeshEditorSubsystem.set_lod_material_slot(mesh, 1, lod, 1)`. Controllare sempre le sezioni dei LOD sulle mesh a più slot.
- Texture importate una volta sola (`AssetImportTask`): `T_Morin_Imbarco_D/N/ORM`, `T_Morin_Imbarco_Legno_D/N/ORM`, 2048, N = Normalmap senza flip,
  ORM = Masks sRGB off, **LODBias 0**. `MI_Morin_Imbarco` e `MI_Morin_Imbarco_Legno` su `M_Morin_Master_PBR` (BaseColor/Normal/ORM).

### Posa (Outliner `Arte/Imbarco`; singoli duplicati da `Arte_Arredi_Gazebo`, HISM da `Arte_Arredi_Tombini` + `clear_instances`; `Rotator(roll, pitch, yaw)`)
| Attore | Mesh | Posa |
|---|---|---|
| `Arte_Imbarco_Battello` | Battello | **(6656, −6200, −100)**, yaw 90 (CSV X 6670: vedi sotto) |
| `Arte_Imbarco_Pontile` | PontileImbarco | (7200, −8020,56, 0), yaw 0,1241 |
| `Arte_Imbarco_Biglietteria` | Biglietteria | (7580, −7760,56, 1), yaw 0,1241 (sulla piattaforma di radice) |
| `Arte_Imbarco_Cestini` (HISM) | Cestino | 9, Y −9210, Z 15 |
| `Arte_Imbarco_Rastrelliere` (HISM) | Rastrelliera | 3, Y −9260, Z 15 |
| `Arte_Imbarco_Parabordi` (HISM) | Parabordo | 7, Z −52, yaw 0,1241 |
Attori nel livello: 158. Nessun attore esistente spostato, nascosto o cancellato.

**Battello −14 cm in X.** Dai vertici: i parabordi del battello (scafo locale Y ±377, Z −75..0 mondo, Y −7213..−5687) arrivavano a X 7047, il bottazzo
del pontile (locale X −160, Z −79..−39) sta a X 7038..7035 per la rotazione 0,1241°: **compenetrazione 9-12 cm**. Con X 6656 la distanza visiva
minima è ~2 cm, quella fra le collisioni 34 cm. Il CSV/Blender (`BATT_POS` 66,7) va allineato a 66,56 (segnalato).

### Verifiche (line trace in editor)
- **Ponti calpestabili:** griglia 40 × 80 uu sul battello: 653/720 colpi sul battello; coperta di poppa Z 0..5, passavanti laterali Z 0, ponte di prua
  Z 35-42, ponte superiore Z 230 (Z 410 tetto timoniera). La tuga è un convesso pieno (non si entra in cabina). Scala di poppa: rampa continua
  Z 0 → 230 (X 6440 prima dello spostamento, Y −7780..−7460).
- **Varco di poppa:** trace orizzontali a Z 60 dal pontile: liberi da Y −7620 a −7440 (1,8 m), murata colpita fuori dal varco; a Z 150 nessun ostacolo.
  Pavimento a Y −7530: pontile Z −10 fino a X 7050, poi acqua, poi coperta Z +1..+4 da X 6996: **fessura ~54 cm** (40 cm prima dello spostamento),
  gradino +11..14 cm. Da provare in sessione.
- **Pontile dalla banchina:** camminamento Z 0 → ciglio −0,5 (collisione) → piattaforma Z +1 da Y −8025 (X 7100/7300/7700), rampa dal Y −7650
  (Z +1) a −7200 (Z −34), impalcato Z −34 fino a Y −5250: continuo.
- **Compenetrazioni** (AABB di ogni istanza contro tutti gli attori `Arte*`/`Blockout*` visibili, poi trace): nessuna con scalette, bitte, panchine,
  lampioni, aiuole. Cestini e rastrelliere: trace orizzontali a +20/50/80 cm sull'impronta (ignorando l'imbarco) senza impatti, poggiano su
  `Arte_Pav_FasciaPalme` a Z 15, palma più vicina a 2,5 m (cestini) e 4,5 m (rastrelliere). Sovrapposizioni **volute** da Blender, da confermare:
  parabordi incassati ~4-5 cm nel paramento (origine a ciglio + 4 cm), labbro della piattaforma del pontile 12 cm sopra il ciglio (Z −39..+1).
- **Battello/banchina:** distanza minima 2,03 m (poppa Y −7800, parabordo banchina Y −8003). **Battello/pontile:** vedi sopra.
- **Scalette X 44 e 92:** 1.050 trace verticali ciascuna su X ±2 m, Y −7990..−6000: nessun impatto. Battello da X 6279, pontile fino a ~7750.
- **Acqua V2** (`Acqua_Golfo_Device`): box X −16850..33850, Y −11744..30844, superficie Z −103 → copre tutto il battello. Fascia blu dello scafo
  Z −130..−45 (locale −0,3..0,55): la superficie la taglia ~27 cm sopra il bordo inferiore; nel render la fascia blu emerge come previsto.

### Salvataggio, validazione, log, memoria
`save_dirty_packages` 09:30:31: 6 OFPA (date 09:30:33 su disco) + 14 asset in `Arte/Imbarco` + 12 `TMPI_*`; nessun pacchetto sporco.
Validazione `LaSpezia/`: **419/419 validi, 0 errori, 17 avvisi** (13 di prima + 4 "un solo LOD" su `TMPI_SM_Morin_Battello/PontileImbarco_LOD1/2`,
temporanei non referenziati). Log: nessun errore nuovo.
Memoria texture (metodo §21): 2 set 2048 D+N+ORM a LODBias 0 = **+21,3-26,7 MiB** (PNG sorgenti RGBA: caso alto se UE tiene l'alfa nelle D);
totale progetto stimato **213,6-259,4 MiB** (prima 192,3-232,7). Il caso alto supera la soglia di 245 MiB del §21.

### Render
`docs/qa/uefn_imbarco_v1.png` (UE 5300, −8350, 170; yaw 42,2; pitch −3; FOV 75; 1024 px; ombre; mip forzati): camminamento, ciglio, poppa del
battello con scala, fascia blu sull'acqua, biglietteria sulla piattaforma del pontile.

### Temporanei e problemi aperti
- 12 `LaSpezia/_Temp/TMPI_<asset>_LOD1/_LOD2`, nessun referencer; eliminabili con conferma dell'utente.
- **(blender-artist)** `BATT_POS` X 66,7 → 66,56 (o parabordi del battello/bottazzo più sottili) e rigenerare il CSV.
- **(qa-tester)** salita a bordo dal varco con la fessura di ~54 cm, scala di poppa, rampa del pontile, nessun incastro fra scafo e pontile.
- **(utente)** memoria: se il caso alto è reale, valutare LODBias 1 su `T_Morin_Imbarco_Legno_*` o sul set atlante.

## 23. Incrocio v1, viale v4, parcheggio v3 (2026-11-20, ~09:40-09:55 ora locale)

Sorgenti: `exports/incrocio/` (28 FBX), `exports/incrocio/incrocio_posizioni_v1.csv` (56 righe), `exports/parcheggio/SM_Parcheggio_Asfalto_v2.fbx`,
`parcheggio_posizioni_v3.csv` (64), `exports/viale/viale_posizioni_v4.csv` (167), texture `blender/textures/incrocio/`. Controllo iniziale: nessun
asset né attore con questi nomi. Metodo del §13: LOD0 col nome finale (`ImportFile`, materiali/texture off), LOD1/2 come `_Temp/TMPX_<asset>_LOD1/2`,
`remove_lods` + `set_lod_from_static_mesh(..., True)`, Nanite off, Use Simple Collision As Complex, soglie 1,0 / 0,2 / 0,08, MinLOD Low/Medium 2
(asset a 1 LOD e temporanei: 0). Sezioni dei LOD1/2 rimappate sugli slot giusti (insidia del §22) su spartitraffico e modulo del viale.

### Asset
| Asset | Cartella | Tri LOD0/1/2 | Bbox locale (uu) | Convessi | Slot → MI |
|---|---|---|---|---|---|
| `SM_Morin_Dissuasore` | Arte/Incrocio | 182 / 130 / 54 | X ±12,5 · Y ±12,2 · Z 0..65 | 1 | `MI_Incrocio_Props` |
| `SM_Morin_Semaforo` | Arte/Incrocio | 214 / 104 / 54 | X −48..10 · Y ±24 · Z 0..466 | 2 | `MI_Incrocio_Props` |
| `SM_Morin_CartelloPrecedenza` | Arte/Incrocio | 56 / 50 / 14 | X −5..3,2 · Y ±45 · Z 0..294 | 1 | `MI_Incrocio_Props` |
| `SM_Morin_CartelloObbligoDestra` | Arte/Incrocio | 100 / 70 / 28 | X −5..3,2 · Y ±30 · Z 0..229 | 1 | `MI_Incrocio_Props` |
| `SM_Morin_Scooter` | Arte/Incrocio | 440 / 276 / 180 | X −98..95 · Y ±36 · Z 0,7..134 | 2 | `MI_Incrocio_Props` |
| `SM_Viale_Spartitraffico_Fiori` | Arte/Incrocio | 82 / 58 / 46 | X 0..475 · Y ±50 · Z 15..73 | 0 (automatico tolto) | `MI_Pav_Fascia`, `MI_Pav_Terra`, `MI_Viale_Fiori` |
| `SM_Viale_Italia_Incrocio` | Arte/Incrocio | 256 / 254 / 128 | X 0..1900 · Y −2415..0 · Z −5..15,5 | 0 (automatico tolto) | `MI_Molo_Asfalto`, `MI_Pav_Fascia`, `MI_Viale_Segnaletica` |
| `SM_Molo_DehorsVetrato` | Arte/Incrocio | 2.496 / 1.579 / 246 | X −828..495 · Y −11744..−11122 · Z 0..293 | 7 | `MI_Incrocio_Props` |
| `SM_Fondale_EdificioVetrate` | Arte/Incrocio | 44 / 44 / 10 | X ±1610 · Y −1200..220 · Z 0..740 | 0 (automatico tolto) | `MI_Fondale_EdificioVetrate` |
| `SM_Viale_Incrocio_Marciapiede` | Arte/Incrocio | 27 | X 660..2000 · Y −12085..−11375 · Z 0..15 | 2 | `MI_Molo_Masselli_Grigio`, `MI_Pav_Fascia`, `MI_Viale_Segnaletica` |
| `SM_Parcheggio_Asfalto_v2` | Arte/Parcheggio | 173 | X 2000..10600 · Y −12085..−10200 · Z 2..15 | 6 | come v1 (`MI_Parcheggio_Asfalto`, Segnaletica, Fascia, Terra) |

Texture (9, `Arte/Incrocio`, 1024, **LODBias 0**): `T_Incrocio_Props_*`, `T_Viale_Fiori_*` (D RGBA), `T_Fondale_EdificioVetrate_*`;
N = Normalmap senza flip, ORM = Masks sRGB off. MI nuove: `MI_Incrocio_Props`, `MI_Fondale_EdificioVetrate` su `M_Morin_Master_PBR`,
`MI_Viale_Fiori` su `M_Morin_Master_PBR_Masked` (masked, two-sided: stesso master delle chiome). Nessun master nuovo.

### Posa (HISM duplicati da `Arte_Arredi_Tombini` + `clear_instances`, singoli dal gazebo; `Rotator(roll, pitch, yaw)`; profilo `FortStaticMesh`)
| Attore (Outliner) | Mesh | Istanze / posa | Collisione |
|---|---|---|---|
| `Arte_Incrocio_Marciapiede` (Arte/Incrocio) | Viale_Incrocio_Marciapiede | (0,0,0) | Query Only |
| `Arte_Incrocio_DehorsVetrato` | Molo_DehorsVetrato | (0,0,0) | Query Only |
| `Arte_Incrocio_EdificioVetrate` | Fondale_EdificioVetrate | (4600, −15100, 0) | No Collision |
| `Arte_Incrocio_Spartitraffico` (HISM) | Spartitraffico_Fiori | 22 (Y −13150) | No Collision |
| `Arte_Incrocio_Dissuasori` / `_Semafori` / `_Scooter` | Dissuasore / Semaforo / Scooter | 8 / 4 / 6 | Query Only |
| `Arte_Incrocio_CartelliPrecedenza` / `_CartelliObbligoDestra` / `_CartelliP` | idem / `SM_Morin_CartelloP` | 1 / 1 / 2 | Query Only |
| `Arte_Incrocio_PlataniA` / `_PlataniB` | `Arte/Alberi/SM_Albero_LatifogliaA/B` | 5 / 4 (Giardini pubblici) | Query Only |
| `Arte_Viale_Incrocio` (HISM, Arte/Viale) | Viale_Italia_Incrocio | 1: `Viale_Strada_SO_00` (300, −12085, 0) | No Collision |
| `Arte_Parcheggio_Asfalto_v2` (Arte/Parcheggio) | Parcheggio_Asfalto_v2 | (0,0,0) | Query Only |

- **Viale v4:** `Viale_Strada_SO_00` tolta da `Arte_Viale_Strada` e ricreata in `Arte_Viale_Incrocio`; `Viale_Strada_SO_m1` (−1600, −12085) aggiunta a
  `Arte_Viale_Strada` (17 istanze); `Auto_065` (1742,22, −12222,96) tolta da `Arte_Parcheggio_AutoB_Col_v2_GrigioScuro` (dove era finita col §20;
  la copia nell'HISM nascosto `Arte_Viale_AutoB` non è stata toccata). Confronto con il CSV v4 sulle istanze visibili: 166/166 righe HISM trovate
  (+ `Prato_Giardini`, attore singolo), **0 duplicati, 0 istanze in più**.
- **Parcheggio v3:** tolte le 9 `ParkAuto_010-018`, aggiunte le 18 `ParkAuto_Pettine_00-17` negli HISM `_Col_v2` del loro modello/colore, 7 pini
  e `Cartello_P_01` aggiornati (match per posizione v2). Confronto di tutti gli HISM con il CSV v3 (X/Y ±1 uu, Z ±0,5, yaw/pitch ±0,05°):
  0 mancanti, 0 errati; le 12 istanze in più sono le auto del viale in sosta a Y ≈ −122 m spostate negli HISM del parcheggio al §20 (sono nel CSV v4).
- **Nascosti, non cancellati** (metodo §14): `Arte_Molo_Tendone` (sostituito dal dehors vetrato), `Arte_Parcheggio_Asfalto`. Attori nel livello: 172.

### Verifiche (line trace in editor)
- **Suolo X 0..25 m, Y 110..122 m** (griglia 25 uu, 4.949 punti, prop ignorati): **nessun buco**, salto massimo fra punti vicini **15 cm**.
  Suolo: strada del molo +1/+15, masselli del molo +1, marciapiede dell'incrocio +15 (1.130 punti), asfalto v2 +2, blockout fondale 0.
- **Marciapiede sulle lastre:** nella sua impronta il primo impatto è il marciapiede (1.128 punti) o la strada del molo; il blockout compare solo
  in 20 punti verso l'angolo smussato (Y < −11965), dove manca la collisione del marciapiede (sotto).
- **Collisione sotto il modulo del viale e nella fascia raggiungibile** (X ≥ 1700 fino a `Barriera_LatoCitta_Parcheggio`, Y −12185): sempre presente,
  ma è `Blockout_Fondale_v4` a Z 0 in X 975..2000 / Y < −11965 (marciapiede visibile a Z 15: **piedi 15 cm dentro**), in X ≥ 2000 / Y < −11800
  (asfalto v2 visibile a Z 2: 2 cm) e sotto il modulo del viale (Y < −12085, nessuna collisione propria). Gli UCX di marciapiede e asfalto v2 non
  coprono tutta l'impronta visibile: **da estendere in Blender** fino a Y −12085.
- **Prop:** trace orizzontali sulle istanze: dissuasori 8/8, semafori 4/4, scooter 6/6, cartelli 4/4, platani 9/9 colpiti. Dehors: 303/495 trace
  verticali sulla bbox colpiscono pavimento Z 75 / tetto Z 250-293, 14/21 trace orizzontali a Z 100 dal lato mare (gli altri passano dalle aperture).
  Dissuasori `_00-_04` (Y −11860), scooter, cartelli P e `Semaforo_02` stanno dentro o oltre il volume di `Barriera_LatoCitta_SO` (Y −11802..−12058):
  non raggiungibili.
- **Parcheggio:** auto a pettine 18/18 colpite dall'alto (tetti Z > 120); collisioni a pettine Y −11095..−11558; fila in linea lato corsia Y −10460:
  **corsia libera 6,35 m** (nessun ostacolo fra le due file). Pini: base sull'aiuola (cordolo a Y ≈ −11575, suolo Z 14); tronco (Z 20-150, con
  l'inclinazione) fino a Y −11571..−11583, tranne `Pino_04` che a 1,5 m arriva a −11557 (~18 cm sopra lo stallo, a ~1 cm dalla collisione dell'auto).
- **Barriere (§20):** nessun device toccato; i nuovi attori non aprono varchi (nessuna geometria tolta lungo le barriere; il tendone nascosto stava
  all'interno dell'area giocabile).

### Salvataggio, validazione, log, memoria
`save_dirty_packages` 09:50:35 (29 asset + 25 pacchetti mappa/OFPA), nessun pacchetto sporco. Validazione `LaSpezia/`: **460/460 validi, 0 errori,
18 avvisi** (17 noti + "un solo LOD" su `TMPX_SM_Molo_DehorsVetrato_LOD1`, temporaneo non referenziato). Log: nessun errore (solo avvisi
"accesso CPU" delle letture dei vertici fatte per la verifica).
Memoria texture (metodo §21): 3 set 1024 a LODBias 0 = **+8,7-10,0 MiB**; totale progetto stimato **222,3-269,4 MiB** (prima 213,6-259,4):
il caso alto resta sopra la soglia di 245 MiB.

### Render
- `docs/qa/uefn_incrocio_v1.png`: camera `CAM_Incrocio_F1` Blender (8; 118; 2,7) az −32° → UE (800, −11800, 270), yaw **−122** (= atan2(−cos az, sin az)),
  pitch 0, **FOV 150** (accettato da `RenderLevelPOVs`), 1024 px, ombre, mip forzati. Inquadratura uguale a `arte_incrocio_v1_confronto.png`:
  dehors a sinistra, scooter e dissuasori sul marciapiede, strisce, semafori e spartitraffico, edificio a vetrate a destra.
- `docs/qa/uefn_parcheggio_v3.png`: (2150, −10660, 212), yaw −8, pitch −6, FOV 78.

### Temporanei e problemi aperti
- 18 `LaSpezia/_Temp/TMPX_<asset>_LOD1/_LOD2`, nessun referencer; eliminabili con conferma dell'utente.
- **(blender-artist)** UCX di `SM_Viale_Incrocio_Marciapiede` e `SM_Parcheggio_Asfalto_v2` fino al bordo visibile (Y −12085); valutare `Pino_04` (inclinazione).
- **(qa-tester)** in sessione: marciapiede e dehors, corsia, auto a pettine, barriera davanti al parcheggio.

## 24. Marciapiede v2, asfalto v3, dehors vetrato v2, Pino_04 (2026-11-20, ~10:00-10:10 ora locale)

Sorgenti: `exports/incrocio/SM_Viale_Incrocio_Marciapiede_v2.fbx`, `exports/parcheggio/SM_Parcheggio_Asfalto_v3.fbx`,
`exports/incrocio/SM_Molo_DehorsVetrato_v2.fbx` (+`_LOD1/_LOD2`), `exports/parcheggio/parcheggio_posizioni_v4.csv`. Metodo del §13/§23:
LOD0 col nome finale (`ImportFile`, materiali/texture off), LOD1/2 del dehors come `_Temp/TMPX_SM_Molo_DehorsVetrato_v2_LOD1/2`, `RemoveLods`,
`set_lod_from_static_mesh(..., True)`, Nanite off, Use Simple Collision As Complex, soglie 1,0 / 0,2 / 0,08, MinLOD Low/Medium 2 sul dehors
(0 su marciapiede e asfalto, 1 LOD). Nessun convesso automatico (tutti con UCX).

| Asset | Tri LOD0/1/2 | Bbox (uu) | Convessi | Slot → MI |
|---|---|---|---|---|
| `Arte/Incrocio/SM_Viale_Incrocio_Marciapiede_v2` | 27 | come v1 | 1 (X 955..2000, Y −12085..−11375, Z −30..15) | come v1 |
| `Arte/Parcheggio/SM_Parcheggio_Asfalto_v3` | 173 | come v2 | 6 | come v2 |
| `Arte/Incrocio/SM_Molo_DehorsVetrato_v2` | 3.168 / 1.579 / 366 | come v1 | 7 (identici alla v1, confrontati da `agg_geom`) | `MI_Incrocio_Props`, `MI_Molo_Vetro` |

- **Insidia §22 confermata:** dopo `set_lod_from_static_mesh` le sezioni dei LOD1/2 puntavano entrambe allo slot 0; rimappate con
  `set_lod_material_slot(mesh, 1, lod, 1)` → sezioni [0,1] su tutti e 3 i LOD.
- **Vetro:** nessun master traslucido nel progetto → nuovo `Arte/Materiali/M_Morin_Master_Vetro` (Translucent, two-sided, parametri `Colore`
  0,10/0,16/0,20, `Opacita` 0,25, `Metallic` 0,05, `Specular` 0,8, `Roughness` 0,08; usage Nanite e ISM come `M_Morin_Master_PBR`) e
  `Arte/Incrocio/MI_Molo_Vetro`. `MaterialCostToolset.GetCost` non misura (manca il Mali Offline Compiler nelle preferenze): usate le
  statistiche del compilatore. Istruzioni PS per modalità di illuminazione: Surface 1.197, Surface per-pixel 1.743, **Volumetric Directional
  385** (scelta), Non Directional 360 (opaco PBR: 213). Superficie piccola: costo accettabile. Niente riflessi speculari della scena (volumetrico).

### Posa (duplicati dei vecchi attori, stessa cartella, profilo `FortStaticMesh`, Query Only, nessun override di materiale)
| Nuovo | Mesh | Vecchio, **nascosto** (metodo §14: Hidden In Game, Visible falso, No Collision, Actor Collision off) |
|---|---|---|
| `Arte_Incrocio_Marciapiede_v2` | Marciapiede_v2, (0,0,0) | `Arte_Incrocio_Marciapiede` |
| `Arte_Parcheggio_Asfalto_v3` | Asfalto_v3, (0,0,0) | `Arte_Parcheggio_Asfalto_v2` |
| `Arte_Incrocio_DehorsVetrato_v2` | DehorsVetrato_v2, (0,0,0) | `Arte_Incrocio_DehorsVetrato` |

`Arte_Parcheggio_Pini` istanza 4 (= `Parcheggio_Pino_04`, (6744,35; −11621,15; 12)): yaw 56,52 → **−10**, pitch −7,03 → **−4** (CSV v4).
Attori nel livello: 175. Nulla cancellato.

### Verifiche (line trace in editor)
- **Suolo X 975..10600, Y −12085..−11300** (griglia 25 uu, 12.352 punti, prop ignorati): **nessun buco**. Impronta visibile del marciapiede
  (triangoli LOD0): 1.179/1.179 punti sul marciapiede v2 a Z 15. Impronta dell'asfalto: 9.061 a Z 2 e 1.160 sull'aiuola a Z 14;
  sovrapposizioni attese con strada del molo (X 2000-2375, Y > −11385, sopra) e pavimento del chiosco (X 9500-10150, Y > −11335, Z 15).
  **Problema:** 392 punti (X 9525..10575) colpiscono `Blockout_Passeggiata_v5` / `Blockout_Fondale_v4` a Z 0: il convesso dello smusso NE va
  da (9500, −11350) a (10600, −12085), ma il triangolo visibile da (9500, −10225) a (10600, −12085) → fascia senza collisione propria,
  piedi 2 cm dentro l'asfalto. Da correggere in Blender (PLAN.md).
- **Dehors v2:** 7 convessi identici alla v1; 260/495 trace verticali sulla bbox colpiscono pavimento/tetto (aperture libere come la v1).
  Nel render il vetro è trasparente (tavoli e sedie visibili dentro).
- **Pino_04:** collisione del tronco a Z 20-200 fino a Y −11580..−11582 (cordolo −11575): non entra più negli stalli; auto più vicina a
  Y −11553 (27 cm).

### Salvataggio, validazione, log
`save_dirty_packages` 10:05 e dopo il cambio di usage del master: nessun pacchetto sporco. Validazione `LaSpezia/`: **467/467 validi,
0 errori, 20 avvisi** (18 noti + "un solo LOD" su `TMPX_SM_Molo_DehorsVetrato_v2_LOD1/2`, temporanei). Log: nessun errore; avvisi
dell'import di `SM_Parcheggio_Asfalto_v3` (tangenti degeneri, normali quasi nulle: come le versioni precedenti, superficie piana) e un
"MI_Molo_Vetro missing usage flag Nanite" risolto attivando l'usage sul master.

### Render
`docs/qa/uefn_incrocio_v2.png`: stessa camera del §23 (800, −11800, 270; yaw −122; pitch 0; FOV 150; 1024 px; ombre; mip forzati).

### Temporanei e problemi aperti
- 2 nuovi `LaSpezia/_Temp/TMPX_SM_Molo_DehorsVetrato_v2_LOD1/_LOD2`; i 3 attori nascosti e le loro mesh restano finché l'utente non conferma.
- **(blender-artist)** convesso dello smusso NE di `SM_Parcheggio_Asfalto_v3` (sopra).

## 25. Viale Italia senza sosta e traffico finto (2026-11-20, ~10:15-10:30 ora locale)

Decisione dell'utente (2026-11-20): in Viale Italia niente auto in sosta, solo auto che passano; le auto del parcheggio vicino alla passeggiata
restano. Nessun attore né asset cancellato.

### Auto in sosta tolte
- **Nascosti** (metodo §14: Hidden In Game, componente Visible falso, No Collision, Actor Collision off): i 9 HISM `Arte_Viale_Auto{A,B,C}_v2_<Colore>`
  (78 istanze, `Arte/Viale`). Le vecchie `Arte_Viale_AutoA/B/C` restano nascoste.
- **Istanze rimosse** dagli HISM del parcheggio: le auto del viale che non compaiono in `exports/parcheggio/parcheggio_posizioni_v4.csv` (match per
  asset e X/Y ±2 uu). Sono **12**: la 13a (`Auto_065`, 1742,22; −12222,96) era già stata tolta al §23. Dopo la rimozione gli HISM `_Col_v2`
  del parcheggio coincidono col CSV v4: **49/49**, 0 in più. Trasformazioni rimosse (UE, uu, world space, scala 1, pitch e roll 0; indice prima della rimozione):

| HISM | Indice | X | Y | Z | Yaw |
|---|---|---|---|---|---|
| `Arte_Parcheggio_AutoB_Col_v2_Argento` | 3 | 6518,11 | −12207,36 | 2,0 | 179,95 |
| `Arte_Parcheggio_AutoB_Col_v2_Argento` | 6 | 2288,02 | −12212,58 | 2,0 | 179,07 |
| `Arte_Parcheggio_AutoB_Col_v2_Argento` | 7 | 5422,19 | −12207,64 | 2,0 | −179,66 |
| `Arte_Parcheggio_AutoA_Col_v2_Azzurro` | 1 | 8625,17 | −12208,61 | 2,0 | −179,33 |
| `Arte_Parcheggio_AutoA_Col_v2_Azzurro` | 3 | 3862,15 | −12214,65 | 2,0 | −179,70 |
| `Arte_Parcheggio_AutoC_Col_v2_BiancoPerla` | 3 | 5947,79 | −12209,48 | 2,0 | −179,64 |
| `Arte_Parcheggio_AutoB_Col_v2_Arancio` | 2 | 7577,52 | −12216,41 | 2,0 | 179,52 |
| `Arte_Parcheggio_AutoA_Col_v2_Bianco` | 5 | 4364,12 | −12221,57 | 2,0 | −179,27 |
| `Arte_Parcheggio_AutoA_Col_v2_Bianco` | 6 | 4894,62 | −12214,52 | 2,0 | −179,71 |
| `Arte_Parcheggio_AutoA_Col_v2_Rosso` | 3 | 8094,05 | −12211,69 | 2,0 | 178,97 |
| `Arte_Parcheggio_AutoC_Col_v2_BluScuro` | 0 | 7041,51 | −12220,64 | 2,0 | 179,88 |
| `Arte_Parcheggio_AutoC_Col_v2_BluScuro` | 3 | 3361,11 | −12213,24 | 2,0 | 178,72 |

  Per ripristinarle: `add_instance` con queste trasformazioni (world space) nello stesso HISM.
- **Verifica:** nessuna istanza visibile di mesh auto tra Y −12100 e −14000; line trace verticali (X −1600..33000, Y −12100..−14000, passo
  50 × 25 uu): impatti su auto solo a Y −12100..−12175 = musi delle auto a pettine del parcheggio (CSV v4, fino a ~Y −12180). Il resto è
  `Blockout_Fondale_v4`, masselli, strada del molo, un semaforo.

### Corsie (dalla mesh `SM_Viale_Italia_Strada`, origine moduli Y −12085, carreggiata Z 2,5)
| Fascia | Y UE | Uso |
|---|---|---|
| Striscia con stalli lato giardini | −12100..−12330 | vuota (stalli ancora disegnati, vedi problemi) |
| Corsia mare 1 | −12330..−12700 (asse −12515) | traffico NE, 34 km/h |
| Corsia mare 2 | −12700..−13080 (asse −12890) | traffico NE, 42 km/h |
| Spartitraffico | −13100..−13200 | — |
| Striscia con stalli lato città | −13220..−13450 (asse −13335) | traffico SO, 31 km/h |
| Corsia città | −13450..−13840 (asse −13645) | traffico SO, 40 km/h |

Il modello ha 3 corsie di marcia + 2 strisce di sosta; `ref/sezione.md` dice 4 corsie su due carreggiate (assi Y 128 e 135 m): uso anche la
striscia lato città come quarta corsia. **Senso di marcia [S]:** carreggiata lato mare verso **NE** (+X), lato città verso **SO** (−X), come
vuole la circolazione a destra (vedi `decisioni.md`).

### Traffico (metodo senza Verse)
- **Attori:** `Arte_Viale_Traffico_00..13` (Outliner `Arte/Viale/Traffico`), `FortStaticMeshActor`, componente **Movable**, profilo `NoCollision`,
  Actor Collision off, mesh `SM_Morin_Auto_{A,B,C}_v2_<Colore>` (9 colori a rotazione), override slot 0 → `MI_Morin_Auto_v2_Luci`.
  Fari a +X locale nella mesh (verificato incrociando UV e texture E: bianchi a X +196..+221, rossi a −196..−220): yaw 0 verso NE, 180 verso SO.
- **Sequenza:** `LaSpezia/Arte/Viale/LS_Viale_Traffico`, 30 fps, frame 0-1800 (**60 s**), 14 binding possessable con traccia Transform.
  Ogni auto percorre X −15000 → 33000 (o il contrario) a velocità costante (chiavi lineari), poi salta a Z −3000 sotto il suolo (chiavi
  costanti) e aspetta lì il giro successivo. Corsa 480 m: 41,1 s a 42 km/h, 50,8 s a 34, 43,2 s a 40, 55,7 s a 31.
  Partenze (s): mare 2 → 0/14/31/45, mare 1 → 6/26/47, città → 3/18/33/48, striscia città → 10/30/52. Le auto con la corsa a cavallo della fine
  del giro hanno a frame 0 e 1800 la stessa posizione intermedia: loop continuo.
- **Verifica (scrub ogni 10 frame):** in media **7,8 auto** sul tratto visibile del viale (X −16..326 m, max 9); distanza minima fra auto della
  stessa corsia **155 m**; nessun salto di posizione con l'auto visibile; il salto avviene a X −150 m (oltre il modulo `Viale_Strada_SO_m1`,
  ~115 m oltre la barriera del molo) e a X +330 m (fine del fondale, dove finisce il suolo).
- **Device:** `Device_Cinematica_TrafficoViale` (Cinematic Sequence Device, `Device/Cinematiche`, (16000, −14300, 0)): Riproduzione automatica SÌ,
  Loop SÌ, Visibilità TUTTI, Si abilita nella fase SEMPRE, attore sempre connesso SÌ, HUD visibile, input non disattivato.
  **Insidia:** `SetClassicDeviceOption` rifiuta la sequenza ("Allowed values: ." vuoto anche dopo il salvataggio); assegnata con
  `set_editor_property('Sequence', ...)` in transazione: `ListClassicDeviceOptions` la mostra, validazione OK. Da confermare in sessione.
- **Costo:** 14 static mesh mobili (1.804-1.844 tri al LOD0, LOD1/2 attivi), nessuna luce dinamica, solo emissive.

### Fari
- `T_Morin_Auto_v2_E` importata in `Arte/Auto` (2048, sRGB, LODBias 0, compressione Default). Memoria stimata +2,7-5,3 MiB (BC1/BC3 con mip).
- Il master `M_Morin_Master_PBR` non ha emissive: duplicato in **`Arte/Materiali/M_Morin_Master_PBR_Emissive`** (stesso grafo + `Emissive`
  TextureSampleParameter2D sulla stessa UV × scalare `Emissive_Intensita`, default 0, → Emissive Color; usage ISM e Nanite come l'originale).
- **`Arte/Auto/MI_Morin_Auto_v2_Luci`**: stesse D/N/ORM di `MI_Morin_Auto_v2`, `Emissive` = E, **`Emissive_Intensita` 4** (Blender 6): nel render al
  tramonto fari bianchi e fanali rossi leggibili senza effetto neon (`docs/qa/uefn_viale_traffico_fari.png`). Usata solo dalle 14 auto in movimento.

### Audio
- **Nessun suono di traffico o clacson utilizzabile.** L'Audio Player accetta solo la sua lista interna (136 voci: stinger, Halloween, fiera,
  fantasy): niente traffico. In `/AmbientAudioContent` ci sono loop di città (`Ambience_CrimeTown_City_Evening_Loop_Ext_Cue` ecc.), ma al salvataggio
  `AssetValidator_AssetReferenceRestrictions` dà **errore** ("fa riferimento illegalmente a /AmbientAudioContent/..."); la validazione per oggetto
  con usecase Script diceva VALID: non basta. Nessun clacson nemmeno lì (solo treno, nave; il clacson del bus è in `/Game`, non utilizzabile).
- Attori lasciati **vuoti e inattivi** (non cancellati): `Device_Audio_TrafficoViale_SO` (Audio Player, `Device/Audio`, (8000, −13800, 300),
  audio NESSUNO, volume 0,3, Riproduci all'impatto NO, invisibile) e `Audio_Viale_BrusioTraffico` (AmbientSound, Outliner `Audio`,
  (16000, −13800, 300), suono None, auto-activate off, attenuazione box 180 × 9 × 6 m + falloff 40 m già impostata). Servono WAV importati
  nel progetto (PLAN.md).

### Salvataggio, validazione, log, render
`save_dirty_packages` dopo ogni passo, nessun pacchetto sporco. Validazione `LaSpezia/`: **471/471 validi, 0 errori, 20 avvisi** (gli stessi del §24,
"un solo LOD" sulle mesh statiche). Log: l'unico errore è quello dell'AmbientSound col cue di `/AmbientAudioContent`, risolto togliendo il cue
(il salvataggio successivo non lo ripete); il resto sono avvisi EOS/HTTP e di deprecazione Python. Attori nel livello: 192 (+17: 14 auto,
2 device, 1 AmbientSound). Render (sequenza a metà, frame 900, mip forzati, ombre, 1024 px, FOV 80): `docs/qa/uefn_viale_traffico.png`
(UE 24500, −12150, 450; yaw −160; pitch −7) e `docs/qa/uefn_viale_traffico_fari.png` (20900, −12750, 140; yaw −170; pitch −3).

### Problemi aperti
1. **(qa-tester/utente)** In sessione: la sequenza parte da sola, in loop, per tutti i giocatori; movimento fluido; salti non visibili.
2. **(utente)** File audio esterni (traffico lontano, clacson): vedi PLAN.md.
3. **(blender-artist)** Stalli di sosta ancora disegnati sulle strisce laterali del viale: ridisegnare la segnaletica a 4 corsie.

## 26. Viale a 4 corsie, incrocio senza marciapiede, asfalto parcheggio v4, audio del viale (2026-11-20, ~11:00-11:20 ora locale)

Sorgenti: `exports/viale/SM_Viale_Italia_Strada_v2{,_Varco}{,_LOD1,_LOD2}.fbx`, `exports/incrocio/SM_Viale_Italia_Incrocio_v3{,_LOD1,_LOD2}.fbx`,
`exports/incrocio/SM_Viale_Incrocio_Asfalto.fbx`, `exports/molo/SM_Molo_Pav_Strada_v2.fbx`, `exports/parcheggio/SM_Parcheggio_Asfalto_v4.fbx`,
`exports/audio/*.wav`. Metodo del §23/§24 (LOD0 col nome finale via `ImportFile`, materiali off; LOD1/2 come `_Temp/TMPX_<asset>_LOD1/2`,
`remove_lods` + `set_lod_from_static_mesh`, sezioni dei LOD1/2 rimappate sugli slot 0/1/2, Nanite off, Use Simple Collision As Complex,
soglie 1,0 / 0,2 / 0,08, MinLOD Low/Medium 2 sulle mesh a 3 LOD, 0 sulle altre e sui temporanei). Convesso automatico tolto dai moduli del viale
(come v1/v2). Materiali riassegnati alle MI esistenti, nessuna MI nuova.

| Asset | Tri LOD0/1/2 | Bbox (uu) | Convessi | Slot → MI |
|---|---|---|---|---|
| `Arte/Viale/SM_Viale_Italia_Strada_v2` | 80 / 80 / 32 | X 0..1900 · Y −2415..0 · Z −5..15,5 | 0 | `MI_Molo_Asfalto`, `MI_Pav_Fascia`, `MI_Viale_Segnaletica` |
| `Arte/Viale/SM_Viale_Italia_Strada_v2_Varco` | 132 / 132 / 46 | idem | 0 | idem |
| `Arte/Incrocio/SM_Viale_Italia_Incrocio_v3` | 244 / 244 / 130 | idem | 0 | idem |
| `Arte/Incrocio/SM_Viale_Incrocio_Asfalto` | 100 | X 660..2000 · Y −12085..−11375 · Z −15..15 | 2 | idem |
| `Arte/Molo/SM_Molo_Pav_Strada_v2` | 22 | X 650..2400 · Y −12100..−8600 · Z −15..1 | 3 | `MI_Molo_Asfalto` (unico slot: il `M_Pav_Fascia` della v1 era il cordolo tolto) |
| `Arte/Parcheggio/SM_Parcheggio_Asfalto_v4` | 173 | come v3 | 4 | come v3 |

### Posa
- `Arte_Viale_Strada` (HISM): mesh → `SM_Viale_Italia_Strada_v2` (pose invariate); **istanza X 2200 (`Viale_Strada_SO_01`) tolta** (era (2200, −12085, 0),
  yaw 0, scala 1) e ricreata come attore singolo `Arte_Viale_Strada_SO_01_Varco` (Arte/Viale, stessa posa, mesh `_Varco`, No Collision come l'HISM).
  Istanze HISM: 16.
- `Arte_Viale_Incrocio` (HISM, 1 istanza SO_00 a (300, −12085, 0)): mesh → `SM_Viale_Italia_Incrocio_v3`.
- Nuovi a (0,0,0), duplicati del vecchio attore (FortStaticMesh, Query Only): `Arte_Incrocio_Asfalto` (Arte/Incrocio), `Arte_Molo_Pav_Strada_v2` (Arte/Molo),
  `Arte_Parcheggio_Asfalto_v4` (Arte/Parcheggio).
- **Nascosti, non cancellati** (metodo §14): `Arte_Incrocio_Marciapiede_v2`, `Arte_Molo_Pav_Strada`, `Arte_Parcheggio_Asfalto_v3`
  (`Arte_Incrocio_Marciapiede` era già nascosto). `Semaforo_02` (1320, −12045, 15) non toccato: ora poggia sulla base tonda.

### Verifiche (line trace in editor, prop ignorati)
- **X 950..2600, Y −12100..−10900** (griglia 25 uu, 3.283 punti): **nessun buco**. Asfalto incrocio Z +2 (1.183 punti) + base del semaforo Z 15
  (6 punti, X 1300-1350 / Y −12075..−12025); strada molo v2 Z +1 (748); asfalto parcheggio v4 Z +2 (1.194) + aiuola Z 14 (6); lastre
  `Arte_Pav_AngoloMolo` Z 15 solo sulla fila Y −10900/−10925 (bordo della passeggiata, come prima); `Blockout_Fondale_v4` Z 0 solo sulla fila
  Y −12100 (oltre il bordo dell'asfalto −12085, sotto il viale: zona non giocabile). **Nessun cordolo residuo**, nessun gradino tra molo, ramo,
  parcheggio e incrocio (salti di 1 cm); l'unico salto di 15 cm è la base del semaforo.
- **Asfalto parcheggio v4:** smusso NE (triangolo visibile (9500, −10225)-(10600, −12085), griglia 20 uu) 2.618/2.618 punti su v4 a Z +2;
  tacca X 2000-2400 / Y −11400..−10925 (griglia 10 uu) 1.968/1.968 su v4 a Z +2. La v3 lasciava 392 punti sul blockout.

### Audio
- **Import** (`SoundWaveToolset.ImportFile`) in `LaSpezia/Audio/`: `A_Viale_TrafficoLontano_Loop` (60,0 s, **Looping** sì), `A_Viale_Clacson_01..06`
  (0,85 / 1,55 / 0,50 / 2,00 / 0,70 / 0,60 s). Nuovo `ATT_Viale_ClacsonLontano` (SoundAttenuation: sfera 15 m, falloff 120 m lineare,
  spazializzato), assegnato ai 6 clacson.
- **Brusio:** `Audio_Viale_BrusioTraffico` (AmbientSound, (16000, −13800, 300)) suono = loop, Auto Activate sì, volume 0,3, override attenuazione:
  box 180 × 9 × 6 m (estensioni 18000 × 900 × 600) + falloff **80 m lineare** (prima 40 m log): sulla passeggiata (Y ≈ −8500..−9000, ~40 m
  dal box) arriva a circa metà del volume 0,3.
- **Clacson:** l'Audio Player (`Device_Audio_TrafficoViale_SO`) accetta il SoundWave del progetto (impostato con `ObjectToolset.SetProperties`
  su `audio`; non compare nella lista di `SetClassicDeviceOption`), ma riproduce un solo suono, senza casualità né pause tra le ripetizioni
  (il loop di un clacson da 1 s suonerebbe di continuo). Soluzione senza Verse: **tracce Audio sui binding delle auto nella sequenza
  `LS_Viale_Traffico`** (60 s, già in loop per tutti con `Device_Cinematica_TrafficoViale`); il suono segue l'auto:
  | t (s) | Clacson | Auto (X al momento) |
  |---|---|---|
  | 3,00 | 03 | `Arte_Viale_Traffico_12` (~45 m, carreggiata città) |
  | 3,65 | 06 | idem (doppio colpo) |
  | 19,00 | 01 | `Arte_Viale_Traffico_00` (~71 m, carreggiata mare) |
  | 41,00 | 04 | `Arte_Viale_Traffico_08` (~74 m, carreggiata città) |
  Intervalli 16 / 22 / 22 s; volume sezione 0,45, pitch 1. Clacson_02 e _05 importati ma non usati. Lo schema si ripete identico ogni 60 s
  (niente casualità). `Device_Audio_TrafficoViale_SO`: audio = Clacson_01, nessuna riproduzione automatica, quindi **inerte**.
- **Traffico riallineato** ai centri corsia v2 (canale Y di ogni binding): −12515 → −12380, −12890 → −12860, −13335 → −13375, −13645 → −13685.

### Salvataggio, validazione, log, render
`save_dirty_packages` 11:14 e dopo la correzione dei temporanei: nessun pacchetto sporco. Validazione `LaSpezia/` + mappa: **492/492 validi,
0 errori**, avvisi = i 20 noti ("un solo LOD"); i 12 avvisi "MinLOD 2 fuori intervallo" sui 6 nuovi `TMPX_*` risolti (MinLOD 0). Log: nessun
errore dopo l'import (nessun "riferimento illegale" sui SoundWave, sulla sequenza o sui device). Attori nel livello: 196 (+4).
Render `docs/qa/uefn_incrocio_v3.png`: punto della foto dell'utente, Blender (15,6; 100,5; 2,1) → UE (1560, −10050, 210), yaw −90 (verso il viale),
pitch −10, FOV 90, 1024 px, ombre: asfalto continuo dall'imbocco del molo al viale, nessun cordolo.

### Temporanei e problemi aperti
- 6 nuovi `LaSpezia/_Temp/TMPX_SM_Viale_Italia_{Strada_v2,Strada_v2_Varco,Incrocio_v3}_LOD1/_LOD2`; eliminabili con conferma dell'utente.
- **(utente/qa-tester)** In sessione: brusio udibile ma di sottofondo; clacson lontani; le tracce Audio delle cinematiche suonano davvero in UEFN
  (non verificato in gioco). Piano B: Timer device + Audio Player, oppure Verse per la casualità vera.
- Asset ora inutilizzati (nessuna istanza visibile): `SM_Viale_Italia_Strada`, `SM_Viale_Italia_Incrocio` (restano finché l'utente non conferma).

## 27. Ponte Thaon di Revel v1 (2026-11-20, ~11:30-11:50 ora locale)

Sorgenti: `exports/ponte/` (4 asset + `_LOD1`/`_LOD2`, LOD con bake_rotation), `exports/ponte/ponte_posizioni_v1.csv` (tutti a (0,0,0), yaw 0),
texture `blender/textures/ponte/`. Controllo iniziale: nessun asset né attore con questi nomi. Metodo del §13/§22: LOD0 col nome finale in
`LaSpezia/Arte/Ponte` (`ImportFile`, materiali/texture off, combine on), LOD1/2 come `_Temp/TMPP_SM_Ponte_<pezzo>_LOD1/2`, `remove_lods`
(di nuovo 3 LOD automatici, anche sui temporanei) + `set_lod_from_static_mesh(..., True)`, sezioni dei LOD controllate slot per slot (nessuna da
rimappare), Nanite off, Use Simple Collision As Complex, soglie 1,0 / 0,2 / 0,08, MinLOD Low/Medium 2 (temporanei 0).
`remove_collisions` sugli stralli (ImportFile aveva aggiunto 1 convesso automatico) e attore stralli No Collision.
Nota: il prefisso `TMPP_` era già usato dai temporanei di auto/cartelli del §19-20 (nomi diversi, nessun conflitto).

| Asset (`Arte/Ponte`) | Tri LOD0/1/2 | Vertici LOD0 | Bbox (uu) | Convessi | Slot → MI |
|---|---|---|---|---|---|
| `SM_Ponte_Impalcato` | 13.538 / 6.698 / 1.964 | 18.864 | X −873..300 · Y 0..17900 · Z −300..437 | 14 | Legno, Acciaio, Paramento → `MI_Ponte_Legno`, `MI_Ponte_Acciaio`, `MI_Banchina_Paramento` |
| `SM_Ponte_Parapetti` | 33.472 / 17.148 / 4.944 | 37.392 | X −845..325 · Y 0..17893 · Z 10..551 | 22 | Acciaio, Cavo (LOD2 solo Acciaio: i cavi sono decimati) |
| `SM_Ponte_Antenne` | 1.436 / 572 / 380 | 1.088 | X −420..−171 · Y 7962..12938 · Z 350..3350 | 2 | Acciaio |
| `SM_Ponte_Stralli` | 3.360 / 2.016 / 448 | 6.048 | X −868..270 · Y 4737..16163 · Z 226..2953 | 0 | Cavo |
Totale LOD0 51.806 tri (budget 120k). **Segno di Y verificato:** Blender Y negativo → UE Y positivo, il ponte va verso Mirabello (Y +), come il blockout.

Texture (`TextureToolset.ImportFile`, una volta sola, condivise): `T_Ponte_Legno_D/N/ORM`, `T_Ponte_Acciaio_D/N/ORM` 4096, `T_Ponte_Cavo_D/N/ORM` 1024;
N = Normalmap senza flip, ORM = Masks, sRGB off. **Insidia nuova:** le 4096 arrivano con **LODBias 2** automatico (le 1024 con 0): portate a **0**
come da brief. MI nuove su `M_Morin_Master_PBR` (BaseColor/Normal/ORM): `MI_Ponte_Legno`, `MI_Ponte_Acciaio`, `MI_Ponte_Cavo`.

### Posa (Outliner `Arte/Ponte`, duplicati di `Arte_Arredi_Gazebo`: FortStaticMesh, Query Only, Static, nessun override di materiale)
`Arte_Ponte_Impalcato`, `Arte_Ponte_Parapetti`, `Arte_Ponte_Antenne`, `Arte_Ponte_Stralli` (No Collision) in (0,0,0), yaw 0, scala 1.
**Nascosto, non cancellato** (metodo §14): `Blockout_Ponte` (`SM_Blockout_Ponte`). `Blockout_Mirabello` resta visibile. Attori nel livello: 200 (+4).

### Verifiche (line trace in editor)
- **Calpestio:** griglia trasversale ogni 50 cm (Y −100..18000, ±4,5 m dall'asse, passo 10 cm) + profilo sull'asse ogni 10 cm: **nessun buco**.
  Rampa Z 0 → 430 (Y 0 → 7000, 6,1 %), piano 430 fino a Y ~13610, discesa a **130 a Y 17900**. Larghezza libera fra i parapetti **5,7 m**
  (X asse −280..+290), 7,7 m agli anelli delle antenne. Nessun gradino trasversale (0 cm) né longitudinale (max 3,1 cm ogni 50 cm di rampa).
- **Fori delle antenne** (Y ~7750-8250 e ~12750-13000): attorno a ogni antenna una ringhiera ad anello; ai lati due corsie di **2,8 m e 2,9 m**,
  nessuna cella senza collisione fra impalcato, ringhiera e antenna.
- **Raccordi:** passeggiata/impalcato a Y 0: `Arte_Molo_Pav_Masselli_03` Z +1 → impalcato Z 0..0,3, salto **1 cm**, nessuna fessura (passo 5 cm,
  28 colonne). Impalcato/spalla Mirabello a Y 17900: Z 130,0 → `Blockout_Mirabello` 129,4, salto **0,6 cm**, nessuna fessura.
- **Parapetti:** trace orizzontali ogni 25 cm (Y 25..17875) da dentro verso fuori, entrambi i lati, a +20/60/100/115 cm dal calpestio: **colpiti
  sempre**, a +125 e +140 mai → altezza 1,15-1,25 m (1,21 da Blender). Nessun varco.
- **Stralli:** 3.286 trace (Visibility e Camera, verticali e orizzontali nella bbox) senza alcun colpo; componente No Collision.
- **Linea di vista** dalla partenza (24000, −8250/−8400/−8450, 180) alle due antenne a Z 10/20/30 m: il primo colpo è sempre l'antenna (27-76 uu dal bersaglio).

### Memoria texture (metodo §21, ricalcolato su tutte le 138 texture di `LaSpezia/`, esclusi i `_Temp`)
- Ponte: Legno 42,7-53,3 + Acciaio 42,7-53,3 + Cavo 2,7-3,3 = **+88,0-110,0 MiB** (a LODBias 0).
- Totale progetto: prima **225,7-281,5 MiB**, ora **313,7-391,5 MiB**: **oltre la soglia di 245 MiB in entrambi i casi**. Nessuna modifica fatta.
- Proposta (NON applicata), risparmio basso-alto in MiB: `T_Ponte_Acciaio_*` a LODBias 1 (2048 effettive; antenne e parapetti bianchi, poco dettaglio
  da vicino) −32,0-40,0 · `T_Morin_Auto_v2_*` −10,0-14,0 · `T_Morin_Imbarco_*` e `T_Morin_Imbarco_Legno_*` −16,0-20,0 · `T_Pav_Terra_*` −8,0-10,0 ·
  `T_Banchina_Paramento_*` (lato mare, si vede solo dall'acqua) −8,0-10,0. Totale −74,0-94,0 → **239,7-297,5 MiB**: sotto soglia solo nel caso basso.
  Per chiudere il caso alto: "Compress Without Alpha" sulle D opache (il caso alto suppone che UE tenga l'alfa nei PNG RGBA) oppure Legno a LODBias 1.
  `T_Ponte_Legno_*` resta a 0 (ci si cammina sopra).

### Salvataggio, validazione, log
`save_dirty_packages` 11:38:32: 24 asset (4 mesh, 8 temporanei, 9 texture, 3 MI) + 5 OFPA (4 attori nuovi + `Blockout_Ponte`) + 1 external object,
date 11:38:34-38 su disco; **nessun pacchetto sporco**. Validazione `LaSpezia/`: **515/515 validi, 0 errori, 27 avvisi** = 20 noti + 6 "un solo LOD"
sui `TMPP_SM_Ponte_*` (temporanei; le antenne sono sotto soglia) + **`SM_Ponte_Parapetti`: "numero di vertici del LOD0 troppo elevato"** (37.392).
Log: nessun errore.

### Render (`docs/qa/`, 1024 px, ombre, `r.Streaming.FullyLoadUsedTextures 1`)
- `uefn_ponte_v1_calpestio.png`: (−120, 4300, 429), yaw 90, pitch 4, FOV 62 (= `CAM_Ponte_F1`), confronto con `arte_ponte_v1_confronto_calpestio.png`.
- `uefn_ponte_v1_passeggiata.png`: (24000, −8400, 180), yaw 142,3, pitch 3, FOV 70 (= `CAM_Ponte_Partenza`, X 240 m): due antenne visibili, nessun ostacolo.
- **Insidia:** il primo render del calpestio mostrava i parapetti **senza montanti** (proxy di rendering non aggiornato dopo la posa); dopo un
  `set_forced_lod_model` 1 → 0 sul componente (nessuna modifica salvata) i montanti compaiono. In sessione va controllato a occhio.
- **Stralli:** da vicino continui, con qualche tratto più scuro (ombra sui cilindri sottili); a ~120 m (vista di prova dall'acqua, FOV 40) restano
  visibili ma **tratteggiati** (aliasing dei cavi da pochi cm), non spariscono. In movimento è probabile uno sfarfallio: da verificare in sessione.

### Temporanei e problemi aperti
- 8 `LaSpezia/_Temp/TMPP_SM_Ponte_{Impalcato,Parapetti,Antenne,Stralli}_LOD1/_LOD2`, nessun referencer; eliminabili con conferma dell'utente.
- **(utente)** Memoria oltre soglia: scegliere fra le proposte qui sopra.
- **(blender-artist)** `SM_Ponte_Parapetti` 37k vertici: avviso del validatore. Opzione: dividere in due mesh (lato sinistro/destro) o in moduli istanziati.
- **(blender-artist, facoltativo)** stralli tratteggiati a distanza: raggio un po' maggiore nei LOD1/2 o card.
- **(qa-tester)** In sessione: rampa e discesa, passaggio ai lati delle antenne, parapetti, montanti visibili, sfarfallio degli stralli.
- `Blockout_Mirabello`: a Y 18000 la rampa di arrivo ha un rialzo a +110 (parapetto del blockout) solo sul lato X+; sul lato X− bordo libero a ~1,2 m
  dal suolo (preesistente, non toccato).

### Memoria: "senza alpha + 5 a metà" applicato (scelta dell'utente, 2026-11-20 ~11:45)
1. **Compress Without Alpha** (`compression_no_alpha`) su **47 texture `_D` opache** di `LaSpezia/`: Tombino, Banchina Paramento/Ghisa/Ciglio/Blocchi,
   Fondale (Tenda, 10 Colline/Colle_Suolo, Facciata, Palazzo A/B/C, EdificioVetrate), Pav Lastre/Terra/Fascia/Cubetti, PalmaA_Tronco, Platano e Pino
   cortecce, Molo Asfalto/Facciate/Masselli, Chiosco, Dehors, Oleandro_Fusto, Prato, Bosso, Viale_Segnaletica, Auto, Auto_v2, Parcheggio_Asfalto,
   Cartelli, NewJersey, Imbarco, Imbarco_Legno, Incrocio_Props, Ponte Legno/Acciaio/Cavo.
   Controllo dell'alfa: grafi dei master (`GetGraph`): solo `M_Morin_Master_PBR_Masked` usa `BaseColor.A` (→ OpacityMask); PBR, Pav, Fondale,
   PBR_Emissive non usano mai il canale A; Vetro (traslucido) non ha texture. **Escluse** (MI sul master masked): `T_Morin_PalmaA_Fronde_D`,
   `T_Albero_Latifoglia_Chioma_D`, `T_Morin_PinoDomestico_Chioma_D`, `T_Morin_Oleandro_Chioma_D`, `T_Viale_Fiori_D`, `T_Morin_Gazebo_Fregio_D`.
   Il bosso è su `M_Morin_Master_PBR` opaco: incluso.
2. **LODBias 1** (19 texture): `T_Ponte_Acciaio_*`, `T_Morin_Auto_v2_*` (anche `_E`), `T_Morin_Imbarco_*`, `T_Morin_Imbarco_Legno_*`, `T_Pav_Terra_*`,
   `T_Banchina_Paramento_*`.
3. **Stima (metodo §21, 138 texture):** prima 313,7-391,5 MiB → **dopo 235,5-236,2 MiB**, sotto la soglia di 245 (ponte 54,0 MiB). Il caso alto ora
   differisce dal basso solo per `T_Morin_Auto_v2_E`.
`save_dirty_packages` 11:47:37 (60 texture), nessun pacchetto sporco; validazione `LaSpezia/` 515/515 validi, 0 errori, 27 avvisi (gli stessi).
Cattura di controllo `docs/qa/uefn_ponte_v1_calpestio_mem.png` (stessa camera di `uefn_ponte_v1_calpestio.png`): colori invariati.

## 28. Testata di Porto Mirabello v1 (2026-11-20, ~12:20-12:45 ora locale)

Sorgenti: `exports/mirabello/` (16 FBX), `exports/mirabello/mirabello_posizioni_v1.csv` (102 righe utili; nel CSV le auto sono **41**, non 47).
Controllo iniziale: nessun asset né attore con questi nomi. Metodo del §13/§27: LOD0 col nome finale in `LaSpezia/Arte/Mirabello`
(`ImportFile`, materiali/texture off, combine on), LOD1/2 come `_Temp/TMPMB_SM_Mirabello_<asset>_LOD1/2`, `remove_lods` (di nuovo 3 LOD
automatici su tutti) + `set_lod_from_static_mesh(..., True)`, sezioni di ogni LOD controllate (nessuna da rimappare), Nanite off,
Use Simple Collision As Complex, soglie 1,0 / 0,2 / 0,08, MinLOD Low/Medium 2 sui 4 asset a 3 LOD, 0 sui pezzi unici e sui temporanei.
`remove_collisions` dove non c'è UCX (Fondale, Pontile, YachtA/B, Fanale e temporanei: `ImportFile` aveva aggiunto 1 convesso automatico).
**Nessuna texture né materiale creato** (in `Arte/Mirabello` solo le 9 StaticMesh; texture di `LaSpezia/` sempre 138): slot `M_<x>` → MI
esistenti `MI_<x>` (Parcheggio_Asfalto, Viale_Segnaletica, Molo_Masselli/_Grigio, Morin_Bosso, Morin_Prato, Ponte_Legno, Ponte_Acciaio,
Banchina_Paramento, Pav_Fascia, Morin_Imbarco/_Legno).

| Asset (`Arte/Mirabello`) | Tri LOD0/1/2 | Bbox (uu) | Convessi |
|---|---|---|---|
| `SM_Mirabello_Suolo` | 104 | X −2020..980 · Y 16764..21800 · Z 0..100 | 4 |
| `SM_Mirabello_Pianerottolo` (+ scala) | 644 | X −1780..300 · Y 17900..18660 · Z 0..255 | 8 |
| `SM_Mirabello_Passerella` | 1.292 | X −60..4613 · Y 17660..18040 · Z 0..245 | 5 |
| `SM_Mirabello_Multipiano` | 1.319 | X −13600..3550 · Y 20770..30280 · Z 0..1030 | 1 (fronte X −2496..1504, Y 20828..21904, Z 0..810) |
| `SM_Mirabello_Fondale` | 549 | X −6000..11680 · Y 16120..25000 · Z −160..120 | 0 |
| `SM_Mirabello_Pontile` | 248 / 240 / 10 | X 0..4800 · Y ±148 · Z −55..100 | 0 |
| `SM_Mirabello_YachtA` | 600 / 272 / 126 | X −695..625 · Y ±200 · Z −85..350 | 0 |
| `SM_Mirabello_YachtB` | 522 / 282 / 122 | X −550..550 · Y ±180 · Z −70..1550 | 0 |
| `SM_Mirabello_Fanale` | 144 / 96 / 72 | X ±60 · Y ±60 · Z 0..630 | 0 |

### Posa (Outliner `Arte/Mirabello`; singoli duplicati da `Arte_Arredi_Gazebo`, HISM da `Arte_Arredi_Tombini` + `clear_instances`; `Rotator(roll, pitch, yaw)`)
- Singoli in (0,0,0): `Arte_Mirabello_Suolo`, `_Pianerottolo`, `_Passerella`, `_Multipiano` (Query Only, `FortStaticMesh`), `_Fondale` (No Collision);
  `Arte_Mirabello_Fanale` (10970, 16560, 2), No Collision.
- HISM nuovi (anche per gli asset riusati, che altrove sono già HISM): `Arte_Mirabello_Banchina_Moduli` (7, yaw 176,93 = −183,07),
  `_Banchina_Bitte` (2), `_Lampioni` (3), `_Panchine` (2), `_Cestini` (2), `_PalmaA` (3, scala 1) Query Only; `_Pontili` (5), `_YachtA` (9),
  `_YachtB` (23) No Collision; auto in 17 HISM `Arte_Mirabello_Auto{A,B,C}[_Col]_v2_<Colore>`.
- **Auto:** con la barriera spostata (sotto) 20 auto senza collisione del CSV cadevano nell'area giocabile (Auto_006, 009-018, 032-040, X −2116..4368):
  spostate negli HISM `_Col_v2_` dello stesso modello e colore (stessa regola del §20). Risultato: **25 con collisione, 16 senza** (tutte fuori area).
  L'HISM `Arte_Mirabello_AutoB_v2_Argento`, rimasto vuoto, è stato riusato (rinominato `..._AutoB_Col_v2_Argento`, mesh `_Col`, Query Only).
- **Nascosto, non cancellato** (metodo §14): `Blockout_Mirabello` (Visible falso, Hidden In Game, No Collision, Actor Enable Collision no).
- `Blockout_Fondale_v4` non toccato. Il suo blocco edificio dietro il multipiano (Z 700, X −15200..3150, Y 21850..30350) **sporge di 16 m**
  oltre il fianco ovest del multipiano (X −15200..−13600, tutta la profondità, alto 7 m); dentro l'impronta è coperto (multipiano alto 10,3 m).
  Attori nel livello: 234 (+34).

### Barriera (decisione dell'utente "Sposta la barriera")
Barrier device con le stesse opzioni (Scatola, invisibile, sempre, altezza 10, base −700); larghezza/profondità accettano solo 0,5 o valori interi.

| Label | Centro | Unità L × P | Ingombro (`BarrierBounds`) |
|---|---|---|---|
| `Barriera_Mirabello_LatoPiuX` (spostata, prima X 1110) | (5150, 18875, −700) | 0,5 × 12 | X 5022..5278 · Y 15803..21947 |
| `Barriera_Mirabello_FronteNE` (nuova, dup.) | (3448, 20572, −700) | 9 × 0,5 | X 1144..5752 · Y 20444..20700 |
| `Barriera_Mirabello_RaccordoNE` (nuova, dup.) | (1272, 21226, −700) | 0,5 × 3 | X 1144..1400 · Y 20458..21994 |

`LatoMenoX` e `Fondo` invariate. Perimetro: LatoMenoX → Fondo → Raccordo (dentro la X dell'UCX del multipiano, che finisce a 1504) →
FronteNE (davanti alla facciata: Y 20828 a X 1400, Y 20770 all'angolo X 2790; oltre X 1504 il multipiano non ha collisione) → LatoPiuX.
Area nuova: X 980..5022, dal mare a Y 20444 (passerella, parcheggio a due file, quai in masselli fino alla recinzione).
**Continuità** (passo 4 uu sulla linea mediana, quadrato ±120 uu attorno a ogni campione): nessun varco; le sole "mancanze" sono le due estremità
in mare (Y < 15925, lato mare aperto come prima) e l'angolo esterno Fondo/Raccordo (X 1272..1400, Y 21994..22008), chiuso dalla sovrapposizione
X 1144..1272 · Y 21752..21994. Sovrapposizioni: LatoMenoX/Fondo 256 × 195, Fondo/Raccordo 128 × 242, Raccordo/FronteNE 256 × 242, FronteNE/LatoPiuX 256 × 256.

### Verifiche (line trace in editor)
- **Ponte → pianerottolo** (X −790..−230 ogni 10 cm, Y 17850..17960 ogni 2 cm): nessuna fessura, salto max 0,2 cm (impalcato 131 → pianerottolo 130).
- **Scala** (5 profili X −1760..−1440, ogni 2 cm): rampa di collisione continua da Z 130 (Y 18260) a Z 0 (Y ~18660), pendenza ~19°, nessun buco.
- **Passerella** (3 profili Y 17700/17850/18000, ogni 5 cm): continua da Z 130 a 0, finisce a X 4610 a raso su `Blockout_Fondale_v4` (Z 0).
- **Ringhiere** (trace orizzontali a +20/60/100/115 cm, ogni 20-25 cm): colpite su passerella (entrambi i lati), scala (entrambi), pianerottolo O/S/E,
  testa della passerella; altezza ~1,15-1,25 m. **Bordo aperto:** pianerottolo lato N tra il parapetto del ponte e la testa della passerella,
  **X −190..−55 a Y 17900** (1,35 m), salto di 1,30 m sul suolo (Z 0) senza ringhiera (sotto non c'è acqua: non è una trappola).
- **Gradini** (griglia 50 cm su X −2000..5000, Y 16500..20450, prop esclusi): nessun gradino percorribile oltre 40 cm; i salti > 40 cm sono bordi di
  passerella/pianerottolo con ringhiera, la siepe (Z 100, con UCX) e il bordo aperto sopra. Suolo Mirabello +15 → fondale 0 a X 980 (15 cm).
- **Suolo continuo**: nessun buco interno nella griglia; nell'area nuova il suolo con collisione è `Blockout_Fondale_v4` a Z 0 (sotto il
  `SM_Mirabello_Fondale` visivo a +2/+5 cm). Senza collisione: **recinzione metallica** tra quai e parcheggio (si attraversa) e prati del Fondale;
  multipiano oltre X 1504 (chiuso dalla barriera).
- **Yacht, pontili, fanale**: nessun impatto (No Collision). Nell'area nuova il **Pontile_087** (X 2795, radice a Y 16500, 0,75 m dal ciglio) e i
  suoi yacht sono a portata di salto: chi ci sale cade in acqua. Altri yacht nell'acqua davanti all'area (X −1951..3659). Decide l'utente.

### Salvataggio, validazione, log, memoria
`save_dirty_packages` 12:39:26: 17 asset (9 mesh + 8 temporanei) + 36 OFPA + 1 external object (date su disco controllate); **nessun pacchetto
sporco**. Validazione `LaSpezia/`: **532/532 validi, 0 errori, 33 avvisi** = 27 noti + 6 "un solo LOD" (Fondale, Multipiano, Passerella,
Pianerottolo: pezzi unici; `TMPMB_..._YachtA_LOD1`, `_YachtB_LOD1`). Log: nessun errore (solo EOS/audio). **Memoria texture invariata:
235,5-236,2 MiB** (nessuna texture nuova, 138 texture); mesh nuove ~6,5k tri LOD0 in tutto.

### Render (`docs/qa/`, 1024 px, ombre, `r.Streaming.FullyLoadUsedTextures 1`)
- `uefn_mirabello_v1.png`: (−510, 15600, 440), pitch −9, yaw 90, FOV 80, dal calpestio del ponte verso l'arrivo. I parapetti del tratto finale
  si vedono **a giorno** (montanti, corrimano, cavi), **non** come pannelli pieni bianchi. Le auto del parcheggio appaiono quasi bianche
  (`T_Morin_Auto_v2_*` a LODBias 1 + mip in streaming, come nel §20): da guardare in sessione.
- `uefn_mirabello_v1_b.png`: (−1300, 19000, 180), pitch 4, yaw −84, FOV 80, dalla testata verso il ponte: scala, muro del pianerottolo in
  paramento, ringhiere, antenne e stralli.

### Temporanei e problemi aperti
- 8 `LaSpezia/_Temp/TMPMB_SM_Mirabello_{Pontile,YachtA,YachtB,Fanale}_LOD1/_LOD2`, nessun referencer; eliminabili con conferma dell'utente.
- **(blender-artist)** Ringhiera mancante sul bordo N del pianerottolo, Blender X −1,9..−0,55, Y −179.
- **(blender-artist)** `Blockout_Fondale_v4`: il blocco Z 7 m sporge di 16 m a ovest del multipiano (X −152..−136 m): versione tagliata a X ≥ −136.
- **(blender-artist)** UCX per la recinzione del Fondale (ora attraversabile).
- **(utente)** Pontile_087 e yacht senza collisione raggiungibili dall'area nuova: accettare (si cade in acqua) o dare collisione.
- **(qa-tester)** In sessione: barriere nuove, scala a rampa, passerella fino a terra, bordo aperto, auto quasi bianche.

## 29. Correzioni Mirabello v2 e auto bianche (2026-11-20, ~13:00-13:15 ora locale)

### A. Import (metodo §28: `ImportFile` da zero con nomi nuovi, materiali/texture off; nessun asset vecchio cancellato)
| Asset | Tri LOD0/1/2 | Convessi | Note |
|---|---|---|---|
| `Arte/Mirabello/SM_Mirabello_Pianerottolo_v2` | 704 | 9 (UCX) | `remove_lods` (pezzo unico), bbox identica alla v1 (X −1780..300 · Y 17900..18660 · Z 0..255) |
| `Arte/Mirabello/SM_Mirabello_Fondale_v2` | 549 | 1 (UCX recinzione, **nessun `remove_collisions`**) | `remove_lods`; nessun convesso automatico in più |
| `Arte/Mirabello/SM_Mirabello_YachtB_v2` | 522 / 282 / 77 | 0 (`remove_collisions`) | LOD1/2 da `_Temp/TMPMB_SM_Mirabello_YachtB_v2_LOD1/_LOD2` (`set_lod_from_static_mesh`), soglie 1,0/0,2/0,08, MinLOD Low/Medium 2 |
| `Blockout/SM_Blockout_Fondale_v5` | 397 | 41 (UCX) | `remove_lods`; slot `M_Blockout_Fondale` → `M_Blockout_Fondale`, `M_Blockout_Verde` → `MI_Morin_Prato_Mondo` (come v4) |
Tutti: Nanite off, Use Simple Collision As Complex, slot → stesse MI degli asset v1 (nessuna texture né materiale nuovo).

Posa: `Arte_Mirabello_Pianerottolo` → mesh v2 (Query Only, invariato); `Arte_Mirabello_Fondale` → mesh v2, **No Collision → `FortStaticMesh` Query Only**;
`Arte_Mirabello_YachtB` (HISM) → mesh v2, 23/23 istanze, No Collision; nuovo `Blockout_Fondale_v5` (dup. di `Blockout_Fondale_v4`, (0,0,0), Query Only,
Outliner `Blockout`). **Nascosto, non cancellato** (§14): `Blockout_Fondale_v4` (Visible falso, Hidden In Game, No Collision, collisione attore off).
Attori nel livello: 235 (+1). `SM_Mirabello_Pianerottolo`, `_Fondale`, `_YachtB` e `SM_Blockout_Fondale_v4` restano inutilizzati nel Content Browser.

Line trace (in editor):
- **Ringhiera N** (X −195..−50 ogni 5 cm, da Y 17960 a 17840, calpestio Z 130): colpita **30/30 a +20/60/100/115 cm**, 1/30 a +125 (parapetto del ponte),
  0/30 a +140 → altezza ~1,15-1,25 m, varco chiuso.
- **Recinzione** (X 1000..5000 ogni 50 cm, da Y 16700 a 18300): colpita **81/81 a Z 10/20/60/100/120**, mai a 130 → alta ~1,25 m, a Y 17243..17500
  (leggermente ruotata). Suolo sotto = `Blockout_Fondale_v5` Z 0. Trace verticali sul Fondale (griglia 4 m, 1035 punti): **0 colpi** → prati e
  asfalto restano senza collisione, l'unico convesso è la recinzione.
- **Fondale v5 vs v4** (`line_trace_component` sulle due mesh, griglia 2,5 m su tutta la bbox, 47.718 punti): **204 differenze, tutte a X −150,5..−138,
  Y 21850..30100**: v4 Z 700 (blocco) → v5 nessuna superficie. Il blocco non sporge più a ovest del multipiano; dentro l'impronta (X −135..−120)
  resta il blocco a Z 700. Nota: nella fascia tagliata non c'è suolo con collisione (fuori dall'area giocabile, oltre la barriera `Fondo`).
- Yacht a vela: render `docs/qa/uefn_mirabello_v2_yacht.png` (1900, 17300, 500), yaw −90, FOV 60: genoa **bianco** sugli yacht vicini (LOD0).
  Sugli yacht a 20-45 m (LOD1/LOD2) lo strallo mostra ancora **tratti neri** vicino alla base e in testa: probabili UV dei LOD1/2 non aggiornate.

### B. Auto tutte bianche: causa e correzione
- **Sintomo** (`docs/qa/uefn_auto_colori_prima.png`, camera di `uefn_parcheggio_v2.png`): auto completamente bianche, senza vetri, fanali né cerchi, cioè
  non un mip basso (le celle dell'atlante 3 × 3 sono grandi, ~680 px; un mip mescolato darebbe colori medi e vetri scuri), ma **nessuna texture**.
- **Prove:** `TextureToolset.GetSize` = **0 × 0** su 4 texture su 138: `T_Morin_Auto_v2_D`, `T_Morin_Imbarco_D`, `T_Morin_Imbarco_Legno_D`, `T_Ponte_Acciaio_D`
  (le uniche con "senza alfa" **e** LODBias 1 cambiati insieme, insieme a Pav_Terra_D e Banchina_Paramento_D che invece si erano compilate). Log:
  `LogTexture: Warning: ... contains no miplevels! (Format: 0)` per tutte e 4 alle **11:47:19 ora locale** (= passo "senza alfa + LODBias" del §27).
  Il sorgente è intatto (`ExportPng` del D: atlante 2048 con i 9 colori corretti). Impostazioni del D normali: LOD Group World, Mip Gen da gruppo,
  MaxTextureSize 0, streaming normale (NeverStream off), sRGB on. MI corrette: `MI_Morin_Auto_v2` = D/N/ORM giusti, `MI_Morin_Auto_v2_Luci` = D/N/ORM + `_E`
  (Emissive_Intensita 4) usata solo dalle auto in movimento. La `_E` era sana (2048). Luce/esposizione non c'entrano (le altre superfici sono normali).
- **Causa:** il LODBias è stato scritto mentre la ricompilazione asincrona dovuta a "senza alfa" era in corso → dati di piattaforma vuoti → il materiale
  campiona la texture di default (bianca). Riprodotto: riscrivere `lod_bias` su quella texture ha di nuovo dato "no miplevels" (log 13:09:13).
- **Correzione (memoria invariata):** sulle 4 texture `compression_no_alpha` False → attesa compilazione → True → attesa (GetSize di nuovo 2048/2048/2048/4096),
  LODBias 1 lasciato. Dopo: 138/138 texture con dimensione valida, nessun nuovo avviso. `T_Morin_Auto_v2_E` invariata (LODBias 1).
  **Memoria texture: 235,5-236,2 MiB, invariata** (stesse impostazioni del §27; la stima già le contava).
- **Regola:** dopo un cambio di compressione aspettare la fine della compilazione (GetSize > 32) prima di toccare LODBias o altro, e controllare GetSize ≠ 0.
- Render: `docs/qa/uefn_auto_colori_fix.png` (stessa camera di `uefn_parcheggio_v2.png`): colori, vetri, fanali, targhe corretti;
  `docs/qa/uefn_mirabello_auto_fix.png` (−300, 18750, 330), pitch −12, yaw 35, FOV 70: parcheggio di Mirabello colorato. Lo stesso guasto
  riguardava gli asset sull'atlante Imbarco (battelli, multipiano, pontili, yacht) e l'acciaio del ponte: ora hanno di nuovo la texture (yacht verificati nel render).

### Salvataggio, validazione
`save_dirty_packages` 13:10:31: 10 asset (4 mesh, 2 temporanei, 4 texture) + 5 OFPA (Pianerottolo, Fondale, YachtB, Fondale_v4, Fondale_v5); date su disco
controllate; **nessun pacchetto sporco**. Validazione `LaSpezia/`: **538/538 validi, 0 errori, 37 avvisi** (33 noti + "un solo LOD" sui nuovi pezzi
unici e temporanei).

### Temporanei e problemi aperti
- 2 `LaSpezia/_Temp/TMPMB_SM_Mirabello_YachtB_v2_LOD1/_LOD2`, nessun referencer; eliminabili con conferma dell'utente.
- **(blender-artist)** `SM_Mirabello_YachtB_v2_LOD1/_LOD2`: strallo con tratti neri da 20-45 m (UV del genoa non aggiornate nei LOD?).
- **(qa-tester)** Confermare in sessione e dopo un riavvio dell'editor che le 4 texture restino colorate.

## 30. Memoria reale di pubblicazione (Memory Calculation di UEFN, letta il 2026-11-20 ~13:30 ora locale)
Sola lettura, nessuna sessione avviata, nessuna modifica agli asset. Fonte: il calcolo ufficiale `LogValkyrieMemoryCalculation`
che UEFN rifà a ogni cook (avvio sessione / push changes) e pubblica nello **Spatial Profiler** come sorgente **"Pubblica"**
(metrica `ValkyrieFortniteEditorPublishMemory`, "Budget memoria mappa", categoria Pubblicazione). Letta con
`SpatialProfilerToolset.ProfilerToolset.ListSources/ListMetrics/GetMetricStats` e dal log dell'editor.

**Ultimo calcolo disponibile: cook delle 09:38 ora locale (2026-11-20)**, cioè con la sessione dell'utente del mattino.
È **precedente** a ponte (§27), riduzione texture (§27), Mirabello v1/v2 (§28-29): quei lavori entreranno nel prossimo cook.

| Voce | Byte | MiB | % del limite |
|---|---:|---:|---:|
| **Totale "Budget memoria mappa" (picco)** | **10.651.648** | **10,16** | **3,4 %** |
| Mesh statiche | 6.801.408 | 6,49 | 2,2 % |
| Blueprint (device, ecc.) | 1.133.568 | 1,08 | 0,36 % |
| Texture | 1.131.520 | 1,08 | 0,36 % |
| Materiali | 739.328 | 0,71 | 0,24 % |
| Livello | 494.592 | 0,47 | 0,16 % |
| Altro | 304.128 | 0,29 | 0,10 % |
| Audio | 47.104 | 0,04 | 0,01 % |
| **Limite (soglia di pubblicazione)** | **314.572.800** | **300** | 100 % |

Andamento nel log: 5,81 MB (19/11 16:56) → 8,16 MB (19/11 22:28) → 10,65 MB (20/11 09:38). Un solo campione
(`sampled=1`, cella da 2,59 km che copre tutta la mappa): il calcolo è fatto sull'isola intera, non per posizione.

**Lettura.** Il budget di pubblicazione conta la memoria **statica** dei pacchetti cotti. I mip delle texture in streaming
non ci entrano: alle 09:38 avevamo già ~200-260 MiB di texture secondo la stima a mano (§21-§26), ma la voce Texture vale 1,08 MiB.
Quindi **la stima a mano (236 MiB) e la soglia interna di 245 MiB non misurano il limite di Epic**: misurano (per eccesso) la memoria
texture a piena risoluzione, che conta per il pool di streaming e il download, non per il blocco di pubblicazione.

**LODBias → 0 su tutte (le 30 vicine alla corsia e le 19 del §27).** Effetto sul budget di pubblicazione: trascurabile
(la parte statica di una texture è l'header più la coda dei mip piccoli, indipendente dal LODBias; ordine dei KB, < 0,1 MiB in tutto).
Il ponte e Mirabello aggiungono soprattutto mesh: stima prudente del prossimo cook **15-25 MiB (5-8 %)**, margine > 90 % sul limite,
ben oltre il 15 % richiesto. Costo vero di LODBias 0: memoria texture a runtime (stima a mano: torna a 313,7-391,5 MiB di mip
a piena risoluzione, gestiti dallo streaming) e dimensione di download (limite 400 MiB; v7 era 21,4 MiB). **Nulla applicato**: decide l'orchestratore.

**Voci più pesanti per asset.** Gli strumenti MCP danno solo i totali per tipo e per cella; nessun elenco per asset, nessun file
di report su disco (`Saved/` del progetto e dell'editor controllati). Da leggere a mano nel pannello (vedi sotto).

**Streaming World Partition: NON attivo** (evidenza indiretta: `FortWorldSettings.bHideEnableStreamingWarning = false`, cioè
l'avviso "streaming disattivato" è ancora mostrato; e il calcolo usa un solo campione su tutta la mappa). La proprietà
`WorldPartition.bEnableStreaming` non è leggibile via MCP. Se si attivasse, il budget si calcolerebbe per posizione del giocatore
(picco della cella peggiore, non il totale): con 3,4 % sul totale non serve. Decisione del progetto invariata: non accettare il popup.

**Per l'utente, dopo la prossima sessione o push changes** (il cook rifà il calcolo): scheda **Spatial Profiler** → sorgente
**"Pubblica"** → metrica **"Budget memoria mappa"** (unità byte; soglia 314.572.800 = 300 MiB); sotto "Memoria mappa per tipo" le voci
Texture / Mesh statica / Materiale / Blueprint / Audio / Livello / Altra. Se il pannello mostra l'elenco degli asset della cella,
annotare i primi 15. In alternativa, nel registro di output cercare `Memory calculation complete: peak=` (byte).

**Proposta:** sostituire la soglia interna di 245 MiB con il limite reale (300 MiB di memoria statica, con allarme al 85 % = 255 MiB
del valore misurato) e trattare la memoria texture a piena risoluzione come voce di qualità/prestazioni, da verificare in sessione
con lo Spatial Profiler (metriche client, profilo Desktop) e non come vincolo di pubblicazione.

**Decisione (2026-11-20, utente tramite orchestratore):** la soglia interna di 245 MiB è sostituita dal limite reale: **300 MiB di memoria
statica di pubblicazione, allarme all'85 % (255 MiB)**, controllato sul valore **"Budget memoria mappa" della sorgente "Pubblica"** dello
Spatial Profiler. Le stime "metodo §21" restano solo informative (memoria texture a runtime). Riga in `docs/decisioni.md`.

## 31. LODBias 0 su tutte le texture (2026-11-20, ~13:18-13:22 ora locale)
- Inventario `LaSpezia/`: 138 Texture2D, **49 a LODBias 1** (nessuna a 2): `T_Morin_Gazebo_Fregio_*`, `T_Banchina_Paramento_*`, `T_Banchina_Ciglio_*`,
  `T_Pav_Terra_*`, `T_Albero_Latifoglia_Chioma_*`, `T_Molo_Asfalto/Facciate/Masselli_*`, `T_Morin_PinoDomestico_Chioma_*`, `T_Morin_Oleandro_Chioma_*`,
  `T_Morin_Prato_*`, `T_Parcheggio_Asfalto_*`, `T_Morin_Auto_v2_D/N/ORM/E`, `T_Morin_Imbarco_*`, `T_Morin_Imbarco_Legno_*`, `T_Ponte_Acciaio_*` (4096).
- Procedura (regola §29): **una texture alla volta**: `finish_all_asset_compilation` → `lod_bias = 0` → `finish_all_asset_compilation` →
  `TextureToolset.GetSize` > 32 → successiva. 49/49 a dimensione piena (2048, Ponte_Acciaio 4096; Fregio 2048 × 512). "Compress Without Alpha" non toccato.
- Controllo finale: **138/138** a LODBias 0 e dimensione valida; nessun nuovo `contains no miplevels` nel log (gli ultimi sono quelli già noti del §29).
- Salvati i 49 pacchetti; poi **0 pacchetti sporchi** (contenuti e mappe).
- Validazione `LaSpezia/` (`validate_assets_with_settings`): **538 controllati, 538 validi, 0 errori**, 37 avvisi tutti di `ValkyrieValidator_StaticMesh`
  (già noti, conteggio vertici); `ValkyrieValidator_Textures` 138, 0 avvisi.
- Render `docs/qa/uefn_lodbias0_parcheggio.png` (camera di `uefn_auto_colori_fix.png`: UE 2150, −10660, 212; yaw −8; pitch −6; FOV 78; 1024 px; ombre;
  mip forzati residenti 20 s): auto colorate con vetri, fanali e targhe; asfalto, strisce, chiome e palme nitidi.
- Memoria: budget di pubblicazione invariato in pratica (§30); stima a mano a piena risoluzione (solo informativa) ≈ 314-392 MiB a runtime in streaming.
  Da rileggere "Budget memoria mappa" (sorgente "Pubblica") dopo la prossima sessione dell'utente.

## 32. Blocco 2 v1: passeggiata X 251-566 (2026-11-20, ~13:00-13:25 ora locale)

Sorgenti: `exports/blocco2/` (5 asset con LOD, 7 pezzi unici, 9 CSV in coordinate UE), `exports/blockout/SM_Blockout_{Passeggiata_B2,Fondale_B2_Terreno}.fbx`,
texture `blender/textures/blocco2/T_Morin_Corten_D/N/ORM.png`. Metodo del §13/§21 (LOD0 col nome finale via `ImportFile`, materiali/texture off;
LOD1/2 come `_Temp/TMPB2_<asset>_LOD1/2`; `remove_lods` + `set_lod_from_static_mesh(..., True)`; sezioni dei LOD1/2 rimappate sugli slot 0/1;
Nanite off; Use Simple Collision As Complex; soglie 1,0/0,2/0,08; MinLOD Low/Medium 2 sulle mesh a 3 LOD, 0 sui pezzi unici e sui temporanei).
Tutti gli FBX LOD0 hanno UCX (controllato nei file): nessun `remove_collisions`. Nessun attore né asset cancellato.

### Asset (`LaSpezia/Arte/Blocco2`, blockout in `LaSpezia/Blockout`)
| Asset | Tri LOD0/1/2 | Bbox locale (uu) | Convessi | Slot → MI |
|---|---|---|---|---|
| `SM_Morin_Cannone` | 1.208 / 840 / 280 | X ±51 · Y −112..145 · Z 0..111 | 2 | `MI_Banchina_Ghisa`, `MI_Morin_Cannone_Legno` |
| `SM_Morin_Redamare` | 612 / 540 / 468 | X ±400 · Y ±30 · Z 0..135 | 2 | `MI_Morin_Corten` |
| `SM_Banchina_Angolo_MoloItalia` | 1.311 / 731 / 31 | X 0..762 · Y −55..3216 · Z −300..0 | 2 | `MI_Banchina_Blocchi`, `MI_Banchina_Paramento` |
| `SM_Morin_ChioscoOttagonale` | 138 / 122 / 106 | X ±370 · Y ±370 · Z 0..345 | 2 | `MI_Morin_Chiosco`, `MI_Morin_Dehors` |
| `SM_Morin_AstaBandiera` | 140 / 112 / 70 | X ±22 · Y ±21 · Z 0..1152 | 2 | `MI_Pav_Fascia` |
| `SM_Pav_Camminamento_4m_B2` | 2 | X 0..400 · Y −940..−54 · Z 0 | 1 (Z −30..0) | `MI_Pav_Lastre` |
| `SM_Pav_FasciaPalme_Fine` | 36 | X 0..900 · Y −10200..−8915 · Z ±15 | 1 | `MI_Pav_Cubetti`, `MI_Pav_Fascia` |
| `SM_Morin_Prato_Giardini_B2` | 105 | X 25000..55875 · Y −12085..−10190 · Z −5..8 | 3 | `MI_Morin_Prato` |
| `SM_Pav_Vialetti_B2` | 26 | X 28731..55875 · Y −11800..−10096 · Z 5..11 | 9 | `MI_Pav_Cubetti` |
| `SM_Pav_Piazzetta_Chiosco_B2` | 18 | X 52660..55875 · Y −11545..−10200 · Z 7..15 | 1 | `MI_Pav_Cubetti`, `MI_Pav_Fascia` |
| `SM_Pav_Piazzale_Fine_B2` | 10 | X 54927..56600 · Y −12100..−4709 · Z −300..0 | 3 | `MI_Pav_Cubetti` |
| `SM_Pav_Scritta_Morin` | 265 | X 55467..55802 · Y −9960..−9260 · Z 15,3 | 1 | `MI_Pav_Fascia` |
| `Blockout/SM_Blockout_Passeggiata_B2` | 19 | X 25000..55920 · Y −12100..−7927 · Z −300..−15 | 1 | `M_Blockout_Pietra` → `MI_Pav_Lastre` |
| `Blockout/SM_Blockout_Fondale_B2_Terreno` | 10 | X 33000..58000 · Y −30000..−12085 · Z −300..0 | 1 | `M_Blockout_Verde` → `MI_Morin_Prato_Mondo` |

- **Texture:** `T_Morin_Corten_D/N/ORM` 1024 (Poly Haven, CC0) in `Arte/Blocco2`; N = Normalmap senza flip, ORM = Masks, sRGB off, LODBias 0.
  Regola §29 rispettata (una alla volta, `GetSize` = 1024 dopo ogni cambio). Texture del progetto: 141 (+3).
- **MI nuove** (`Arte/Blocco2`, parent `M_Morin_Master_PBR`): `MI_Morin_Corten` (D/N/ORM corten) e `MI_Morin_Cannone_Legno`
  (`T_Morin_Imbarco_Legno_D/N/ORM`, Tinta 0,30 / 0,22 / 0,16). Tutti gli altri slot sulle MI esistenti.
- **Log:** `SM_Morin_ChioscoOttagonale` (e i suoi LOD) dà "basi tangenti degeneri / normali quasi nulle": facce degeneri nel modello (blender-artist).

### Posa (Outliner `Arte/Blocco2/<gruppo>`, blockout in `Blockout`; HISM nuovi, nessuna istanza aggiunta agli HISM del Blocco 1)
HISM duplicati da `Arte_Arredi_Tombini` (Query Only `FortStaticMesh`, Static) o da `Arte_Viale_PalazzoA` (No Collision) + `clear_instances`;
pezzi unici duplicati da `Arte_Arredi_Gazebo`, l'ancora da `Arte_Banchina_AncoraMonumento`, i blockout da `Blockout_Fondale_v5`. Trasformazioni dal CSV
(yaw, scala uniforme `scala`). **620 istanze** in 45 attori (654 righe − 34 auto statiche non posate).

| Gruppo | Attori (istanze) |
|---|---|
| banchina | `Arte_B2_Banchina_Mod4m_v2` (68), `_Mod4m_Nicchia` (6), `_Scaletta_v2` (6), `Arte_B2_Ancora_02` (1) |
| pav | `Arte_B2_Pav_Camminamento_4m_B2` (77), `_Cordolo_9m` (34), `_FasciaPalme_9m` (33), `_Aiuola` (68), `Arte_B2_Fascia_33` (FasciaPalme_Fine) |
| palme | `Arte_B2_Palme_Morin_PalmaA` (68) |
| arredi | `Arte_B2_Arredi_Morin_{Panchina 17, Cestino 11, Lampione 8, Tombino 10}` |
| giardini | `Arte_B2_Giardini_Morin_{OleandroAlberello_Bianco 27, _Rosa 26, PanchinaLunga_Mod 63}` |
| viale | `Arte_B2_Viale_Italia_Strada_v2` (13, No Collision), `Arte_B2_Viale_Spartitraffico_Fiori` (18, No Collision), `Arte_B2_Viale_Morin_Semaforo` (4) |
| fondale | `Arte_B2_Fondale_Palazzo_{A,B,C}` (2+2+2), `_Albero_LatifogliaA/B` (4/5), `_Morin_PinoDomestico` (7), `_Morin_PalmaA` (6): tutti No Collision (come `Arte_Viale_GP_*`) |
| chiosco | `Arte_B2_Chiosco_Morin_{Ombrellone, TavoloSet, Sgabello}` (4 ciascuno), `_Fioriera` (2), `_FiorieraB` (2), `_Lampione` (2) |
| nuovi | `Arte_B2_Nuovi_Morin_Cannone` (2), `_AstaBandiera` (3), `Arte_B2_Redamare`, `Arte_B2_Angolo_MoloItalia`, `Arte_B2_ChioscoOttagonale`, `Arte_B2_Morin_Prato_Giardini_B2`, `Arte_B2_Pav_{Vialetti_B2, Piazzetta_Chiosco_B2, Piazzale_Fine_B2, Scritta_Morin}`; `Blockout_Passeggiata_B2`, `Blockout_Fondale_B2_Terreno` |

**Nascosto, non cancellato** (§14): `Arte_Banchina_Testata_Fine`. Attori nel livello: 290 (+55).

### Barriere (`Device/Barriere`, copie con le stesse opzioni: Scatola, invisibile, sempre attiva, altezza 10, blocca proiettili)
Segno della Y verificato sulle esistenti: `Barriera_LatoCitta` a Y −11930 (città = Y negativo), `Barriera_Acqua_LatoMare` a Y +30928 (mare = Y positivo).
**Deroga:** `BarrierWidth` accetta solo valori fissi (… 20, 30, 40, 50, 60 …): 51 e 56 non esistono. Usati 50 e 60 con i centri richiesti.

| Label | Centro | Unità L × P | Ingombro (`BarrierBounds`) |
|---|---|---|---|
| `Barriera_FineBlocco` (spostata) | (56700, 10930, −700) | 0,5 × 90 | X 56572..56828 · Y −12110..33970 |
| `Barriera_LatoCitta_B2` (nuova) | (43872, −11930, −700) | **50** × 0,5 | X 31072..56672 · Y −12058..−11802 |
| `Barriera_Acqua_LatoMare_B2` (nuova) | (42700, 30928, −700) | **60** × 0,5 | X 27340..58060 · Y 30800..31056 |

Continuità sui bounds, passo 4 uu: lato città X −3510..56828 (tratto del parcheggio invariato), lato mare X −17600..56828, fine blocco
Y −12058..31056: **nessun varco**. Sovrapposizioni ai raccordi: LatoCitta/LatoCitta_B2 32 uu in X (stessa fascia Y), LatoCitta_B2/FineBlocco 100 uu,
LatoMare/LatoMare_B2 1140 uu; gli spigoli (56572; −11802) e (56572; 30800) sono dentro due barriere. Molo Italia chiuso da `Barriera_FineBlocco`.

### Acqua
Acqua V2 limitata a 100 tiles (512 m): `Acqua_Golfo_Device` resta X −17100..34100. Nuovo **`Acqua_Golfo_Device_B2`** (copia, stesse opzioni:
profondità 84, altezza 1, 100 % verticale, tipo Default, sempre attivo) al centro (45876, 9550, −484), larghezza **46** → volume
`FortWaterBodyCubeVolumeComponent` **X 34100..57652** · Y −11954..31054 · Z −484..−100, identico in Y e Z al primo. Bordo comune a X 34100:
**fessura 0, sovrapposizione 0** (il riquadro di sola edizione è rientrato di 115-250 uu, ma non è l'acqua).

### Traffico (`LS_Viale_Traffico`)
Le 34 auto statiche del CSV viale **non posate** (richiesta dell'utente). Sequenza estesa: giro **90 s** (frame 0-2700 a 30 fps, prima 60 s),
corsa **X −15000 ↔ 57300** (723 m, prima 480 m), sezioni Transform 0-2700, chiavi X lineari durante la corsa e costanti nell'attesa a Z −3000 (stesso schema
del §25; le auto a cavallo del giro hanno la stessa X a frame 0 e 2700). Corse: 62,0 s a 42 km/h, 76,6 s a 34, 65,1 s a 40, 84,0 s a 31.
**+7 auto** (`Arte_Viale_Traffico_14..20`, duplicate dalle esistenti: Movable, No Collision, `MI_Morin_Auto_v2_Luci`; binding possessable nuovi) per
mantenere la densità: 21 auto, partenze ogni 15 s (corsie mare 2 e città), 22,5 s (mare 1), 18 s (striscia città).
Verifica (scrub ogni 10 frame, interpolazione ricostruita dalle chiavi): tratto Blocco 1 (X −16..326 m) **7,8 auto in media** (max 9, come prima),
tratto Blocco 2 (X 326..573 m) 5,7 (max 8); distanza minima fra auto della stessa corsia **155 m**; nessun salto con l'auto visibile.
Le auto dei clacson sono in strada agli istanti delle tracce Audio (Traffico_12 a 3,0/3,65 s, _00 a 19 s, _08 a 41 s); lo schema ora si ripete ogni 90 s.
Salti: a X −150 m (come prima) e a **X +573 m**, fine dei moduli viale del Blocco 2 (visibile da lontano dal piazzale finale).

### Verifiche (line trace in editor; prop ignorati per suolo e gradini)
- **Suolo X 248..566** (griglia 100 × 100 uu dal ciglio a Y −11790, 12.748 punti): **0 buchi**; gli unici 30 senza impatto sono a X 566,0
  (bordo del piazzale, oltre la faccia interna della barriera a 565,72). `Blockout_Passeggiata_B2` non è mai la superficie più alta.
- **Gradini:** nessuno > 40 cm. Salti trovati: cordolo 15 cm, piazzetta/scritta/fascia → piazzale 15 cm (atteso), prato → fascia 7, vialetti 2-10, aiuole 2.
- **Raccordo B1/B2** (X 249..254, passo 10 × 20 uu, 5.661 punti): 0 buchi; profili lungo X a Y −79,9 / −82 / −85 / −88,8 / −89 / −90 / −95 / −101 m
  con salto massimo **0 cm** (2 cm sul bordo aiuola): camminamento Z 0, striscia tattile 1,2, cordolo e fascia 15, banchina −0,5 continui.
- **Angolo verso il Molo Italia:** bordo terra monotono (smusso da X 549 a Y −79 fino a X 554,2 a Y −48), nessun buco interno. Oltre Y −47,09 il piazzale
  finisce sull'acqua (ciglio, come la banchina): Blocco 3 non ancora costruito.
- **Collisione prop:** cannoni 2/2, aste 3/3, panchine 17/17, panchine lunghe 63/63, lampioni 8/8, cestini 11/11, palme 68/68, tavoli 4/4,
  REDAMARE 30/30 trace orizzontali, chiosco ottagonale colpito (22/30, i mancati sono oltre il raggio di 3,7 m).

### Salvataggio, validazione, render
`save_dirty_packages`: **0 pacchetti sporchi**; 97 `.uasset` con data nuova (57 OFPA, 17 in `Arte/Blocco2`, `LS_Viale_Traffico`, i 2 blockout).
Validazione `LaSpezia/`: **567/567 validi, 0 errori, 41 avvisi** (`ValkyrieValidator_StaticMesh`: i 37 noti + "un solo LOD" sui nuovi `TMPB2_*`).
Log: nessun errore nuovo sul progetto (solo `LogAudioMixer` di sistema e gli avvisi di tangenti del chiosco ottagonale).
Render 1024 px, ombre, mip forzati (`docs/qa/`): `uefn_blocco2_redamare.png` (25420, −9150, 165; yaw 90; pitch −4; FOV 70),
`uefn_blocco2_infilata.png` (26300, −9610, 185; yaw 0; pitch −2; FOV 75), `uefn_blocco2_fine.png` (56150, −9610, 180; yaw 180; pitch −12; FOV 75).

### Temporanei e problemi aperti
- 10 nuovi `LaSpezia/_Temp/TMPB2_SM_{Morin_Cannone, Morin_Redamare, Banchina_Angolo_MoloItalia, Morin_ChioscoOttagonale, Morin_AstaBandiera}_LOD1/_LOD2`;
  eliminabili con conferma dell'utente.
- **(blender-artist)** `SM_Morin_ChioscoOttagonale`: tangenti degeneri/normali nulle (facce ad area zero?).
- **(qa-tester)** In sessione: traffico a 90 s con 21 auto (loop, salto a X 573 m dal piazzale), barriere B2 (non visibili ai trace in modalità Crea),
  bordo acqua tra i due device Acqua V2 a X 341 m, piazzale finale sull'acqua oltre Y −47 m.
- Memoria: +3 texture 1024 (~2,7 MiB a runtime), mesh trascurabili; rileggere "Budget memoria mappa" dopo la prossima sessione (§30).

## 33. Blocco 2 v2 e Molo Italia v1 (2026-11-20, ~14:00-15:25 ora locale)

Sorgenti: `exports/blocco2/` (CSV `blocco2_nuovi_v2.csv`), `exports/molo_italia/` (65 FBX, CSV `molo_italia_posizioni_v1.csv`, 315 righe),
texture `blender/textures/blocco2/T_Morin_Bandiere_*` e `blender/textures/molo_italia/`. Metodo del §32 (LOD0 col nome finale via `ImportFile`,
materiali/texture off; LOD1/2 come `_Temp/TMPB2V2_*` e `_Temp/TMPB3_*`; `remove_lods` + `set_lod_from_static_mesh(..., True)`; sezioni rimappate
per nome di slot; Nanite off; Use Simple Collision As Complex; soglie 1,0/0,2/0,08). Nessun attore né asset cancellato.
**Insidia nuova:** modificare `sm.static_materials[i].material_interface` e riscrivere l'array non assegna nulla (le voci sono copie):
usare `StaticMesh.set_material(i, mi)`. Prima della correzione le mesh nuove risultavano con `WorldGridMaterial`.

### A. Blocco 2 v2 (`LaSpezia/Arte/Blocco2`)
| Asset | Tri LOD0/1/2 | Bbox locale (uu) | Convessi | Slot → MI |
|---|---|---|---|---|
| `SM_Morin_ScrittaLaSpezia` | 420 / 364 / 296 | X ±400 · Y ±30 · Z 0..135 | 2 | `MI_Morin_Corten` |
| `SM_Morin_ChioscoOttagonale_v2` | 138 / 138 / 106 | X ±370 · Y ±370 · Z 0..312 | 2 | `MI_Morin_Chiosco`, `MI_Morin_Dehors` |
| `SM_Pav_Piazzale_Fine_B2_v2` | 10 | X 54927..56600 · Y −12100..−4709 · Z −300..0 | 3 | `MI_Pav_Cubetti` |
| `SM_Morin_Bandiera_Italia/_Comune/_Aquile` | 96 / 24 / 4 | X 6..240 · Y −16..11 · Z 955..1125 | 0 | `MI_Morin_Bandiere` |
- Texture `T_Morin_Bandiere_D/N/ORM` 2048 (D con alfa), N Normalmap, ORM Masks sRGB off, LODBias 0, regola §29 (una alla volta, `GetSize` 2048).
- `MI_Morin_Bandiere` su `M_Morin_Master_PBR_Masked` (two-sided, il master delle chiome).
- **Sostituzioni (cambio di mesh sull'attore, stesse trasformazioni):** `Arte_B2_Redamare` → mesh `SM_Morin_ScrittaLaSpezia`, rinominato
  **`Arte_B2_ScrittaLaSpezia`** (25420, −8255, 0; yaw 0,1241): REDAMARE non è più in scena; `Arte_B2_ChioscoOttagonale` → `_v2` (55206, −10872, 15);
  `Arte_B2_Pav_Piazzale_Fine_B2` → `_v2`. Le mesh v1 restano nel Content Browser, non più referenziate dagli attori.
- **Bandiere:** 3 attori `Arte_B2_Bandiera_{Italia,Comune,Aquile}` (Outliner `Arte/Blocco2/nuovi`) alle posizioni delle 3 aste del CSV, yaw −70, No Collision.
- Avvisi di tangenti degeneri: **nessuno** sul chiosco v2 (log controllato dopo l'import).

### B. Molo Italia v1 (`LaSpezia/Arte/MoloItalia`)
| Asset | Tri LOD0/1/2 | Bbox (uu) | Convessi | MinLOD L/M |
|---|---|---|---|---|
| `SM_MoloItalia_Suolo` | 66 | X 55510..68870 · Y −4162..33260 · Z −300..12 | 4 | 0 |
| `SM_MoloItalia_Suolo_Radice` | 104 | X 55500..64000 · Y −12085..−130 · Z −300..0 | 4 | 0 |
| `SM_Molo_Scogliera_A/B/C` | 1362/342/182 · 1282/322/182 · 1442/362/182 | ~X −87..864 · Y −84..664 · Z −326..48 | 1 | 2 |
| `SM_MoloItalia_Dito` | 142 / 142 / 14 | X 0..4950 · Y ±300 · Z −350..1 | 1 | 0 |
| `SM_MoloItalia_Faro` | 2144 / 1316 / 432 | X ±205 · Y ±205 · Z 0..840 | 4 | 0 |
| `SM_MoloItalia_RistorantePiccioni` | 1748 / 1508 / 208 | X −1280..975 · Y −585..516 · Z −200..600 | 11 | 0 |
| `SM_MoloItalia_Capitaneria` | 998 / 766 / 98 | X 58630..61755 · Y −8075..−4395 · Z 0..1515 | 3 | 0 |
| `SM_MoloItalia_Edificio4P` | 266 / 266 / 34 | X 57895..59385 · Y −4085..−1905 · Z 0..2315 | 1 | 0 |
| `SM_MoloItalia_EdificioEst` | 50 / 50 / 34 | X 61514..63086 · Y −4136..−1935 · Z 0..1120 | 1 | 0 |
| `SM_MoloItalia_InfoPoint_Blu/_Rosso` | 38 | X ±185 · Y ±185 · Z 0..300 | 1 | 2 |
| `SM_Morin_LampionePastorale` | 768 / 508 / 160 | X −20..113 · Y ±23 · Z 0..505 | 2 | 2 |
| `SM_MoloItalia_RinghieraModulo` | 132 / 100 / 56 | X −3..203 · Y ±8 · Z 0..102 | 1 | 2 |
| `SM_MoloItalia_Monumento` | 465 / 423 / 333 | X 54835..55500 · Y −4705..−3855 · Z −120..285 | 13 | 0 |
| `SM_MoloItalia_MonumentoAlpini` | 72 | X ±110 · Y ±80 · Z 0..255 | 2 | 2 |
| `SM_MoloItalia_Rimorchiatore_Tiramolla/_Spingitutto/_Ostinato` | 2032/1488/124 · 2112/1568/124 · 1896/1352/124 | X ±1500 · Y ±540 · Z −360..1250 | 2 | 2 |
| `SM_MoloItalia_Motovedetta` | 1388 / 1340 / 72 | X ±800 · Y ±233 · Z −130..600 | 2 | 2 |
| `SM_MoloItalia_NaveCrociera` | 1126 / 1062 / 130 | X ±12500 · Y ±1615 · Z −800..5200 | 0 | 2 |
| `SM_MoloItalia_GruPortuale` | 92 | X −900..900 · Y −4000..1300 · Z 0..5910 | 0 | 2 |
- Slot → MI: `M_MoloItalia_Tinte/_Cemento/_Facciata` → `MI_MoloItalia_*`, `M_Molo_Scogliera` → `MI_Molo_Scogliera` (nuove, `M_Morin_Master_PBR`);
  `M_MoloItalia_FaroLuce` → `MI_MoloItalia_FaroLuce`; riusate `MI_Molo_Asfalto`, `MI_Morin_Ghisa`, `MI_Morin_Globo`, `MI_Pav_Fascia`, `MI_Pav_Cubetti`,
  `MI_Banchina_Paramento`. Nessuno slot senza MI.
- Texture (12, `Arte/MoloItalia`): `T_MoloItalia_Tinte_*`, `T_MoloItalia_Facciata_*`, `T_Molo_Scogliera_*` 1024, `T_MoloItalia_Cemento_*` 2048;
  LODBias 0, regola §29 rispettata, tutte con dimensione valida. Texture del progetto: 156 (+15).
- LOD2 sensibilmente più bassi del LOD0 (non è una rotazione): `Edificio4P` Z max 1480 contro 2315, `Capitaneria` 1000 contro 1515,
  rimorchiatori 800 contro 1250, motovedetta 330 contro 600: a distanza la sagoma si abbassa di colpo.

### Faro lampeggiante Fl R 4 s (senza Verse)
- Master nuovo **`Arte/Materiali/M_Morin_Master_Lampeggio`** (opaco, usage ISM e Nanite): Emissive = `Colore × Emissivo × If(fmod(Time + Fase, Periodo) < Acceso, 1, Spento_Residuo)`;
  BaseColor = `Colore × BaseColor_Mult`. Parametri: `Periodo` 4, `Acceso` 1, `Fase` 0, `Spento_Residuo` 0, `Emissivo`, `Colore`, `Roughness`, `BaseColor_Mult` 0,6.
- `MI_MoloItalia_FaroLuce`: Colore (1; 0,02; 0,01), Emissivo 3, Periodo 4, Acceso 1 → **1 s acceso, 3 s spento**. Verificato con 11 render a 0,7-0,8 s
  di distanza: lanterna accesa solo quando `fmod(t, 4) < 1`. Libreria shader +1 master.
- Facoltativo fatto: **`Luce_Faro_MoloItalia`** (Point Light, Outliner `Luci`) a (67860, 32710, 732) dentro la lanterna, rossa, 300 cd, raggio 2500,
  senza ombre, Movable, con light function **`Arte/MoloItalia/M_MoloItalia_FaroLampo_LF`** (stessa formula, 1 s su 4). Costo: una luce dinamica senza ombre.
- Insidia: i pin del nodo If si chiamano `A > B`, `A == B`, `A < B` (con spazi). Con `A>B` la connessione fallisce in silenzio e la validazione segnala
  "Missing If AGreaterThanB input".

### Posa (Outliner `Arte/MoloItalia/<gruppo>`)
HISM duplicati da `Arte_B2_Banchina_Mod4m_v2` (Query Only `FortStaticMesh`, Static) o da `Arte_B2_Fondale_Morin_PalmaA` (No Collision) + `clear_instances`;
pezzi unici duplicati da `Arte_B2_ChioscoOttagonale`; override di materiale azzerati. **315 istanze**, tutte le righe del CSV (yaw, scala uniforme).

| Gruppo | Attori (istanze) |
|---|---|
| suolo | `Arte_B3_Suolo`, `_Suolo_Radice`, `_Monumento`, `_Capitaneria`, `_Edificio4P`, `_EdificioEst` |
| banchina | `Arte_B3_banchina_Mod4m_v2` (107), `_Bitta_v2` (25) |
| scogliera | `Arte_B3_scogliera_Scogliera_A/B/C` (18/19/18) |
| dita | `Arte_B3_dita_Dito` (2), `_Bitta_v2` (16) |
| landmark | `Arte_B3_Faro`, `Arte_B3_RistorantePiccioni`, `Arte_B3_MonumentoAlpini` |
| arredi | `Arte_B3_arredi_{LampionePastorale 19, RinghieraModulo 14, Panchina 8, NewJersey 5}` |
| radice | `Arte_B3_radice_{InfoPoint_Blu 2, PalmaA 5, PinoDomestico 4}`, `Arte_B3_InfoPoint_Rosso` |
| auto | 9 HISM `Arte_B3_auto_Auto_*_Col_v2_*` (30) |
| barche | `Arte_B3_barche_Battello` (2), `_Motovedetta` (2), `Arte_B3_Rimorchiatore_{Tiramolla,Spingitutto,Ostinato}` |
| fondale | `Arte_B3_NaveCrociera`, `Arte_B3_fondale_GruPortuale` (5): No Collision |

Attori nel livello: 291 → **344** (+3 bandiere, +40 molo, +5 barriere nuove, +2 device Acqua V2 con i loro 2 `BP_FortWaterBodyCubeVolume_C`, +1 luce; `Arte_B2_Redamare` rinominato).

### Barriere (`Device/Barriere`, copie di `Barriera_LatoCitta_B2` con le stesse opzioni) e acqua
`BarrierWidth/Depth` accettano solo 0,01 · 0,05 · 0,5 · 1…20 · 30 … 100 (unità da 512 uu): servono 6 pezzi.

| Label | Centro | L × P | Ingombro |
|---|---|---|---|
| `Barriera_FineBlocco` (**spostata** da X 56700) | (64128, −7093, −700) | 0,5 × **20** | X 64000..64256 · Y −12213..−1973 |
| `Barriera_LatoCitta_B3` | (60416, −11957, −700) | 15 × 0,5 | X 56576..64256 · Y −12085..−11829 |
| `Barriera_Acqua_RadiceEst_B3` | (67968, −1026, −700) | 16 × 4 | X 63872..72064 · Y −2050..−2 |
| `Barriera_Acqua_LatoPiuX_B3` | (72128, 18430, −700) | 0,5 × 80 | X 72000..72256 · Y −2050..38910 |
| `Barriera_Acqua_LatoMare_B3` | (64576, 35128, −700) | 30 × 0,5 | X 56896..72256 · Y 35000..35256 |
| `Barriera_Acqua_Raccordo_B3` | (57932, 33004, −700) | 0,5 × 9 | X 57804..58060 · Y 30700..35308 |

- `Barriera_FineBlocco` non può arrivare a Y −130 (24 unità non esistono): il tratto Y −1973..−130 è chiuso da `RadiceEst_B3`, che occupa una striscia di
  1,28 m (X 63872..64000) all'angolo est della radice sul mare. Lato città a Y −12085 come richiesto (faccia esterna sul bordo della radice).
- Nessuna barriera sul ciglio del molo. `Barriera_Acqua_LatoMare_B2` (Y 30928, fino a X 58060) resta com'era; il raccordo la collega alla nuova linea Y 35000.
- **Continuità:** percorso lungo il perimetro (città B2 → città B3 → fine radice → costa est → lato +X → lato mare B3 → raccordo → mare B2) campionato
  ogni **4 uu**: 23.899 punti, **0 scoperti**; flood fill a 64 uu da (60000, 10000) nel riquadro X 50000..76000 · Y −14000..40000: **nessuna fuga**
  a est, a nord o verso la città.
- **Acqua V2** (copie di `Acqua_Golfo_Device_B2`, stesse opzioni, Z −484, altezza 1): **`Acqua_Golfo_Device_B3`** larghezza 29 × profondità 69 →
  X 57652..72500 · Y −130..35198; **`Acqua_Golfo_Device_B3_Nord`** 7,5 × 8,09375 → X 53812..57652 · Y 31054..35198. Bordi comuni con B2 a X 57652 e
  Y 31054 senza fessure né sovrapposizioni. Insieme a B2 coprono il box X 54000..72000 · Y −130..35000.

### Verifiche (line trace in editor)
- **Suolo continuo** (griglia 100 × 100 uu su X 54800..69200 · Y −12100..33500, 66.265 trace): ricerca in ampiezza dal piazzale B2 (56000, −9000)
  con gradino ≤ 40 cm: **raggiunte tutte** le celle di `Suolo`/`Suolo_Radice` (16.176 celle in tutto), 62 celle entro 5 m dal faro, Y max 33400.
- **Gradini** sul percorso (suolo, radice, piazzale B2, dita): massimo **15,3 cm** (scritta Morin, piazzetta); marciapiede del molo **12 cm**;
  B2 → radice 0 cm. Salti > 40 cm solo dentro la scogliera (pendenza 50-55 cm/m), sul monumento (gradoni 70 cm) e sullo zoccolo del faro.
- **Ristorante:** passerelle (Z −30..0) e coperta (Z −20) raggiungibili dal molo; **terrazza (Z 300) calpestabile ma NON raggiungibile**: la scala
  (cuneo X −915..−255 locale, Y 305..465) passa sotto la soletta della terrazza (convesso unico X ±955 · Y ±495 · Z 275..300). Sweep di capsula
  r 34 / hh 88 lungo la scala: blocco contro la soletta a Z 275 dopo ~2,4 m. Da correggere in Blender (vano scala aperto nella soletta e nel suo UCX).
- **Collisioni:** faro 1/1, ristorante 1/1, Capitaneria 16/16 trace orizzontali, Edificio4P 15/16 (il 16° colpisce un'auto parcheggiata a 40 cm dal muro),
  EdificioEst 16/16, monumento 8/8 sotto i 2,85 m, Monumento Alpini 1/1, lampioni 19/19, ringhiere 14/14, New Jersey 5/5, panchine 8/8, auto 30/30,
  info point 3/3, palme 5/5, pini 4/4, battelli 2/2, motovedette 2/2, rimorchiatori 3/3. **Senza collisione:** nave da crociera (0 impatti su 33 trace
  verticali) e gru (0/5).

### Salvataggio, validazione, log, render
`save_dirty_packages`: **0 pacchetti sporchi**. Validazione `LaSpezia/`: **671/671 validi, 0 errori, 56 avvisi** (`ValkyrieValidator_StaticMesh`:
i noti + "un solo LOD" sui temporanei `TMPB3_*`/`TMPB2V2_*`; MinLOD dei temporanei portato a 0). Log: nessun errore sul progetto dopo la correzione del nodo If.
Render 1024 px con ombre (`docs/qa/`): `uefn_blocco2_v2_laspezia.png` (camera di `uefn_blocco2_redamare.png`), `uefn_moloitalia_faro.png`
(64300, 29300, 300; yaw 45; pitch 4; FOV 55), `uefn_moloitalia_ristorante.png` (56300, 2600, 320; yaw 50; pitch −6; FOV 70),
`uefn_moloitalia_infilata.png` (56450, −3000, 180; yaw 90; pitch −2; FOV 75), `uefn_moloitalia_alto.png` (49000, −9000, 9000; yaw 58; pitch −28; FOV 80).

### Temporanei e problemi aperti
- 52 nuovi temporanei in `LaSpezia/_Temp` (`TMPB2V2_*` 10, `TMPB3_*` 42), nessun referencer; eliminabili con conferma dell'utente.
- **(blender-artist)** Scala del ristorante bloccata dalla soletta della terrazza (vedi sopra). LOD2 di Edificio4P, Capitaneria, rimorchiatori e motovedetta più bassi.
- **(qa-tester)** In sessione: lampo del faro (`Time` del materiale in gioco) e luce rossa; bordo dell'acqua oltre le barriere (l'acqua finisce a
  Y 352 m e X 725 m, cioè ~20-25 m oltre il faro: si vede il vuoto?); sfumature verdi sotto l'acqua del bacino interno lungo la costa X 640-720
  (probabile terreno di `Arte_Fondale_Citta_NE_01`, senza collisione); barriere B3 dall'acqua.
- Memoria: +15 texture (≈ 30 MiB a runtime, stima informativa), mesh trascurabili; rileggere "Budget memoria mappa" dopo la prossima sessione (§30).

## 34. Molo Italia v2 e acqua oltre il faro (2026-11-20, ~15:40-15:55 ora locale)

Sorgenti: `exports/molo_italia/*_v2{,_LOD1,_LOD2}.fbx` (13 asset), `exports/fondale/SM_Fondale_Colline_NE_v2.fbx`. Metodo §32/§33: LOD0 col nome
finale via `ImportFile` (materiali/texture off) in `Arte/MoloItalia` (colline in `Arte/Fondale`), LOD1/2 come `_Temp/TMPB3V2_<asset>_v2_LOD1/2`,
`remove_lods` + `set_lod_from_static_mesh(..., True)`, MI con `StaticMesh.set_material` (insidia §33) copiate slot per slot dalla v1, sezioni dei LOD
controllate per nome di slot (§22: nessuna da rimappare), Nanite off, Use Simple Collision As Complex, soglie 1,0/0,2/0,08, MinLOD Low/Medium = v1
(rimorchiatori, motovedetta, lampione, scogliere 2; gli altri 0; temporanei 0). Nessun attore né asset cancellato: le v1 restano nel Content Browser.

### Asset v2 (bbox e convessi = v1, salvo dove indicato)
| Asset | Tri LOD0/1/2 | Convessi | Bbox LOD1/LOD2 vs LOD0 |
|---|---|---|---|
| `SM_MoloItalia_RistorantePiccioni_v2` | 1884 / 1604 / 272 | **17** (v1 11) | 0,05 % |
| `SM_MoloItalia_Edificio4P_v2` | 266 / 266 / 82 | 1 | 0,01 % (Z 2315 in tutti i LOD) |
| `SM_MoloItalia_Capitaneria_v2` | 998 / 766 / 114 | 3 | 0,00 % (Z 1515) |
| `SM_MoloItalia_Faro_v2` | 2144 / 1316 / 440 | 4 | 0,00 % |
| `SM_MoloItalia_Rimorchiatore_{Tiramolla,Spingitutto,Ostinato}_v2` | 2032/1488/160 · 2112/1568/160 · 1896/1352/160 | 2 | 0,14 % (Z 1250) |
| `SM_MoloItalia_Motovedetta_v2` | 1388 / 1340 / 80 | 2 | **1,37 %** (larghezza 466/469/460; Z 600) |
| `SM_MoloItalia_Dito_v2` | 142 / 142 / 46 | 1 | 0,00 % |
| `SM_Morin_LampionePastorale_v2` | 768 / 508 / 174 | 2 | 0,00 % |
| `SM_Molo_Scogliera_{A,B,C}_v2` | 1362/342/182 · 1282/322/182 · 1442/362/182 | 1 | 0,00 % |
| `SM_Fondale_Colline_NE_v2` | 7005 (solo LOD0, come le altre colline) | 0 (convesso automatico rimosso) | — |
Bbox letta con GeometryScript dalla mesh sorgente di ogni LOD dell'asset finale. Slot → MI identici alla v1; sul faro lo slot `M_MoloItalia_FaroLuce`
resta `MI_MoloItalia_FaroLuce` (lampeggio). Colline: `MI_Fondale_Colline_NE`, MinLOD 0, nessuna collisione.

### Cambio di mesh (stesse trasformazioni, nessun override di materiale)
Singoli: `Arte_B3_RistorantePiccioni`, `_Edificio4P`, `_Capitaneria`, `_Faro`, `Arte_B3_Rimorchiatore_{Tiramolla,Spingitutto,Ostinato}`.
HISM (istanze e trasformazioni identiche prima/dopo): `Arte_B3_barche_Motovedetta` (2), `Arte_B3_dita_Dito` (2), `Arte_B3_arredi_LampionePastorale` (19),
`Arte_B3_scogliera_Scogliera_A/B/C` (18/19/18). Fondale: `Arte_Fondale_Colline_NE` (518000, 48000, 0) → `_v2`, sempre No Collision, senza ombre.
Insidia: uno script unico con 14 `set_static_mesh` + confronto di tutte le trasformazioni ha fatto cadere la connessione MCP (ECONNRESET, nessuna
modifica applicata); a gruppi piccoli funziona.

### Acqua oltre il faro (3 device Acqua V2 nuovi, copie di `Acqua_Golfo_Device_B3_Nord`: stesse opzioni, Z −484, altezza 1, 100 %, Default, sempre attivo)
| Label | Centro | L × P (unità 512) | Volume `FortWaterBodyCubeVolume` |
|---|---|---|---|
| `Acqua_Golfo_Device_B3_Mare` | (75444, 45438, −484) | 84,5 × 40 | X 53812..97076 · Y 35198..55678 |
| `Acqua_Golfo_Device_B3_Est` | (84788, 20606, −484) | 48 × 57 | X 72500..97076 · Y 6014..35198 |
| `Acqua_Golfo_Device_B2_Mare` | (43956, 43366, −484) | 38,5 × 48,09375 | X 34100..53812 · Y 31054..55678 |
- Dal faro (67860, 32710): acqua fino a **230 m** verso il mare aperto (+Y), **292 m** verso est (+X), 338 m verso ovest. Bordi comuni con B2, B3 e
  B3_Nord senza fessure né sovrapposizioni. La nave da crociera (X 85002..94997) ora galleggia sull'acqua.
- `B3_Est` parte da **Y 6014** e non da −130: a X 725-820 m, fino a Y ~60 m, ci sono i blocchi di `Arte_Fondale_Citta_NE_01` con la base a
  Z −1,3..−2,9 m e, a X 726-750 m, un fondale a −8 m: coprirli faceva comparire edifici "in acqua" e nuove macchie chiare. Il rettangolo X 725-971 m ·
  Y −1,3..60 m resta senz'acqua come prima (terra del porto a Z −0,3..−0,5 m).
- **Barriere invariate.** Flood fill a 64 uu dall'interno del Blocco 3 (60000, 10000) nel riquadro X 26000..90000 · Y −14000..58000 con i box reali
  delle barriere (centro ± unità × 256): 470.045 celle raggiunte, **nessuna** dentro i tre volumi nuovi, nessuna sui bordi est/nord/città del riquadro
  (tocca solo il bordo X 26000, cioè la continuazione verso i Blocchi 1-2).
- Log: alla duplicazione 3 avvisi "TimelinePostUpdateFunc / Vertical Water Movement Timeline: Unable to find function" (riferiti al device sorgente):
  il riempimento verticale non è usato (100 % fisso); da guardare in sessione.

### Verifiche (line trace e sweep in editor)
- **Ristorante:** percorso molo (locale X −1450, Y 385) → passerella (Z 0) → piede della scala (X −920) → rampa fino a Z 300 (X −255, pendenza ~26°,
  19,4 cm ogni 40 cm) → terrazza Z 300 → centro terrazza: sweep di capsula r 34 / hh 88 a passi di 10 cm, **0 blocchi**, salto massimo fra due passi
  4,8 cm, altezza libera minima 2,35 m (sotto la copertura a Z ~5,4 m). Vano aperto nella soletta Y 295..480 locali con ringhiera sui lati.
  (Con la capsula appoggiata a 3 cm dalla rampa lo sweep "tocca" la rampa stessa: artefatto del test, sparisce sollevandola di 20 cm come fa lo step-up.)
- **LOD:** bbox LOD1/LOD2 entro il 2 % del LOD0 su tutti i 13 asset (max 1,37 % motovedetta).
- **Bacino X 640-720 m:** vista zenitale e obliqua: nessuna macchia verde sott'acqua; resta solo la riga di costa (terra sopra l'acqua).

### Salvataggio, validazione, log, render
`save_dirty_packages`: **0 pacchetti sporchi**. Validazione `LaSpezia/`: **711/711 validi, 0 errori, 57 avvisi** (i 56 noti + "un solo LOD" su
`SM_Fondale_Colline_NE_v2`, come le altre colline). Log: nessun errore sul progetto (solo `LogHotfixManager`, `LogEOSSDK`, `LogAudioMixer` di sistema).
Attori nel livello: 344 → **350** (+3 device Acqua V2 e i loro 3 `BP_FortWaterBodyCubeVolume_C`).
Render 1024 px con ombre (`docs/qa/`): `uefn_moloitalia_v2_terrazza.png` (59065, 5430, 480; yaw 195; pitch −14; FOV 80),
`uefn_moloitalia_v2_bacino.png` (68000, 6000, 14000; zenitale; FOV 70), `uefn_moloitalia_v2_testata.png` (67550, 32500, 185; yaw 75; pitch −3; FOV 90).

### Temporanei e problemi aperti
- 26 nuovi temporanei `LaSpezia/_Temp/TMPB3V2_*_v2_LOD1/_LOD2`, nessun referencer; eliminabili con conferma dell'utente (insieme alle mesh v1 ora
  non più usate: 13 `SM_MoloItalia_*`/`SM_Molo_Scogliera_*`/`SM_Morin_LampionePastorale` e `SM_Fondale_Colline_NE`).
- **(qa-tester)** In sessione: salita alla terrazza; acqua oltre il faro e bordo a X 971 m / Y 557 m visto dalla testata; device Acqua V2 copiati
  (avviso della timeline); il rettangolo senz'acqua a est del bacino (X 725-971 m, Y < 60 m) visto dal molo.
- **(blender-artist, facoltativo)** `Arte_Fondale_Citta_NE_01`: basi dei blocchi a X 725-820 m sotto il livello dell'acqua (Z −1,3..−2,9 m) e fondale
  a −8 m sotto l'edificio a X ~745 m, Y ~35 m: se si vuole l'acqua anche lì vanno alzate o ritagliate.

## 35. Diagnosi difetti e audit realismo (2026-11-20, ~16:00-16:30 ora locale)

Solo diagnosi: nessun asset, attore, device o impostazione modificati, niente sessioni di gioco, nessun commit. Catture con `RenderLevelPOVs`
(ombre attive, `r.Streaming.FullyLoadUsedTextures 1`), analisi geometrica con GeometryScript sulle render data dei LOD.
Coordinate UE (X, Y, Z in uu); in Blender Y = −Y UE / 100. Superficie dell'acqua Acqua V2: **Z −100**.

### A. Forme verdi sull'acqua del Blocco 2: `Arte_Fondale_Colline_NE` (`SM_Fondale_Colline_NE_v2`, `MI_Fondale_Colline_NE`)
- Bounds degli attori su X 250-580 m, lato mare (Y UE > −7900): l'unica mesh visibile con superficie fra Z −484 e Z 0 è il fondale colline NE
  (bbox X 33000..1002000, Y −330000..426000, Z −1000..31931; attore a (518000, 48000, 0), Static, No Collision, senza ombre).
  `Blockout_Fondale_v5` finisce a X 33000; `Blockout_Fondale_B2_Terreno`, `Blockout_Passeggiata_B2`, `SM_Morin_Prato_Giardini_B2` e `Colline_SE`
  non hanno triangoli in quell'area (0 punti). `Blockout_Fondale_v2/v3/v4` sono già invisibili.
- Campionamento dei triangoli della mesh (griglia 100 uu, quota massima per punto), due macchie **sopra** la superficie:

| Macchia | X (m) | Y UE (uu) → Y Blender (m) | Z (uu) | Area |
|---|---|---|---|---|
| A | 340-380 | −8000..−6000 → 80..60 | −80 (≈ 20 cm sopra l'acqua) | ~440 m² |
| B | 519-580 | −8000..+2000 → 80..−20 | −55..−100 (media −75) | ~2.830 m² |

  Altri ~1.160 m² fra 0 e 2 m **sotto** la superficie (X 341-577, Y Blender 79..−25) si vedono in trasparenza come velo verde.
  Tinta del materiale (0,34; 0,52; 0,38): è il verde visto nelle catture.
- Catture: `docs/qa/diag_b2_acqua_passeggiata_X380.png`, `_X500.png` (dalla passeggiata), `diag_b2_acqua_alto.png` (zenitale, X 170-670 m),
  `diag_b2_acqua_macchia_X340_380.png`, `diag_b2_acqua_macchia_X520_580.png` (obliqua: il cuneo verde contro il ciglio vicino all'angolo del Molo Italia).
- **Correzione (blender-artist):** in `SM_Fondale_Colline_NE_v2` abbassare sotto Z −5 m (fondo dell'acqua −4,84 m) o eliminare le facce con
  X < 580 m e Y Blender > −100 m (tutto il lato mare del Blocco 2): sotto la passeggiata c'è già il suolo del Blocco 2.
  Il fondale non va nascosto: è anche il profilo delle colline NE.
- Da verificare (non richiesto): sullo stesso fondale, fra X 577 e 971 m e Y Blender 1..−93 m, ci sono ~2 ha con Z fra −1 m e +0,05 m. Gran parte è
  sotto il suolo del molo o nel rettangolo senz'acqua del §34; il controllo con trace dall'alto ha fatto cadere la connessione MCP e non è concluso.

### B. Chiosco ottagonale v2 (`Arte_B2_ChioscoOttagonale`, `SM_Morin_ChioscoOttagonale_v2`): **normali del corpo invertite**
- Attore: (55206, −10872, 15), yaw 0, scala 1, nessun override di materiale; slot `MI_Morin_Chiosco`, `MI_Morin_Dehors`; MinLOD 0, LOD forzato 0.
  Nessun attore usa la v1 (`SM_Morin_ChioscoOttagonale`) e nulla si sovrappone (vicini: ombrelloni, sgabelli, tavoli, piazzetta).
- LOD: 3; soglie 1,0 / 0,2 / 0,08; tri 138 / 138 / 106; in tutti i LOD 2 sezioni, sezione 0 → slot 0, sezione 1 → slot 1 (corretto).
- Materiali: `MI_Morin_Chiosco` e `MI_Morin_Dehors` (`Arte/Chiosco`, master `M_Morin_Master_PBR`, opaco) **non two-sided**, nessun override.
  Texture D/N/ORM 2048 presenti (le stesse del chiosco del Blocco 1, che si vede bene).
- Normali per faccia nel LOD0 (uguale nel LOD1; LOD2 stesso schema), classificate rispetto all'asse del chiosco:

| Parte | Mat | Tri | Area | Normale |
|---|---|---|---|---|
| Tetto (Z ~3 m) | 0 | 6 | 21,4 m² | in su, **giusta** |
| Gronda/fascia del tetto (Z 2,42-2,72) | 0 | 32 | 12,2 m² | verso fuori, **giusta** |
| Pareti posteriori, 3 lati (azimut 225°, 270°, 315°; Z 0-2,62; r ≈ 2,6 m) | 0 | 12 | ~19 m² | **verso l'interno** |
| Fascia alta dei 5 lati anteriori (Z 1,10-2,62; r ≈ 2,0 m) | 0 | 10 | ~12 m² | **verso l'interno** |
| Bancone dei 5 lati anteriori (Z 0-1,10; r ≈ 2,6 m) | 1 | 10 | 12,4 m² | **verso l'interno** |
| Piano del bancone (Z ~1,1) | 1 | 10 | 5,6 m² | **verso il basso** |

  Normali di vertice concordi con quelle di faccia (0 discordanze), 0 triangoli degeneri. Nessuna parete verticale del corpo ha la normale verso fuori.
  La v1 aveva normali miste (12 tri verso fuori, 18 verso dentro, piano del bancone in su): l'inversione è stata introdotta nella v2.
- Effetto: da fuori le facce vicine sono scartate dal back-face culling (materiale a una faccia) e si vede l'interno, buio, delle 2-3 pareti lontane:
  è "un terzo della parete" e il blocco scuro senza texture delle catture.
- Catture `docs/qa/diag_chiosco_{vicino,lontano}_{E,S,O,N}.png` (11 m e 50 m, FOV 60): LOD0 e LOD1 hanno la stessa geometria, il difetto è identico.
  `_vicino_N` è coperta da un tronco di palma.
- **Correzione (blender-artist):** ricalcolare le normali verso l'esterno del corpo (pareti, fascia, bancone) e verso l'alto del piano del bancone,
  esportare `SM_Morin_ChioscoOttagonale_v3` con i LOD; non rendere two-sided il materiale (raddoppia il costo e illumina male l'interno).

### C. Nave da crociera (`Arte_B3_NaveCrociera`, `SM_MoloItalia_NaveCrociera`, `MI_MoloItalia_Tinte`)
- Attore (90000, 26000, −103), yaw −74, scala 1 → Blender (900; −260), rotZ 74°. Bounds mesh X ±12500 · Y ±1615 · Z −800..5200.
- **Misure:** lunghezza **250 m**, larghezza **32,3 m**, altezza sull'acqua **52 m** (cima a Z 5097), immersione 8 m. Estremità a (93450, 13988) e
  (86550, 38012) UE. Distanze minime dallo scafo: dalla lanterna del faro **~180 m**, dalla fine della passeggiata (56600, −8000) **~430 m**,
  dal punto simulato di `giardini.webp` (38000, −10800) ~640 m al centro.
- Confronto con una nave grande (290-330 × 38 m, 55-65 m sull'acqua): la nostra è **più piccola** del tipico. La scala non è il problema.
- Causa probabile: **posizione**. La nave è in acqua aperta, ~180 m a est del faro, di traverso (asse ~N-S), senza banchina. Nella foto
  `ref/foto/arredi/giardini.webp` la nave è una striscia sottile all'orizzonte, cioè molto più lontana (le navi ormeggiano nel porto commerciale,
  Molo Garibaldi, `ref/molo_italia.md` §14: posizione [S]). Contribuiscono la nebbia debole (densità 0,004: quasi nessuna prospettiva aerea a 400-600 m)
  e la sagoma a gradoni bianca piatta, che sembra vicina.
- Catture: `docs/qa/diag_nave_giardini.png` (dai Giardini verso NE, FOV 80), `diag_nave_fine_passeggiata.png` (dal piazzale finale: la nave è coperta
  dalla Capitaneria e dagli edifici del molo), `diag_nave_faro.png` (dalla testata: la fiancata riempie metà dell'inquadratura).
- **Correzione:** geo-scout misura la posizione reale di ormeggio (Molo Garibaldi) da OSM; uefn-builder sposta e ruota l'attore (solo trasformazione,
  scala 1:1). Facoltativo (blender-artist): sagoma meno a gradoni (prua, balconate, scialuppe) e un tratto di banchina sotto.

### D. Audit realismo: 10 catture a occhio d'uomo (`docs/qa/realismo_00..09.png`, 1024 px, ombre)
Materiali individuati con trace dalla camera (griglia 20 × 20) e lettura delle MI. Master: `M_Morin_Master_PBR` (solo `UV_Tiling`, `Roughness_Mult`),
`M_Morin_Master_Pav` (`Tile_m`, `Roughness_Mult`, `Tinta`); nessuna MI controllata usa `Roughness_Mult` diverso da 1.

| # | Inquadratura (posizione; pitch, yaw; FOV) | Materiali meno realistici e cosa non va |
|---|---|---|
| 00 | Partenza B1, X 240 m verso il ponte (24000, −8400, 180; 3, 142,3; 75) | **Acqua V2**: specchio bianco-azzurro con increspatura fine ripetuta, nessuna profondità né colore del golfo. **`MI_Banchina_Blocchi`** (ciglio): bianco piatto, nessuna usura né segni d'acqua. **`MI_Pav_Lastre`**: chiazze arancioni di luce fra le fronde troppo sature; giunti tutti uguali. Le antenne del ponte si leggono appena (sottili e chiare sul cielo chiaro) |
| 01 | Pavimentazione ravvicinata (8000, −8500, 170; −35, 200; 70) | **`MI_Pav_Lastre`** (Tile_m 3,2, 2048): stesse macchie ripetute ogni 3,2 m, giunti dipinti senza rilievo (normal debole), roughness uniforme, tono freddo-violaceo. **`MI_Pav_Fascia`** (cordolo, Tile_m 1): bianco marmo troppo chiaro, sembra plastica. **`MI_Pav_Cubetti`**: violaceo |
| 02 | Banchina e acqua verso l'imbarco (12500, −8250, 170; −8, 165; 75) | **Acqua V2** (riflesso del cielo quasi bianco, increspatura a pixel). **`MI_Banchina_Blocchi`** (ciglio uniforme). **`MI_Morin_PalmaA_Tronco`**: tronchi lontani quasi neri |
| 03 | Giardini a Mare e Viale Italia (15300, −9650, 180; −3, −90; 90) | **`MI_Morin_Prato`** (UV_Tiling 1): verde lime uniforme, senza variazioni né ciuffi, troppo saturo rispetto a `giardini.webp`. **`MI_Pav_Cubetti`**: viola-bruno, ventagli troppo grandi. **`MI_Albero_Latifoglia_Chioma`**: chiome a grumi scuri "dipinti", bordo delle card visibile. `MI_Pav_Terra` (aiuole) rosata |
| 04 | Parcheggio (2150, −10660, 212; −6, −8; 78) | **`MI_Morin_Auto_v2`**: carrozzerie lattiginose, tetti polverosi, nessun riflesso (roughness alta). **`MI_Parcheggio_Asfalto`**: macchie scure grandi e ripetute, nessuna grana fine. **`MI_Morin_PinoDomestico_Corteccia`**: tronchi arancio piatti |
| 05 | Incrocio (1560, −10050, 210; −2, −90; 90) | **`MI_Pav_Cubetti`** (scala e tinta). **`MI_Albero_Latifoglia_Chioma`**. **`M_Blockout_Fondale`** su `Blockout_Fondale_v5`: a sinistra si vedono ancora volumi grigio-bianchi del blockout |
| 06 | Ponte, calpestio (−120, 4300, 429; 4, 90; 75) | **`MI_Ponte_Acciaio`** (4096): bianco pieno senza sfumature né riflessi, sovraesposto. **`MI_Ponte_Legno`**: doghe rosate e tutte uguali, fughe poco scure. `MI_Ponte_Cavo`: cavi tratteggiati (aliasing) |
| 07 | Mirabello, testata verso il ponte (−1300, 19000, 180; 4, −84; 80) | **`MI_Parcheggio_Asfalto`** su `SM_Mirabello_Suolo`: rosato e piatto; **`MI_Molo_Masselli`** a toppe che sembrano decal. **`MI_Banchina_Paramento`**: muro scuro e uniforme |
| 08 | Blocco 2, scritta LA SPEZIA (25420, −9150, 165; −4, 90; 70) | **`MI_Morin_Corten`** (1024): arancio-bruno uniforme, niente colature né variazioni di ruggine, risoluzione bassa per un asset vicino alla corsia. **`MI_Pav_Fascia`** (cordolo bianco). Sullo sfondo la macchia verde B del §35.A |
| 09 | Molo Italia verso il faro (64300, 29300, 180; 3, 45; 70) | **`MI_MoloItalia_Cemento`**: bianco quasi saturo, griglia di piastrelle visibile, nessuna sporcizia. **`MI_Molo_Scogliera`** (1024): massi beige "spugnosi", texture a scala troppo grande. **`MI_Molo_Asfalto`**: viola-grigio a chiazze. `MI_Morin_NewJersey`: plastica bianca |

Problemi comuni: grigi e pietre virano al **viola/freddo**; i bianchi (cemento, fascia, ciglio, acciaio del ponte, New Jersey) sono **sovraesposti**
e piatti; diverse texture vicine alla corsia sono a **1024** (corten, scogliera, New Jersey, tinte); nessuna variazione a grande scala (le stesse
macchie si ripetono a ogni modulo).

### E. Luce e post-process (letti, NON modificati)
- **`Luce_OraDelGiorno`** (`BP_DaySequenceModifier_Device_C`, Outliner `Luci`): sempre attivo, **orario fisso 18,0**, priorità 2000, velocità 1,
  senza volume. Override **nebbia: SÌ**: densità **0,004**, colore (0,30; 0,38; 0,52), diminuzione in altezza 0,02, dispersione direzionale
  (0,67; 0,48; 0,30), nebbia secondaria 0, dispersione volumetrica del sole 1, opacità massima 1. Override sole, luce cielo, cielo e nuvole: **NO**
  (valori di default della Day Sequence di Fortnite alle 18). Sequenza giorno utente: nessuna.
- **`IslandSettings0`**: orario, luminosità luce, colore luce, densità e colore nebbia = **Predefinito** (nessun override); luce di contorno 0.
- Nel livello non ci sono Post Process Volume, Directional Light, Sky Light, Sky Atmosphere né Exponential Height Fog propri: tutto viene dalla
  Day Sequence. L'unica luce piazzata è `Luce_Faro_MoloItalia`. Il device non espone l'esposizione.
- Nelle catture: cielo pallido e lattiginoso, orizzonte quasi bianco, poco contrasto; ombre lunghe ma morbide; dominante fredda su grigi e pietre;
  le colline lontane hanno un po' di foschia, gli oggetti a 400-600 m (nave, città NE) quasi niente.
- **Proposte (da NON applicare senza l'utente; da verificare in sessione, perché il render dell'editor può differire dal gioco):**
  1. Override sole: sole radente da ovest-sud-ovest (`SunlightRotationZ/X`, azimut ~250°, elevazione ~15-20°), colore caldo (1,0; 0,86; 0,70),
     intensità ~8 invece di 10: luce dorata e meno bianchi bruciati.
  2. Override luce cielo: intensità 0,7-0,8, colore neutro-caldo (1,0; 0,97; 0,93), per togliere la dominante viola.
  3. Nebbia: densità 0,006-0,008, colore meno saturo (0,45; 0,52; 0,62), diminuzione 0,03-0,05, opacità massima 0,9: prospettiva aerea per nave,
     città e colline senza farle sparire.
  4. Nuvole: override con copertura 0,25-0,35, come i cumuli delle foto.
  5. Lato materiali (blender-artist): albedo dei bianchi ≤ 0,75; `Roughness_Mult` più basso per auto e acciaio del ponte; variazione a grande scala
     (seconda texture) su lastre, cubetti, prato e asfalto; texture 2048 per corten, scogliera, New Jersey.

### Temporanei e problemi aperti
- Nessun asset o attore temporaneo creato; script di lavoro solo nella scratchpad della sessione.
- **(blender-artist)** colline NE sopra l'acqua del Blocco 2 (§35.A); normali del chiosco v2 (§35.B); materiali dell'audit (§35.D).
- **(geo-scout → uefn-builder)** posizione reale della nave da crociera (§35.C).
- **(utente)** scegliere se e quali proposte di luce e nebbia applicare (§35.E).

## 36. Luce e atmosfera v1 (2026-11-20, ~16:40 ora locale)

### A. Valori PRIMA della modifica (per tornare indietro)
Device `Luce_OraDelGiorno` (`BP_DaySequenceModifier_Device_C_UAID_F068E322B343471603_1565984562`, Outliner `Luci`), letti con `ListClassicDeviceOptions`:
- Abilita durante la fase TUTTO · Modalità ORARIO FISSO · Tempo 18,0 · Priorità 2000 · Velocità dissolvenza 1 · Usa volume NO · Sequenza giorno utente nessuna.
- **Override luce sole: NO** (valori inattivi: intensità 10, colore (1; 1; 1; 0), rotazione Z 0, rotazione X 0, componente sole SÌ, brillamento SÌ).
- **Override nebbia: SÌ** · componente SÌ · densità **0,004** · colore (0,30; 0,38; 0,52; 1) · diminuzione altezza 0,02 ·
  dispersione direzionale (0,666667; 0,481005; 0,302083; 1) · nebbia secondaria densità 0, diminuzione 0,65, sfalsamento 0 ·
  dispersione volumetrica sole 1 · opacità massima 1.
- **Override luce cielo: NO** (inattivi: intensità 1, colore (1; 1; 1; 1)).
- **Override cielo: NO** (inattivi: sfumatura gradiente 0, basso (0,408; 0,719; 0,880), medio (0,068; 0,338; 0,948), alto (0,0037; 0,039; 0,141),
  dimensione sole 2, intensità sole 1, colore sole (0,906; 0,924; 1), sfumatura colore sole 0; luna 0,1 / 0,2; stelle 0).
- **Override nuvole: NO** (inattivi: colore chiaro (0,255; 0,255; 0,255), luminosità 5, copertura 0,4, opacità 1, colore ombra (0,151; 0,281; 0,5),
  velocità 1, direzione (1; 0), dimensione 1).

Valori effettivi letti sui componenti della Day Sequence del livello (`DSA_UEFN_Ch5S1_C_0`, generata da Fortnite, non salvata nel livello) alle 18,0:
- Sole: rotazione (pitch −27,2; yaw 41,9; roll −14,9) → luce che viaggia verso yaw UE 41,9: **sole da azimut geografico ~263° (ovest), elevazione 27°**
  (X UE = azimut 41,3°); intensità 12,96; colore (255; 219; 168); angolo sorgente 1,5; ombre dinamiche 3 cascate fino a 45 m.
- Luce cielo: intensità 4,37, cubemap specificata, colore bianco.
- Nebbia: come l'override sopra.
- Post process della Day Sequence (non modificabili dal device): `PostProcess` (priorità −10, unbound): esposizione istogramma, bias 0,15,
  luminosità min 0,06 / max 1,5, saturazione e contrasto 1, bloom 0,2, film toe 0,55, white temp non sovrascritta (6500).
  `ExposureLowEndPostProcess` (−8, solo low end): esposizione base 0,8-1,0. `BloomConvoutionHighEndPostProcess` (−6): bloom 0,4.
- `IslandSettings0`: orario, luce, nebbia = Predefinito. Nessun Post Process Volume nel livello.

### B. Come funzionano gli override (verificato leggendo il sole della Day Sequence dopo ogni modifica)
- Con *Override luce sole* = SÌ, **Rotazione Z luce solare = yaw assoluto della luce** (direzione in cui viaggia, in coordinate UE). Azimut geografico
  del sole = Z + 180° + 41,3° (X UE = azimut 41,3°). **Rotazione X fa ruotare attorno all'asse X (rollio/inclinazione laterale), non alza o abbassa il sole.**
- L'**elevazione** dipende solo dall'orario: 18,0 → 28°, 18,5 → 23°, 18,8 → 20°, 19,0 → 18°, 19,2 → 16° (~10°/h).
- *Intensità luce cielo* in override è **assoluta**: la Day Sequence di default alle 18 dà 4,37; 0,8 la riduce di ~5,5 volte (ombre più scure e meno blu).
- Esposizione, contrasto, saturazione e temperatura colore **non sono esposti** dal device. Stanno nei Post Process della Day Sequence (§36.A),
  non modificabili. Il *Post Process device* di Creative (`PID_CP_Devices_PostProcess`) offre solo effetti preimpostati, non l'esposizione:
  non usato. Non è stato piazzato nessun Post Process Volume.

### C. Valori DOPO (applicati con `SetClassicDeviceOption` sullo stesso device; nessun secondo modifier)
| Opzione | Prima | Dopo |
|---|---|---|
| Tempo ciclo giorno-notte | 18,0 | **18,5** (sole a 23° di elevazione) |
| Override luce sole | NO | **SÌ** |
| Intensità luce solare | (10) | **8** |
| Colore luce solare | (1; 1; 1; 0) | **(1,0; 0,86; 0,70; 1)** |
| Rotazione Z / X luce solare | (0 / 0) | **20 / 0** → sole da azimut **~241°** (OSO) |
| Override luce cielo | NO | **SÌ** |
| Intensità / colore luce cielo | (1; bianco) → effettiva 4,37 | **0,8 / (1,0; 0,97; 0,93; 1)** |
| Densità nebbia | 0,004 | **0,007** |
| Colore nebbia | (0,30; 0,38; 0,52) | **(0,45; 0,52; 0,62)** |
| Diminuzione altezza nebbia | 0,02 | **0,04** |
| Opacità massima nebbia | 1 | **0,9** |
| Dispersione direzionale nebbia | (0,667; 0,481; 0,302) | **(0,85; 0,62; 0,40)** |
| Override nuvole | NO | **SÌ**, copertura **0,3** (altri valori di nuvole = default del device) |
| Override cielo | NO | NO (invariato) |

Per tornare indietro: rimettere i valori della colonna "Prima" (§36.A); gli override a NO bastano per sole, cielo e nuvole.

**Ritocco luce cielo (2026-11-20 ~17:52, approvato dall'orchestratore, vedi §38.H):** colore luce cielo (1,0; 0,97; 0,93) → **(1,0; 0,92; 0,84)**,
intensità 0,8 → **1,0**. Per tornare indietro: `SkylightColor` (R=1, G=0,97, B=0,93, A=1) e `SkylightIntensity` 0,8.

**Taratura del sole (catture zenitali sulla passeggiata a X 150 m, scartate):** con l'azimut proposto 250° (Z 28,7) e 15-20° di elevazione le
ombre dei due filari di palme, lunghe ~3 volte l'altezza e spostate di ~15 m verso il mare, coprono **tutto** il camminamento e finiscono in acqua:
camminamento uniformemente in ombra, nessuna striscia leggibile. Anche la luce originale (azimut ~263°, 27°) lo copriva quasi tutto.
Con il sole più a sud (Z 20 → 241°) e 23° di elevazione le ombre corrono in diagonale e lasciano lame di sole verso il ciglio: scelto questo.
Deroga dalla proposta: azimut 241° invece di 250° ed elevazione 23° invece di 15-20°.

### D. Catture dopo (`docs/qa/realismo_luce_00..09.png`, stessi punti, FOV e risoluzione del §35.D, ombre attive) e confronto
`docs/qa/realismo_luce_confronto.png`: prima a sinistra, dopo a destra, per partenza (00), Giardini (03), ponte (06).
- **Migliora:** il cielo ha cumuli e un blu più profondo, l'orizzonte non è più bianco; luce calda e radente con **ombre lunghe e diagonali**
  di palme, panchine e lampioni sul camminamento (00, 01, 02, 03, 07); i bianchi non bruciano più (acciaio del ponte con chiaroscuro e stralli leggibili
  in 06, cemento del Molo Italia in 09, ciglio della banchina); grigi e cubetti meno viola; l'acqua riflette un cielo più blu e prende colore;
  foschia leggibile su colline e fondale (prospettiva aerea).
- **Non migliora o peggiora:** dove la vista è tutta in ombra (incrocio 05, scritta LA SPEZIA 08, parte del parcheggio 04) l'immagine è più scura
  e piatta; le chiome delle latifoglie in controluce sono quasi nere; le antenne del ponte dalla partenza (00) restano poco leggibili (ora per la
  foschia, prima per il cielo bianco); i difetti di materiale del §35.D (ripetizione delle lastre, corten, scogliera, prato lime) restano tutti:
  la luce non li corregge.
- **Attenzione:** le catture sono `RenderLevelPOVs` dell'editor, con la Day Sequence in anteprima. In gioco esposizione automatica (istogramma,
  0,06-1,5), bloom, scalabilità delle ombre e nuvole possono dare un risultato diverso: va controllato in sessione.

### E. Salvataggio e validazione
- Salvato l'unico pacchetto sporco (attore esterno del device `.../__ExternalActors__/LasPezia_Island/4/I8/YS7RUD2FV4XAJUCMZN3Z7R`); dopo il salvataggio
  nessun pacchetto sporco (contenuti e mappe). `ValidateAssets` sul livello: 1 controllato, 0 errori, 0 avvisi.
- Nessun attore creato o cancellato, nessuna sessione di gioco, nessun commit. Prove intermedie solo nella scratchpad.

## 37. Chiosco ottagonale v3, nave da crociera v2, colline NE v3, acqua del Molo Garibaldi (2026-11-20, ~16:40-16:55 ora locale)

Sorgenti: `exports/blocco2/SM_Morin_ChioscoOttagonale_v3*`, `exports/molo_italia/SM_MoloItalia_NaveCrociera_v2*` (+ `molo_italia_posizioni_v2.csv`),
`exports/fondale/SM_Fondale_Colline_NE_v3*`, texture `blender/textures/blocco2/T_Morin_ChioscoOtt_v3_*` e `blender/textures/molo_italia/T_MoloItalia_NaveCrociera_v2_*`.
Metodo §32/§33: LOD0 col nome finale via `ImportFile` (materiali/texture off), LOD1/2 come `_Temp/TMPB2V3_*`, `_Temp/TMPB3V3_*`, `_Temp/TMPF3_*`,
`remove_lods` + `set_lod_from_static_mesh(..., True)`, MI assegnate con `StaticMesh.set_material`, Nanite off, Use Simple Collision As Complex, soglie
1,0/0,2/0,08, temporanei MinLOD 0. Un cambio per chiamata MCP (una chiamata che creava due MI e le assegnava ha fatto cadere la connessione,
ECONNRESET, nessuna modifica applicata; rifatta a passi con `MaterialInstanceToolset`). Nessun attore né asset cancellato; le mesh precedenti restano
nel Content Browser.

### Asset
| Asset | Tri LOD0/1/2 | Bbox locale (uu) | Convessi | Slot → MI | MinLOD L/M |
|---|---|---|---|---|---|
| `Arte/Blocco2/SM_Morin_ChioscoOttagonale_v3` | 428 / 376 / 218 | X ±355,7 · Y ±355,7 · Z 0..384 (LOD1/2 identica) | 4 (UCX) | `MI_Morin_ChioscoOtt_v3`, `MI_Morin_ChioscoOtt_v3_Vetro` | 2 (come v2) |
| `Arte/MoloItalia/SM_MoloItalia_NaveCrociera_v2` | 2170 / 1350 / 1281 | X ±15000 · Y ±1960 · Z −850..6100 | **0** (2 UCX rimossi: fondale, come la v1) | `MI_MoloItalia_NaveCrociera_v2` | 2 (come v1) |
| `Arte/Fondale/SM_Fondale_Colline_NE_v3` | 7652 / 4082 / 1457 | come v2 | 0 (convesso automatico rimosso) | `MI_Fondale_Colline_NE` | 0 (come v2) |

- **Insidia §22 di nuovo:** sezione 1 dei LOD1/2 del chiosco sullo slot 0 → `set_lod_material_slot(mesh, 1, lod, 1)`: sezioni [0,1] in tutti i LOD.
- Texture (regola §29, una alla volta, LODBias 0, `GetSize` controllato): `Arte/Blocco2/T_Morin_ChioscoOtt_v3_D/N/ORM` 2048,
  `T_Morin_ChioscoOtt_v3_Vetro_D` 512; `Arte/MoloItalia/T_MoloItalia_NaveCrociera_v2_D/N/ORM` 2048. N Normalmap senza flip, ORM Masks sRGB off,
  D opache con "Compress Without Alpha" (§27). Vetro_N/ORM non importate (il master del vetro non ha texture).
- **Vetro:** `MI_Morin_ChioscoOtt_v3_Vetro` su `M_Morin_Master_Vetro` (Translucent, Volumetric Directional) con override **Two Sided = falso**,
  `Opacita` 0,28, `Colore` (0,30; 0,36; 0,38). Il master ha solo parametri scalari/vettore: la alpha di `T_Morin_ChioscoOtt_v3_Vetro_D` (macchie
  chiare) **non è campionata**; la texture è importata ma non referenziata. Per l'opacità da texture serve un parametro texture nel master
  (tocca anche `MI_Molo_Vetro`).
- Log degli import: nessun avviso (né tangenti degeneri né normali nulle).

### Posa (stessa cartella Outliner, nessun override di materiale)
- `Arte_B2_ChioscoOttagonale` → v3, (55206, −10872, 15), yaw 0, `FortStaticMesh` invariato.
- `Arte_B3_NaveCrociera` → v2, **(109466,41; 35323,52; −103), yaw 137,3163**, scala 1, No Collision. Bounds X 97111..121822 · Y 23713..46934 · Z −953..5997.
- `Arte_Fondale_Colline_NE` → v3, (518000, 48000, 0), No Collision, senza ombre (invariati).
- **Insidia nuova:** `StaticMeshComponent.set_static_mesh` e `set_actor_location` da Python **non marcano sporco il pacchetto OFPA**: dopo
  `save_dirty_packages` i 3 attori non risultavano salvati. Corretto con `actor.modify()` + `component.modify()` e nuovo salvataggio
  (file `__ExternalActors__/.../3/OG/WJ6C…`, `7/R6/TWRA…`, `7/WT/S8DG…` con data nuova). Controllare sempre la data dei file OFPA.

### Acqua: `Acqua_Golfo_Device_B3_Garibaldi` (Outliner `Acqua`, copia di `_B3_Est`, stesse opzioni: sempre attivo, altezza 1, 100 %, Default)
- Centro (114228, 30846, −484), larghezza **67** × profondità **97** → volume **X 97076..131380 · Y 6014..55678 · Z −484..−100**. Bordo comune con
  `_B3_Est` (Y 6014..35198) e `_B3_Mare` (Y 35198..55678) a X 97076: fessura 0, sovrapposizione 0. Esteso fino a X 1314 m (non 1260) perché il
  bacino del Molo Garibaldi, senza fondale, chiude solo a X ~1290-1310 m: un bordo a 1260 m lasciava un buco sul vuoto.
- Fondale sotto il volume (rasterizzazione dei triangoli LOD0 a 2 m su X 960-1280 m e a 5 m fino a X 1520 m):
  sotto lo scafo il fondale è a −3,9..−10 m (bacino nelle colline); attorno, terra di `Colline_NE`/`Colline_E` a **−0,85..−0,40 m**
  (20-60 cm sopra l'acqua, come le banchine; solo 5 celle a −1,00..−0,95 m a X 1018-1026 m, Y 62 m, sul bordo sud).
  Edifici di `Citta_NE_01`/`Citta_E_01` dentro il volume: tutti su terra sopra l'acqua, **tranne un blocco di `Arte_Fondale_Citta_E_01`** a
  X 1000-1014 m, Y UE 478-492 m (Blender Y −478..−492), ~140 m² di impronta sulla scarpata a mare (terreno < −1 m): la base risulta in acqua.
  Il volume non si può ritagliare lì (serve acqua fino a X ~1008 m alla stessa Y). **Conflitto segnalato a blender-artist.**
- **Barriere invariate** (area non giocabile, oltre `Barriera_Acqua_LatoPiuX_B3`). Log: alla duplicazione lo stesso avviso
  "TimelinePostUpdateFunc ... Unable to find function" del §34.

### Verifiche
- **Chiosco:** catture `docs/qa/uefn_chiosco_ott_v3_{E,S,O,N,SE}.png` (8-11 m, FOV 60, ombre; E = +X, S = +Y lato mare, O = −X, N = −Y lato città):
  tutte le 8 pareti si vedono da fuori, nessuna trasparente o buia; dietro i 3 banconi vetrati si vedono scaffali e frigo; insegna e tettoia corrette.
  Collisione: 24 trace orizzontali (8 direzioni × Z 60/200/330) → 23 sul chiosco (r 2,95 m), 1 su uno sgabello davanti.
- **Nave:** `docs/qa/uefn_nave_v2_faro.png` (64300, 29300, 180; yaw 30; pitch 2; FOV 75), come `ref/foto/vista/faro_2.png`: nave a sinistra del faro,
  parallela alla costa del Molo Garibaldi, sull'acqua. Rispetto alla foto appare ~1,5 volte più grande nell'inquadratura (punto di ripresa della
  foto non noto con precisione).
- **Colline NE v3, Blocco 2:** rasterizzazione a 1 m su X 330-580 m, lato mare (Y UE > −7900): nessun punto sopra l'acqua né sotto la superficie
  che non sia coperto da suolo con collisione (radice del Molo Italia, piazzale), salvo 7 punti a −3,2..−4,7 m nello smusso X 549-554 m.
  Catture `docs/qa/uefn_b2_acqua_fix.png` (passeggiata X 380, punto di `diag_b2_acqua_passeggiata_X380.png`), `uefn_b2_acqua_fix_X550.png`
  (52000, −8300, 170; yaw 60), `uefn_b2_acqua_fix_alto.png` (42000, −1000, 36000; zenitale; FOV 70, come `diag_b2_acqua_alto.png`):
  **le macchie verdi A e B sono sparite**. Restano rettangoli d'acqua leggermente più chiari lungo la banchina (fondo a −5 m in trasparenza), non verdi.

### Salvataggio, validazione, log
`save_dirty_packages`: **0 pacchetti sporchi** (contenuti e mappe); 19 asset nuovi + 4 OFPA salvati. Validazione `LaSpezia/`: **730/730 validi,
0 errori, 57 avvisi** (i noti di `ValkyrieValidator_StaticMesh`). Log: nessun errore sul progetto (solo `LogEOSSDK` di sistema, l'avviso di timeline
del device Acqua e due errori di una mia query con indice di sezione sbagliato, senza effetti). Attori nel livello: 350 → **352** (+device Acqua V2
e il suo `BP_FortWaterBodyCubeVolume_C`).

### Temporanei e problemi aperti
- 6 nuovi temporanei `LaSpezia/_Temp/TMPB2V3_*`, `TMPB3V3_*`, `TMPF3_*` (LOD1/LOD2), nessun referencer; eliminabili con conferma dell'utente insieme a
  `SM_Morin_ChioscoOttagonale_v2`, `SM_MoloItalia_NaveCrociera`, `SM_Fondale_Colline_NE_v2`, ora non usate.
- **(blender-artist)** blocco di `Arte_Fondale_Citta_E_01` con la base in acqua a X 1000-1014 m, Y Blender −478..−492 m.
- **(blender-artist / utente, facoltativo)** opacità del vetro da texture: serve un parametro texture in `M_Morin_Master_Vetro`.
- **(qa-tester)** In sessione: vetro del chiosco (traslucenza, interno visibile), nave e bordo dell'acqua a X 1314 m visti dal faro.

## 38. Texture v2 realistiche e macro-variazione (2026-11-20, ~17:40 ora locale)

Istruzioni: `docs/texture_v2.md`. Sorgenti `blender/textures/v2/*.png`. Nessuna texture v1 sovrascritta: cambiano solo i riferimenti nelle MI.

### A. Valori PRIMA della modifica (per tornare indietro)
Percorso radice `LaSpezia/Arte/`. Tutte le MI usano i parametri texture `BaseColor`, `Normal`, `ORM` (+ `Emissive` per le luci delle auto) con le
texture `<cartella>/<nome>_D/_N/_ORM` indicate. Nessuna MI aveva override di `Roughness_Mult` (default del master 1,0) né di `UV_Tiling` (default 1,0).

| MI (cartella) | Master | Texture v1 (prefisso) | Scalari / vettori con override |
|---|---|---|---|
| `MI_Pav_Lastre` (Pavimentazione) | Pav | `Pavimentazione/T_Pav_Lastre` | `Tile_m` 3,2 · `Tinta` (0,60; 0,56; 0,48; 1) |
| `MI_Pav_Cubetti` (Pavimentazione) | Pav | `Pavimentazione/T_Pav_Cubetti` | `Tile_m` 3,2 · `Tinta` (0,62; 0,58; 0,52; 1) |
| `MI_Pav_Fascia` (Pavimentazione) | Pav | `Pavimentazione/T_Pav_Fascia` | `Tile_m` 1,0 |
| `MI_Banchina_Blocchi` (Banchina) | PBR | `Banchina/T_Banchina_Blocchi` | — |
| `MI_Morin_Prato` (Viale) | PBR | `Viale/T_Morin_Prato` | — |
| `MI_Morin_Prato_Mondo` (Viale) | Pav | `Viale/T_Morin_Prato` | `Tile_m` 4,0 |
| `MI_Parcheggio_Asfalto` (Parcheggio) | PBR | `Parcheggio/T_Parcheggio_Asfalto` | — |
| `MI_Molo_Asfalto` (Molo) | PBR | `Molo/T_Molo_Asfalto` | — |
| `MI_MoloItalia_Cemento` (MoloItalia) | PBR | `MoloItalia/T_MoloItalia_Cemento` | — |
| `MI_Molo_Scogliera` (MoloItalia) | PBR | `MoloItalia/T_Molo_Scogliera` | — |
| `MI_Morin_Corten` (Blocco2) | PBR | `Blocco2/T_Morin_Corten` | — |
| `MI_Ponte_Legno` (Ponte) | PBR | `Ponte/T_Ponte_Legno` | — |
| `MI_Ponte_Acciaio` (Ponte) | PBR | `Ponte/T_Ponte_Acciaio` | — |
| `MI_Morin_NewJersey` (Parcheggio) | PBR | `Parcheggio/T_Morin_NewJersey` | — |
| `MI_Banchina_Paramento` (Banchina) | PBR | `Banchina/T_Banchina_Paramento` | — |
| `MI_Morin_PalmaA_Tronco` (Palme) | PBR | `Palme/T_Morin_PalmaA_Tronco` | — |
| `MI_Morin_PinoDomestico_Corteccia` (Alberi) | PBR | `Alberi/T_Morin_PinoDomestico_Corteccia` | — |
| `MI_Albero_Latifoglia_Chioma` (Alberi) | PBR_Masked | `Alberi/T_Albero_Latifoglia_Chioma` | — |
| `MI_Morin_Auto_v2` (Auto) | PBR | `Auto/T_Morin_Auto_v2` (D, N, ORM) | — |
| `MI_Morin_Auto_v2_Luci` (Auto) | PBR_Emissive | `Auto/T_Morin_Auto_v2` (D, N, ORM) + `Auto/T_Morin_Auto_v2_E` | `Emissive_Intensita` 4,0 |

Master prima della modifica: `M_Morin_Master_PBR` 10 espressioni (UV0 × `UV_Tiling` → BaseColor/Normal/ORM; BaseColor × `Tinta`; ORM.G × `Roughness_Mult`;
ORM.R → AO, ORM.B → Metallic). `M_Morin_Master_Pav` 33 espressioni (UV da posizione mondo / `Tile_m`·100 con proiezione verticale, BaseColor × `Tinta`,
ORM.G × `Roughness_Mult`; 8 nodi orfani non collegati, lasciati). Default: `UV_Tiling` 1, `Tile_m` 3,2, `Roughness_Mult` 1, `Tinta` bianco.
Per tornare indietro: rimettere nelle MI i riferimenti e i valori della tabella e portare `Macro_Int` a 0 (il default).

### B. Import (`LaSpezia/Arte/Texture_v2`, 54 texture, nomi nuovi, nessun reimport sulle v1)
- `AssetImportTask` (automated, replace off) **una texture alla volta**; poi le impostazioni **una proprietà alla volta** con
  `finish_all_asset_compilation` prima e dopo ogni `set_editor_property` (in Python `Texture2D` non ha `post_edit_change`; ogni set ricompila),
  infine `TextureToolset.GetSize` > 32 prima della texture successiva (regola §29).
- D: sRGB on, Default, **Compress Without Alpha on** (tranne `T_Albero_Latifoglia_Chioma_v2_D`: alfa conservata). N: Normalmap, sRGB off, nessun flip.
  ORM e `T_Morin_MacroVar`: Masks, sRGB off. Tutte: gruppo World, LODBias 0, mip da gruppo.
- Dimensioni lette: 4096 per `T_Pav_Lastre_v2`, `T_Pav_Cubetti_v2`, `T_Parcheggio_Asfalto_v2`, `T_Molo_Asfalto_v2`, `T_MoloItalia_Cemento_v2`,
  `T_Ponte_Legno_v2`, `T_Ponte_Acciaio_v2` (7 set, 21 texture; il documento dice "nove set" ma ne elenca 7); 2048 per tutte le altre.
- Controllo finale: **217/217 texture di `LaSpezia/` con GetSize > 32**; nessun `contains no miplevels` nel log.

### C. Master: macro-variazione (`T_Morin_MacroVar`, coordinate mondo, 32 m)
Aggiunti a `M_Morin_Master_PBR` e `M_Morin_Master_Pav` (gruppo `Macro`) 13 nodi ciascuno, formula di `docs/texture_v2.md`:
`WorldPosition.xy / 3200` → `MacroVar` (TextureSampleParameter2D, sampler Masks, campionatore condiviso Wrap World) → R = M;
BaseColor = (BaseColor × Tinta) × lerp(1, 2M, `Macro_Int`); Roughness = saturate(ORM.G × `Roughness_Mult` + (M − 0,5) × 0,3 × `Macro_Int`).
`Macro_Int` default **0** (le MI che non lo impostano restano invariate). Nessun altro nodo toccato; i nodi orfani del Pav restano.
Statistiche (`MaterialToolset.GetStatistics`, prima → dopo): PBR **213 → 225** istruzioni pixel, campioni 3 → 4, campionatori 3 → 4;
Pav **213 → 225**, campioni 6 → 7, campionatori 3 → 4; vertex invariati. +12 istruzioni (+5,6 %): costo ragionevole. Compilazione senza errori
(22 shader, nessun errore `LogMaterial`/`LogShaderCompilers`). Nota: anche le MI con `Macro_Int` 0 pagano il campione in più
(niente static switch, per non creare permutazioni).

### D. MI ricollegate (20: le 19 della tabella del documento + `MI_Morin_Auto_v2_Luci`)
| MI | Texture | Tile_m / UV_Tiling | Roughness_Mult | Macro_Int | Altro |
|---|---|---|---|---|---|
| `MI_Pav_Lastre` | `T_Pav_Lastre_v2` | Tile_m **4,8** | 1,0 | 0,35 | `Tinta` → bianco (1; 1; 1) |
| `MI_Pav_Cubetti` | `T_Pav_Cubetti_v2` | Tile_m **2,8** | 1,0 | 0,30 | `Tinta` → bianco |
| `MI_Pav_Fascia` | `T_Pav_Fascia_v2` | Tile_m **2,0** | 1,0 | 0,25 | |
| `MI_Banchina_Blocchi` | `T_Banchina_Blocchi_v2` | UV 1 | 1,0 | 0,25 | |
| `MI_Morin_Prato` / `MI_Morin_Prato_Mondo` | `T_Morin_Prato_v2` | UV 1 / Tile_m 4 | 1,0 | 0,45 | |
| `MI_Parcheggio_Asfalto` / `MI_Molo_Asfalto` | `T_Parcheggio_Asfalto_v2` / `T_Molo_Asfalto_v2` | UV 1 | 1,0 | 0,35 | |
| `MI_MoloItalia_Cemento` | `T_MoloItalia_Cemento_v2` | UV 1 | 1,0 | 0,30 | |
| `MI_Molo_Scogliera` | `T_Molo_Scogliera_v2` | UV 1 | 1,0 | 0,20 | |
| `MI_Ponte_Legno` | `T_Ponte_Legno_v2` | UV 1 | 1,0 | 0,20 | |
| `MI_Banchina_Paramento` | `T_Banchina_Paramento_v2` | UV 1 | 1,0 | 0,25 | |
| `MI_Ponte_Acciaio` | `T_Ponte_Acciaio_v2` | UV 1 | **0,9** | 0 | |
| `MI_Morin_Corten`, `MI_Morin_NewJersey`, `MI_Morin_PinoDomestico_Corteccia` | rispettive `_v2` | UV 1 | 1,0 | 0 | |
| `MI_Morin_PalmaA_Tronco` | `T_Morin_PalmaA_Tronco_v2` | — | 1,0 | 0 | |
| `MI_Albero_Latifoglia_Chioma` (Masked) | `T_Albero_Latifoglia_Chioma_v2` | — | 1,0 | (non nel master) | |
| `MI_Morin_Auto_v2` | D/ORM `T_Morin_Auto_v3`, N `T_Morin_Auto_v2_N` | — | 1,0 | 0 | |
| `MI_Morin_Auto_v2_Luci` (Emissive) | D/ORM `T_Morin_Auto_v3`, N ed E v2 | — | 1,0 | (non nel master) | `Emissive_Intensita` 4 invariato |

Deroga annotata: `Tinta` di lastre e cubetti portata a bianco come chiede la tabella (`Tinta` 1): l'albedo v2 è già tarato, il vecchio
(0,6; 0,56; 0,48) lo avrebbe scurito del 40 %.

### E. Catture (`docs/qa/realismo_tex_00..09.png`, stessi punti e FOV del §35.D, 1024 px, ombre, `r.Streaming.FullyLoadUsedTextures 1`, doppio render con 8 s di attesa)
Extra: `realismo_tex_extra_10.png` (asfalto del parcheggio dall'alto, pitch −40), `_11` (cubetti e fascia ravvicinati), `_12` (cubetti dell'incrocio).
Confronto `docs/qa/realismo_tex_confronto.png`: a sinistra `realismo_luce_*` (texture v1), a destra `realismo_tex_*`; righe 01 pavimentazione,
03 giardini, 06 ponte, 09 molo.
- **Migliora:** cubetti finalmente porfido credibile (cubetti piccoli, ventagli più stretti, fughe scure, niente viola-bruno uniforme);
  fascia e cordoli in pietra opaca invece di plastica bianca; cemento del Molo Italia sporco e senza griglia di piastrelle (09); scogliera con
  massi rocciosi veri; asfalto del parcheggio senza i rettangoli scuri ripetuti, con macro-variazione morbida; corten con chiazze e colature (08);
  New Jersey grigio cemento invece di bianco; tronchi delle palme più chiari; auto con riflessi della vernice.
- **Scacchiera delle lastre:** resta una variazione di tono **per lastra** ben visibile (alcune lastre più scure, distribuite in modo regolare):
  meno "macchia ripetuta" della v1, ma a 5-15 m si legge ancora come una scacchiera leggera. In più le lastre v2, senza la vecchia `Tinta` calda,
  sono **più chiare e fredde (grigio-azzurro)** della v1 e della foto `pav_1.png`: da valutare con l'utente (rimedio rapido: `Tinta` ~(0,95; 0,92; 0,86)).
- **Macchie d'olio lucide sull'asfalto:** nelle catture (anche quella ravvicinata extra_10, con sole radente) **non si vede nessun riflesso lucido**:
  le macchie si percepiscono appena e l'asfalto da vicino è piuttosto uniforme e un po' morbido. Nessun difetto, ma nemmeno l'effetto cercato.
- **Verde del prato:** non più lime: verde oliva più scuro e naturale (03); la macro-variazione a 0,45 dà chiazze molto morbide, ma a distanza il
  prato resta abbastanza uniforme.
- **Cubetti:** il miglioramento più netto. Difetti: in ombra virano al **lilla** (luce cielo fredda sulla tinta grigio-bruna) e con tile 2,8 m i
  ventagli si ripetono in modo visibile sui piazzali larghi (extra_12).
- **Invariato o quasi:** legno del ponte (06) quasi identico alla v1; acciaio del ponte poco diverso (già meno bruciato con la luce v1);
  strisce pedonali con macchie bianco-grigie (texture non rifatta); paramento della radice del molo (07) ancora scuro e uniforme.
- Attenzione: sono catture dell'editor (`RenderLevelPOVs`), non in gioco.

### F. Salvataggio, validazione, memoria
- `save_dirty_packages`: 76 pacchetti (54 texture, 2 master, 20 MI); su disco 76 `.uasset` con data 17:43:47; dopo il salvataggio
  **0 pacchetti sporchi** (contenuti e mappe). Nessun attore toccato (352), nessuna sessione, nessuna cancellazione.
- Validazione `LaSpezia/`: **784/784 validi, 0 errori, 57 avvisi** (i noti di `ValkyrieValidator_StaticMesh`); `ValkyrieValidator_Textures` 217, 0 avvisi.
- Log: nessun errore di texture, materiali o shader; solo `LogEOSSDK` di sistema.
- **Memoria texture a runtime (stima a mano, solo informativa, metodo §21):** texture v2 a piena risoluzione con mip (BC1 0,5 B/px per D e ORM
  opachi, BC5 1 B/px per N, BC3 per la chioma, ×1,33): 7 set 4096 ≈ **299 MiB**, 10 set 2048 ≈ 109 MiB, auto v3 + MacroVar ≈ 8 MiB, **≈ 416 MiB**
  in più se fossero tutte residenti. Le v1 sostituite restano nel progetto ma queste MI non le referenziano più. Lo streaming ne tiene residente
  solo una parte e il budget di pubblicazione (300 MiB statici, §30) non conta i mip in streaming: rileggere "Budget memoria mappa" (sorgente
  "Pubblica") dopo la prossima sessione dell'utente. Per ridurre: cemento del Molo Italia e asfalto del molo a 2048 (come suggerisce il documento).

### Problemi aperti
- **(utente)** Giudizio sulle catture: tono freddo e chiaro delle lastre (`Tinta`), lilla dei cubetti in ombra, ripetizione dei ventagli.
- **(blender-artist, facoltativo)** Macchie d'olio dell'asfalto troppo deboli per sembrare lucide; legno del ponte quasi uguale alla v1;
  strisce pedonali e paramento della radice del molo non rifatti.
- **(qa-tester)** Verifica in sessione (esposizione automatica) e, dopo un riavvio dell'editor, che le 54 texture restino valide.
- Le texture v1 restano nel progetto (nessuna cancellazione); eliminabili solo con conferma dell'utente.

### G. Ritocco Tinta (approvato dall'orchestratore, reversibile)
- `MI_Pav_Lastre`: `Tinta` (1; 1; 1) → **(0,95; 0,92; 0,86)**. `MI_Pav_Cubetti`: `Tinta` (1; 1; 1) → **(0,97; 0,94; 0,90)**. Per tornare indietro: rimettere (1; 1; 1).
- Catture `docs/qa/realismo_tex_01b.png` e `realismo_tex_03b.png` (stessi punti di 01/03). Lastre: leggermente più calde, ma nelle zone in ombra
  resta una dominante grigio-azzurra; la foto `ref/foto/pavimentazione/pavimento verso il ponte.png` è un grigio neutro-caldo. La differenza residua
  viene soprattutto dalla luce cielo fredda sulle ombre, non dall'albedo. Cubetti: al sole un po' più caldi; il lilla in ombra cambia poco, quindi
  **viene dal cielo** (luce cielo e nebbia del §36), non dall'albedo. Correggerlo con altra tinta scurirebbe/arrosserebbe le parti al sole.
- Salvati i 2 pacchetti, 0 sporchi; validazione `LaSpezia/` 784/784, 0 errori, 57 avvisi noti.

### H. Luce cielo più calda (approvato dall'orchestratore; valori vecchi annotati nel §36.C)
- Device `Luce_OraDelGiorno`, `SetClassicDeviceOption`: `SkylightColor` (1; 0,97; 0,93) → **(1,0; 0,92; 0,84)**; provate intensità 0,8 e 1,0
  (catture 01, 03, 05 per entrambe). Scelta **1,0**: con 0,8 le ombre dell'incrocio restano più scure; con 1,0 sono un po' più aperte, i cubetti in
  ombra diventano grigio-bruni neutro-caldi (niente più lilla) e le lastre in ombra perdono quasi tutta la dominante azzurra. Le zone al sole non bruciano.
- Catture `docs/qa/realismo_tex_01c.png`, `_03c.png`, `_05c.png` (stessi punti del §35.D).
- Salvato l'attore esterno del device (`__ExternalActors__/LasPezia_Island/4/I8/YS7RUD2FV4XAJUCMZN3Z7R`, data 17:52:40); 0 pacchetti sporchi;
  validazione `LaSpezia/` 784/784, 0 errori, 57 avvisi noti. Da confermare in sessione (esposizione automatica).

## 39. Marina del Blocco 1 v1: pontili, passerelle, colonnine, circolo, 544 barche (2026-11-20, ~18:05-18:30 ora locale)

Sorgenti: `exports/marina/` (68 FBX), `marina_pontili_v2.csv` (101 righe), `marina_barche_v2.csv` (544), texture `blender/textures/marina/`.
Controllo iniziale: nessun asset né attore con questi nomi. Nessun attore esistente spostato, nascosto o cancellato. Nessuna sessione avviata.

### Import (metodo §13/§22/§29)
- LOD0 col nome finale in `LaSpezia/Arte/Marina` con `StaticMeshToolset.ImportFile` (materiali e texture **off**: l'atlante incorporato negli FBX
  non è stato importato 68 volte), LOD1/2 come `_Temp/TMPMA_<asset>_LOD1/_LOD2` (44), `remove_lods` (di nuovo 3 LOD automatici) +
  `set_lod_from_static_mesh(..., True)`, sezioni dei LOD controllate per nome di slot (nessuna da rimappare), Nanite off,
  Use Simple Collision As Complex, soglie 1,0/0,2/0,08, MinLOD Low/Medium 2 sui 22 asset a 3 LOD, 0 su largo, circolo e temporanei.
- Barche: `remove_collisions` (0 convessi). Pontili: UCX arrivati con l'import, nessun convesso automatico in più.
- Texture **una sola volta** (`AssetImportTask`, una alla volta, attesa della compilazione dopo ogni proprietà, `GetSize` 2048 su tutte e 3;
  nessun `no miplevels` nel log): `T_Morin_Marina_D` sRGB, Default, Compress Without Alpha; `_N` Normalmap senza flip; `_ORM` Masks sRGB off;
  LODBias 0. `MI_Morin_Marina` su `M_Morin_Master_PBR` (BaseColor/Normal/ORM). Nota: l'attesa giusta in Python è
  `unreal.AutomationUtilsBlueprintLibrary.finish_all_asset_compilation()` (non esiste `unreal.AssetCompilingManager`).
- Slot: `M_Morin_Marina` → `MI_Morin_Marina` (barche, colonnina, circolo), `M_Morin_Imbarco` / `M_Morin_Imbarco_Legno` → MI esistenti di `Arte/Imbarco`
  (pontili, passerella, largo, circolo). In `Arte/Marina`: 24 mesh, 3 texture, 1 MI. **Nessun duplicato** di texture o materiali.

| Asset | Tri LOD0/1/2 | Bbox locale (uu) | Convessi |
|---|---|---|---|
| `SM_Morin_Barca_Gommone_{Grigio,Nero,Rosso}` / `_Prua` | 980 / 488 / 222 | X −320..266 (prua −272..315) · Y ±110 · Z −38..124 | 0 |
| `SM_Morin_Barca_Gozzo_{FasciaAzzurra,FasciaVerde,Legno}` / `_Prua` | 718 / 454 / 200 | X −346..298 (prua −297..347) · Y ±115 · Z −42..180 | 0 |
| `SM_Morin_Barca_Motoscafo_{TelaBlu,TelaBeige,Blu}` | 1.134 / 660 / 272 | X −465..366 · Y ±135 · Z −50..209 | 0 |
| `SM_Morin_Barca_Vela9_{CoprirandaBlu,CoprirandaGrigio,Blu}` | 974 / 488 / 192 | X −488..455 · Y ±150 · Z −40..1300 | 0 |
| `SM_Morin_Marina_Pontile12` | 246 / 98 / 58 | X 0..1200 · Y ±150,5 · Z −55..12 | 1 (X 0..1200, Y ±140, Z −55..0) |
| `SM_Mirabello_Pontile_Col` | 248 / 248 / 48 | X 0..4800 · Y ±148 · Z −55..100 | 6 (calpestio + 5 colonnine 30 × 30 cm **in asse**, ogni 10 m) |
| `SM_Morin_Marina_Passerella` | 204 / 188 / 92 | X −35..395 · Y ±140 · Z −58..103,5 | 3 (rampa + 2 corrimano) |
| `SM_Morin_Marina_Colonnina` | 66 / 58 / 46 | X ±16 · Y −16..13 · Z 0..116 | 1 |
| `SM_Morin_Marina_PontileLargo` | 998 | X 0..3470 · Y ±250 · Z −220..38 | 1 |
| `SM_Morin_Marina_Circolo` | 862 | X ±850 · Y −800..650 · Z −220..700 | 5 |

Bbox dei LOD1/LOD2 entro 5 uu dal LOD0 (Pontile12 LOD1/2 Y ±148 contro ±150,5). Triangoli = PLAN.

### Posa (Outliner `Arte/Marina/<gruppo>`)
HISM duplicati: pontili da `Arte_Arredi_Tombini` (`FortStaticMesh`, Query Only), barche da `Arte_Mirabello_YachtA` (Custom, No Collision);
singoli da `Arte_Arredi_Gazebo`; `clear_instances`, poi `Rotator(roll, pitch, yaw)` dal CSV. Tutti Static.

| Attore | Mesh | Istanze |
|---|---|---|
| `Arte_Marina_Pontili_PontileCol` / `_Pontile12` / `_Passerelle` | Pontile_Col / Pontile12 / Passerella | 22 / 46 / 3 |
| `Arte_Marina_Arredi_Colonnine` | Colonnina | 28 |
| `Arte_Marina_PontileLargo`, `Arte_Marina_Circolo` (singoli) | Largo (12690, −8008,7, 0) yaw 89,67 · Circolo (16100, −7200, 0) yaw 0 | 1 + 1 |
| `Arte_Marina_Barche_<Tipo>_<Variante>[_Prua]` (18 HISM, cartella `Barche`) | barche | 461 |
| `Arte_Marina_Yacht_YachtA` / `_YachtB_v2` (cartella `Yacht`) | `Arte/Mirabello/SM_Mirabello_YachtA` / `_YachtB_v2` (riusati) | 38 / 45 |
| `Arte_Marina_Pontili_Raccordi` (vedi sotto) | Pontile12 scalato in X | 10 |

Totale: 101 pezzi del CSV + 544 barche + 10 raccordi. Attori nel livello 352 → **379**.
- **Quota delle barche: −103** (CSV). Nelle catture ravvicinate il fondo rosso antivegetativa emerge già di ~10 cm; a −100 emergerebbe di più,
  quindi resta −103 (gli yacht di Mirabello restano a −100).
- **Verso "+X = prua":** viste dall'alto di YachtA e YachtB_v2: prua in +X, poppa sul pontile. Controllo su tutte le 544 (trace orizzontali a Z −70
  in avanti e indietro fino al pontile): le 487 normali hanno la poppa verso il pontile, le 57 `_Prua` la prua: **544/544 coerenti** col CSV.

### Raccordi (deroga di posa, da sostituire con la correzione del CSV)
Line trace a griglia (fascia ±1 m dall'asse di ogni pontile) + "caduta" di una capsula r 34 / hh 88 sui punti senza pavimento: con i soli pezzi
del CSV c'erano **buchi veri**: radici dei fingers F1-F5 staccate dal fianco della spina di **57 / 46 / 39 / 23 / 17 cm** (la spina devia di 0,28°
e il CSV mette le radici a X 152-153 m); gomiti della spina (UE 15030, 8600 e 19550, 13200: tacche triangolari fino a 1 m sul bordo esterno,
capsula sostenuta) e del pontile esterno 2 (UE 19600, 21284 e 21375, 22956: distacco 52 e 41 cm + tacca, **la capsula cadeva in acqua**);
angolo del pontile a L (quadrato 2,8 × 1,4 m mancante). Aggiunti 10 pezzi `SM_Morin_Marina_Pontile12` in un HISM a parte,
**Z −46** (1 cm sotto il calpestio, come le sovrapposizioni del CSV), scala X = lunghezza / 12 m: radici 0,37-0,77 m lungo l'asse del finger
(da 10 cm dentro la spina a 10 cm dentro il finger), gomiti 1,3-2,0 m sulla bisettrice, angolo L 2,9 m. Nei gomiti i pezzi sporgono di
pochi cm dal bordo (≤ 12 cm sugli UCX). La correzione vera va fatta nel generatore (segnalata); poi l'HISM si toglie.

### Verifiche (line trace e sweep in editor)
- **Percorrenza** (15 catene: spina, esterno, esterno 2, F1-F8, L gamba/testa/ramo, NE; partenza dalla banchina a Y −8400 per spina, L e NE):
  griglia 10 cm, 311.002 punti: nessun buco salvo le linee di giunzione fra moduli (strisce di 1 campione, larghezza 0) e punti oltre le
  testate; **0 cadute di capsula**, abbassamento massimo della capsula 3 cm (radice F7). Gradini fra campioni a 10 cm: **max 3,1 cm**
  (passerella: Z 0 sul ciglio → −45 in 3,9 m, continua); raccordi −46 contro −45.
- **Sweep di capsula** (r 34, hh 88, 20 cm sopra il pavimento, passo 10 cm) su corsie a ±60 cm dall'asse: **0 blocchi** dalla banchina alla
  punta di ogni finger. In asse la capsula urta le colonnine centrali del `Pontile_Col` (30 × 30 cm ogni 10 m) e le `Colonnine`: si passa di lato.
- **Barche:** 3.264 trace verticali (canali Visibility e Camera, 3 punti per barca): **0 colpi**.
- **Zone libere** (OBB delle istanze contro le zone del generatore): specchi davanti alle scalette X 92/140/188 (±4 m, Y 66-82 Blender)
  **liberi**; zona del battello X 55-90 m: nessuna barca; vi entrano solo le punte OSM del pontile a L (testa fino a X 89,4 m, ramo 88,9 m), 0,5-1,1 m.
- **Barriere: invariate.** Lato mare del Blocco 1 = `Barriera_Acqua_LatoMare` (X −17600..28480) + `Barriera_Acqua_LatoMare_B2` (X 27340..58060),
  entrambe Y 30800..31056, sovrapposte per 1140 uu: nessun varco. I pontili arrivano al massimo a Y +23118 (esterno 2, Blender −231 m), 77 m dentro.
  Nessun'altra barriera interseca l'impronta della marina (X 8800..31700, Y −8100..23200). `Acqua_Golfo_Device` arriva a X 33850, Y 30844: copre tutto.

### Salvataggio, validazione, log, memoria
`save_dirty_packages` 18:11 (68 asset), 18:13 (27 OFPA + 5 external object delle cartelle), raccordi su disco 18:20; poi **0 pacchetti sporchi**;
date dei 27 `.uasset` in `__ExternalActors__` controllate su disco. Validazione `LaSpezia/`: **856/856 validi, 0 errori, 80 avvisi** = 57 noti +
"un solo LOD" su largo, circolo (pezzi unici) e sui 21 temporanei `TMPMA_*_LOD1` delle barche. Log: nessun errore sul progetto (solo
`LogAudioMixer` di sistema e deprecazioni Python di `TraceTypeQuery`). Memoria texture: +1 set 2048 D/N/ORM ≈ **+10,7 MiB** con i mip.
Una chiamata MCP con 6 HISM in un colpo ha fatto cadere la connessione (ECONNRESET, nessuna modifica applicata): rifatta a 2 HISM per chiamata (§34).

### Catture (`docs/qa/`, 1024 px, ombre, `r.Streaming.FullyLoadUsedTextures 1`, doppio render)
- `uefn_marina_banchina.png`: (30000, −8100, 170), yaw 173,5, pitch −0,2, FOV 64. **Nota:** con la camera Blender `CAM_Mar_Banchina` (X 282 m)
  l'ancora del monumento sta accanto alla camera; l'inquadratura di `arte_marina_v1_banchina_confronto.png` (pontile NE con passerella a sinistra,
  ancora ~15 m avanti, circolo in fondo) torna con la camera a **X 300 m**: usata questa.
- `uefn_marina_finger.png`: (15600, −1880, 120), yaw 0,8, pitch −1,6, FOV 70 (sul finger F3 verso la punta).
- `uefn_marina_alto.png`: (7500, −17500, 11000), yaw 56,3, pitch −29, FOV 62.

### Temporanei e problemi aperti
- 44 `LaSpezia/_Temp/TMPMA_*_LOD1/_LOD2`, nessun referencer; eliminabili con conferma dell'utente.
- **(blender-artist)** Correggere nel generatore le radici dei fingers, i 4 gomiti e l'angolo del pontile a L (vedi Raccordi), poi togliere
  `Arte_Marina_Pontili_Raccordi`.
- **(blender-artist, verifica)** `CAM_Mar_Banchina` dello script (X 282) non corrisponde all'immagine di confronto (sembra X ~300).
- **(qa-tester)** In sessione: passerelle, raccordi, colonnine in asse sui `Pontile_Col`, barche senza collisione, acqua attorno ai pontili.

## 40. Marina: pontili v3 e raccordi tondi (2026-11-20, ~18:35-18:50 ora locale)

Sorgenti: `exports/marina/SM_Morin_Marina_Raccordo{,_LOD1,_LOD2}.fbx`, `marina_pontili_v3.csv` (111 righe, coordinate UE). Nessun attore né asset
cancellato, nessuna sessione avviata.

### Import (metodo §39)
- LOD0 col nome finale `LaSpezia/Arte/Marina/SM_Morin_Marina_Raccordo` (`StaticMeshToolset.ImportFile`, materiali/texture off, combine on),
  LOD1/2 come `_Temp/TMPMA_SM_Morin_Marina_Raccordo_LOD1/_LOD2`; `remove_lods` su tutti e tre, `set_lod_from_static_mesh(..., True)`.
- **Insidia:** dopo la copia la sezione 1 dei LOD1/2 puntava allo slot 0 (nei temporanei era [0, 1]): rimappata con
  `set_lod_material_slot(mesh, 1, lod, 1)` → tutti i LOD [0, 1]. Controllare sempre le sezioni per indice, non solo per nome.
- Slot `M_Morin_Imbarco` → `MI_Morin_Imbarco`, `M_Morin_Imbarco_Legno` → `MI_Morin_Imbarco_Legno` (anche sui temporanei). Nanite off,
  Use Simple Collision As Complex, soglie 1,0/0,2/0,08, MinLOD Low/Medium 2 (temporanei 0).
- Tri **110 / 78 / 22**, bbox di tutti i LOD X ±150 · Y ±150 · Z −55..0, **1 convesso** (UCX arrivato con l'import).

### Posa
- `Arte_Marina_Pontili_PontileCol` 22, `_Pontile12` **50** (era 46), `Arte_Marina_Arredi_Colonnine` **27** (era 28): `clear_instances` +
  `add_instances` dal CSV v3, `Rotator(roll, pitch, yaw)` come in §39. Quote dal CSV: moduli −45, radici −45,5, ultimo modulo prima di un gomito −46.
- **`Arte_Marina_Pontili_Raccordo`** (nuovo, cartella `Arte/Marina/Pontili`): duplicato di `_Pontile12` (HISM `FortStaticMesh`, Query Only,
  Static), mesh `SM_Morin_Marina_Raccordo`, **7 istanze** a Z −47 (Spina_v1/v2/v3/fine, Esterno2_v1/v2, L_Gamba_v1).
- Passerelle (3), `Arte_Marina_PontileLargo`, `Arte_Marina_Circolo`: già identici al CSV v3, non toccati.
- **`Arte_Marina_Pontili_Raccordi` (10 pezzi provvisori) nascosto, non cancellato** (metodo §14): Actor Hidden In Game sì, componente
  Visible falso, Collision Enabled No Collision, Actor Enable Collision no. Per riattivarlo: inverso, profilo Query Only.
- Attori nel livello 379 → **380**.

### Barche: Z −103 → −110
Catture a filo d'acqua (camera 7 m di lato, Z −80): a −103 la fascia rossa emergeva ~10-12 cm su gozzo e motoscafo. Abbassate a **−110** le
461 istanze dei 18 HISM `Arte_Marina_Barche_*` (Gommone, Gozzo, Motoscafo, Vela9, anche `_Prua`); **yacht di Mirabello invariati** (−100).
Dopo: sul galleggiamento resta la riga scura, il rosso si vede solo nel riflesso. Log decisioni in `docs/decisioni.md`.

### Verifiche (editor, nessuna sessione)
- **Line trace** a griglia 10 cm su ogni pezzo del CSV (Pontile12, Pontile_Col, passerelle; fascia ±1 m dall'asse, 60 cm oltre le testate di ogni
  pezzo per coprire giunti, radici e gomiti) = **370.944 punti** + dischi r 1,4 m sui 7 raccordi: **0 buchi veri**. I 233 "buchi" della griglia
  sono campioni esattamente sulle linee di giunzione fra moduli (larghezza 0): riprovati a ±1 cm hanno tutti calpestio. Gradino massimo fra
  campioni vicini **3,2 cm** (piede della passerella, Z 0 → −45), sui raccordi 2,0 cm.
- **Caduta di capsula** (r 34, hh 88) ogni 50 cm su asse e ±60 cm di tutti i pezzi + su tutti i campioni di giunzione + 5 punti per raccordo:
  **10.951 prove, 0 cadute** dentro i pontili; le uniche cadute sono 50 cm oltre le **15 testate** (nessun calpestio nei 3 m successivi).
- **Barche:** profilo Custom / No Collision su tutti i 20 HISM; 9 trace per barca (544): 0 colpi su barche, **0 punti barca sopra un pontile**.
- Validazione `LaSpezia/` + mappa: **860/860 validi, 0 errori, 80 avvisi** (gli stessi di §39: "un solo LOD" su temporanei, largo, circolo,
  blockout). Log: nessun errore; il raccordo e i suoi temporanei passano senza avvisi.
- `save_dirty_packages` 18:45 (23 OFPA: 18 HISM barche, 3 HISM ripopolati, `_Raccordo`, `_Raccordi`; asset su disco 18:40), poi **0 pacchetti sporchi**.

### Catture (`docs/qa/`, 1024 px, ombre, doppio render, stesse camere di §39)
- `uefn_marina_finger_v3.png`: (15600, −1880, 120), yaw 0,8, pitch −1,6, FOV 70.
- `uefn_marina_alto_v3.png`: (7500, −17500, 11000), yaw 56,3, pitch −29, FOV 62.

### Temporanei e problemi aperti
- Temporanei `_Temp/TMPMA_*` ora 46 (+2 del raccordo) e `Arte_Marina_Pontili_Raccordi` nascosto: eliminabili con conferma dell'utente.
- `marina_barche_v2.csv` ha ancora Z −103 per le 4 famiglie nuove: va allineato a −110 al prossimo giro (blender-artist).
- (qa-tester) In sessione: gomiti e radici raccordati, colonnine, barche senza collisione.

## 41. Pulizia di attori e asset superati v2 (2026-11-20, autorizzata dall'utente)

Conferma dell'utente (2026-11-20): "Confermo cancellazione e continua con le migliorie possibili", riferita alla proposta di cancellare
le versioni vecchie nascoste e i temporanei di `LaSpezia/_Temp` senza utilizzatori, con l'avvertenza di non rompere dipendenze.

### Metodo (come §15)
- Attori nascosti: tutti gli attori con *Actor Hidden In Game* = sì o con tutti i componenti primitivi `Visible` = falso: **48**.
  Tenuti 4 che non sono versioni vecchie: `Audio_Viale_BrusioTraffico` (AmbientSound, nascosto in gioco per natura, è l'audio attivo),
  `IslandSettings0`, `WorldDataLayers`, `WorldPartitionMiniMap`. Da cancellare **44**.
- Per ogni attore: referencer del pacchetto OFPA nell'asset registry (riferimenti hard/soft/management) = solo la mappa `LasPezia_Island`;
  nessun genitore né figlio; ricerca testuale dell'ID oggetto (`UAID_...`) nei 1289 `.uasset`/`.umap` del progetto: compare solo nel proprio OFPA.
  Unico asset fuori da `__ExternalActors__` con ID di attori: `LS_Viale_Traffico`, i cui 21 binding sono `Arte_Viale_Traffico_00..20` (visibili, non toccati).
- Asset: grafo dei referencer di tutti gli 859 asset di `LaSpezia/` dall'asset registry; si cancella un asset solo se tutti i suoi referencer sono
  nella lista (cancellazione a cascata dagli OFPA sopra). Nessun file Verse. Ricerca testuale di `/LaSpezia/_Temp/` fuori da `_Temp`: nessun risultato.
- Controllo incrociato con gli attori caricati: nessun componente StaticMesh visibile usa le mesh in lista (le v1 hanno tutte un successore usato:
  `_v2`/`_v3`, `ScrittaLaSpezia` al posto di `Redamare`, texture `Texture_v2/*_v2` al posto delle v1).
- Cancellazione con `AssetToolset.Delete` / `EditorAssetLibrary`, mai force delete né replace references. Ordine: attori, mesh, materiali, `_Temp`,
  poi `MI_Morin_Auto` e le sue texture `T_Morin_Auto_*` v1 (dopo `_Temp` perché i 6 `TMPV_SM_Morin_Auto_*_LOD1/2` la referenziano), poi le altre texture.

### Attori (44, tutti nascosti con il metodo del §14)
Blockout: `Blockout_Fondale_v2`, `_v3`, `_v4`, `Blockout_Passeggiata_v2`, `_v3`, `_v4`, `Blockout_Ponte`, `Blockout_Mirabello`,
`Blockout_Palme_HISM` (segnaposto delle palme, cartella `Blockout/Sostituiti`).
Arte: `Arte_Banchina_Moduli`, `_Bitte`, `_Scalette` (v1), `Arte_Banchina_Testata_Fine`; `Arte_Fondale_Citta_NO_01..03`, `_N_01..02`
(v1 sostituiti dal colle v2, `uefn_fondale.md` §10.4); `Arte_Incrocio_DehorsVetrato` (v1), `Arte_Incrocio_Marciapiede`, `_v2`;
`Arte_Molo_Tendone`, `Arte_Molo_Pav_Strada`; `Arte_Parcheggio_Asfalto`, `_v2`, `_v3`; `Arte_Parcheggio_AutoA/B/C_Col`,
`Arte_Parcheggio_LatifogliaA/B`; `Arte_Viale_AutoA/B/C`; `Arte_Viale_Auto{A,B,C}_v2_<Colore>` (9); `Arte_Marina_Pontili_Raccordi`.

### Asset (412)
`LaSpezia/_Temp`: **298 StaticMesh** (`TMPMA` 46, `TMPB3` 42, `TMPA2` 36, `TMPB3V2` 26, `TMPX` 26, `TMPB2` 24, `TMPP` 20, `TMPC` 18,
`TMPV` 16, `TMPI` 12, `TMPB2V2` 10, `TMPMB` 10, `TMPG` 6, `TMPF3`/`TMPB3V3`/`TMPB2V3` 2), nessun referencer (i LOD copiati con
`set_lod_from_static_mesh` non creano riferimenti, confermato dall'asset registry). ~12 MB su disco.

Fuori da `_Temp` (percorsi relativi a `LaSpezia/`, referencer verificati):
#### StaticMesh (57)
- `Arte/Banchina/SM_Banchina_Bitta` - referencer: OFPA Arte_Banchina_Bitte
- `Arte/Banchina/SM_Banchina_Mod4m` - referencer: OFPA Arte_Banchina_Moduli
- `Arte/Banchina/SM_Banchina_Scaletta` - referencer: OFPA Arte_Banchina_Scalette
- `Arte/Banchina/SM_Banchina_Testata_Fine` - referencer: OFPA Arte_Banchina_Testata_Fine
- `Arte/Blocco2/SM_Morin_ChioscoOttagonale` - referencer: nessuno
- `Arte/Blocco2/SM_Morin_ChioscoOttagonale_v2` - referencer: nessuno
- `Arte/Blocco2/SM_Morin_Redamare` - referencer: nessuno
- `Arte/Blocco2/SM_Pav_Piazzale_Fine_B2` - referencer: nessuno
- `Arte/Fondale/SM_Fondale_Citta_NO_01` - referencer: OFPA Arte_Fondale_Citta_NO_01
- `Arte/Fondale/SM_Fondale_Citta_NO_02` - referencer: OFPA Arte_Fondale_Citta_NO_02
- `Arte/Fondale/SM_Fondale_Citta_NO_03` - referencer: OFPA Arte_Fondale_Citta_NO_03
- `Arte/Fondale/SM_Fondale_Citta_N_01` - referencer: OFPA Arte_Fondale_Citta_N_01
- `Arte/Fondale/SM_Fondale_Citta_N_02` - referencer: OFPA Arte_Fondale_Citta_N_02
- `Arte/Fondale/SM_Fondale_Colline_NE` - referencer: nessuno
- `Arte/Fondale/SM_Fondale_Colline_NE_v2` - referencer: nessuno
- `Arte/Incrocio/SM_Molo_DehorsVetrato` - referencer: OFPA Arte_Incrocio_DehorsVetrato
- `Arte/Incrocio/SM_Viale_Incrocio_Marciapiede` - referencer: OFPA Arte_Incrocio_Marciapiede
- `Arte/Incrocio/SM_Viale_Incrocio_Marciapiede_v2` - referencer: OFPA Arte_Incrocio_Marciapiede_v2
- `Arte/Incrocio/SM_Viale_Italia_Incrocio` - referencer: nessuno
- `Arte/Mirabello/SM_Mirabello_Fondale` - referencer: nessuno
- `Arte/Mirabello/SM_Mirabello_Pianerottolo` - referencer: nessuno
- `Arte/Mirabello/SM_Mirabello_YachtB` - referencer: nessuno
- `Arte/Molo/SM_Molo_Pav_Strada` - referencer: OFPA Arte_Molo_Pav_Strada
- `Arte/Molo/SM_Molo_Tendone` - referencer: OFPA Arte_Molo_Tendone
- `Arte/MoloItalia/SM_MoloItalia_Capitaneria` - referencer: nessuno
- `Arte/MoloItalia/SM_MoloItalia_Dito` - referencer: nessuno
- `Arte/MoloItalia/SM_MoloItalia_Edificio4P` - referencer: nessuno
- `Arte/MoloItalia/SM_MoloItalia_Faro` - referencer: nessuno
- `Arte/MoloItalia/SM_MoloItalia_Motovedetta` - referencer: nessuno
- `Arte/MoloItalia/SM_MoloItalia_NaveCrociera` - referencer: nessuno
- `Arte/MoloItalia/SM_MoloItalia_Rimorchiatore_Ostinato` - referencer: nessuno
- `Arte/MoloItalia/SM_MoloItalia_Rimorchiatore_Spingitutto` - referencer: nessuno
- `Arte/MoloItalia/SM_MoloItalia_Rimorchiatore_Tiramolla` - referencer: nessuno
- `Arte/MoloItalia/SM_MoloItalia_RistorantePiccioni` - referencer: nessuno
- `Arte/MoloItalia/SM_Molo_Scogliera_A` - referencer: nessuno
- `Arte/MoloItalia/SM_Molo_Scogliera_B` - referencer: nessuno
- `Arte/MoloItalia/SM_Molo_Scogliera_C` - referencer: nessuno
- `Arte/MoloItalia/SM_Morin_LampionePastorale` - referencer: nessuno
- `Arte/Parcheggio/SM_Morin_Auto_A_Col` - referencer: OFPA Arte_Parcheggio_AutoA_Col
- `Arte/Parcheggio/SM_Morin_Auto_B_Col` - referencer: OFPA Arte_Parcheggio_AutoB_Col
- `Arte/Parcheggio/SM_Morin_Auto_C_Col` - referencer: OFPA Arte_Parcheggio_AutoC_Col
- `Arte/Parcheggio/SM_Parcheggio_Asfalto` - referencer: OFPA Arte_Parcheggio_Asfalto
- `Arte/Parcheggio/SM_Parcheggio_Asfalto_v2` - referencer: OFPA Arte_Parcheggio_Asfalto_v2
- `Arte/Parcheggio/SM_Parcheggio_Asfalto_v3` - referencer: OFPA Arte_Parcheggio_Asfalto_v3
- `Arte/Viale/SM_Morin_Auto_A` - referencer: OFPA Arte_Viale_AutoA
- `Arte/Viale/SM_Morin_Auto_B` - referencer: OFPA Arte_Viale_AutoB
- `Arte/Viale/SM_Morin_Auto_C` - referencer: OFPA Arte_Viale_AutoC
- `Arte/Viale/SM_Viale_Italia_Strada` - referencer: nessuno
- `Blockout/SM_Blockout_Fondale_v2` - referencer: OFPA Blockout_Fondale_v2
- `Blockout/SM_Blockout_Fondale_v3` - referencer: OFPA Blockout_Fondale_v3
- `Blockout/SM_Blockout_Fondale_v4` - referencer: OFPA Blockout_Fondale_v4
- `Blockout/SM_Blockout_Mirabello` - referencer: OFPA Blockout_Mirabello
- `Blockout/SM_Blockout_PalmaSegnaposto` - referencer: OFPA Blockout_Palme_HISM
- `Blockout/SM_Blockout_Passeggiata_Pav_v2` - referencer: OFPA Blockout_Passeggiata_v2
- `Blockout/SM_Blockout_Passeggiata_Pav_v3` - referencer: OFPA Blockout_Passeggiata_v3
- `Blockout/SM_Blockout_Passeggiata_Pav_v4` - referencer: OFPA Blockout_Passeggiata_v4
- `Blockout/SM_Blockout_Ponte` - referencer: OFPA Blockout_Ponte
#### Material (2)
- `Blockout/M_Blockout_Pietra` - referencer: SM_Blockout_Mirabello, SM_Blockout_PalmaSegnaposto
- `Blockout/M_Blockout_Ponte` - referencer: SM_Blockout_Mirabello, SM_Blockout_Ponte
#### MaterialInstanceConstant (2)
- `Arte/Banchina/MI_Banchina_Ciglio` - referencer: SM_Banchina_Mod4m
- `Arte/Viale/MI_Morin_Auto` - referencer: TMPV_SM_Morin_Auto_A_LOD1, TMPV_SM_Morin_Auto_A_LOD2, TMPV_SM_Morin_Auto_B_LOD1, TMPV_SM_Morin_Auto_B_LOD2, TMPV_SM_Morin_Auto_C_LOD1, TMPV_SM_Morin_Auto_C_LOD2, SM_Morin_Auto_A_Col, SM_Morin_Auto_B_Col, SM_Morin_Auto_C_Col, SM_Morin_Auto_A, SM_Morin_Auto_B, SM_Morin_Auto_C
#### Texture2D (53)
- `Arte/Alberi/T_Albero_Latifoglia_Chioma_D` - referencer: nessuno
- `Arte/Alberi/T_Albero_Latifoglia_Chioma_N` - referencer: nessuno
- `Arte/Alberi/T_Albero_Latifoglia_Chioma_ORM` - referencer: nessuno
- `Arte/Alberi/T_Morin_PinoDomestico_Corteccia_D` - referencer: nessuno
- `Arte/Alberi/T_Morin_PinoDomestico_Corteccia_N` - referencer: nessuno
- `Arte/Alberi/T_Morin_PinoDomestico_Corteccia_ORM` - referencer: nessuno
- `Arte/Auto/T_Morin_Auto_v2_D` - referencer: nessuno
- `Arte/Auto/T_Morin_Auto_v2_ORM` - referencer: nessuno
- `Arte/Banchina/T_Banchina_Blocchi_D` - referencer: nessuno
- `Arte/Banchina/T_Banchina_Blocchi_N` - referencer: nessuno
- `Arte/Banchina/T_Banchina_Blocchi_ORM` - referencer: nessuno
- `Arte/Banchina/T_Banchina_Paramento_D` - referencer: nessuno
- `Arte/Banchina/T_Banchina_Paramento_N` - referencer: nessuno
- `Arte/Banchina/T_Banchina_Paramento_ORM` - referencer: nessuno
- `Arte/Blocco2/T_Morin_Corten_D` - referencer: nessuno
- `Arte/Blocco2/T_Morin_Corten_N` - referencer: nessuno
- `Arte/Blocco2/T_Morin_Corten_ORM` - referencer: nessuno
- `Arte/Molo/T_Molo_Asfalto_D` - referencer: nessuno
- `Arte/Molo/T_Molo_Asfalto_N` - referencer: nessuno
- `Arte/Molo/T_Molo_Asfalto_ORM` - referencer: nessuno
- `Arte/MoloItalia/T_MoloItalia_Cemento_D` - referencer: nessuno
- `Arte/MoloItalia/T_MoloItalia_Cemento_N` - referencer: nessuno
- `Arte/MoloItalia/T_MoloItalia_Cemento_ORM` - referencer: nessuno
- `Arte/MoloItalia/T_Molo_Scogliera_D` - referencer: nessuno
- `Arte/MoloItalia/T_Molo_Scogliera_N` - referencer: nessuno
- `Arte/MoloItalia/T_Molo_Scogliera_ORM` - referencer: nessuno
- `Arte/Palme/T_Morin_PalmaA_Tronco_D` - referencer: nessuno
- `Arte/Palme/T_Morin_PalmaA_Tronco_N` - referencer: nessuno
- `Arte/Palme/T_Morin_PalmaA_Tronco_ORM` - referencer: nessuno
- `Arte/Parcheggio/T_Morin_NewJersey_D` - referencer: nessuno
- `Arte/Parcheggio/T_Morin_NewJersey_N` - referencer: nessuno
- `Arte/Parcheggio/T_Morin_NewJersey_ORM` - referencer: nessuno
- `Arte/Parcheggio/T_Parcheggio_Asfalto_D` - referencer: nessuno
- `Arte/Parcheggio/T_Parcheggio_Asfalto_N` - referencer: nessuno
- `Arte/Parcheggio/T_Parcheggio_Asfalto_ORM` - referencer: nessuno
- `Arte/Pavimentazione/T_Pav_Cubetti_D` - referencer: nessuno
- `Arte/Pavimentazione/T_Pav_Cubetti_N` - referencer: nessuno
- `Arte/Pavimentazione/T_Pav_Cubetti_ORM` - referencer: nessuno
- `Arte/Pavimentazione/T_Pav_Fascia_D` - referencer: nessuno
- `Arte/Pavimentazione/T_Pav_Fascia_N` - referencer: nessuno
- `Arte/Pavimentazione/T_Pav_Fascia_ORM` - referencer: nessuno
- `Arte/Ponte/T_Ponte_Acciaio_D` - referencer: nessuno
- `Arte/Ponte/T_Ponte_Acciaio_N` - referencer: nessuno
- `Arte/Ponte/T_Ponte_Acciaio_ORM` - referencer: nessuno
- `Arte/Ponte/T_Ponte_Legno_D` - referencer: nessuno
- `Arte/Ponte/T_Ponte_Legno_N` - referencer: nessuno
- `Arte/Ponte/T_Ponte_Legno_ORM` - referencer: nessuno
- `Arte/Viale/T_Morin_Auto_D` - referencer: MI_Morin_Auto
- `Arte/Viale/T_Morin_Auto_N` - referencer: MI_Morin_Auto
- `Arte/Viale/T_Morin_Auto_ORM` - referencer: MI_Morin_Auto
- `Arte/Viale/T_Morin_Prato_D` - referencer: nessuno
- `Arte/Viale/T_Morin_Prato_N` - referencer: nessuno
- `Arte/Viale/T_Morin_Prato_ORM` - referencer: nessuno
### Tenuti (senza referencer ma non versioni superate)
- `Arte/Chiosco/SM_Morin_Sedia`, `SM_Morin_Tavolino`: pezzi singoli mai posati (si usa `SM_Morin_TavoloSet`, §16); non sono versioni vecchie.
- `Arte/Blocco2/T_Morin_ChioscoOtt_v3_Vetro_D`: texture della generazione attuale, non collegata perché il master vetro ha solo parametri scalari (§37).
- `Audio/A_Viale_Clacson_02`, `_05`: audio, fuori dal perimetro (mesh/materiali/texture).
- `M_Blockout_Verde`, `M_Blockout_Fondale`, `T_Banchina_Ciglio_*` e ogni altro asset con almeno un referencer vivo.

### Esito
- **Cancellati:** 44 attori (OFPA rimossi dal disco al salvataggio, controllato), 57 StaticMesh, 2 Material, 2 MaterialInstanceConstant,
  53 Texture2D, 298 temporanei di `_Temp` (cartella ora vuota, resta per i prossimi import). Totale **412 asset**, 0 saltati: subito prima
  di ogni cancellazione i referencer letti dall'asset registry erano zero. `MI_Morin_Auto` è stata saltata al primo giro (referenziata dai 6
  `TMPV_*`) e cancellata dopo `_Temp`, come previsto. Nessun force delete, nessun replace references, nulla fuori da `LaSpezia/`.
- **Numeri:** attori nel livello 380 → **336**; asset in `LaSpezia/` 859 → **447**; `_Temp` ~12 MB liberati, più le mesh/texture v1.
- **Salvataggio:** `save_dirty_packages` dopo gli attori e dopo gli asset; **0 pacchetti sporchi**.
- **Validazione** di tutti i 447 asset di `LaSpezia/`: **447 validi, 0 errori, 15 avvisi già noti** ("un solo LOD" su colline, marina
  circolo/pontile largo, Mirabello, `SM_Blockout_Fondale_v5`; vertici di `SM_Ponte_Parapetti`).
- **Ricaricamento della mappa** (`load_map`): 336 attori, **MapCheck 0 errori, 0 avvisi**; nel log nessun "Failed to load"/"missing"
  legato al progetto (solo messaggi generici del motore: sottosistemi Verse/Mass, cvar Athena, voice chat, rete EOS).
- **Catture** (1024 × 576, `Lit`, stessa telecamera prima e dopo): `docs/qa/uefn_pulizia2_partenza_prima/_dopo.png`
  (UE 24000, −8450, 300; yaw 180), `uefn_pulizia2_marina_*` (15000, −11000, 1800; pitch −25, yaw 75),
  `uefn_pulizia2_moloitalia_*` (48000, −12000, 2500; pitch −18, yaw 45). **Geometria identica** (barche, pontili, palme, edifici, nave,
  faro). Dopo il ricaricamento il cielo è più blu e senza nuvole e l'esposizione più chiara: è lo stato di luce dell'editor ricaricato
  (nessun asset cancellato era usato da cielo o luci: tutti erano senza referencer), da ricontrollare in sessione.
- **Controllo luce dopo il ricaricamento** (richiesto dall'orchestratore): le opzioni di `Luce_OraDelGiorno` lette con `ListClassicDeviceOptions` sono
  **tutte salvate e attive**: orario fisso 18,5; override sole SÌ, intensità 8, colore (1; 0,86; 0,70), rotazione Z 20; override luce cielo SÌ,
  1,0, (1; 0,92; 0,84); override nebbia SÌ, densità 0,007; override nuvole SÌ, copertura 0,3. Invece i componenti di `DSA_UEFN_Ch5S1_C_0` (la Day
  Sequence generata dall'editor) dopo il reload sono ai valori di default: sole 10 bianco, nebbia 0,025, nuvole volumetriche invisibili.
  Quindi la differenza è solo nell'**anteprima dell'editor**, che dopo il reload non riapplica il modificatore. Non ho cambiato nulla
  (0 pacchetti sporchi). Cattura `docs/qa/uefn_luce_dopo_reload.png`. Il risultato in gioco va confermato in sessione.

## 42. Texture v3 e ristorante C v2 "Al Muscolo Stanco" (2026-11-20, ~19:55-20:10 ora locale)

Istruzioni: `docs/texture_v3.md` e PLAN.md (voce "Import ristorante C v2"). Nessuna sessione di gioco, nessuna cancellazione, nessun commit.

### A. Valori PRIMA della modifica (per tornare indietro)
| MI | Master | Texture (BaseColor/Normal/ORM) | Scalari con override | MacroVar |
|---|---|---|---|---|
| `Ponte/MI_Ponte_Legno` | PBR | `Texture_v2/T_Ponte_Legno_v2_*` | `UV_Tiling` 1 · `Roughness_Mult` 1 · `Macro_Int` 0,2 | default del master (`T_Morin_MacroVar`) |
| `Viale/MI_Viale_Segnaletica` | PBR | `Viale/T_Viale_Segnaletica_*` (v1) | nessuno (`UV_Tiling` 1 e `Macro_Int` 0 dal master) | default |
| `Pavimentazione/MI_Pav_Cubetti` | Pav | `Texture_v2/T_Pav_Cubetti_v2_*` | `Tile_m` 2,8 · `Roughness_Mult` 1 · `Macro_Int` 0,3 · `Tinta` (0,97; 0,94; 0,90) | default |
| `Viale/MI_Morin_Prato` | PBR | `Texture_v2/T_Morin_Prato_v2_*` | `UV_Tiling` 1 · `Roughness_Mult` 1 · `Macro_Int` 0,45 | default (nessun override) |
| `Viale/MI_Morin_Prato_Mondo` | Pav | `Texture_v2/T_Morin_Prato_v2_*` | `Tile_m` 4 · `Roughness_Mult` 1 · `Macro_Int` 0,45 | default (nessun override) |

Per tornare indietro: rimettere texture e scalari della tabella e togliere l'override `MacroVar` dalle due MI del prato.

### B. Texture v3 (`LaSpezia/Arte/Texture_v3`, 13 texture, nomi nuovi, nessuna v1/v2 sovrascritta)
Metodo §38.B: `AssetImportTask` una texture alla volta, una proprietà alla volta con `finish_all_asset_compilation` prima e dopo, poi `GetSize` > 32.
D: sRGB, Default, Compress Without Alpha; N: Normalmap, sRGB off, nessun flip; ORM e `T_Morin_Prato_MacroVar`: Masks, sRGB off (come
`T_Morin_MacroVar`). Tutte gruppo World, LODBias 0. Dimensioni lette: 4096 per `T_Ponte_Legno_v3_*`, `T_Pav_Cubetti_v3_*`, `T_Morin_Prato_v3_*`;
2048 per `T_Viale_Segnaletica_v2_*` e `T_Morin_Prato_MacroVar`. Nessun `contains no miplevels` nel log.

### C. MI dopo
| MI | Texture | Scalari | Altro |
|---|---|---|---|
| `MI_Ponte_Legno` | `T_Ponte_Legno_v3_*` | `UV_Tiling` 1 · `Roughness_Mult` 1 · `Macro_Int` **0,15** | |
| `MI_Viale_Segnaletica` | `T_Viale_Segnaletica_v2_*` | `UV_Tiling` **0,5** · `Roughness_Mult` 1 · `Macro_Int` 0 | |
| `MI_Pav_Cubetti` | `T_Pav_Cubetti_v3_*` | `Tile_m` **5,6** · `Roughness_Mult` 1 · `Macro_Int` **0,35** | `Tinta` invariata (0,97; 0,94; 0,90) |
| `MI_Morin_Prato` | `T_Morin_Prato_v3_*` | `UV_Tiling` **0,5** · `Roughness_Mult` 1 · `Macro_Int` **0,6** | `MacroVar` = `T_Morin_Prato_MacroVar` |
| `MI_Morin_Prato_Mondo` | `T_Morin_Prato_v3_*` | `Tile_m` **8** · `Roughness_Mult` 1 · `Macro_Int` **0,6** | `MacroVar` = `T_Morin_Prato_MacroVar` |

Nota Python: `MaterialEditingLibrary.set_material_instance_*_parameter_value` restituisce falso anche quando applica il valore: verificare rileggendo.

### D. Catture texture (`docs/qa/`, 1024 px, ombre, `r.Streaming.FullyLoadUsedTextures 1`, doppio render con 8 s di attesa)
- `uefn_texture_v3_ponte.png` (−120, 4300, 429; pitch −22, yaw 90; FOV 75; punto 06 del §35.D più inclinato sul calpestio): **doghe trasversali**
  alla direzione di marcia, giunto continuo sull'asse, due file di borchie. Le UV del ponte sono giuste: niente da segnalare a blender-artist.
- `uefn_texture_v3_cubetti.png` (1100, −10300, 400; −25, −90; 80; piazzale dell'incrocio): ventagli ad archi irregolari, nessuna ripetizione
  evidente sul piazzale.
- `uefn_texture_v3_prato.png` (punto 03 del §35.D: 15300, −9650, 180; −3, −90; 90).
- `uefn_texture_v3_strisce.png` (650, −11250, 320; −45, −90; 70; strisce pedonali dell'incrocio): vernice consumata a chiazze, asfalto che traspare.

### E. Ristorante C v2: asset (`LaSpezia/Arte/Molo`, metodo §13/§39)
LOD0 col nome finale (`ImportFile`, materiali e texture off), LOD1/2 come `_Temp/TMPMC_<asset>_LOD1/_LOD2` (12), `remove_lods` +
`set_lod_from_static_mesh(..., True)`. **Rimappatura degli slot dei LOD:** dopo la copia le sezioni dei LOD1/2 puntavano tutte allo slot 0;
riportate per nome di slot del temporaneo con `set_lod_material_slot` (sezione 0 → materiale, sezione 1 → tela, fogliame o fronde).
**Insidia:** riassegnare `static_materials` copiando l'array e rimettendolo con `set_editor_property` non ha avuto effetto (slot rimasti a
`WorldGridMaterial`, prima cattura tutta grigia); funziona `StaticMesh.set_material(indice, MI)`.
Nanite off nelle impostazioni (`IsNaniteMesh` del toolset risponde vero anche sull'edificio C v1, che ha Nanite off: non è affidabile),
Use Simple Collision As Complex, soglie 1,0/0,2/0,08, MinLOD Low/Medium 0 su edificio e dehors, 2 sui prop, 0 sui temporanei.

| Asset | Tri LOD0/1/2 | Bbox LOD0 (uu) | Convessi = UCX | Slot → MI |
|---|---|---|---|---|
| `SM_Molo_Edificio_C_v2` | 1.940 / 773 / 316 | X −1216..−732 · Y −4226..−2474 · Z 0..485 (mondo) | 5 | `MI_Molo_RistoranteC`, `MI_Albero_Latifoglia_Chioma` |
| `SM_Molo_DehorsRighe` | 768 / 340 / 162 | X −766..−427 · Y −3871..−2649 · Z 0..304 (mondo) | 6 | `MI_Molo_RistoranteC`, `MI_Molo_TendaRighe` |
| `SM_Molo_SetLegno` | 416 / 288 / 92 | X ±60 · Y −87..85 · Z 0..86 | 1 | `MI_Molo_RistoranteC` |
| `SM_Molo_OmbrelloneLegno` | 340 / 228 / 92 | X ±139 · Y ±139 · Z 0..292 | 3 | `MI_Molo_RistoranteC`, `MI_Molo_TendaRighe` |
| `SM_Molo_CavallettoMenu` | 68 / 68 / 68 | X ±35 · Y ±21 · Z 0..109 | 1 | `MI_Molo_RistoranteC` |
| `SM_Molo_PalmaVaso` | 406 / 258 / 162 | X −143..117 · Y −128..121 · Z 0..346 | 1 | `MI_Molo_RistoranteC`, `MI_Morin_PalmaA_Fronde` |

Bbox dei LOD1/2 entro 2 uu dal LOD0; triangoli = PLAN. Texture `T_Molo_RistoranteC_D/N/ORM` 2048 e `T_Molo_TendaRighe_D/N/ORM` 1024 (metodo B).
MI nuove su `M_Morin_Master_PBR`: `MI_Molo_RistoranteC`, `MI_Molo_TendaRighe` (BaseColor/Normal/ORM, `Macro_Int` 0).

### F. Posa (Outliner `Arte/Molo/RistoranteC`, CSV `exports/molo/molo_posizioni_v2.csv`, 32 righe, tutte posate)
| Attore | Mesh | Istanze / trasformazione |
|---|---|---|
| `Arte_Molo_Edificio_C_v2`, `Arte_Molo_DehorsRighe` (dup. di `Arte_Molo_Edificio_C`) | omonime | (0,0,0), yaw 0 |
| `Arte_Molo_CavallettoMenu_00` (dup. di `Arte_Arredi_Gazebo`) | CavallettoMenu | (−255, −3890, 1), yaw −35 |
| `Arte_Molo_SetLegno` / `_OmbrelloneLegno` / `_PalmaVaso` (HISM, dup. di `Arte_Arredi_Tombini`) | rispettive | 10 / 4 / 7 |
| `Arte_Molo_FiorieraC_A` / `_B` / `_C` (HISM) | `Chiosco/SM_Morin_Fioriera` / `B` / `C` | 2 / 2 / 1 |
| `Arte_Molo_PalmaAlta` (HISM) | `Palme/SM_Morin_PalmaA` | 3 |

Tutti `FortStaticMesh` Query Only, Static, nessun override di materiale. **Nascosto, non cancellato** (§14): `Arte_Molo_Edificio_C` (v1):
componente Visible falso, No Collision, Hidden In Game, collisione attore off. Attori nel livello 336 → **346**.

### G. Verifiche (line trace in editor, canale Visibility)
- **Collisioni:** verticale su ogni pezzo del CSV: tavoli colpiti a Z 77 (10/10; i due sotto la tenda colpiscono prima la tettoia a Z 276),
  ombrelloni a 293, cavalletto 110, fioriere 101, palme in vaso 93, palme alte 738. Orizzontale a Z 45: tutti colpiti. Tettoia del dehors:
  griglia 8 × 13, 101/104 sul dehors (3 sul tetto dell'edificio). A Z 100 da +X la fronte del dehors è aperta (solo montanti a X −440/−430).
- **Corridoio X −230 → 740 (−2,3 → 7,4 m), Y −1200 → −4200, Z 15/60/100/150/190, passo 10 cm (490 trace lungo Y):** colpi solo a
  X −230/−220 (convesso di `SetLegno_09` fino a X −221, cioè **9 cm dentro il bordo**) e a X −230 Z 100 (cavalletto, sul bordo).
  Da X −210 a 740 **nessun colpo**: corsia libera ~9,5 m (≥ 8 m). Le palme in vaso a X 800 arrivano a X 743.
- **Imbocco del ponte** (X −873..300, Y −1200..300, 380 trace orizzontali): solo parapetti e impalcato del ponte già esistenti; trace verticali
  su griglia 50 cm: `Arte_Molo_Pav_Masselli_03` Z 1, `Blockout_Passeggiata_v5` Z 0, impalcato. Nessun oggetto nuovo.
- Normali: nelle catture nessuna faccia rovesciata visibile.
- Una chiamata MCP con due griglie di trace (circa 1000 multi-trace) ha fatto cadere la connessione (ECONNRESET, nessuna modifica): rifatta in due.

### H. Catture ristorante (`docs/qa/`, 1024 px, ombre, doppio render)
- `uefn_ristorante_c_v2.png`: camera F3 di `arte_ristorante_c_v2.png` (Blender (4,45; 46,4; 2,3), az 213,4° → UE (445, −4640, 230), yaw 123,4, FOV 92,5).
- `uefn_ristorante_c_v2_vicino.png` (extra): (150, −4300, 170), pitch −4, yaw 140, FOV 70.

Giudizio: sagoma, tenda a righe blu, insegna, vetrate, finestra a griglia, fioriere sul tetto, tavoli con sedute colorate, ombrelloni e palme
alte tornano come nel render Blender. Alle 18,5 il ristorante è tutto in ombra (latifoglia ed edifici a ovest): bianchi grigio-azzurri,
meno leggibile della foto F3 (presa di giorno). Le fronde della palma in vaso sono scure e rade. A destra dell'inquadratura resta
visibile un volume grigio liscio dietro l'edificio (fondale/blockout, non toccato).

### I. Salvataggio, validazione, log, memoria
`save_dirty_packages` 20:02 (texture v3 + 5 MI), 20:08 (26 asset + 12 OFPA: 11 attori nuovi e C v1), poi i 12 temporanei con MinLOD 0;
**0 pacchetti sporchi**. Validazione `LaSpezia/`: **486/486 validi, 0 errori, 20 avvisi** (15 noti + "un solo LOD" su 5 temporanei
`TMPMC_*`). Log: nessun `no miplevels`, nessun errore `LogMaterial`/shader; solo `LogEOSSDK` e messaggi generici del motore.
Memoria texture (stima a mano, solo informativa, metodo §38.F): texture v3 ≈ 141 MiB se tutte residenti, ma le MI non referenziano più legno,
cubetti e prato v2 e la segnaletica v1 → saldo ≈ **+45 MiB**; ristorante +1 set 2048 e +1 set 1024 ≈ **+13 MiB**. Rileggere "Budget memoria mappa".

### Temporanei e problemi aperti
- 12 `LaSpezia/_Temp/TMPMC_*_LOD1/_LOD2`, nessun referencer; eliminabili con conferma dell'utente. Le texture v2 sostituite restano nel progetto.
- **(blender-artist, minore)** I tavoli della fila esterna a yaw −92 (`SetLegno_03/05/07/09`, X −311) sporgono di 9 cm nel corridoio
  (collisione fino a X −221): spostarli di 10 cm verso −X nel CSV se si vuole il margine pieno. Il cavalletto tocca il bordo (X −230).
- **(utente)** Giudizio sulle catture texture v3 e ristorante; luce serale che mette il ristorante tutto in ombra.
- **(qa-tester)** In sessione: collisione di tavoli e tettoia, corsia libera verso il ponte, prato da lontano.

## 43. Imbarco v2, ingresso della marina, dettagli della radice (2026-11-20, ~22:00-22:20 ora locale)

Sorgenti: `exports/imbarco/` (`*_v2`), `exports/marina/` (ufficio, portale, passerella v2, bitta ruggine), `exports/dettagli/` (19 asset × 3 LOD),
CSV `imbarco_posizioni_v2.csv` (3), `marina_ingresso_v1.csv` (6), `dettagli_posizioni_v1.csv` (119), `dettagli_cestini_sostituzione_v1.csv` (9).
Texture `blender/textures/{imbarco_v2,marina_ingresso,dettagli}/`. Nessuna sessione di gioco, nessuna cancellazione, nessun commit.

### A. Import (metodo §13/§39/§42)
- LOD0 col nome finale (`StaticMeshToolset.ImportFile`, materiali e texture off, combine on), LOD1/2 come `_Temp/TMPIV2_*`, `TMPMI_*`, `TMPD_*`
  (52 temporanei), `remove_lods` + `set_lod_from_static_mesh(..., True)`, poi **rimappatura delle sezioni dei LOD per nome di slot** del temporaneo
  (§22/§40) con `set_lod_material_slot`: tutte le sezioni sugli slot giusti. Nanite off, Use Simple Collision As Complex, soglie 1,0/0,2/0,08,
  MinLOD Low/Medium 2 (0 sui pontiletti, pezzi di suolo, e sui temporanei). UCX arrivati con l'import (nessun convesso automatico sui LOD0).
  Pescherecci: `remove_collisions` (0 convessi). I temporanei **non** hanno MI assegnate (così non creano referencer, cfr. §41).
- Materiali assegnati con `StaticMesh.set_material(indice, MI)` (§42.E), verificati rileggendo `static_materials`.

| Asset | Cartella | Tri LOD0/1/2 | Bbox locale (uu) | UCX | Slot → MI |
|---|---|---|---|---|---|
| `SM_Morin_Biglietteria_v2` | Arte/Imbarco | 1.268 / 1.116 / 860 | X −419..411 · Y −70..820 · Z −3..812 | 16 | Imbarco_v2, Bigl_Righe, Bigl_Schermo, Bigl_Rete |
| `SM_Morin_PontileImbarco_v2` | Arte/Imbarco | 3.436 / 1.916 / 1.048 | X −434..425 · Y 0..2821 · Z −400..114 | 13 | Imbarco_v2, Pontile_Legno_v2 |
| `SM_Morin_Traghetto_v2` | Arte/Imbarco | 4.452 / 3.324 / 1.286 | X ±1400 · Y ±357 · Z −130..882 | 19 | Imbarco_v2 |
| `SM_Morin_Marina_Ufficio` | Arte/Marina | 3.407 / 2.001 / 591 | X ±574 · Y −355..430 · Z −161..472 | 7 | Marina_Ingresso, Marina_Doghe |
| `SM_Morin_Marina_Portale` | Arte/Marina | 1.542 / 671 / 591 | X −175..155 · Y −20..162 · Z 0..300 | 9 | Marina_Ingresso, Marina_LamieraBlu |
| `SM_Morin_Marina_Passerella_v2` | Arte/Marina | 260 / 180 / 84 | X −35..395 · Y ±140 · Z −58..114 | 3 | Marina_Ingresso, `MI_Morin_Imbarco_Legno` |
| `SM_Banchina_Bitta_Ruggine` | Arte/Marina | 336 / 252 / 88 | X ±20 · Y ±20 · Z 0..71 | 1 | `MI_Banchina_Bitta_Ruggine` |
| `SM_Molo_Ombrellone3x3` / `4x4` | Arte/Dettagli | 362 / 202 / 134 | ±150 / ±200 · Z 0..300 / 0..315 | 2 | `MI_Molo_Dettagli` |
| `SM_Molo_TavoloNero` | Arte/Dettagli | 70 / 62 / 44 | ±35 · Z 0..75 | 3 | idem |
| `SM_Molo_SediaNera` | Arte/Dettagli | 128 / 72 / 56 | X −32..23 · Y ±22 · Z 0..86 | 2 | idem |
| `SM_Molo_FiorieraAntracite` | Arte/Dettagli | 280 / 156 / 72 | X ±62 · Y ±39 · Z 0..145 | 2 | Dettagli, `MI_Molo_Arbusto`, `MI_Molo_Arbusto_Card` |
| `SM_Molo_Lavagna` / `_CavallettoPescheria` | Arte/Dettagli | 104 / 104 / 104 | ±23 × ±28/31 · Z 2..108/110 | 1 | Dettagli |
| `SM_Molo_Insegna_PescatoriPigri` / `_RetiBucate` | Arte/Dettagli | 100/68/52 · 12/12/12 | X ±50 · Y −4..0 · Z ±60 / X ±65 · Y −3..0 · Z ±19 | 1 | Dettagli |
| `SM_Morin_Cestino_v2` | Arte/Dettagli | 534 / 298 / 172 | X ±25 · Y −19..22 · Z 0..95 | 2 | Dettagli |
| `SM_Morin_PaloCartelli` | Arte/Dettagli | 126 / 102 / 66 | X −30..93 · Y −3..5 · Z 0..323 | 2 | Dettagli |
| `SM_Morin_NJPlastica_Blu` / `_Bianca` | Arte/Dettagli | 86 / 86 / 54 | X ±60 · Y ±23 · Z 0..75 | 2 | Dettagli |
| `SM_Molo_Sirena` | Arte/Dettagli | 914 / 612 / 376 | X ±70 · Y −50..51 · Z 0..210 | 3 | Dettagli |
| `SM_Molo_Peschereccio14` / `11` / `SM_Molo_GozzoTuga` | Arte/Dettagli | 1.665/1.115/519 · 1.561/1.035/483 · 1.319/865/425 | 14,0 × 4,85 × 6,92 · 11,0 × 4,25 × 5,57 · 8,5 × 3,03 × 3,60 m | 0 | Dettagli |
| `SM_Molo_Pontiletto_Nord` / `_Sud` | Arte/Dettagli | 308/212/96 · 564/372/152 | mondo: X 864..1123 · Y −3510..10 / X 688..1044 · Y −10..7790 · Z −220..−11 | 1 | Dettagli, `MI_Morin_Imbarco_Legno` |

Triangoli, dimensioni e UCX = scheda di blender-artist (PLAN). Bbox dei LOD1/2 uguali al LOD0 (controllati sui temporanei).

### B. Texture (36, una alla volta: `AssetImportTask` + `finish_all_asset_compilation` dopo ogni proprietà, `GetSize` > 32, LODBias 0)
- `Arte/Imbarco`: `T_Morin_Imbarco_v2_*` 2048, `T_Morin_Pontile_Legno_v2_*` 2048, `T_Morin_Bigl_Righe_*` 1024, `T_Morin_Bigl_Schermo_*` 1024 × 512,
  `T_Morin_Bigl_Rete_*` 512 (D con alfa: Compress Without Alpha **off**).
- `Arte/Marina`: `T_Morin_Marina_Ingresso_*` 2048, `_Doghe_*` 1024, `_LamieraBlu_*` 1024, `T_Banchina_Bitta_Ruggine_*` 512 × 1024.
- `Arte/Dettagli`: `T_Molo_Dettagli_*` 2048, `T_Molo_Arbusto_*` 1024, `T_Molo_Arbusto_Card_*` 512 (D con alfa).
- D sRGB/Default/World (senza alfa salvo rete e card), N Normalmap senza flip, ORM Masks sRGB off. Ogni atlante importato **una sola volta**.

### C. MI (12 nuove; nessun master nuovo)
| MI | Master | Note |
|---|---|---|
| `MI_Morin_Imbarco_v2`, `MI_Morin_Bigl_Righe`, `MI_Morin_Pontile_Legno_v2` | `M_Morin_Master_PBR` | `Macro_Int` 0 |
| `MI_Morin_Bigl_Schermo` | `M_Morin_Master_PBR_Emissive` | `Emissive` = `T_Morin_Bigl_Schermo_D`, `Emissive_Intensita` 2 |
| `MI_Morin_Bigl_Rete`, `MI_Molo_Arbusto_Card` | `M_Morin_Master_PBR_Masked` | **masked, two-sided** (alfa nella D) |
| `MI_Morin_Marina_Ingresso`, `_Doghe`, `_LamieraBlu`, `MI_Banchina_Bitta_Ruggine` | `M_Morin_Master_PBR` | `Macro_Int` 0 |
| `MI_Molo_Dettagli`, `MI_Molo_Arbusto` | `M_Morin_Master_PBR` | `Macro_Int` 0 |

Slot `M_Morin_Imbarco_Legno` (passerella v2, pontiletti) → MI esistente `Arte/Imbarco/MI_Morin_Imbarco_Legno`.

### D. Posa (singoli duplicati da `Arte_Arredi_Gazebo`, HISM da `Arte_Arredi_Tombini` + `clear_instances`, barche da `Arte_Mirabello_YachtA`; `Rotator(roll, pitch, yaw)`)
| Attore (Outliner) | Mesh | Posa |
|---|---|---|
| `Arte_Imbarco_Pontile_Imbarco_v2`, `_Biglietteria_v2` (`Arte/Imbarco/v2`) | v2 | (7170, −8020,63, 0), yaw 0,1241 |
| `Arte_Imbarco_Traghetto_v2` (`Arte/Imbarco/v2`) | Traghetto_v2 | (7665, −6450, −100), yaw −88,1785 |
| `Arte_Marina_Portale`, `Arte_Marina_Ufficio`, `Arte_Marina_Bitta_Ruggine_00` (`Arte/Marina/Ingresso`) | | (15100, −8120, 0) · (15830, −7100, −50) · (14750, −8040, 0) |
| `Arte_Marina_Pontili_Passerelle_v2` (HISM, `Arte/Marina/Pontili`) | Passerella_v2 | 3: Spina, L_Gamba, NE (yaw 90) |
| `Arte_Dettagli_Ombrelloni3x3` / `_Fioriere` / `_Sedie` / `_Tavoli` (HISM, `Arte/Dettagli/Dehors`) | | 7 / 16 / 53 / 18 |
| `Arte_Dettagli_Ombrellone_00`, `_Lavagna_00`, `_Cavalletto_RistoLischeria` (`Dehors`) | | dal CSV |
| `Arte_Dettagli_Insegna_PescatoriPigri`, `_RetiBucate` (`Insegne`) | | dal CSV |
| `Arte_Dettagli_Cestini_v2` (HISM, `Arredi`) | Cestino_v2 | 9 (stesse posizioni dei vecchi) |
| `Arte_Dettagli_PaloCartelli_00`, `Arte_Dettagli_NJPlastica_Blu` / `_Bianca` (HISM 2 + 2) (`Cartelli`) | | dal CSV |
| `Arte_Dettagli_Sirena_GolfoPoeti` (`Sirena`) | | (1380, −9190, 15), yaw −170 |
| `Arte_Dettagli_Peschereccio_A_MugugnoII`, `_B_AcciugaFelice`, `Arte_Dettagli_Gozzo_C_NonCeNe` (HISM 1 istanza, Custom / No Collision, `Pescherecci`) | | dal CSV, Z −100 |
| `Arte_Dettagli_Pontiletto_Nord`, `_Sud` (`Pontiletto`) | | (0,0,0) |

- **Nascosti, non cancellati** (metodo §14: Hidden In Game, componenti Visible falso, No Collision, collisione attore off): `Arte_Imbarco_Battello`,
  `Arte_Imbarco_Pontile`, `Arte_Imbarco_Biglietteria`, `Arte_Marina_Circolo`, `Arte_Marina_Pontili_Passerelle` (3 passerelle v1),
  `Arte_Imbarco_Cestini` (9 cestini v1). Per riattivarli: inverso, profilo `FortStaticMesh` Query Only.
- **Bitta `Bitta_04`** di `Arte_Banchina_Bitte_v2`: (7400, −8058,13) → **(7700, −8057,48, −1,2)** (Y sulla stessa retta delle altre).
  Dalla mappa dei trace la casetta est arriva a X ≈ 7575: ora la bitta è ~1,2 m oltre.
- Attori nel livello 349 → **375** (+26).

### E. Verifiche (line trace e capsula r 34 / hh 88 in editor, canale Visibility)
- **Imbarco.** Camminata a X 7150 (asse del cancello) da Y −8400 a −5260: banchina Z 0 → piastra +2 → pontile +1 → rampa −15/−31 → impalcato −34,
  **0 blocchi e 0 gradini > 40 cm** fino alla ringhiera di testa. A X 7100 e 7200 la capsula tocca casette e montanti: luce utile ~1,1 m su X 7150.
- **Traghetto.** Varco di poppa sul lato pontile a **Y −5395..−5295 (~1,0 m)**, libero a Z 60; ciglio del pontile X 7254, coperta del traghetto da
  X 7304: **fessura 50 cm** sull'acqua e **gradino +39 cm** (−34 → +5). Si sale (come la v1: 54 cm), da provare in sessione. Coperta continua
  nella mappa dei trace (Z ~+6, campanatura).
- **Marina.** Passerelle v2 L_Gamba e NE: dal camminamento al pontile (Z 0 → −45) **0 problemi**; Spina percorribile dal ciglio dietro il portale.
  **Portale: NON si passa con la capsula.** Trace a Z 93 e Z 10 lungo Y liberi solo da X 15050 a 15090 (~0,5 m); l'anta sinistra aperta ha
  collisione in diagonale da (15010, −8120) a (15045, −8040) e la metà destra (X 15100-15250) ha collisione a Y −8124 a tutte le quote, anche
  se nel render l'anta destra è aperta. Capsula bloccata su tutte le X da 14960 a 15250. Da correggere in Blender (vedi H).
- **Corsia X 4,2-9,55 m, Y 62-108 m** (275 trace a Z 15/60/100/150/190): la attraversano **`Arte_Dettagli_Cavalletto_RistoLischeria`**
  (X 480-530, Y ≈ −10040) e **`Arte_Dettagli_Lavagna_00`** (X 540-600, Y ≈ −9270), posati come da CSV (X 5,1 e 5,7 m): in quei punti restano liberi
  X 6,1-9,55 m. A Y −6650 `Arte_Molo_PalmaVaso` (ristorante C, §42) a X 750-850. Nessun altro oggetto nuovo.
- **Corridoio verso il ponte** (595 trace, X −2,3..9,6 m, Y −6200 → +300): solo oggetti già noti (cavalletto del ristorante C sul bordo X −230,
  ponte, palma in vaso X 750-850 a Y −5818). Nessun oggetto nuovo.
- **Pontiletti.** Sud a X 688-1044 lungo il molo d'accesso (Y 0 → 77,9 m), Nord a X 864-1123: calpestio Z −35, gradino 35 cm dal molo (Z 0 / +1),
  fessura col ciglio ≤ 10 cm. Nessuna geometria del ponte sopra o dentro il pontiletto Sud (trace verticali su tutta l'impronta: solo pontiletto,
  `Blockout_Passeggiata_v5` e acqua; parapetti del ponte a X ≤ 320, 3,7 m più in là): **Sud lasciato visibile**.
- **Barche senza collisione:** 198 trace verticali (Visibility e Camera) sui 3 pescherecci: **0 colpi**. Distanza dal pontiletto Nord 14-17 cm.
- **Insegne:** collisione della facciata di `SM_Molo_Edificio_A1A2` 4-7 cm dietro `PescatoriPigri` e 1,4 cm dietro `RetiBucate`; faccia vista 3-4 cm
  davanti: nessuna superficie complanare; nella cattura dehors nessuno sfarfallio. Da riguardare in gioco (la collisione non è la mesh visibile).
- Parabordo v1 #3 di `Arte_Imbarco_Parabordi` (X 6800, Z −52) cade dentro l'impronta X del pontile v2 (X 6736-7595) senza toccarne la collisione:
  controllare a vista (non toccato).

### F. Catture (`docs/qa/`, 1024 px, ombre, `r.Streaming.FullyLoadUsedTextures 1`, doppio render con 8 s di attesa)
- `uefn_biglietteria_v2.png`: punto T2 (7170, −8400, 250), yaw 90, FOV 90. Casette a righe, portale con schermo emissivo, cancello con l'onda,
  rete, traghetto e pennone: come il confronto Blender.
- `uefn_marina_ingresso.png`: punto M2 (15100, −8400, 200), yaw 90, FOV 85. Portale ASSONNAUTICA con le ante aperte, passerella, ufficio a doghe.
- `uefn_dehors.png` (950, −10500, 250; pitch −4,7; yaw 143,9; FOV 90), `uefn_sirena.png` (1460, −9640, 175; −7,5; 100,1; 58),
  `uefn_cartelli.png` (1590, −8360, 170; 4,1; 37,1; 42), `uefn_pescherecci.png` (400, −5050, 260; −4,6; 69,8; 62): camere `CAMERE` di
  `morin_dettagli_radice.py` convertite (UE = 100·(x, −y, z)).

### G. Salvataggio, validazione, log, memoria
- `save_dirty_packages` 22:07 (mesh e temporanei), 22:09:55 (texture e MI; date su disco 22:09:52-54), 22:11:21 (33 OFPA: 26 attori nuovi,
  6 nascosti, bitte; date su disco 22:11:20-21), 22:17 (nulla di sporco). **0 pacchetti sporchi.**
- Validazione `LaSpezia/`: **612/612 validi, 0 errori, 40 avvisi** = 20 di prima + 20 "un solo LOD" sui temporanei nuovi.
- Log: nessun `no miplevels`, nessun errore `LogMaterial`/shader; un *ensure* del motore (`IsInGameThread`, `AppTime.cpp`) alle 22:09:57 subito
  dopo un salvataggio, gestito, non legato al contenuto.
- **Memoria (Spatial Profiler, sorgente "Pubblica", "Budget memoria mappa"):** **13.660.160 byte = 4,34 %** di 314.572.800 (log `peak=13660591`,
  cook delle 20:55 ora locale con la sessione dell'utente: include il ristorante C v2, **non** questo import). Per tipo: mesh 9.064.448, texture 1.343.488,
  Blueprint 1.133.568, livello 964.608, materiali 785.408, altro 317.440, audio 52.224. Nessun cook dopo l'import (nessuna sessione avviata):
  rileggere dopo la prossima sessione.

### H. Temporanei e problemi aperti
- 52 temporanei `LaSpezia/_Temp/TMPIV2_*`, `TMPMI_*`, `TMPD_*` (nessun referencer): eliminabili con conferma dell'utente.
- **(blender-artist) Portale della marina non attraversabile**: varco libero ~0,5 m (serve ≥ 0,9 m per la capsula): rivedere gli UCX delle ante
  (anta sinistra in diagonale; collisione della metà destra in posizione chiusa) o aprire le ante a 90°. Le altre due passerelle portano comunque ai pontili.
- **(blender-artist / utente)** Lavagna e cavalletto della pescheria dentro la corsia (X 5,1 e 5,7 m): spostarli a X ≤ 4,2 m nel CSV o confermarli.
- **(qa-tester)** In sessione: salita sul traghetto (fessura 50 cm + gradino 39 cm), cancello della biglietteria, pontiletti (gradino 35 cm),
  insegne a distanza (z-fighting), barche senza collisione.

## 44. Portale della marina v2, fioriera v2, lavagna e cavalletto fuori corsia (2026-11-20, ~22:40-22:52 ora locale)

Sorgenti: `exports/marina/SM_Morin_Marina_Portale_v2{,_LOD1,_LOD2}.fbx`, `exports/dettagli/SM_Molo_FiorieraAntracite_v2{,_LOD1,_LOD2}.fbx`,
`exports/dettagli/dettagli_posizioni_v2.csv`. Nessuna sessione di gioco, nessuna cancellazione, nessun commit. Le v1 restano nel content browser.

### A. Import (metodo §13/§43)
- LOD0 col nome finale (`StaticMeshToolset.ImportFile` chiamato **direttamente dal server MCP**, materiali/texture off, combine on); LOD1/2 come
  `_Temp/TMPV2_SM_Morin_Marina_Portale_v2_LOD1/2` e `_Temp/TMPV2_SM_Molo_FiorieraAntracite_v2_LOD1/2`.
  **Insidia:** `ImportFile` lanciato da `execute_python` via `toolset_registry` ha fatto cadere la connessione (ECONNRESET) senza importare nulla;
  chiamato come tool MCP diretto funziona.
- `remove_lods` + `set_lod_from_static_mesh(dest, i, tmp, 0, True)`; dopo, le sezioni dei LOD1/2 puntavano tutte allo slot 0: **rimappate per nome di
  slot** con `set_lod_material_slot` (sezioni con `StaticMesh.get_num_sections(lod)`). Nanite off, Use Simple Collision As Complex,
  soglie 1,0/0,2/0,08, MinLOD Low/Medium 2 (temporanei: 1 LOD, MinLOD 0, nessuna MI). Materiali con `StaticMesh.set_material(indice, MI)`.

| Asset | Tri LOD0/1/2 | Bbox locale (uu) | Convessi | Slot → MI |
|---|---|---|---|---|
| `SM_Morin_Marina_Portale_v2` (Arte/Marina) | 1.542 / 671 / 230 | X −175..155 · Y −20..162 · Z 0..300 (= v1) | 9 | `MI_Morin_Marina_Ingresso`, `MI_Morin_Marina_LamieraBlu` |
| `SM_Molo_FiorieraAntracite_v2` (Arte/Dettagli) | 936 / 430 / 174 | X ±62 · Y ±38,5 · Z 0..142 (LOD2 0..141) | 2 | `MI_Molo_Dettagli`, `MI_Molo_Arbusto`, `MI_Molo_Arbusto_Card` (masked, two-sided: verificato sul master) |

### B. Posa (nessun override di materiale)
- `Arte_Marina_Portale`: mesh → v2, posa invariata (15100, −8120, 0), yaw 0.
- `Arte_Dettagli_Fioriere` (HISM): mesh → v2; 16 istanze confrontate con le 16 righe del CSV v2: scarto 0 cm / 0°.
- `Arte_Dettagli_Lavagna_00` (570, −9280, yaw −55) → **(375, −9070, 1), yaw 0**: bounds X 352..398 · Y −9098..−9042.
- `Arte_Dettagli_Cavalletto_RistoLischeria` (510, −10040, yaw −45) → **(330, −9860, 1), yaw 0**: bounds X 307..353 · Y −9891..−9829.
  Box trace sulle impronte (da 4 cm sopra il suolo): nessuna sovrapposizione con fioriere o altro.

### C. Verifiche (canale Visibility, in editor)
- **Portale:** capsula r 34 / hh 88 lungo Y −8300 → −7950, X 14950-15250 ogni 1 cm, a Z 93/95/120: centri liberi **X 15049-15151**, contigui
  → **luce 1,70 m** (come il test di Blender). Fuori da quella fascia la capsula tocca le ante aperte (Y ≈ −8142..−8169).
- Percorso a X 15060/15100/15140 da Y −8400 a −7480: camminamento Z 0 → banchina −0,5 → passerella Spina +2 → pontile −45, **gradino max 2,5 cm**,
  capsula a Z 95 continua da −8300 a −7700 libera; architrave del portale sopra Z 300 (nessun ostacolo per la testa).
- **Corsia X 4,2-9,55 m, Y 62-108 m:** 2.310 line trace (Y ogni 20 cm, Z 15/60/100/150/190, nei due versi X 420↔955): colpiti solo
  `Arte_Molo_PalmaVaso` (X 746-854, Y −6740..−6660, nota §42) e `Arte_Pav_AngoloMolo` esattamente a X 955 a Z 15 (cordolo al bordo della corsia).
  Capsule lungo Y a X 455/500/600/700/800/900/920 (Z 95): libere tranne X 800 (palma in vaso). Suolo Z 1 (strada v2, masselli). **Nient'altro.**

### D. Catture (`docs/qa/`, 1024 px, ombre, `r.Streaming.FullyLoadUsedTextures 1`, doppio render con 8 s di attesa)
- `uefn_marina_portale_v2.png`: M2 (15100, −8400, 200), yaw 90, FOV 85: entrambe le ante aperte, passerella e pontile visibili nel varco.
- `uefn_dehors_v2.png`: stessa camera di `uefn_dehors.png` (950, −10500, 250; pitch −4,7; yaw 143,9; FOV 90): fioriere a siepe, lavagna in fila con le fioriere.

### E. Salvataggio, validazione, log
- `save_dirty_packages` 22:51:10: 6 mesh (2 finali + 4 temporanei) e 4 OFPA (portale, fioriere, lavagna, cavalletto); date su disco 22:51:10.
  **0 pacchetti sporchi.**
- Validazione `LaSpezia/`: **618/618 validi, 0 errori, 43 avvisi** = 40 di prima + 3 "un solo LOD" sui temporanei (il LOD2 della fioriera, 174 tri,
  non è segnalato).
- Log 22:40-22:52: nessun errore, nessun `no miplevels`, nessun `LogMaterial`, nessun ensure; solo avvisi `LogEOSSDK`/`LogHttp` di rete.
- Attori nel livello: 375 (invariati). Memoria: nessun cook (nessuna sessione): rileggere dopo la prossima sessione.

### F. Temporanei e problemi aperti
- 4 temporanei nuovi `LaSpezia/_Temp/TMPV2_*` (nessun referencer), eliminabili con conferma dell'utente (si aggiungono ai 52 del §43).
- **(qa-tester)** In sessione: passaggio dal portale (1,70 m), dehors con lavagna e cavalletto spostati, aspetto delle card della fioriera a distanza (LOD1/2).

## 45. Layout v5 della passeggiata: palme a passo 8 m da X 20,4, 136 palme (2026-11-20, ~23:15-23:30 ora locale)

Sorgenti: `exports/pavimentazione/SM_Pav_FasciaPalme_8m.fbx`, `SM_Pav_FasciaPalme_Testa.fbx`, `exports/blocco2/SM_Pav_FasciaPalme_Fine_v2.fbx`;
CSV `pav_posizioni_v5.csv`, `palme_posizioni_v5.csv`, `blocco2_palme_v5.csv`, `blocco2_pav_v5.csv`, `blocco2_arredi_v5.csv`,
`dettagli/dettagli_posizioni_v3.csv`, `imbarco/imbarco_posizioni_v3.csv`. Nessuna cancellazione, nessuna sessione, nessun commit.
Trasformazioni di tutte le istanze PRIMA della modifica salvate (per tornare indietro) nello scratchpad della sessione (`hism_prima_v5.json`);
in alternativa i CSV v3/v1 restano validi.

### A. Import (`StaticMeshToolset.ImportFile`, materiali/texture off, combine on; nomi nuovi, nessun temporaneo)
| Asset | Cartella | Tri | Bbox locale (uu) | UCX | Slot → MI |
|---|---|---|---|---|---|
| `SM_Pav_FasciaPalme_8m` | Arte/Pavimentazione | 36 | X 0..800 · Y −10200..−8915 · Z −15..15 | 1 | Cubetti → `MI_Pav_Cubetti`, Fascia → `MI_Pav_Fascia` |
| `SM_Pav_FasciaPalme_Testa` | Arte/Pavimentazione | 16 | X 0..665 · Y −10200..−8915 · Z −15..15 | 1 | Cubetti → `MI_Pav_Cubetti` |
| `SM_Pav_FasciaPalme_Fine_v2` | Arte/Blocco2 | 46 | X 0..635 · Y −10200..−8915 · Z −15..15 | 1 | Cubetti, Fascia (come sopra) |
`RemoveLods` (solo LOD0, come la fascia 9 m), Nanite off, Use Simple Collision As Complex, MinLOD Low/Medium 0. UCX = box uguale alla bbox.

### B. HISM e attori (UE = CSV; confronto istanza per istanza X/Y ±1 uu, Z ±0,5, yaw ±0,05°, scala ±0,002: 0 mancanti, 0 in più)
| Attore | Prima | Dopo | Note |
|---|---|---|---|
| `Arte_Palme_PalmaA` | 54 | **60** | yaw/scala `random.Random(20261119)` in ordine di CSV (§12) |
| `Arte_B2_Palme_Morin_PalmaA` | 68 | **76** | yaw/scala dal CSV |
| `Arte_Pav_Aiuole` / `Arte_B2_Pav_Aiuola` | 54 / 68 | **60 / 76** | |
| `Arte_Pav_Panchine` / `Arte_B2_Arredi_Morin_Panchina` | 13 / 17 | **14 / 19** | |
| `Arte_Arredi_Lampioni` / `Arte_B2_Arredi_Morin_Lampione` | 7 / 8 | **7 / 10** | |
| `Arte_Arredi_Tombini` / `Arte_B2_Arredi_Morin_Tombino` | 8 / 10 | 8 / 10 | posizioni nuove |
| `Arte_Dettagli_Cestini_v2` / `Arte_B2_Arredi_Morin_Cestino` | 9 / 11 | 9 / 11 | posizioni nuove |
| `Arte_Imbarco_Rastrelliere` | 3 | 3 | X 56,4 / 88,4 / 104,4 |
| `Arte_Pav_FasciaPalme_8m` (nuovo HISM, dup. di `Arte_Pav_FasciaPalme`, Static) | — | **30** | `Arte/Pavimentazione` |
| `Arte_B2_Pav_FasciaPalme_8m` (nuovo HISM, dup. di `Arte_B2_Pav_FasciaPalme_9m`) | — | **37** | `Arte/Blocco2/pav` |
| `Arte_Pav_FasciaPalme_Testa` (FortStaticMeshActor, dup. di `Arte_B2_Fascia_33`) | — | (975, 0, 0) | |
| `Arte_B2_Fascia_Fine_v2` (idem) | — | (55240, 0, 0) | |
| `Arte_Arredi_Gazebo` | (2550, −9300, 15) | **(4040, −9320, 15)** | |
| `Arte_Molo_Lampione2Globi_00` | (1300, −10600, 15) | **(1530, −10190, 15)** | |
| `Arte_B2_Pav_Scritta_Morin` | (0, 0, 0) | **(420, 0, −15)** | Z −15 aggiunto il 2026-11-21: sul piazzale (quota 0) le lettere galleggiavano di 15 cm |
| Camminamento B1/B2 (58/77), cordolo B1/B2 (27/34) | | invariati | già identici al CSV v5 |

**Nascosti, non cancellati** (metodo §14, spostati nelle cartelle `Arte/Pavimentazione/Sostituiti` e `Arte/Blocco2/pav/Sostituiti`):
`Arte_Pav_FasciaPalme` (27 × `SM_Pav_FasciaPalme_9m`), `Arte_B2_Pav_FasciaPalme_9m` (33), `Arte_B2_Fascia_33` (`SM_Pav_FasciaPalme_Fine` v1).
Istanze intatte: per riattivarli basta l'inverso del §14 (e nascondere i nuovi). Attori nel livello 375 → **379**.

### C. Verifiche (in editor, canale Visibility)
- **Conteggio:** palme 60 + 76 = **136**, aiuole 60 + 76 = **136**.
- **Impronte** (bounds XY delle mesh ruotati per istanza; palma = tronco r 30 cm × scala; esclusa la coppia palma-propria aiuola): 371 impronte fra palme,
  aiuole, panchine, lampioni (anche 2 globi), cestini, tombini, gazebo, Sirena, palo cartelli, new jersey, rastrelliere → **1 contatto**:
  `NJPlastica_02`/`_03` (bbox AABB 6 cm, già segnalato da blender-artist, non toccato). Sotto 15 cm solo `NJPlastica_00`/`_01` (10 cm, preesistenti).
- **Corsia Y 80-89** (25.323 trace verticali, X 9,75 → 560 m, passo 0,5 × 0,4 m): **nessun oggetto del v5**. Ostacoli preesistenti, non toccati:
  `PaloCartelli_00` (X 19,25; Y 81,3), ancora monumento (X 224-227), `Arte_B2_Ancora_02` (X 279-281), cannone e scritta "La Spezia" (X 249-260, Y 81-83),
  biglietteria v2 e portale marina sul ciglio, new jersey del parcheggio (X 60-67, Y 80,5), scalette sul ciglio. I 181 trace senza impatto a Y 80,1
  (X 19-121 m) sono oltre il ciglio della banchina (filo dei moduli a Y 80,1-80,3 per lo yaw 0,1241°), non buchi.
- **Suolo della fascia** (trace ogni 20 cm in X da 9,6 a 559 m su 9 linee Y 89,3-101,9, ignorando palme, aiuole e arredi): 0 buchi, superficie a Z +15 su
  testa, moduli 8 m e Fine_v2, giunti 16,4 / 24,4 + 8k / 552,4 compresi. Altri primi impatti: `Arte_Pav_AngoloMolo` a X 9,6 (Z +15), panchine lunghe
  dei Giardini sul bordo Y 101,9 (preesistenti), ombrelloni del chiosco, scritta Morin (+15,3), piazzale di fine.

### D. Catture (`docs/qa/`, 1024 px, ombre, `r.Streaming.FullyLoadUsedTextures 1`, doppio render con 8 s di attesa)
- `uefn_layout_v5_inizio.png`: punto S1 (UE 1440, −10260, 265; pitch −6; yaw 71; FOV 95), confronto con `ref/foto/vista/vista__statua.png`:
  palo del lampione a 2 globi in primo piano, angolo in cubetti senza palme, Sirena, cestino, prima coppia di palme.
- `uefn_layout_v5_alto.png`: (3300, −6900, 2300; pitch −58; yaw −90; FOV 90), dal mare: testa, Sirena, prime 6 coppie, gazebo fra 3ª e 4ª palma.

### E. Salvataggio, validazione, log
- `save_dirty_packages` 23:23:02 (3 mesh + OFPA degli attori toccati/nuovi). **0 pacchetti sporchi.**
- Validazione `LaSpezia/`: **621/621 validi, 0 errori, 43 avvisi** (gli stessi del §44); le 3 mesh nuove senza avvisi.
- Log: nessun errore; solo avvisi `LogEOSSDK`/`LogHttp` di rete e deprecazioni Python.

### F. Problemi aperti
- **(utente)** `PaloCartelli_00` dentro la corsia (7,47 m liberi a X 19,3) e `NJPlastica_02`/`_03` sovrapposti: fuori dal v5, lasciati come sono.
- **(utente)** `Arte_Pav_FasciaPalme`, `Arte_B2_Pav_FasciaPalme_9m`, `Arte_B2_Fascia_33` nascosti: le mesh `SM_Pav_FasciaPalme_9m` e `_Fine` v1 restano in
  cottura finché l'utente non conferma la cancellazione.
- **(qa-tester)** Prova in sessione dell'inizio passeggiata (angolo senza palme, Sirena, lampione a 2 globi, gazebo a X 40,4) e memoria dopo il cook.

## 46. NPC: prova di fattibilità (2026-11-21, ~00:00-00:30 ora locale)

Richiesta dell'utente: persone sulla scena, ma "ferme immobili non ne vale la pena": serve almeno un minimo di movimento.
Prova approvata con **un solo personaggio**. Niente sessioni di gioco, niente Blender, nessuna cancellazione, nessun commit.

### A. Attori piazzati (Outliner `NPC`, entrambi **nascosti/spenti in gioco** finché l'utente non decide)
| Etichetta | Dispositivo | Posizione UE | Yaw | Stato in gioco |
|---|---|---|---|---|
| `NPC_Prova_00` | `PID_Device_Character` (`Device_Character_V2_C_UAID_F068E322B343D61603_1438725036`) | (300, −9700, 1), masselli del dehors (trace: `Arte_Molo_Pav_Masselli_01`, Z 1), 1,6 m dal cavalletto | 90 (guarda il mare, verificato in cattura) | `VisibleDuringGame` NO, `EnableCharacterCollision` NO |
| `NPC_Prova_Generatore_00` | `PID_Device_AISpawner_Character` (`Device_CharacterSpawner_C_UAID_F068E322B343D61603_1686651037`) | (700, −9700, 1) | 90 | `EnabledAtGameStart` NO, `SpawnOnEnabled` NO, `SpawnOnTimer` NO, `AllowInfiniteSpawn` NO (1 in totale) |

- **Anomalia di `PlaceDevice`:** chiesto yaw 90, il Personaggio è arrivato a yaw **155** e il Generatore a **−180**. Corretti a 90 a mano
  (`set_actor_rotation` in transazione). Dopo ogni `PlaceDevice` va riletta la rotazione.
- Il personaggio guarda lungo l'asse avanti (+X) dell'attore: yaw attore 90 = sguardo verso +Y UE (il mare).
- Per riattivarlo: `VisibleDuringGame` SÌ e, se serve, `EnableCharacterCollision` SÌ con `SetClassicDeviceOption`.
- Ogni device crea un attore figlio `Character_Mannequin_C` (anteprima, ChildActor), che non conta fra gli attori di livello. Attori nel livello 379 → **381**.

### B. Opzioni del Personaggio (`ListClassicDeviceOptions`, 21 opzioni)
| Opzione | Valori | Note |
|---|---|---|
| `Character` (Personaggio) | **1316** costumi (1311 letti con filtri a 2 lettere; elenco nello scratchpad di sessione, non nel repo) | "Modificare quest'opzione avrà effetto sul consumo di memoria". Impostato **MATCH POINT** (`CID_468_Athena_Commando_F_TennisWhite`) |
| `UseAnimatedIdle` | SÌ/NO | **SÌ**. Con NO usa la posa statica |
| `Idle (Pose)` (statica, 25) | Gran fanfara 1/2, Afflitto, Balzo, Pollice in su, A testa alta, Dita a pistola, Corsa, Corsa con determinazione, Calcia la palla, Attenti!, Flessione, Mani a cuore, In ginocchio, Guarda lontano (Survey), Mani sui fianchi 1/2, Decolla, Pronto a lottare, Passo spavaldo, Fluttuante (+ guardando indietro), Saluta, Mani a stop, Segno della pace | pose ferme: escluse per richiesta dell'utente |
| `Idle (Animated)` (18, **in loop**) | Grido (Cry), Evviva, Applauso, **Richiamo** (Hailing), **In attesa** (Waiting), **Standing_A**, **Standing_B**, **StandingLeaning_A/B** (appoggiato), **Seated_A/B** (seduto), **SeatedSleeping**, **SeatedCounter_A**, **SeatedCounterDrinking_A/B/C** (seduto al banco che beve), **Idle_SeatedFloor_A** (seduto per terra), **Idle_StandingCounter_A** (in piedi al banco) | impostato **Standing_A**. Una sola animazione per device: **nessuna rotazione o sequenza** fra più idle |
| `RandomIdleStart` / `InitialIdleAnimationPosition` (0-100) | | **SÌ**: più personaggi con lo stesso idle non vanno a tempo |
| `Synchronise Animation` | SÌ/NO | NO |
| `Emote` (12, **non in loop**, parte con `PlayEmote`) | Siedi sulla sedia, Chitarra invisibile, Schianto terrestre, Cenno, Trombetta, Evviva, Applauso, **Cenno della testa**, **L'onda telefonica**, **Punto** (indica), **Scuoti la testa**, **Saluta** | da evento (binding o Verse), poi torna all'idle |
| `CustomIdle` / `CustomEmote` | solo "Senza override" | nessuna emote del Locker selezionabile qui |
| `InteractType` / `InteractText` / `InteractTime` | Non interagire / Invia solo evento | evento `OnInteractedWith` |
| `VisibleDuringGame` | SÌ/NO | "influisce sulle proprietà di collisione" |
| `EnableCharacterCollision`, `GenerateOverlapEvents` | SÌ/NO | |
| `CharacterSlot` (0-19) | | lega il personaggio al Telecomando (D) |
| `AutoRegisterWithBudgetAllocator`, `OnlyTickAnimationPoseWhenRendered` | SÌ/NO | budget di animazione: lasciati ai default (SÌ / NO) |
| `UseLiveLink`, `Live Link Subject` | | solo editor, non utile |

Binding del Personaggio: evento `OnInteractedWith`; funzioni `TurnOnVisibility`, `TurnOffVisibility`, `Enable`, `Disable`, `PlayEmote`.
Verse (`character_device`): solo `Enable/Disable/Show/Hide/PlayEmote` e `InteractedWithEvent`: **da Verse non si cambia idle o costume**
e il personaggio non si sposta (è fermo sul posto).

**Costumi "civili" credibili** fra i 1316 (4 verificati in cattura, gli altri dal nome): MATCH POINT (tennista in bianco, scelto), OPAL
(`Character_CasualCherie`, giovane in giacca verde, molto "Fortnite"), SPECIALISTA DELL'ABBRONZATURA (bagnino in costume, `CID_176`), MAESTRO DI SUSHI
(cuoco, stilizzato), BIRDIE e varianti golf, SOCCORSO IN CORSA (bagnina), RECLUTA (16 varianti `rebirthdefault`; la A maschile è in tenuta militare
con zaino, scartata), REYETTA (`cid_578 fisherman`). Nessun costume è "realistico": sono tutti personaggi stilizzati di Fortnite.

### C. Movimento in editor
- **In editor l'idle NON si anima.** 3 catture a ~1,3 s e 3 a ~2,7 s (`npc_prova_00..02`, `npc_prova_fronte_00..02`): fotogrammi identici;
  posizione dell'osso `hand_r` identica in tutte. In editor si vede solo la posa di partenza: **il movimento si vede solo in gioco**
  (da verificare in sessione).
- Il costume si carica in modo asincrono: la prima cattura dopo il cambio (`npc_prova_00`) è vuota.
- Le catture fuori schermo rispettano `VisibleDuringGame`: con NO il personaggio sparisce anche dalle catture (`npc_prova_finale_vicino`).

### D. Telecomando dispositivi Personaggio (`PID_CP_Character_Device_Controller` e `_V2`, non piazzato)
"Controlla gruppi di dispositivi Personaggio in base allo slot": opzioni Outfit, Pose, Backbling, EmoteIndex, AnimatedIdleIndex, CustomizationSlot
(lette dall'asset `Character_Device_Controller_UserOptions`). Applica **lo stesso costume/idle/emote a tutti** i Personaggi con lo stesso
`CharacterSlot` quando riceve un evento. Serve a cambiare in blocco (a un evento o a un timer); con più telecomandi e un timer si può simulare
un cambio d'idle, ma **non è un sequencer di animazioni**.

### E. Generatore di PNG (`PID_Device_AISpawner_Character`, piazzato per leggerne le opzioni)
Opzioni classiche (13): `SpawnCount` 1-200, `SpawnThroughWalls`, `AllowInfiniteSpawn`, `TotalSpawnLimit` 1-100, `AllowExceedRecommendedSpawnLimit`,
`SpawnOnTimer` / `SpawnTimer` 0-300 s, `ShowSpawnRadius` / `SpawnRadius` 1-50, `UseDeviceSpawnLocation`, `EnabledAtGameStart`, `DespawnAIsWhenDisabled`,
`SpawnOnEnabled`. Binding: eventi `OnSpawnedWithRequestID`, `On Spawned`, `On Eliminated`; funzioni `Enable`, `Disable`, `Spawn`, `Despawn`, `Reset Total Spawn Count`.
- **Aspetto e comportamento NON sono opzioni classiche**: stanno nei componenti `NPCCharacterDefinitionComponent.NPCCharacterDefinition` (vuoto)
  e `NPCBehaviorScriptComponent.NPCBehaviorScript` (vuoto). Serve un asset **NPC Character Definition** (tipo Personalizzato / Guardia / Fauna;
  modificatori in `/CRD_AISpawner/SpawnDefinitions/Modifiers/`: Cosmetic, Emotes, Movement, Navigation, PatrolPath, VerseBehavior…), da creare nel Content Browser.
- Device collegati nel catalogo: `PID_CP_Devices_AIPatrolPath` (Percorso di pattuglia IA: nodi, `NodeReachedEvent`, `Assign(agent)`),
  `PID_Device_GuardSpawner_V2`, `PID_Device_WildlifeSpawner(V2)`, `PID_CP_Devices_CrowdVolume` (folla da stadio), `PID_Device_Conversation`.
- Verse (`Fortnite.digest.verse`): `npc_behavior` (OnBegin/OnEnd), `npc_actions_component.NavigateTo / Idle / Focus / MovementSpeedMultiplier`,
  `guard_actions_component.RoamAround`, `play_animation_controller.PlayAndAwait(animation_sequence)` su `fort_character`, `npc_spawner_device.SpawnAt`.
  Per un passante che cammina, si ferma, guarda il mare e riparte serve **un `npc_behavior` in Verse** (verse-dev); in alternativa il Percorso
  di pattuglia senza Verse, ma il comportamento base del PNG personalizzato va verificato in sessione.
- Le AgentSkill dell'editor (`ListSkills`, 33) non hanno nulla su NPC, navigazione o device Personaggio.
- **Mesh di navigazione:** in editor non c'è un `NavigationSystem` (nessun dato nav: si genera in gioco), quindi non è verificabile da qui.
  **Rischio trovato:** tutti i **133 HISM** del livello (camminamento, fascia palme, pontili, aiuole, arredi…) hanno `CanEverAffectNavigation = false`;
  i 78 `FortStaticMeshComponent` (edifici, masselli, vialetti) e i device/barriere sì. Se la navmesh di UEFN rispetta il flag, sul
  camminamento a lastre e sulla fascia palme **non ci sarebbe navigazione**: da verificare in sessione con un PNG prima di qualsiasi lavoro sui passanti.
  Non modificato.

### F. Catture (`docs/qa/`)
`npc_prova_00..02.png` (lato mare, yaw iniziale 155: di profilo; la 00 vuota per il caricamento), `npc_prova_fronte_00..02.png` (di fronte, Recluta, identiche),
`npc_prova_aspetto_{OPAL,MATCH_POINT,MAESTRO_DI_SUSHI,SPECIALISTA_DELLABBRONZATURA}.png`, `npc_prova_finale_vicino.png` (dopo `VisibleDuringGame` NO: vuoto),
`npc_prova_finale_contesto.png` (dal camminamento: si vede l'anteprima del Generatore, solo editor).

### G. Salvataggio e validazione
- `save_dirty_packages` 00:28 (2 OFPA degli attori + 1 oggetto esterno). **0 pacchetti sporchi.**
- `ValidateAssets` su `LaSpezia/` + mappa: **622/622 validi, 0 errori, 43 avvisi** (gli stessi del §45). `EditorValidatorSubsystem` sui 2 device: VALID.

## 47. Prova di combattimento (2026-11-21, TEST reversibile)

Richiesta dell'utente: "Devo prima provare per capire, aggiungi un forziere con delle armi e se possibile NPC che vogliono uccidermi".
È una **prova**: la modalità di gioco resta rimandata (CLAUDE.md §1). Niente sessioni di gioco, niente Blender, niente Verse, nessun commit.
Tutti gli attori nuovi sono nella cartella Outliner **`Test_Combattimento`**, con etichetta `Test_*`. Attori nel livello 381 → **389**.

### A. Zona: primo braccio del Molo Italia, vicino alla radice
- Spawn del giocatore (invariato): `Player 1/2 Spawn Pad` a (24000, −8250/−8650, 0), PlayerStart yaw 180.
- **Zona scelta:** strada del primo braccio del Molo Italia, X 55800..57100 · Y 500..10000 (UE), suolo **`Arte_B3_Suolo`** (`SM_MoloItalia_Suolo`,
  attore singolo `FortStaticMeshComponent`, Query Only `FortStaticMesh`, **`CanEverAffectNavigation = true`**), quota Z 0 (marciapiede ovest Z 12).
  Corridoio sgombro largo ~13 m e lungo ~95 m: ai lati solo lampioni e panchine (X ~55600) e bitte (X 57142); prima dei "diti" (Y 11143) e del battello.
  Un'auto con collisione a (56094, 437), all'imbocco.
- **Scartate:** Mirabello (piazzale 30 × 50 m già occupato da pianerottolo, 25 auto con collisione, lampioni e panchine; ~500 m dallo spawn passando
  dal ponte) e la testata del Molo Italia (~740 m dallo spawn).
- **Distanza a piedi** dallo spawn: ~340 m (camminamento verso +X fino a X ~56000, poi a destra, verso il mare, sul molo). Probabilmente oltre il minuto:
  per questo c'è un **teletrasporto** a 14 m dallo spawn (sotto).
- Navigazione: in editor non c'è navmesh (si genera in gioco), quindi non è verificabile da qui; il suolo della zona è un attore singolo con il flag
  attivo, a differenza dei 133 HISM del §46.E (non toccati).

### B. Attori (`Test_Combattimento`)
| Etichetta | Dispositivo / classe | Posizione UE | Yaw |
|---|---|---|---|
| `Test_Teletrasporto_Spawn` | Teletrasporto (`PID_Device_Teleporter`), gruppo **T** → destinazione **U**, collegato al bersaglio SÌ, orienta il giocatore SÌ, posizione relativa NO | (24040, −9610, 15), fascia palme fra le palme X 23640/24440 | 180 |
| `Test_Teletrasporto_Molo` | Teletrasporto, gruppo **U** → **T** (andata e ritorno), stesse opzioni | (56450, 500, 0) | 90 (verso il molo) |
| `Test_Forziere` | `Tiered_Chest_Athena_C` (forziere classico, bottino casuale delle tabelle di Fortnite) | (56250, 1850, 0) | 90 |
| `Test_Arma_FucileAssalto` | Generatore oggetti (`PID_Device_ItemSpawner` creato da `PlaceDevice` con `WID_Assault_Auto_Athena_R_Ore_T03`, raro) | (56450, 1550, 0) | 90 |
| `Test_Arma_FucilePompa` | Generatore oggetti, `WID_Shotgun_Standard_Athena_UC_Ore_T03` (pompa, non comune) | (56450, 1850, 0) | 90 |
| `Test_Arma_Pistola` | Generatore oggetti, `WID_Pistol_SemiAuto_Athena_R_Ore_T03` (rara) | (56450, 2150, 0) | 90 |
| `Test_Cura_Medikit` | Generatore oggetti, `Athena_Medkit` | (56450, 2450, 0) | 90 |
| `Test_Nemici_Guardie` | Generatore di guardie (`PID_Device_GuardSpawner_V2`) | (56450, 8000, 0), 61 m dal forziere | −90 |

- Generatori di armi: prima comparsa **0 s**, rigenerazione 15 s dopo la raccolta, munizioni di riserva **240** (fucile d'assalto),
  **60** (pompa), **120** (pistola); base visibile. Il medikit ha prima comparsa 0 s.
- Il **forziere non permette di scegliere le armi** (bottino casuale): per questo ci sono accanto i 4 generatori con le armi scelte.
- **Guardie:** tipo **OMBRE** (Shadow), 4 attive alla volta, **generazioni infinite** (una guardia nuova ogni 5 s finché ce ne sono meno di 4: è il
  riposizionamento dopo la morte), abilitato all'avvio della partita, raggio di generazione 6 m (non nel punto del device), non attraverso i muri,
  pattuglia entro 8 m, squadra **"Animali selvatici e creature"** (ostile ai giocatori), salute 100, scudo 0, precisione MODERATA,
  raggio visivo 40 m (solo se ignare), barra della salute visibile, lasciano l'inventario all'eliminazione.
  **L'arma delle guardie non è un'opzione**: dipende dal tipo (Ombre); da verificare in sessione che sparino.
- `PlaceDevice` e lo yaw (§46): rispettato dai generatori di oggetti (90); **non rispettato** dal generatore di guardie (chiesto −90, arrivato 180) né dai
  teletrasporti (chiesti 0 e 90, arrivati 90 e −180). Corretti con `set_actor_rotation` in transazione e riletti.

### C. Catalogo consultato
- Contenitori: `PID_CP_Devices_ItemContainer_V2` ("Posizionatore oggetti": un solo oggetto, nessuna opzione per scegliere armi), `PID_Device_ItemSpawner`
  (la lista degli oggetti non è un'opzione classica: si riempie passando a `PlaceDevice` la definizione dell'oggetto, un generatore per arma),
  `PID_CP_Devices_ItemGranter`. Nessun device "Chest"/"Forziere"/"Treasure"; il forziere vero arriva solo dal playset **`PID_019_PG_Props_S_Loot`
  ("Galleria forziere e munizioni")**, che piazza **17 contenitori** (forzieri normale, Oak, militare, Hero, ghiacciaia, munizioni, rifornimenti,
  cassa del cibo, Loot Cannon…) e un `FortPlaysetRoot`. Tenuto solo `Tiered_Chest_Athena_C` (staccato dalla radice); **rimossi gli altri 16, la radice
  del playset, il Posizionatore oggetti e un generatore oggetti vuoto**, tutti creati da questo task pochi minuti prima e mai salvati.
  Nessun attore preesistente toccato.
- Nemici: `PID_Device_GuardSpawner_V2` (scelto, **senza Verse**), `Creative_Device_SentryProp(_V2)` (torretta), `PID_Device_AISpawner_Character`
  (Generatore di PNG: serve una Character Definition, §46.E), `PID_Device_WildlifeSpawner(V2)`.

### D. Impostazioni dell'isola (`IslandSettings0`)
| Opzione | Prima | Dopo |
|---|---|---|
| `DropAllItemsOverride` (Oggetti giocatori eliminati) | **ForceDrop** (RILASCIA) | **ForceKeep** (TIENI): alla morte si tengono le armi |

Già adatte, **non modificate**: `bInvincibility` NO (danno ai giocatori attivo), `RespawnTime` 1 s, `SpawnLimit` senza override (rinascite infinite),
`SpawnLocation` pedane di generazione (si rinasce allo spawn), `bIsPlayerTriggeredRespawnAllowed` SÌ, `Teams` tutti contro tutti,
`AllowHealthRecharge` NO, `StartingShieldPercentage` 0, `Enabled` (inizia con il piccone) NO, `PickaxeDamagePreset` giocatori e guardie,
**`AllowBuilding` NESSUNO (costruzione disattivata, non toccata)**.
Per tornare indietro: `SetClassicDeviceOption(IslandSettings_0, "DropAllItemsOverride", "ForceDrop")`.

### E. Come disattivare tutto
- Più rapido (senza cancellare): `Test_Nemici_Guardie` → `EnabledAtGameStart` DISATTIVATO; 4 generatori → `Enabled At Game Start` NO;
  2 teletrasporti → `EnabledDuringPhase` NESSUNA; forziere: nasconderlo in gioco o spostarlo sotto il suolo (non ha un'opzione di abilitazione).
- Oppure, con conferma dell'utente, cancellare la cartella `Test_Combattimento` (8 attori) e riportare `DropAllItemsOverride` a ForceDrop.

### F. Salvataggio, validazione, cattura
- `save_dirty_packages`: 10 pacchetti (8 attori nuovi, `IslandSettings0`, 1 oggetto esterno), poi **0 pacchetti sporchi**.
- `ValidateAssets` sulla mappa: 1/1 valido, 0 errori, 0 avvisi. `EditorValidatorSubsystem` (MANUAL) sugli 8 attori e su `IslandSettings0`: VALID.
- Cattura `docs/qa/test_combattimento.png` (camera (56450, −1400, 700), yaw 90, pitch −14, FOV 70): imbocco del molo con l'auto, teletrasporto,
  generatori e forziere; il generatore di guardie è in fondo (Y 8000), poco visibile.

### G. Da provare in sessione (utente)
1. Allo spawn, girarsi verso la fascia palme (lato città, ~14 m a destra guardando il ponte): entrare nel teletrasporto → si arriva sul Molo Italia
   guardando lungo il molo. In alternativa a piedi: camminamento in direzione opposta al ponte per ~320 m, poi a destra (verso il mare) sul molo.
2. Raccogliere fucile d'assalto, pompa, pistola, medikit (subito disponibili) e aprire il forziere.
3. Avanzare sul molo: 4 guardie Ombre intorno a Y ~80 m (a ~60 m dalle armi). Controllare: ti vedono (≤ 40 m) e ti attaccano? Hanno un'arma e sparano?
   Si muovono (navmesh sul suolo del molo)? Dopo un'eliminazione ne compare un'altra entro ~5 s?
4. Morire apposta: si rinasce allo spawn in ~1 s **con le armi**; il teletrasporto riporta sul molo.
5. Segnalare: guardie troppo forti/deboli (precisione, salute), se finiscono in acqua, cali di prestazioni.

## 48. Sandbox: NPC di popolamento, casse sparse, banda di guardie, spawn all'inizio (2026-11-21, ~01:00-01:40 ora locale)

Richiesta dell'utente (dopo la prova del §47): "gli npc vanno benissimo, mettine qualcuno giusto per popolare. Metti qualche cassa qua e là e rendi
la banda di npc cattivi capaci di muoversi liberamente per la mappa per eliminarti. Importante: lo spawn voglio che sia all'inizio della passeggiata
con la vista iniziale verso la statua e il ponte". L'isola diventa una **sandbox di esplorazione con combattimento facoltativo** (`docs/decisioni.md`).
Niente sessioni di gioco, niente Blender, niente Verse, nessun commit. Nessun attore preesistente cancellato. Attori nel livello 389 → **423**.
Coordinate UE (X avanti, Y destra); progetto = (X/100; −Y/100).

**`PlaceDevice` e lo yaw:** Personaggio **+65°** sistematico (chiesti 0/2/173/−172/−90/180 → arrivati 65/67/−122/−107/−25/−115), generatore di
guardie −90 (chiesto 0), pedana di generazione −63,1 (chiesto 1,9). Tutti corretti con `set_actor_rotation` in transazione e riletti.

### A. NPC di popolamento (`NPC/Popolamento`, `PID_Device_Character`)
Tutti: idle animato SÌ, `RandomIdleStart` SÌ, `EnableCharacterCollision` NO, `GenerateOverlapEvents` NO, `VisibleDuringGame` SÌ. Nessuno sulla corsia
libera (i due della biglietteria stanno a ~0,6 m dal ciglio, sul bordo; senza collisione).

| Etichetta | Posizione UE | Yaw | Idle animato | Costume |
|---|---|---|---|---|
| `NPC_Pop_Seduto_01` | (75, −10489, 1), sedia 0 del dehors, tavolo (130, −10490) | 2 | Seated_A | OPAL |
| `NPC_Pop_Seduto_02` | (201, −10181, 1), sedia 11, tavolo (150, −10180) | 173 | SeatedCounterDrinking_A | BIRDIE |
| `NPC_Pop_Seduto_03` | (215, −8668, 1), sedia 23, tavolo (160, −8670) | −172 | Seated_B | MISS VOLÉE |
| `NPC_Pop_Chiosco` | (55206, −10520, 15), davanti al bancone lato mare del chiosco "Il Gabbiano Ingordo" | −90 | Idle_StandingCounter_A | MAESTRO DI SUSHI |
| `NPC_Pop_Ponte_01` | (58, 6950, 427), sommità del ponte, schiena al parapetto est | 180 | StandingLeaning_A | SPECIALISTA DELL'ABBRONZATURA |
| `NPC_Pop_Ponte_02` | (58, 7110, 427), idem | 180 | StandingLeaning_B | SOCCORSO IN CORSA |
| `NPC_Pop_Bigl_A` | (6800, −8110, 0), davanti alla casetta sinistra della biglietteria (il varco del portale X 7050-7200 resta libero) | 0 | Standing_A | REYETTA |
| `NPC_Pop_Bigl_B` | (6940, −8110, 0), di fronte al precedente | 180 | Standing_B | CAMPIONE CADDIE |

- La sedia guarda il tavolo lungo il suo +X: lo yaw del personaggio è quello della sedia (istanze HISM di `Arte_Dettagli_Sedie`).
- `NPC_Prova_00` (MATCH POINT, Standing_A, (300, −9700, 1)): `VisibleDuringGame` era già **SÌ** (il §46 lo riportava NO); spostato in `NPC/Popolamento`.
  `NPC_Prova_Generatore_00` resta in `NPC`, spento.
- Catture: `docs/qa/npc_popolamento_dehors.png`, `_seduta03`, `_chiosco`, `_ponte`, `_biglietteria`. In editor si vede la posa iniziale dell'idle
  (seduti, appoggiati a braccia conserte, mani sul bancone); il movimento si vede solo in gioco.

### B. Casse (`Combattimento/Casse`)
Metodo del §47: playset `PID_019_PG_Props_S_Loot` piazzato una volta a (56300, −6000); tenuti il forziere `Tiered_Chest_Athena_C` e la cassa di munizioni
`Tiered_Ammo_Athena_C` (staccati dalla radice), **rimossi gli altri 15 contenitori, la radice del playset e il `FortJumpDownLink` dell'alveare**
(creati da questo task, mai salvati). Le altre casse sono duplicati (`duplicate_actor`). Quota da line trace.

| Etichetta | Posizione UE (Z) | Suolo | Note |
|---|---|---|---|
| `Forziere_01_Palme` | (4840, −9650, 15) | `Arte_Pav_FasciaPalme_8m` | fra i filari, varco X 48,4, ~31 m dallo spawn |
| `Munizioni_01_Palme` | (5040, −9650, 15) | idem | |
| `Forziere_02_DietroChiosco` | (55206, −11420, 15) | `Arte_B2_Pav_Piazzetta_Chiosco_B2` | lato viale del Gabbiano Ingordo |
| `Forziere_03_RadiceMolo` | (−900, −5200, 1) | `Arte_Molo_Pav_Masselli_02` | sul prato lungo il muro, oltre il ristorante C |
| `Forziere_04_PontileMarina` | (12690, −4700, 0) | `Arte_Marina_PontileLargo` | in punta al pontile largo |
| `Forziere_05_Mirabello` | (−1800, 19000, 0) | `Arte_Mirabello_Suolo` | angolo del parcheggio, vicino alle auto |
| `Munizioni_02_Mirabello` | (−1800, 19250, 0) | idem | |
| `Forziere_06_PiazzaleFine` | (56300, −9600, 0) | `Arte_B2_Pav_Piazzale_Fine_B2` | |
| `Munizioni_03_PiazzaleFine` | (56300, −9400, 0) | idem | |
| `Forziere_07_TestataMoloItalia` | (67300, 31600, 0) | `Arte_B3_Suolo` | vicino al faro |
| `Forziere_08_TerrazzoPiccioni` | (59100, 5450, 300) | `Arte_B3_RistorantePiccioni` | angolo della terrazza coperta (tetto a Z 560) |

Ogni punto controllato con 9 line trace a ±70 uu: piano, nessun ostacolo. Catture `docs/qa/casse_*.png` (8).
Bottino casuale dalle tabelle di Fortnite (il forziere non permette di scegliere). Il `Test_Forziere` del §47 resta in `Test_Combattimento`.

### C. Banda di guardie (`Combattimento/Nemici`)
4 generatori `PID_Device_GuardSpawner_V2`, **3 guardie ciascuno = 12 attive al massimo**, rigenerazione infinita ogni 10 s, tutti nella squadra
"Animali selvatici e creature" (ostile ai giocatori; `TeamAwarenessPropagation` SÌ: l'allerta si propaga), tipo OMBRE, salute 100, scudo 0,
precisione MODERATA, barra della salute e indicatore di allerta, lasciano l'inventario, generazione non attraverso i muri, raggio 6 m
(`UseDeviceSpawnLocation` NO). **Pattuglia 200 m** (massimo), **raggio visivo 250 m** (massimo) "solo se ignara" (in allerta non c'è limite).

| Etichetta | Posizione UE | Pattuglia |
|---|---|---|
| `Nemici_Guardie_Blocco1` | (19000, −8450, 0) | **su percorso**: `SpawnOnPatrolPathGroup` 1, cambio percorso "alla generazione", scelta casuale |
| `Nemici_Guardie_Blocco2` | (42000, −8450, 0) | idem |
| `Nemici_Guardie_Mirabello` | (300, 19200, 0), parcheggio di Mirabello | entro 200 m dal generatore (arriva al ponte e al molo d'accesso) |
| `Test_Nemici_Guardie` (§47, spostato qui, etichetta invariata) | (56450, 8000, 0), primo braccio del Molo Italia | entro 200 m; contatore 4 → 3, timer 5 → 10 s, pattuglia 8 → 200 m, vista 40 → 250 m |

**Percorso di pattuglia IA** (`PID_CP_Devices_AIPatrolPath`, `Combattimento/Nemici/Percorso`): 10 nodi `Nemici_Percorso_Nodo_00..09`,
`patrolPathIndex` 1, `patrolPathPointIndex` 0-9, gruppo 1, modalità **avanti e indietro**: camminamento a Y −8500 per X 60, 130, 200, 270, 340, 410,
480, 545 m, poi radice del Molo Italia (56450, −4000) e primo braccio (56450, 3000). Lungo ~530 m: le guardie dei Blocchi 1-2 nascono sui nodi e
percorrono la passeggiata fino al molo. I nodi si collegano con `patrolPathIndex`/`patrolPathPointIndex` (proprietà, non opzioni classiche:
impostate con `SetProperties`). Opzioni classiche del nodo: gruppo, gruppo successivo, ordine, abilitato all'avvio, modalità (avanti e indietro /
circuito / fermata finale), mostra percorso. In editor ogni operazione sul nodo registra l'avviso innocuo `BP_AIPatrolPathComponent.ShouldRenderPath`.
Opzioni lette e non usate: assoldamento, ordini, `Invulnerable`. Il generatore **non ha** un'opzione "insegui ovunque" né un'area di gioco:
l'inseguimento dopo l'allerta è il comportamento interno della guardia.

**Cosa fanno senza Verse:** pattugliano (Blocchi 1-2 lungo tutta la passeggiata, gli altri entro 200 m dal generatore), ti vedono fino a 250 m,
avvisano le compagne, ti inseguono e sparano finché ti percepiscono; quando ti perdono tornano a pattugliare. **Non ti cercano sulla mappa se non ti
hanno visto**: un vero "cacciatore" che conosce sempre la tua posizione richiede un `npc_behavior` in Verse (verse-dev) con
`npc_actions_component.NavigateTo` / `guard_actions_component` verso il giocatore. La base c'è (generatori, percorso, squadra).

**Mappa:** `docs/qa/nemici_distribuzione_alto.png` (vista dall'alto, X verso l'alto, Y verso destra; marcatori temporanei rimossi prima del
salvataggio: rosso generatori, arancio nodi del percorso, giallo casse, blu NPC, verde spawn e teletrasporto).

### D. Navigazione: `CanEverAffectNavigation` = true su 19 HISM del suolo calpestabile
Un componente `HierarchicalInstancedStaticMesh` per attore, con `modify()` su attore e componente, in transazione:
`Arte_Pav_Camminamento`, `Arte_Pav_FasciaPalme_8m`, `Arte_Pav_Cordolo`, `Arte_Pav_Aiuole`, `Arte_Banchina_Moduli_v2`, `Arte_Banchina_Nicchie`,
`Arte_B2_Pav_Camminamento_4m_B2`, `Arte_B2_Pav_FasciaPalme_8m`, `Arte_B2_Pav_Cordolo_9m`, `Arte_B2_Pav_Aiuola`, `Arte_B2_Banchina_Mod4m_v2`,
`Arte_B2_Banchina_Mod4m_Nicchia`, `Arte_Marina_Pontili_Pontile12`, `Arte_Marina_Pontili_PontileCol`, `Arte_Marina_Pontili_Raccordo`,
`Arte_Marina_Pontili_Passerelle_v2`, `Arte_Mirabello_Banchina_Moduli`, `Arte_B3_banchina_Mod4m_v2`, `Arte_B3_dita_Dito`.
- Esclusi: scalette (scendono in acqua), palme, arredi, auto, barche, scogliera, `*Sostituiti` (nascosti), strade del viale e pontili di Mirabello
  (senza collisione). Gli attori singoli (`FortStaticMeshComponent`: masselli, piazzali, suoli di Mirabello e Molo Italia, ponte) avevano già il flag.
- **Rischio residuo:** gli ostacoli (palme, panchine, bitte, tavoli, auto) restano con il flag spento e non ritagliano la navmesh: una guardia potrebbe
  puntare contro un tronco o una panchina. Se in sessione si incastrano, accendere il flag anche su palme, `Arte_Pav_Panchine`, bitte, auto.
- **Per tornare indietro:** stesso elenco, `can_ever_affect_navigation = False`.
- Nessun errore né avviso di navigazione nel log; file `__ExternalActors__` dei 19 attori riscritti al salvataggio (01:32:10).

### E. Spawn all'inizio della passeggiata (`Device/Spawn`)

| Pad | Posizione UE | Yaw pad | PlayerStart (world) | Sguardo |
|---|---|---|---|---|
| `Player 1 Spawn Pad` | (1700, −9400, 15) | −43,7 | (1695, −9399, 131) | **106,3** |
| `Player 2 Spawn Pad` | (1700, −9700, 15) | −43,8 | (1695, −9699, 131) | **106,2** |
| `Player 3 Spawn Pad` (nuovo) | (1700, −10000, 15) | −64,0 | (1695, −9998, 131) | **96,0** |

- Sul piazzale in cubetti della testa (X 17 m, Y 94-100 m di progetto), **fra la Sirena e la prima coppia di palme**, nella fascia libera fra i
  filari; ogni pad controllato con line trace a ±130 uu: piano a Z 15, nessun ostacolo. Le vecchie posizioni (24000, −8250/−8650) sono libere.
- **Sguardo v2** (correzione dell'orchestratore: la v1 a 104-122 puntava sui ristoranti con le antenne fuori quadro): con FOV 90 le antenne stanno
  a −10° dal centro (pad 1-2) e a 0° (pad 3), cioè nel terzo centrale; la Sirena a +40° (pad 1) e a +16° (pad 2-3), cioè nel terzo destro.
  Sul pad 3 un tronco di palma entra a −31°, ma non copre né le antenne né la Sirena. Da X 25-30 m (posizione suggerita)
  il tronco della palma (20,4; 92,6) cadeva in mezzo alla vista (catture di prova); più avanti Sirena e ponte sono a ~90° fra loro e non entrano
  insieme nell'inquadratura. Da X 17 sono a 36-50°.
- **PlayerStart relativo al pad:** +150° sulle due pedane del template, **+160°** su quella nuova da `PlaceDevice` (la freccia `ForwardDirection` è
  a +160 su tutte). Lo yaw di ogni pad è calcolato dal valore letto su quel pad.
- Catture: `docs/qa/spawn_vista.png` (dal PlayerStart 1, occhi a Z 186, yaw 106,3, FOV 90) e `spawn_vista_terzapersona.png` (3 m dietro):
  Sirena nel terzo destro, le due antenne bianche poco a sinistra del centro (sottili, a ~176 m, sopra la testata del ponte), camminamento e ristoranti della radice sullo sfondo.
- `Test_Teletrasporto_Spawn` (§47) spostato da (24040, −9610) a **(2440, −9650, 15)**, yaw 125: nel varco fra la 1ª e la 2ª coppia di palme,
  ~7 m dietro le pedane. Il ritorno dal molo arriva qui guardando verso Sirena e ponte.

### F. Salvataggio e validazione
- Due `save_dirty_packages` (dopo gli NPC e alla fine, 49 pacchetti): **0 pacchetti sporchi**. I file su disco dei 64 attori nuovi o toccati
  sono stati riscritti in questa sessione (l'unico più vecchio è `NPC_Prova_Generatore_00`, non toccato).
- `ValidateAssets` sulla mappa: 1/1 valido, 0 errori, 0 avvisi. `EditorValidatorSubsystem` (MANUAL) su 45 attori nuovi o modificati: tutti VALID.
- Log: avvisi innocui `TimelinePostUpdateFunc` alla duplicazione di forziere e munizioni e `ShouldRenderPath` dei nodi; nessun errore dal task.

### G. Da provare in sessione (utente)
1. Spawn: si nasce dietro la Sirena guardando la statua e il ponte (3 pedane)?
2. NPC: si animano? I seduti stanno sulla sedia (non sprofondati né sospesi)? Gli appoggiati toccano il parapetto del ponte?
3. Casse: si aprono tutte (8 forzieri + 3 munizioni)? La terrazza dei Piccioni si raggiunge?
4. Guardie: camminano su camminamento e pontili (navmesh)? Quelle dei Blocchi 1-2 percorrono il percorso dalla X 60 m al molo? Ti vedono da
   lontano e ti inseguono? Si incastrano su palme o panchine? Arrivano allo spawn troppo presto (allora: vista 250 → 60 m o percorso da X 100)?
5. Per spegnere il combattimento senza cancellare: i 4 generatori `EnabledAtGameStart` DISATTIVATO.

## 49. Piazza Garibaldi in UEFN: import, posa, barriere, teletrasporti, strisce magiche (2026-11-26, ~02:45-04:10 ora locale)

Sorgenti: `exports/piazza_garibaldi/` (47 asset × LOD0/1/2 = 141 FBX), CSV `garibaldi_arredi.csv` (119 istanze), texture
`blender/textures/garibaldi/` (60 + 2 scritte generate in UEFN). Scheda `ref/piazza_garibaldi.md` §11-§13. Nessun attore preesistente
cancellato; tre barriere del lato città **spostate/ridimensionate** (sotto, E). Attori nel livello 407 → **489** (+82).

### A. Collocazione (§13)
- **Traslazione della terna locale: T = (27500, −150000, 30000) uu** in XYZ nativo UE (LUF: Forward 27500, Left 150000, Up 30000).
  Locale (X; Y; Z) m → UE = (27500 + 100·X, −150000 − 100·Y, 30000 + 100·Z); yaw locale → yaw UE = −yaw. Tutti gli asset hanno origine
  (0,0,0) → posa = sola traslazione, yaw 0 (verificato: bbox in UE coerenti con la scheda, Y invertita).
- Cioè **1,4 km verso la città** (dietro lo spawn) **e 300 m sopra lo zero**. Motivo: a 1-2 km a terra ci sono le mesh senza collisione del
  fondale (colle cittadino, colline N/NO/O: quota massima 61-121 m entro 300 m dai punti candidati, letta dai vertici); a +300 m non
  c'è nulla, il sole arriva libero (le colline non fanno ombra, la città sì ma è sotto) e la piazza è chiusa da facciate e fondali.
- **Invisibile dalla passeggiata:** `LDMaxDrawDistance` 40000 uu (400 m) su tutti i componenti della piazza (HISM anche
  `InstanceEndCullDistance` 40000). Dallo spawn la piazza è a 1,43 km: non viene disegnata (nemmeno le ombre). Catture puntate esattamente
  sulla piazza: `docs/qa/uefn_garibaldi_invisibile_da_spawn.png`, `_invisibile_da_ponte.png` (solo cielo). Dentro la piazza il punto più
  lontano visibile (torre del fondale Prione) è a ~180 m: nessun taglio.
- La costruzione è già disattivata su tutta l'isola (`IslandSettings0.AllowBuilding` = NESSUNO, §47.D).

### B. Asset (`LaSpezia/Garibaldi/{Suolo,Facciate,Fondali,Fontana,Arredi,Andata,Texture,Materiali}`)
- Metodo §12/§43: LOD0 col nome finale (`StaticMeshToolset.ImportFile`, materiali/texture off, combine on), `_LOD1/_LOD2` come
  `LaSpezia/_Temp/TMPG_Garibaldi_*` (94 temporanei, nessuna MI, nessun referencer), `remove_lods` + `set_lod_from_static_mesh(..., True)` e
  rimappatura delle sezioni per nome di slot (0 slot mancanti). Nanite off, Use Simple Collision As Complex, soglie 1,0/0,2/0,08,
  MinLOD Low/Medium 2 solo sugli arredi. UCX arrivati con l'import: suolo 8, facciate 1-2, fondali 2 (solo i muri laterali), fontana 21.
  Rimossa la collisione automatica (1 convesso) da `SM_Garibaldi_Fontana_Acqua` (deve essere senza) e `SM_Garibaldi_Intarsio` (a filo del suolo).
- 47 mesh, triangoli totali **75 758 / 42 326 / 13 137** (LOD0/1/2). Bbox (uu, locali): suolo X −5000..4500 · Y −5600..8200 · Z 0..12;
  fontana X −682..643 · Y ±643 · Z −3..321; acqua ±396 · Z 70..107; facciate Z 0..1840-2420; fondale Prione fino a Y 18044 e Z 5102 (torre).
- Arredi dal CSV: 9 attori singoli (`Garibaldi_Arredo_*`, duplicati da `Arte_Arredi_Gazebo`) + 16 HISM (`Garibaldi_Arredi_*`, da
  `Arte_Arredi_Tombini` + `clear_instances`), 119 istanze, colonne `ue_x/ue_y/ue_z/ue_yaw/scala` sommate a T. Riusati senza override
  `SM_Molo_*`, `SM_Morin_*`, `SM_Albero_LatifogliaA/B` (scala 0,7).

### C. Materiali (31 MI, 3 master nuovi, `LaSpezia/Garibaldi/Materiali`)
| MI | Master | Texture |
|---|---|---|
| `MI_Garibaldi_{Lastre,Cubetti,Asfalto,Dettagli,Marmo,MarmoLastre,MarmoScultura,CubettiMarmo,PietraScura,FontanaDettagli,ArchiA,Segnaletica}` | `M_Morin_Master_PBR` (`Macro_Int` 0) | proprie D/N/ORM |
| `MI_Garibaldi_Intonaco_<9 colori>` | idem | `_D` propria, `Intonaco_N/ORM` condivise |
| `MI_Garibaldi_Bugnato_Arenaria/_Grigio` · `_Crema` | idem | `Bugnato_N/ORM` · **`BugnatoLiscio_N/ORM`** |
| `MI_Garibaldi_Ringhiere` | **`M_Garibaldi_Master_Ringhiere`** (masked, two-sided, clip 0,33): PBR masked + emissivo = D × maschera (UV.v > 0,75, riga "luminarie" dell'atlante, e R > 0,85) × `Emissive_Intensita` 6 | Ringhiere_D (alfa)/N/ORM |
| `MI_Garibaldi_Acqua` · `_Schiuma` | **`M_Garibaldi_Master_Acqua`** (Translucent, Surface Per Pixel Lighting): due campionamenti in panner di `T_Garibaldi_Acqua_N` (`Velocita` 0,03, `Normal_Int` 0,6), `Roughness` 0,05, `Opacita` 0,55; schiuma: `Texture_Mix` 0, tinta (0,85; 0,90; 0,90), opacità 0,85 | Acqua_D/N |
| `MI_Garibaldi_StrisceMagiche_Andata/_Ritorno`, `MI_Garibaldi_Scritta_Andata/_Ritorno` | **`M_Garibaldi_Master_StrisceMagiche`** (masked): emissivo che pulsa con un'onda che corre lungo `Direzione` (posizione mondo / `Lunghezza_Onda_uu` 600 − tempo / `Periodo` 1,6 s, `Minimo` 0,25-0,45, `Esponente` 3); maschera = canale R della scritta se `Usa_Testo` 1 | `T_Garibaldi_Scritta_*` |

- Texture: 60 importate (D sRGB, Compress Without Alpha tranne `Ringhiere_D`; N Normalmap senza flip, DirectX; ORM Masks), LODBias 0,
  tutte con dati (GetSize > 32). Scritte: `T_Garibaldi_Scritta_Andata/_Ritorno` 2048 × 1024 disegnate con `Canvas.draw_text` (Roboto Bold
  runtime a 300 px, font temporaneo `_Temp/TMPG_Font_Scritte`, lettere allungate 3:1 per la lettura radente), PNG in `blender/textures/garibaldi/`.
- Andata oro (1,0; 0,78; 0,30), `Emissivo` 5 (strisce) / 3 (scritta), onda verso la città (−Y UE); ritorno azzurro (0,35; 0,75; 1,0),
  3 / 2,5, onda verso il fondo del Prione.

### D. Barriere invisibili (`Garibaldi/Barriere`, duplicati di una barriera esistente, materiale INVISIBILE)
- Le collisioni dei fondali sono **solo i muri laterali**: la parete di fondo e il pavimento delle vie oltre il suolo non hanno collisione.
- `Garibaldi_Barriera_Fondale_<Via>` (6): profondità 0,5 unità, altezza 10 (Z 0..31,4 m), faccia esterna 0,5 m prima del fondo, larghezza
  Fiume/Torino/Prione 3 unità, Isengard 2, Spallanzani 4, Viale 7. Assi delle vie ricavati dai muri laterali (trace) e fondo dai vertici delle
  mesh: le vie sono più lunghe della scheda (fondo a ~61 m dallo sbocco per Fiume/Torino, 65 Viale, 91 Prione, 33 Isengard, 58 Spallanzani).
- `Garibaldi_Barriera_Pavimento_<Via>` (5): lastre di barriera alte 0,05 unità con il piano a Z 0 sotto i tratti delle vie senza collisione
  (2373 celle da 1 m senza suolo trovate dalla prova di riempimento; dopo le lastre 0).
- `Garibaldi_Barriera_Soffitto`: 40 × 50 unità a +27 m (sopra il cornicione più alto, F 24,2 m).
- **Controllo dei 4 punti** (Torino O, Fiume E, Prione E, Spallanzani S): trace laterali ogni 3 m dallo sbocco al fondo: collisione continua
  facciata → fondale (es. Torino O `Facciata_TorinoO` fino a 12 m, poi `Fondale_Torino`; Prione E `Facciata_D_Piazza` → `Fondale_Prione` a 6-9 m).
- **Prova di riempimento** (BFS a passi di 1 m e trace a 1 m da terra, barriere come impronte 2D, perché i trace non vedono le barriere):
  7245 celle raggiungibili dall'arrivo, **0 fughe**, tutte e 6 le barriere di fondo toccate, area raggiungibile X −75..72 · Y −141..84 m locali.

### E. Andata (soluzione b, `Garibaldi/Andata`) — coordinate di progetto
- **Varco X 14,0-16,5** fino a Y 123,1: `Barriera_LatoCitta_SO` **larghezza 10 → 9 unità**, centro X −9,5 → **−11,6** (ora X −34,64..11,44);
  `Barriera_LatoCitta_RaccordoSO` spostata X 15,73 → **12,72** (ora X 11,44..14,00, stesso Y 118,65-123,77: muro sinistro del varco);
  `Barriera_LatoCitta_Parcheggio` spostata X 61,44 → **62,58** (ora X 16,50..108,66, stesso Y: muro destro); nuova `Garibaldi_Varco_Fondo`
  (0,5 × 0,5 unità) X 13,97-16,53 · Y 123,10-125,66: il giocatore non arriva alla corsia delle auto (Y ≥ 124,2). Per tornare com'era: SO
  larghezza 10 e X −9,5; RaccordoSO X 15,73; Parcheggio X 61,44; disattivare i teletrasporti d'andata.
- **Pavimento:** sotto le barre c'è già la collisione di `Blockout_Fondale_v5` a Z 0 (trace a Y 121-122,5): la box non serve; l'asfalto
  dell'incrocio (Z +0,02) finisce a Y 120,85, quindi 2 cm di gradino in discesa.
- `Garibaldi_Teletrasporto_Andata_0/_1` (`PID_Device_Teleporter`) a (14,62 / 15,88; 122,0; 0), yaw UE −90: le due fenditure (capsula
  0,7 × 1,3 m) coprono X 13,97-16,53. Gruppo **G** → destinazione **H**.
- `Garibaldi_Andata_StrisceMagiche` (HISM, 16 istanze di `SM_Garibaldi_StrisciaMagica` 2,5 × 0,5 m, Z +0,035) sopra tutte le barre
  dell'attraversamento (Y 121,5 + k, k 0-9; 132,4 + k, k 0-5): l'onda dorata corre verso la città anche oltre la barriera.
- `Garibaldi_Andata_Scritta` "VAI VERSO / PIAZZA GARIBALDI" (`SM_Garibaldi_Scritta_Andata` 9 × 9 m scalato 0,36 in Y) a (15,25; 115,9), Y
  114,28-117,52, sull'asfalto dell'incrocio. Leggibile dallo spawn: `docs/qa/uefn_garibaldi_andata_spawn.png` (dal PlayerStart 2, girandosi
  verso la città). Mesh piane create con GeometryScript (`create_new_static_mesh_asset_from_mesh`), senza collisione né ombre.
- **Accensione da trigger: non fatta.** I device classici non cambiano un parametro di materiale; si è usato il ripiego previsto: strisce e
  scritta pulsano sempre. Un'accensione vera richiede Verse (verse-dev) o una luce `PID_Device_PointLight` + volume.

### F. Arrivo e ritorno (`Garibaldi/Device`)
- `Garibaldi_Teletrasporto_Arrivo` locale (−2; −31), yaw UE −86,3 (guarda la fontana), gruppo **H** → destinazione **Z** (vuota: inerte).
- `Garibaldi_Teletrasporto_Ritorno_0/1/2` all'imbocco del Prione, 8,5 m dentro la via (centro locale (−9,26; −65,07)), a −1,3 / 0 / +1,3 m
  di lato (copertura ~3,9 m su 9,4), yaw UE 108,2; gruppo **I** → **J**. `Garibaldi_Ritorno_StrisceMagiche` (5 barre azzurre lungo la via)
  e `Garibaldi_Ritorno_Scritta` "TORNA ALLA / PASSEGGIATA MORIN" (8 × 3,6 m, 3,5 m dentro la via). Si può passare di lato e visitare il resto
  del Prione (91 m).
- `Garibaldi_Teletrasporto_Destinazione` sulla passeggiata a (15,25; 112,0; 0,01), yaw UE 90 (verso il mare), gruppo **J** → **Y** (inerte):
  9 m prima delle fenditure d'andata, 2,3 m prima della scritta.
- Opzioni comuni: fenditura invisibile, orienta il giocatore SÌ, posizione relativa NO, conserva quantità di moto NO, effetti visivi e sonori SÌ.
  `PlaceDevice` ha ruotato i teletrasporti di +90° (come §47): yaw corretti con `set_actor_location_and_rotation` e riletti.

### G. Verifiche
- Trace verticali: suolo Z 0 ovunque nella piazza; fontana piattaforma 0,16 (r 5-6,3 m), bordo-sedile **0,94** (r 4,2-4,7: gradino 78 cm
  dalla piattaforma, è il sedile reale: si sale saltando), fondo vasca 0,35 (r 2-3,8), basamento/scultura 1,4-2,35; acqua senza collisione.
- Catture (`docs/qa/`, 1600 × 900, `r.Streaming.FullyLoadUsedTextures 1`, doppio render): `uefn_garibaldi_arrivo.png`, `_prione.png`,
  `_prione_luminarie.png` (lampadine accese), `_andata_spawn.png`, `_invisibile_da_spawn.png`, `_invisibile_da_ponte.png`, `_alto.png`.
- **Memoria (Memory Calculation, sorgente "Pubblica"):** prima **22.264.842 byte** (7,08 %, cook del 25/11 18:22) → dopo
  **26.580.901 byte** (**8,45 %** di 314.572.800; cook della sessione del 26/11 03:03). +4,3 MB.
- Sessione: avviata (cook riuscito) e chiusa subito: nessuna prova di gioco possibile (lo strumento non muove il giocatore). Nel log del client
  9 righe `LogMaterial: Error: Loading a material resource None with an invalid ShaderMap!` al fotogramma 9 dell'avvio, prima del caricamento
  della mappa: non attribuibili alla piazza, da tenere d'occhio.
- `ValidateAssets` su `LaSpezia/Garibaldi` (146 asset) + mappa: **147/147 validi, 0 avvisi** (corretto un errore di compilazione del master
  Ringhiere: maschera di canale a 2 componenti). Salvataggio: 0 pacchetti sporchi.

### H. Temporanei e problemi aperti
- `_Temp/TMPG_Garibaldi_*` (94 mesh) e `_Temp/TMPG_Font_Scritte`: senza referencer, eliminabili con conferma dell'utente.
- Fenditure dei teletrasporti: capsule strette (0,7 × 1,3 m); al Prione si può passare a lato (voluto). Da provare in sessione.
- Barriere-pavimento delle vie a Z 0, marciapiedi del fondale a +12 cm: in fondo alle vie i piedi affondano di 12 cm sui marciapiedi.
- Il teletrasporto d'arrivo potrebbe mostrare una base anche con la fenditura nascosta: verificare in gioco.

### I. Da provare in sessione (utente)
1. Allo spawn girarsi verso la città: si legge "VAI VERSO / PIAZZA GARIBALDI" e le barre pulsano in oro verso il viale?
2. Entrare nel varco (fra il semaforo e il parcheggio): si cammina sulle barre senza cadere? Il teletrasporto scatta su entrambe le metà del
   varco? Oltre Y 123 si è fermati prima della corsia delle auto?
3. Arrivo: si compare a ~31 m dalla fontana guardandola (palazzo G con gli archi dietro)? Nessuna base strana sotto i piedi?
4. Giro della piazza: nessun punto da cui si esce o si vede il vuoto (fondo delle 6 vie, tetti); si cammina in fondo alle vie
   (barriere-pavimento)? Si sale sul bordo della fontana e si entra nell'acqua bassa?
5. Ritorno: strisce azzurre e "TORNA ALLA PASSEGGIATA MORIN" all'imbocco del Prione portano davanti alle strisce d'andata guardando il mare,
   senza rimbalzare in piazza?
6. Dalla passeggiata, dal ponte e dal Molo Italia la piazza non si vede mai in cielo.

### J. Vie aperte: fondali v4, collina, alberi del Viale, fittoni (2026-11-26, ~05:30-06:00 ora locale, rifatto dopo il crash)
Ripresa dopo il crash di UEFN in `VisualizeSkyLightIlluminance` (vedi PLAN): **nelle catture solo Lit/BaseColor/LightingOnly**. Stato alla
riapertura verificato: 489 attori, 0 pacchetti sporchi, nessun temporaneo `_v4` né `MI_Garibaldi_Collina` recuperati, fondali ancora v1
(tri 4878/2772/1604 ecc.). Salvataggio (`save_dirty_packages`) dopo ogni passo. Nessun attore cancellato.

- **Fondali (metodo §12):** 18 temporanei `LaSpezia/_Temp/TMPG_Garibaldi_Fondale_<Via>_v4_LOD0/1/2` (`ImportFile`, materiali/texture off,
  combine on); MI sugli slot dei temporanei per nome; sul `SM_Garibaldi_Fondale_<Via>` esistente: `static_materials` = unione degli slot
  dei temporanei con le MI `MI_Garibaldi_<nome>`, `remove_lods`, `set_lod_from_static_mesh(dest, i, tmp_i, 0, True)` ×3, `agg_geom` del LOD0
  temporaneo (2 convessi; i temporanei LOD1/2 hanno 1 convesso automatico, non usato), Simple As Complex, Nanite off, soglie 1/0,2/0,08.
  Script: `sostituisci_fondale.py` (scratchpad della sessione; logica identica al §12 più il controllo sezione per sezione).

| Fondale | Tri LOD0/1/2 | UCX | Slot | Bbox locale UE (uu) |
|---|---|---|---|---|
| Prione | 7458/3042/910 | 2 | 12 | X −9955..−32 · Y 5691..30810 · Z 0..5102 |
| Fiume | 6926/2586/914 | 2 | 15 | X −5694..11843 · Y −33451..−3145 · Z −50..7585 |
| Torino | 6010/1722/458 | 2 | 15 | X −11760..7359 · Y −35369..−4013 · Z −50..8003 |
| Viale | 6192/1956/634 | 2 | 15 | X −35247..−4188 · Y −8704..11463 · Z −50..8076 |
| D'Isengard | 2490/1324/172 | 2 | 14 | X 774..21227 · Y 123..20414 · Z −50..7157 |
| Spallanzani | 3641/1507/257 | 2 | 12 | X 2770..17435 · Y −4463..11152 · Z −50..5408 |

  Per tutti: **0 sezioni su slot sbagliati** (confronto LOD per LOD con le sezioni dei temporanei), **0 slot senza MI, 0 slot inutilizzati**.
  `M_Garibaldi_Bugnato_Grigio` → `MI_Garibaldi_Bugnato_Grigio` (Fiume, Torino, Viale, Spallanzani); `M_Garibaldi_Collina` → nuova MI
  (Fiume, Torino, Viale, Isengard, Spallanzani). Attori dei fondali non toccati (posa T, `LDMaxDrawDistance` 40000 confermata).
- **`MI_Garibaldi_Collina`** (`Garibaldi/Materiali`): parent `M_Morin_Master_Fondale`, Albedo `T_Fondale_Colline_N_D`, Roughness 0,95,
  **Tinta (0,85; 0,76; 0,78)**. Con Tinta 1 la collina in fondo a Torino/Viale era un verde piatto e saturo (prova A/B in Lit dalla stessa
  camera): la tinta abbassa luminosità e verde, la collina diventa verde oliva. Per tornare indietro: Tinta (1; 1; 1).
- **Alberi del CSV `garibaldi_vie_aperte.csv`** (31 righe, saltata `Albero_VialeV4_29`, doppione a 0,35 m dalla 28): due HISM nuovi in
  `Garibaldi/Arredi`, duplicati di `Garibaldi_Arredi_Albero_LatifogliaA/B` + `clear_instances`, attore in T, **NoCollision**,
  `LDMaxDrawDistance`/`InstanceEndCullDistance` 40000: `Garibaldi_Arredi_Albero_VieAperte_A` (16, `SM_Albero_LatifogliaA`) e `_B`
  (15, `SM_Albero_LatifogliaB`); istanza = T + (`ue_x`, `ue_y`, `ue_z`), yaw `ue_yaw`, scala 0,7. (Un HISM ha una sola mesh: per questo due.)
- **Filare nord di Viale Garibaldi:** 2 istanze in più negli HISM esistenti (collisione come gli altri, FortStaticMesh Query Only):
  `_LatifogliaB` locale (−51; −7,16; 0,115) yaw UE −148, `_LatifogliaA` (−59; −7,65; 0,115) yaw UE −185 (alternanza A/B del filare). B 2 → 3, A 3 → 4.
- **Fittoni** `Garibaldi_Arredi_Fittone_FondoVie` (HISM nuovo, duplicato di `Garibaldi_Arredi_Fittone`: FortStaticMesh, Query Only, 400 m),
  **50 istanze** di `SM_Garibaldi_Fittone` a Z 0, yaw = barriera. Riga a 1,4 m dal centro della barriera di fondo verso la piazza (asse di
  profondità del device, verso scelto verso l'origine della piazza); larghezza libera misurata con trace laterali a 1 m da terra sulla riga
  (muri `Garibaldi_Fondale_<Via>`), fittoni centrati nella luce reale, n = round(L/1,5) − 1, passo L/(n+1):

| Via | Luce misurata (attesa) | Fittoni | Passo |
|---|---|---|---|
| Fiume | 12,27 m (12,3) | 7 | 1,53 m |
| Torino | 11,00 m (11,0) | 6 | 1,57 m |
| Viale | 29,23 m (29,2) | 18 | 1,54 m |
| Prione | 9,56 m (9,6) | 5 | 1,59 m |
| D'Isengard | 7,17 m (7,2) | 4 | 1,43 m |
| Spallanzani | 16,63 m (16,6) | 10 | 1,51 m |

  **Prione:** tenuti. Nella cattura ravvicinata (15 m) i 5 fittoni neri leggono come i dissuasori di una zona pedonale e non coprono la via;
  dall'imbocco (90 m) sono puntini. Fioriere non usate.
- **Catture** (Lit, 1600 × 900, `r.Streaming.FullyLoadUsedTextures 1`, doppio render con 6-8 s di attesa, camera a 1,7 m):
  `docs/qa/uefn_garibaldi_v4_arrivo.png` (dal teletrasporto d'arrivo: Prione, Torino e Viale aperti fino in fondo, collina oltre il palazzo),
  `_prione.png` (luminarie, torre a 252 m, fila di case in fondo), `_viale.png` (dalla carreggiata: filari, fittoni, collina oliva),
  `_fiume.png` (curva e case a gradoni), `_torino.png` (rettilineo e collina). Le vie si vedono fino in fondo; nessun vuoto visibile.
- **Memoria (Memory Calculation, cook della sessione 26/11 ~05:50 locale):** 26.580.901 → **26.545.980 byte (8,44 %** di 314.572.800),
  −34.921 byte. Sessione avviata solo per il cook e chiusa subito. Errori nel log solo di sistema (`LogHotfixManager`, `LogEOSSDK`).
- **Validazione:** `ValidateAssets` su `LaSpezia/Garibaldi` (147 asset) + mappa: **148/148 validi, 0 avvisi**. Salvataggio finale: 0 pacchetti
  sporchi. Attori 489 → **492** (+2 HISM alberi, +1 HISM fittoni).
- **Temporanei:** +18 `_Temp/TMPG_Garibaldi_Fondale_*_v4_LOD*` (MI sugli slot, nessun referencer dopo la copia), eliminabili con conferma.
- **Problemi aperti:** (1) i fittoni sono a Z 0: dove la riga attraversa i marciapiedi del fondale (+12 cm) affondano di 12 cm (base
  nascosta, nessun effetto in gioco); (2) in fondo al Viale c'è un albero del CSV in asse alla carreggiata (filare `_20.._31`, OSM): se il
  Viale reale non ha l'aiuola centrale in quel punto, da spostare nel CSV (blender-artist/geo-scout); (3) luce globale della piazza (scura,
  sole basso caldo) invariata: diagnosi già fatta, nessuna modifica qui.

## 50. Lato città davanti alle strisce d'andata: Pin, recinzione, siepi, magnolie, Viale Diaz (2026-11-26, ~06:35-07:15 ora locale)

Sorgenti: `exports/viale_lato_citta/` (16 asset, LOD1/LOD2 per 14), CSV `viale_lato_citta.csv` (233 istanze), texture
`blender/textures/viale_lato_citta/` (24 PNG). Scheda `ref/viale_lato_citta_pin.md` §6.2. Attori 492 → **526** (+34). Nessun attore cancellato.
Salvataggio (`save_dirty_packages`) dopo ogni passo; 0 pacchetti sporchi alla fine.

### A. Nascosti e tolti (prima della posa)
- **`Fondale_EdificioVetrate_00`** = attore `Arte_Incrocio_EdificioVetrate` (FortStaticMeshActor, `SM_Fondale_EdificioVetrate`, (4600, −15100, 0)):
  **nascosto** col metodo §14 (Hidden In Game, componente Visible falso, No Collision, Actor Collision off). Non cancellato.
- **`Semaforo_01`** non è un attore ma l'**istanza 1 dell'HISM `Arte_Incrocio_Semafori`** (`SM_Morin_Semaforo`). Un'istanza non si può
  nascondere da sola e la rimozione non era autorizzata: **spostata sotto terra**, stessa X/Y/yaw/scala. Originale (UE, world):
  **(1700; −13910; 15), yaw −180, scala 1** → ora Z −100000. Per ripristinarla: `update_instance_transform(1, …)` con Z 15.
- **Istanze rimosse** (autorizzate) dagli HISM dei platani; trasformazioni world, pitch/roll 0, indice prima della rimozione:

| Nome (CSV incrocio v1) | HISM | Indice | X | Y | Z | Yaw | Scala | Perché |
|---|---|---|---|---|---|---|---|---|
| `GiardiniPubblici_Platano_03` | `Arte_Incrocio_PlataniB` | 1 | 1932,11 | −14752,57 | 0 | −72,45 | 1 | sulla recinzione accanto al cancello |
| `GiardiniPubblici_Platano_05` | `Arte_Incrocio_PlataniB` | 2 | 893,38 | −16849,28 | 0 | 66,90 | 1 | in mezzo a Viale Diaz |
| `GiardiniPubblici_Platano_07` | `Arte_Incrocio_PlataniB` | 3 | 9295,65 | −14929,10 | 0 | 164,02 | 1 | sulla linea della recinzione |
| `GiardiniPubblici_Platano_06` | `Arte_Incrocio_PlataniA` | 3 | 7111,60 | −14695,05 | 0 | 48,71 | 1 | sulla linea della recinzione |

  Restano `PlataniA` 4 istanze (`_00`, `_02`, `_04`, `_08`) e `PlataniB` 1 (`_01`). Per ripristinare: `add_instance` con queste trasformazioni.

### B. Asset (`LaSpezia/Arte/VialeLatoCitta`; metodo §12/§49)
LOD0 col nome finale (`StaticMeshToolset.ImportFile`, materiali/texture off, combine on), LOD1/LOD2 come `LaSpezia/_Temp/TMPV_<asset>_LOD1/2`
(28 temporanei), `remove_lods` + `set_lod_from_static_mesh(dest, k, tmp, 0, True)`. Nanite off, Use Simple Collision As Complex, soglie
1,0/0,2/0,08. UCX arrivati con l'import (non usati: tutti i componenti sono No Collision). Diaz e dehors (1 LOD): MinLOD Low/Medium tolto
(default 0), per evitare l'avviso del validatore; gli altri tengono MinLOD Low/Medium 2 dell'import.
**Insidia:** i temporanei avevano WorldGridMaterial su tutti gli slot, quindi `reuse_existing_material_slots` ha mandato tutte le sezioni dei LOD1/2
sullo slot 0 (14 sezioni sbagliate in fascia, magnolia, padiglione, annesso, recinzione). Corrette con `set_lod_material_slot` confrontando
sezione per sezione con il temporaneo: **0 sezioni su slot sbagliati** alla fine. (Mettere le MI sui temporanei *prima* della copia evita il giro.)

| Asset | Tri LOD0/1/2 | Bbox locale UE (uu) | Slot → MI |
|---|---|---|---|
| `SM_Viale_Padiglione` | 565/459/188 | X ±1321 · Y −2560..55 · Z −35..686 | Atlas, Intonaco, Tetto |
| `SM_Viale_PadiglioneAnnesso` | 78/78/32 | X ±407 · Y −805..35 · Z −35..550 | Intonaco, Atlas |
| `SM_Viale_RecinzioneOgive_Mod4m` | 8/6/2 | X 0..400 · Y ±15 · Z −5..223 | Recinzione (masked), `MI_Pav_Fascia` |
| `SM_Viale_SiepeFotinia_Mod4m` | 142/58/22 | X 0..400 · Y −59..60 · Z 0..174 | Fotinia |
| `SM_Viale_SiepeVerde_Mod4m` | 142/58/22 | X 0..400 · Y −43..45 · Z 0..168 | SiepeVerde |
| `SM_Viale_SiepeBassa_Mod4m` | 142/58/22 | X 0..400 · Y −65..66 · Z 0..103 | SiepeVerde |
| `SM_Viale_Magnolia` | 5219/2470/883 | X −339..335 · Y −301..320 · Z 0..943 | Corteccia, Chioma (masked) |
| `SM_Viale_FasciaCitta_Mod19m` | 34/16/12 | X 0..1900 · Y −875..0 · Z −5..17 | `MI_Pav_Terra`, `MI_Molo_Asfalto`, `MI_Molo_Masselli`, Atlas |
| `SM_Viale_Diaz_Imbocco` | 215 | X −3000..5000 · Y −30300..−13875 · Z −5..30 (coordinate di progetto) | Asfalto, Masselli, `MI_Pav_Fascia`, Atlas, Terra |
| `SM_Viale_Parco_Dehors` | 6 | X 1790..6200 · Y −16387..−14730 · Z −5..15 (progetto) | Masselli, Terra |
| `SM_Viale_SemaforoSbraccio` | 200/168/104 | X −15..28 · Y −15..408 · Z 0..600 | Atlas |
| `SM_Viale_PaloVarcoZTL` | 70/54/50 | X −30..355 · Y −7..35 · Z 0..550 | Atlas |
| `SM_Viale_PaloCartelliZTL` | 76/68/60 | X ±30 · Y −7..1 · Z 0..345 | Atlas |
| `SM_Viale_Centralina_A` / `_B` | 32/32/10 ciascuna | ±33×±18×134 / ±38×±23×104 | Atlas |
| `SM_Viale_PannelloParco` | 68/52/36 | X ±110 · Y −7..2 · Z 0..305 | Atlas |

Totale LOD0 del kit (un esemplare per asset): **6 919 tri**. Tri LOD0 = Blender (565, 78, 5219, 8, 142, 34, 215, 200) e bbox coerenti con la scheda.

### C. Texture e materiali
- 24 texture in `Arte/VialeLatoCitta` (Atlas e Magnolia_Chioma 2048; Intonaco, Tetto 1024; Fotinia, SiepeVerde, Recinzione 1024 × 512; Corteccia 512):
  D sRGB (Compress Without Alpha tranne `Recinzione_D` e `Magnolia_Chioma_D`), N Normalmap senza flip (DirectX), ORM Masks; **LODBias 0**; tutte con
  dati (GetSize = dimensione reale).
- 8 MI nuove: `MI_Viale_{Pin_Intonaco, Pin_Tetto, LatoCitta_Atlas, Fotinia, SiepeVerde, Magnolia_Corteccia}` su `M_Morin_Master_PBR` (`Macro_Int` 0);
  **`MI_Viale_Recinzione`, `MI_Viale_Magnolia_Chioma` su `M_Morin_Master_PBR_Masked`** (two-sided, come `MI_Morin_PinoDomestico_Chioma`).
  Riusate senza modifiche `MI_Molo_Asfalto`, `MI_Molo_Masselli`, `MI_Pav_Terra`, `MI_Pav_Fascia`. Siepi: volumi opachi (texture senza alfa).

### D. Posa (Outliner `Arte/VialeLatoCitta`; singoli duplicati da `Arte_Arredi_Gazebo`, HISM da `Arte_Arredi_Tombini` + `clear_instances`)
233 istanze = 233 righe del CSV: colonne `ue_x/ue_y/ue_z/ue_yaw/scala` (già convertite: Y UE = −Y progetto, yaw UE = −yaw), `Rotator(0, 0, yaw)`.
**Tutto No Collision** (verificato: 0 componenti con collisione nella cartella). Override di materiale svuotati.
- 20 attori singoli `Arte_Viale_<nome CSV>`: Padiglione, PadiglioneAnnesso, Diaz_Imbocco, Parco_Dehors, Semaforo_LatoPin, VarcoZTL, CartelliZTL,
  Centralina_A/_B, PannelloParco, LampioneAngolo, CestinoAngolo, BiciAngolo, DiazAuto_01/_09/_19, DiazFondo_0/_1/_2.
- 14 HISM `Arte_VialeLC_*`: FasciaCitta_Mod19m 9, RecinzioneOgive_Mod4m 51, SiepeFotinia 11, SiepeVerde 34, SiepeBassa 34, Magnolia 11,
  Ombrellone3x3 4, PinoDomestico 5, LatifogliaA 19, LatifogliaB 18, Auto_A_v2_Bianco 7, Auto_B_v2_Argento 5, Auto_B_v2_GrigioScuro 2,
  Auto_C_v2_Nero 2, Auto_C_v2_BluScuro 2.
- `SM_Morin_LampionePastorale` del CSV non esiste in UEFN: usato **`SM_Morin_LampionePastorale_v2`** (quello del Molo Italia).
- **`Viale_DiazFondo_0/1/2` posati** (`SM_Fondale_Palazzo_B/A/C` a Y UE −30600): `Blockout_Fondale_v5` non ha vertici sopra 3 m in
  X −60..70 m, Y 250..360 m (lettura dei vertici della mesh) né collisione a Y 306; nessun altro attore/istanza del fondale in quell'area.

### E. Varco d'andata (intatto)
Teletrasporti `Garibaldi_Teletrasporto_Andata_0/1` (1462 / 1588; −12200), `Garibaldi_Andata_StrisceMagiche` 16 istanze, `Garibaldi_Andata_Scritta`,
`Barriera_LatoCitta_SO` (−1160; −11930), `_RaccordoSO` (1272), `_Parcheggio` (6258), `Garibaldi_Varco_Fondo` (1525; −12438),
`Garibaldi_Teletrasporto_Destinazione`: posizioni invariate. Trace verticali nel varco (X 14-16,5, Y 119-124): solo asfalto dell'incrocio
(+2 cm) e `Blockout_Fondale_v5` (Z 0), nessun asset nuovo. Nessun oggetto del CSV sotto Y 138,75.

### F. Catture (Lit, `r.Streaming.FullyLoadUsedTextures 1`, doppio render, camere = `CAMS` di `viale_lato_citta.py`, yaw UE = −φ)
- `docs/qa/uefn_pin_v1_spawn.png` (1600 × 800, (17; 97; 1,85), φ 90, FOV 80) ↔ `blender_pin_v1_spawn.png`
- `docs/qa/uefn_pin_v1_strisce.png` (1600 × 800, (15,25; 123; 1,72), φ 92) ↔ `blender_pin_v1_strisce.png`
- `docs/qa/uefn_pin_v1_pin.png` (1490 × 715, (20; 128,5; 2,5), φ 87, FOV 108) ↔ `blender_pin_v1_pin.png`
- `docs/qa/uefn_pin_v1_pin_basecolor.png` (BaseColor, dal viale davanti al Pin a 17,5 m): verifica dei materiali.

Confronto: posizioni, orientamenti e scale coincidono con Blender in tutte e tre le viste (semaforo a sbraccio verso il viale, palo ZTL, pannello,
centraline, bici, cestino, lampione, recinzione con ogive, fotinia, siepe bassa, magnolie, pini, platani di Diaz, auto in sosta, Pin con annesso e
ombrelloni). In BaseColor il Pin è salmone con telai bianchi e tetto grigio come in Blender. In Lit la facciata (verso il mare) è in ombra
e scura e le chiome sono molto scure: è la luce globale (sole basso alle spalle del Pin), non toccata. Nessuna correzione necessaria.
Nota (asset preesistente, non toccato): il cartello di precedenza sullo spartitraffico in UEFN si vede grigio dal lato città, in Blender rosso.

### G. Validazione, memoria, crash
- `ValidateAssets` sui 48 asset di `Arte/VialeLatoCitta` + mappa: **49/49 validi, 0 avvisi**.
- `StartSession` (solo per il cook): cook del modulo **v24** completato, poi **UEFN è andato in crash per memoria esaurita** (07:07, "Ran out of
  memory allocating 3,6 MiB… il file di paging è troppo piccolo", thread Background Worker #7) durante `ProjectSizeRequest::GetCookedSizes`.
  Tutto era già salvato: alla riapertura 526 attori, 0 pacchetti sporchi.
- **Memory Calculation** (ricalcolata all'avvio sul cook v24): 26.545.980 → **27.050.665 byte (8,60 %** di 314.572.800), **+504.685 byte**.

### H. Temporanei e problemi aperti
- `_Temp/TMPV_SM_Viale_*_LOD1/2` (28 mesh, nessun referencer): eliminabili con conferma dell'utente. **Fatto il 2026-11-26 (§50.I).**
- `Semaforo_01` è sotto terra, non rimosso: se l'utente vuole, rimuovere l'istanza (conferma). **Rimossa il 2026-11-26 (§50.I).**
- Facciata del Pin e chiome scure in Lit: dipende dalla luce globale (sole basso, poca indiretta), già diagnosticata al §49.J.
- **Regola (orchestratore, dopo il crash): MAI avviare sessioni di gioco/test (StartSession, Play, PIE) dagli agenti: le prove le fa solo l'utente.** Solo catture SceneCapture in editor (Lit/BaseColor/LightingOnly). Dopo il riavvio dell'utente lo stato salvato è stato ricontrollato: 526 attori, 34 attori e 233 istanze in `Arte/VialeLatoCitta`, 48 asset, vetrate nascoste, PlataniA 4 / PlataniB 1, `Semaforo_01` a Z −100000, 0 sezioni LOD su slot sbagliati, 0 pacchetti sporchi.

### I. Pulizia autorizzata (2026-11-26 ~09:25, autorizzazione esplicita dell'utente)
- **Cancellati i 28 temporanei `LaSpezia/_Temp/TMPV_SM_Viale_*_LOD1/2`** (Centralina_A/B, FasciaCitta_Mod19m, Magnolia, Padiglione, PadiglioneAnnesso,
  PaloCartelliZTL, PaloVarcoZTL, PannelloParco, RecinzioneOgive_Mod4m, SemaforoSbraccio, SiepeBassa/Fotinia/Verde_Mod4m). Prima della cancellazione:
  `AssetRegistry.get_referencers` (hard + soft + management) e `find_package_referencers_for_asset` vuoti per tutti e 28; nessun componente
  del livello li usa. 28/28 cancellati, 0 falliti. In `_Temp` restano 68 temporanei di import precedenti (TMPD_, TMPIV2_, TMPMI_, TMPV2_, TMPMC_), non toccati.
- **Rimossa l'istanza `Semaforo_01`** dall'HISM `Arte_Incrocio_Semafori`: controllato prima che l'indice 1 fosse proprio (1700; −13910; −100000),
  yaw −180, scala 1 (originale con Z 15, §50.A). L'HISM ora ha 3 istanze: 0 (1355; −13150; 15) yaw 0, 1 (1695; −13150; 15) yaw −180 (ex
  indice 3, rinumerato dall'HISM), 2 (1320; −12045; 15) yaw 0. Per ripristinare: `add_instance` con (1700; −13910; 15), yaw −180.

### J. Cartello di precedenza: retro grigio verso la passeggiata (corretto 2026-11-26 ~09:22)
- Attore: HISM **`Arte_Incrocio_CartelliPrecedenza`**, istanza 0 (1260; −13135; 15) yaw −90 = `Cartello_Precedenza_00` del CSV incrocio v1;
  mesh `LaSpezia/Arte/Incrocio/SM_Morin_CartelloPrecedenza` (1 slot `MI_Incrocio_Props`, 3 LOD tutti sullo slot 0: slot, UV e texture corretti).
- **Causa: avvolgimento dei triangoli invertito nella mesh.** In `build_cartello_precedenza` (`blender/scripts/morin_incrocio.py`) il triangolo
  frontale (x −0,05, UV "precedenza") ha la normale verso **+X** (verso il palo e il retro) e il retro (x −0,035, UV "retro") verso **−X**. Letto
  in UEFN dalla mesh description: tri 24 (faccia, x −5) e 25 (retro, x −3,5) con normali opposte a quelle attese (riferimento: le facce esterne
  del palo). Con l'istanza a yaw −90 il lato −X locale guarda la passeggiata: da lì la faccia rossa viene scartata dal backface culling e si
  vede il retro grigio; dal lato città si vede la faccia rossa **dietro il palo**. In Blender sembrava giusto perché il viewport/render non scarta
  le facce posteriori. Il cartello d'obbligo a destra (`build_cartello_obbligo`, `reversed(ring)`) ha l'avvolgimento corretto.
- **Correzione in UEFN:** nuova `LaSpezia/Arte/Incrocio/MI_Incrocio_Props_DueFacce` (figlia di `MI_Incrocio_Props`, solo override
  **Two Sided** = vero) assegnata come override di materiale allo slot 0 dell'HISM `Arte_Incrocio_CartelliPrecedenza` (solo questo attore).
  Con due facce vince la geometria più vicina all'osservatore: dalla passeggiata il triangolo rosso-bianco (x −5) davanti al palo, dalla città
  il retro grigio con il palo davanti, come nella realtà. Costo trascurabile (56 tri).
- Catture Lit con Lumen (1280 × 720, FOV 50, camera (1330; −12550; 190) verso (1235; −13135; 215)):
  `docs/qa/uefn_cartello_precedenza_prima.png` (triangolo grigio) e `docs/qa/uefn_cartello_precedenza_dopo.png` (bordo rosso, fondo bianco).
  Controllo dal lato città (scratchpad `cartello_dopo_retro.png`): retro grigio, corretto.
- **Correzione definitiva consigliata (blender-artist):** invertire l'ordine dei vertici di `tri` e `back` nello script, riesportare, reimportare
  la mesh e togliere l'override (poi `MI_Incrocio_Props_DueFacce` si può cancellare con conferma).

## 51. Prova luce schiarita (2026-11-26, prova reversibile, livello NON salvato con la luce modificata)

Scopo: video dell'editor (SceneCapture2D Lit, 1280 × 720, 15 fps) con la luce attuale e con una luce di riempimento più forte, per far
decidere all'utente se schiarire. Nessuna sessione di gioco avviata.

### A. Valori originali (letti prima di toccare qualunque cosa)
La luce globale è comandata **solo** dal device `Luce_OraDelGiorno` (`BP_DaySequenceModifier_Device_C_UAID_F068E322B343471603_1565984562`,
cartella `Luci`), che pilota l'attore transitorio della sequenza giorno `DSA_UEFN_Ch5S1_C_0` (componenti Sun, SkyLight, ExponentialHeightFog,
SkyAtmosphere, VolumetricCloud, 4 PostProcess). Nel livello non ci sono altre luci globali né PostProcessVolume (solo `Luce_Faro_MoloItalia`).

Opzioni del device (valori esatti come stringa, da ripristinare identici):

| Opzione | Valore |
|---|---|
| EnableDuringPhase | Always · DayNightCycleMode FixedTime · DayNightCycleTime 10.820002 · Priority 2000 · PlayRate 1.000000 · Use Volume False |
| OverrideSunlight / EnableSunComponent | True / True |
| **SunlightIntensity** | **8.000000** |
| SunlightColor | (R=1.000000,G=0.860000,B=0.700000,A=1.000000) |
| **SunlightRotationX / Z** | **0.000000 / 20.000000** |
| EnableSunFlare | True |
| OverrideFog / EnableFogComponent | True / True |
| FogDensity · FogHeightFalloff · FogMaxOpacity | 0.007000 · 0.040000 · 0.900000 |
| FogColor | (R=0.450000,G=0.520000,B=0.620000,A=1.000000) |
| FogDirectionalInscatteringColor | (R=0.850000,G=0.620000,B=0.400000,A=1.000000) |
| SecondaryFogDensity / Falloff / Offset | 0.000000 / 0.650000 / 0.000000 |
| SunlightVolumetricScattering | 1.000000 |
| OverrideSkylight / EnableSkylightComponent | True / True |
| **SkylightIntensity** | **1.000000** |
| SkylightColor | (R=1.000000,G=0.920000,B=0.840000,A=1.000000) |
| OverrideSky | False (opzioni del cielo inattive) |
| OverrideClouds | True · CloudLightColor (0,255208 grigio) · CloudLightingBrightness 5 · CloudCoverage 0,3 · CloudOpacity 1 · CloudSpeed 1 · Dir (1; 0) · Size 1 |
| UserDaySequence | None |

Valori effettivi sui componenti della sequenza (in editor, letti da Python):
- **Sun** (DirectionalLight): intensità 8,0, colore (255, 239, 218), rotazione mondo pitch −79,29 · yaw −160 · roll 180, Movable, ombre sì,
  atmosphere sun light sì, indirect 1,5, volumetric scattering 1,0.
- **SkyLight**: intensità 1,0, colore (255, 246, 236), `real_time_capture` True, source `SLS_SPECIFIED_CUBEMAP`
  (`/Game/Packages/Fortress_Sky/SkyLightCaptures/Textures/T_SkyLightCapture_12`), lower hemisphere nero no, indirect 1,0.
- **ExponentialHeightFog**: densità 0,007, falloff 0,04, inscattering (0,45; 0,52; 0,62), max opacity 0,9, start 0, direzionale (0,85; 0,62; 0,40).
- **SkyAtmosphere**: Rayleigh (0,075; 0,315; 1,0) × 0,0435, Mie 0,003, multi scattering 1,0, sky luminance factor (2,10; 2,08; 2,88).
- **PostProcess** (4 componenti unbound): `PostProcess` (prio −10) Histogram, **bias 0,15**, min 0,06, max 1,5, bloom 0,2, toe 0,55;
  `ExposureLowEndPostProcess` (prio −8) Basic, bias 0, min 0,8, max 1,0; `BloomConvoutionHighEndPostProcess` (−6) bloom 0,4;
  `120fpsMotionBlurPostProcess` (−4) nessun override di esposizione. Il device non espone l'esposizione: la compensazione non è regolabile
  senza toccare l'attore transitorio della sequenza (non salvabile), quindi nella prova si usano solo le opzioni del device.

### B. Scoperta: le catture SceneCapture finora erano senza Lumen
Il progetto usa Lumen (`r.DynamicGlobalIlluminationMethod` 1, `r.ReflectionMethod` 1). Uno `SceneCapture2D` senza stato di rendering
persistente **non calcola Lumen**: niente illuminazione indiretta né luce cielo nelle zone in ombra. Prova in LightingOnly con luce cielo ×6:
le facciate in ombra della piazza restavano a luce zero. Con **`capture_component2d.always_persist_rendering_state = True`** (storia temporale
per Lumen) e ~10 catture di riscaldamento sulla stessa inquadratura, la stessa scena con la **luce originale** mostra facciate colorate,
fontana bianca, chiome verdi e il Pin leggibile (confronto in `scratchpad/video/cmp_lumen.png`, non nel repo).
**Quindi la "luce globale scura" dei §49.J e §50.F (Pin e chiome nere, facciate scure) era soprattutto un artefatto della cattura**, non
la luce del gioco. Lo strumento `SceneCaptureToolset.Capture` sembra avere lo stesso limite (cattura di prova uguale a quella senza Lumen).
Regola per le prossime catture/video: SceneCapture2D con `always_persist_rendering_state` True, 10-12 catture di riscaldamento, 2 passate
per fotogramma. Le catture `docs/qa/uefn_pin_v1_*` e `uefn_garibaldi_v4_*` vanno lette con questa riserva.

### C. Video (SceneCapture2D unico + render target unico 1280 × 720, `SCS_FINAL_TONE_CURVE_HDR`, FOV 80, 90 fotogrammi a 15 fps, Lit con Lumen)
Script `luce_video.py` / `luce_set.py` nella scratchpad della sessione. Nascosti nella cattura i device (tranne Acqua V2), spawn pad, PlayerStart
e forzieri. Camera a +170 uu sul suolo (trace verticali, media mobile su ±10 fotogrammi), interpolazione smoothstep.
- **a** `fontana_giro`: arco di 120° (100° → 220°) a 14 m dal centro della fontana (27500; −150000), mira a +170 uu sul centro. Suolo 30000.
- **b** `arrivo_fontana`: da (27300; −146900) a (27450; −148150), cioè 12,6 m dall'arrivo del teletrasporto verso la fontana, mira al centro.
- **c** `spawn_strisce`: da (1700; −9750) a (1560; −11000) (accanto al Player 2 Spawn Pad (1408; −9700), spostato di 3 m per non avere il lampione
  in asse), mira a (1525; −12600; 110) oltre le strisce. Suolo 1-15 uu.
- **d** `strisce_pin_viale`: fermo sulle strisce (1525; −12300), panoramica yaw −150° → −25° (viale verso SO → Pin (3750; −15100) → viale verso NE), pitch −2°.
Video in `docs/video/luce/` (cartella ignorata da git): `luce_attuale_<a..d>_<nome>.mp4`, `luce_schiarita_<a..d>_<nome>.mp4`
(1280 × 720) e `luce_confronto_<a..d>_<nome>.mp4` (2560 × 720, scritte ATTUALE / SCHIARITA). 90 fotogrammi ciascuno.
Una prima serie "attuale" senza Lumen è stata scartata (fotogrammi in scratchpad `senzalumen_attuale_*`).

### D. Luce schiarita (solo per i video, non salvata)
Prove (catture singole, auto-esposizione attiva): luce cielo 2,5 e 6 senza Lumen = nessun guadagno nelle ombre, solo velo azzurro
(l'esposizione automatica compensa); con Lumen: 2,5 schiarisce un po' chiome e ombre ma dà una dominante azzurra all'asfalto; 2,0 con colore
più caldo = effetto minimo. **Valori finali della prova:** `SkylightIntensity` **2.5** (da 1.0), `SkylightColor` **(R=1.0, G=0.88, B=0.76)**
(da 1.0/0.92/0.84, più caldo per togliere la dominante azzurra). Sole, rotazione, nebbia, nuvole invariati. L'esposizione non è esposta dal device.
Effetto: chiome e lato in ombra un po' più chiari e verdi, facciate al sole leggermente più pallide; differenza moderata, non decisiva.

### E. Ripristino
`SkylightIntensity` 1.000000 e `SkylightColor` (R=1.000000,G=0.920000,B=0.840000,A=1.000000) reimpostati; rilette **tutte** le 62 opzioni
del device: identiche alla tabella A; componenti della sequenza: SkyLight 1,0 (255, 246, 236), Sun 8,0 (255, 239, 218), rotazione invariata.
Il pacchetto esterno del device (`__ExternalActors__/LasPezia_Island/4/I8/YS7RUD2FV4XAJUCMZN3Z7R`) era sporco per le modifiche: salvato
**solo quello, con i valori identici agli originali**. Capture temporaneo `TMP_LuceVideoCapture` rimosso, render target rilasciato,
`r.Streaming.FullyLoadUsedTextures` riportato a 0. Attori 526, 0 pacchetti sporchi. Nessuna sessione di gioco avviata.

### F. Luce schiarita applicata (definitiva, 2026-11-26 ~09:18, autorizzazione esplicita dell'utente)
- Device `Luce_OraDelGiorno`: **`SkylightIntensity` 1.000000 → 2.500000**, **`SkylightColor` (R=1.0,G=0.92,B=0.84) → (R=1.0,G=0.88,B=0.76)**
  con `SetClassicDeviceOption`. Rilette tutte le 62 opzioni: cambiate solo queste due (sole 8.0, colore sole, rotazione X 0 / Z 20, orario fisso
  10.82, priorità 2000, nebbia, nuvole identici alla tabella A). Componenti della sequenza dopo `recapture_sky`: SkyLight 2,5 colore (255, 241, 226),
  Sun 8,0 pitch −79,29 yaw −160. Salvato il pacchetto del device (`__ExternalActors__/LasPezia_Island/4/I8/YS7RUD2FV4XAJUCMZN3Z7R`).
- Verifica (SceneCapture2D unico + RT unico 1280 × 720, Lit, `always_persist_rendering_state`, 12 catture di riscaldamento + 2 passate,
  stesse camere dei video §51.C, script `luce_video.py`):
  `docs/qa/uefn_luce_schiarita_pin.png` = percorso d fotogramma 63 (strisce (1525; −12300), yaw −52,5, verso il Pin);
  `docs/qa/uefn_luce_schiarita_piazza.png` = percorso b fotogramma 90 (davanti alla fontana). Confronto con `luce_schiarita_d/b` dei video:
  stessa luce, stesse ombre e colori (differiscono solo le nuvole, che si muovono); leggermente più calda della prova grazie al colore.
- Capture temporaneo `TMP_LuceVideoCapture` rimosso, render target rilasciato, `collect_garbage`, `r.Streaming.FullyLoadUsedTextures` 0.
  Nessuna sessione di gioco avviata. Attori 526, 0 pacchetti sporchi. Validazione: `ValidateAssets` 5/5 (mappa, `SM_Morin_CartelloPrecedenza`,
  `SM_Morin_Semaforo`, `MI_Incrocio_Props`, `MI_Incrocio_Props_DueFacce`) senza errori né avvisi; `EditorValidatorSubsystem` VALID su
  `Luce_OraDelGiorno`, `Arte_Incrocio_Semafori`, `Arte_Incrocio_CartelliPrecedenza`.

## 52. Schermo verde sui Giardini pubblici a SO di Viale Diaz + chat vocale di prossimità (2026-11-26)

Segnalazione dell'utente: attraversando le strisce d'andata, **a sinistra** (X < ~5 m, Y > ~140 m) nella realtà ci sono i Giardini
pubblici, in UEFN si vedevano un piazzale con auto parcheggiate e le scatole bianche del blockout. Decisione dell'utente: niente ricostruzione
dei giardini, **coprire la vista con siepi e alberi**. Nessun attore né istanza cancellati; nessuna sessione di gioco; varco del teletrasporto
e luce non toccati.

### A. Cosa si vedeva (inventario, coordinate UE)
- **4 auto "a pettine" a X −3,2 m** (Y 153-166,5), cioè dentro i giardini, dal CSV `viale_lato_citta.csv` (righe "sosta a pettine sotto i
  platani a ovest di Diaz"): attore `Arte_Viale_DiazAuto_19` e 3 istanze di HISM (sotto).
- **Piazzale in ghiaietto** X −9…0,6, Y 145-172: **fa parte della mesh `SM_Viale_Diaz_Imbocco`** (attore `Arte_Viale_Diaz_Imbocco`, pezzo
  unico con tutta Diaz) → non nascondibile da solo; ora è coperto dallo schermo verde (siepe + risvolto). Correzione definitiva consigliata in
  Blender: togliere la faccia "sosta in ghiaietto" da `build_diaz` (`blender/scripts/viale_lato_citta.py`) e le righe delle auto a X −3,2.
- **Scatole bianche**: la casa a un piano OSM 205837697 (X −39,9…−24,7, Y 152,2-160,5, h 4,55) e altri volumi di `Blockout_Fondale_v5`
  (mesh unica, non nascondibile) → coperti.
- Restano (corrette, sulla carreggiata di Diaz X 6,2 e 12,8): le istanze `Arte_VialeLC_Auto_*` a X 620/1280 e gli attori
  `Arte_Viale_DiazAuto_01` (620; −15530) e `_09` (1280; −16240). Restano anche i platani esistenti dei giardini: `Arte_Incrocio_PlataniA` i0
  (−2116; −14977), i1 (484; −14871), i2 (−1491; −16518) e `Arte_Incrocio_PlataniB` i0 (−920; −15234).

### B. Nascosti (reversibile)
| Oggetto | Tipo | Trasformazione originale (UE, world) | Ora |
|---|---|---|---|
| `Arte_Viale_DiazAuto_19` (`SM_Morin_Auto_A_v2_Rosso`) | attore | (−320; −15840; 30) yaw −2,6 scala 1 | Hidden In Game, componente non visibile, No Collision, Actor Collision off (metodo §14) |
| `Arte_VialeLC_Auto_B_v2_Argento` **i4** | istanza HISM | (−320; −15300; 30) yaw 8,8 scala 1 | Z −100000 |
| `Arte_VialeLC_Auto_C_v2_BluScuro` **i0** | istanza HISM | (−320; −15570; 30) yaw −1,1 scala 1 | Z −100000 |
| `Arte_VialeLC_Auto_C_v2_BluScuro` **i1** | istanza HISM | (−320; −16650; 30) yaw −2,9 scala 1 | Z −100000 |

Ripristino: `update_instance_transform(i, …)` con Z 30; per l'attore riattivare visibilità e Hidden In Game (la collisione era già No Collision).

### C. Schermo verde (Outliner `Arte/GiardiniPubblici`, 5 HISM duplicati da `Arte_VialeLC_*` + `clear_instances`, tutti **No Collision**)
Suolo: trace verticali → `Blockout_Fondale_v5` a Z 0 su tutta la fascia (evitata la casa OSM del blockout, tetto a Z 4,55). Conversione
UE = (100X; −100Y; 100Z), yaw UE = −yaw di progetto. Script di layout in scratchpad (`giardini_layout.py`, seed 52).

| HISM | Asset | Istanze | Posa (coordinate di progetto) |
|---|---|---|---|
| `Arte_GiardiniPubblici_SiepeVerde` | `SM_Viale_SiepeVerde_Mod4m` | **86** | (1) siepe sul bordo del parco **Y 145,4**, X −110 → 0,2, passo 3,85 m, 29 moduli, scala Y 1,10-1,25, **Z 1,15-1,30 (h 1,9-2,2 m)**; (2) risvolto lungo il lato ovest di Diaz **X 0,2** (bordo del marciapiede ovest, X 0,6-5,2, dove stanno i platani a X 3,4), Y 145 → ~199,6, yaw UE −90, 14 moduli, stesse scale; (3) **fascia di arbusti alta dietro** a Y 147,0 (X −109 → −1,6, 29 moduli, passo 3,7) e X −1,6 (Y 147 → ~200, 14 moduli), scala Y 1,3-1,5, Z 1,55-1,85 (**h 2,6-3,1 m**); Z 2,10-2,20 (h 3,5-3,7 m) per i 7 moduli X −38,7…−16,5 davanti alla casa del blockout |
| `Arte_GiardiniPubblici_Magnolia` | `SM_Viale_Magnolia` | **28** | fila anteriore Y ~148,6-151 da X −107,7 a −28,5 (passo ~6 m, 14); riempimento fra i platani esistenti (−15,5; 147,6), (−3,5; 150,5), (−22; 155,5), (−16; 156,8), (−11; 158,5), (−5; 157,5), (−3; 166), (−8,5; 168,5); davanti alla casa (−25; 151) e (−31,5; 151,2); dietro il risvolto su Diaz X ~−4, Y 174-195 (4). Scala 1,0-1,3, yaw casuale |
| `Arte_GiardiniPubblici_LatifogliaA` | `Arte/Alberi/SM_Albero_LatifogliaA` | **6** | fila posteriore Y ~159-166: (−106; 160,4), (−88,5; 160,6), (−70,3; 161), (−51,7; 160,8), (−32,7; 166), (−6,4; 161,7); scala 0,90-1,05 |
| `Arte_GiardiniPubblici_LatifogliaB` | `Arte/Alberi/SM_Albero_LatifogliaB` | **3** | (−95,5; 161,7), (−59,6; 159,7), (−23,5; 166); scala 0,91-1,02 |
| `Arte_GiardiniPubblici_PinoDomestico` | `SM_Morin_PinoDomestico` | **2** | (−79; 161,3), (−42,6; 166); scala 0,88-1,12 |

Totale **125 istanze** (86 moduli di siepe, 39 alberi); nessun asset nuovo (solo riuso). Gli alberi della fila posteriore stanno a ≥ 7 m dai
platani esistenti; dietro la casa del blockout vanno a Y 166. Nessun oggetto sotto Y 145 (marciapiede, ciclabile e varco del teletrasporto liberi).
**Perché la fascia alta:** con la sola siepe da 2 m restava una fessura fra la cima della siepe e la base delle chiome (magnolie da ~2,5-3 m,
latifoglie a tronco nudo fino a ~5 m) da cui si vedevano la casa bianca del blockout e i palazzi in fondo; il secondo gradino di arbusti la
chiude e dà un bordo a due altezze, più naturale di un muro unico. Deroga all'altezza 1,8-2,2 m indicata: solo per la fascia interna.

### D. Catture (SceneCapture2D unico + RT unico 1280 × 720, Lit, `always_persist_rendering_state`, 12 di riscaldamento + 2 passate, FOV 80, occhio +170 uu sul suolo; script `giardini_cap.py` in scratchpad)
- `strisce`: (1525; −12300), yaw −52,5, pitch −2 (= `uefn_luce_schiarita_pin.png`, verso il Pin: invariata, i giardini sono fuori campo);
- `sinistra`: (1525; −12300), yaw −125, pitch 2 (girata verso i giardini);
- `spawn`: (1700; −9750) mira a (1000; −12600; 300).

File: `docs/qa/uefn_giardini_prima_{strisce,sinistra,spawn}.png` e `docs/qa/uefn_giardini_dopo_{strisce,sinistra,spawn}.png`.
Iterazioni (scratchpad `gcap/v1…v5_*`): v1 siepe + 2 file → auto sparite ma fessura con la casa bianca; v2 +8 magnolie; v3 + fascia alta;
v4 +2 magnolie davanti alla casa; v5 fascia a 3,5 m davanti alla casa → a sinistra solo verde (siepe a due gradini + chiome), nessuna auto,
nessun buco evidente. Capture e render target rimossi, `r.Streaming.FullyLoadUsedTextures` 0, `collect_garbage`.

### E. Chat vocale di prossimità (compito aggiuntivo autorizzato dall'utente)
Device `IslandSettings0` (`Device_ExperienceSettings_V2_UEFN_C`, Impostazioni isola), opzioni classiche (`SetClassicDeviceOption`):

| Opzione (nome / nome nel pannello) | Prima | Dopo |
|---|---|---|
| `VoiceChat` / Portata della chat vocale | All (TUTTI) | invariata |
| **`bIsProximityChatEnabled` / Attenua voce** | False (DISABILITATO) | **True (ABILITATO)** |
| `ProximityChatDistanceInMeters` / Distanza del volume completo | 5,0 (inattiva) | **5,0** (5 m = 500 uu, ora attiva) |
| `AdditionalFalloffDistanceInMeters` / Distanza di smorzamento | 35,0 (inattiva) | **25,0** |

Lo smorzamento è una distanza **aggiuntiva** oltre il volume pieno e accetta solo passi di 5 m (0, 5 … 50, 60): per "zero a ~28 m"
si è scelto 25 → **silenzio a 30 m** (5 + 25; l'alternativa 20 darebbe 25 m). Rilette tutte le 287 opzioni: cambiate solo queste due.
Salvato il pacchetto del device (`__ExternalActors__/LasPezia_Island/2/47/NXCDMEI8PZPMRV0QIYLWSC`). Non provata in gioco (la prova la fa l'utente).

### F. Validazione e stato
`ValidateAssets` sulla mappa 1/1 valida, 0 avvisi; `EditorValidatorSubsystem` VALID su `IslandSettings0`, i 5 HISM nuovi,
`Arte_Viale_DiazAuto_19`, `Arte_VialeLC_Auto_B_v2_Argento`, `Arte_VialeLC_Auto_C_v2_BluScuro`. Attori 526 → **531** (+5 HISM).
Salvato dopo ogni passo; 0 pacchetti sporchi alla fine. Memory Calculation non ricalcolata (richiede un avvio, lo fa l'utente): impatto
atteso minimo (nessun asset nuovo).

## 53. Reimport degli asset corretti da blender-artist: arredi Garibaldi, cartelli, Viale Diaz (2026-11-26, pomeriggio)

Sorgenti: `exports/piazza_garibaldi/` (8 asset × LOD0/1/2), `exports/incrocio/` e `exports/parcheggio/` (3 cartelli × LOD0/1/2),
`exports/viale_lato_citta/SM_Viale_Diaz_Imbocco.fbx` (LOD unico); FBX del 26/11 13:16-13:21. Nessun attore né asset cancellato, nessuna
sessione di gioco, luce, varco del teletrasporto e impostazioni dell'isola non toccati. Attori 531 (invariati).

### A. Metodo (§12, stessi percorsi in UEFN: HISM e attori restano collegati)
- 34 temporanei nuovi `LaSpezia/_Temp/TMPFIX53_<asset>_LOD0/1/2` (`StaticMeshToolset.ImportFile`, materiali/texture off, combine on);
  **MI messe sui temporanei per nome di slot prima della copia** (0 slot mancanti), così `reuse_existing_material_slots` non sbaglia.
- Sull'asset esistente: `remove_lods`, `set_lod_from_static_mesh(dest, i, tmp_i, 0, True)` ×3 (×1 per Diaz), `agg_geom` del temporaneo LOD0,
  Use Simple Collision As Complex, Nanite off, soglie 1,0/0,2/0,08 (Diaz 1,0). MinLOD per livello di qualità non toccato.
- Controllo sezione per sezione (slot del temporaneo ↔ slot del dest per nome): **0 sezioni da correggere** con `set_lod_material_slot`.
- **`SM_Garibaldi_Intarsio`: collisione lasciata a 0 convessi** come da §49.B (era stata tolta apposta perché a filo del suolo); l'UCX del
  FBX non è stato copiato.
- **`SM_Viale_Diaz_Imbocco`:** dopo la copia lo slot 4 `M_Pav_Terra` (ultimo, nessuna sezione) è stato tolto da `static_materials`; gli altri
  indici non cambiano. L'attore `Arte_Viale_Diaz_Imbocco` non ha override.

### B. Asset (triangoli letti in UEFN = attesi)
| Asset | Tri LOD0/1/2 | Bbox locale (uu) | Convessi | Slot → MI |
|---|---|---|---|---|
| `Garibaldi/Arredi/SM_Garibaldi_Totem` | 880 / 716 / 44 (prima 880/436/44) | X ±52,5 · Y ±20 · Z 0..229 | 1 | `MI_Garibaldi_Dettagli` |
| `SM_Garibaldi_PaloSegnaletica` | 841 / 404 / 134 | X −66,5..18 · Y −4..6,1 · Z 0..343 | 2 | `MI_Garibaldi_Dettagli`, `MI_Garibaldi_Segnaletica` (sezioni [0,1] in tutti i LOD) |
| `SM_Garibaldi_Targhe_A` | 606 / 293 / 60 | X −24,5..432 · Y 0..4,6 · Z 229,5..432 | 1 | `MI_Garibaldi_Dettagli` |
| `SM_Garibaldi_Bicicletta` | 1148 / 568 / 167 | X ±92,4 · Y ±28 · Z −0,2..111,2 | 1 | idem |
| `SM_Garibaldi_Scooter` | 400 / 194 / 46 | X −91,3..94,3 · Y ±36 · Z 0..135 | 1 | idem |
| `SM_Garibaldi_Moto` | 400 / 200 / 52 | X ±102,2 · Y ±38 · Z 0..103,4 | 1 | idem |
| `SM_Garibaldi_Monopattino` | 316 / 156 / 37 | X ±55,7 · Y ±24 · Z 0..113,5 | 1 | idem |
| `SM_Garibaldi_Intarsio` | 56 / 40 / 28 | X ±130 · Y ±130 · **Z 0,6..1,8** (prima 0,3..0,4: strati a 6/12/18 mm) | 0 | idem |
| `Arte/Incrocio/SM_Morin_CartelloPrecedenza` | 56 / 50 / 14 | X −5..3,2 · Y ±45 · Z 0..294 | 1 | `MI_Incrocio_Props` |
| `Arte/Incrocio/SM_Morin_CartelloObbligoDestra` | 100 / 70 / 28 | X −5..3,2 · Y ±30 · Z 0..229 | 1 | `MI_Incrocio_Props` |
| `Arte/Parcheggio/SM_Morin_CartelloDivieto` | 154 / 94 / 48 | X −5,5..3,6 · Y ±30 · Z 0..270 | 1 | `MI_Morin_Cartelli` |
| `Arte/VialeLatoCitta/SM_Viale_Diaz_Imbocco` | 207 (prima 215) | X −3000..5000 · Y −30300..−13875 · Z −5..30 | 1 | `MI_Molo_Asfalto`, `MI_Molo_Masselli`, `MI_Pav_Fascia`, `MI_Viale_LatoCitta_Atlas` (4 slot, nessuno vuoto) |

### C. Override del cartello di precedenza tolto
HISM `Arte_Incrocio_CartelliPrecedenza` (1 istanza): `override_materials` svuotato → slot 0 = `MI_Incrocio_Props`. `MI_Incrocio_Props_DueFacce`
resta nel progetto senza utilizzatori (cancellabile con conferma).

### D. Catture (SceneCapture2D unico + RT unico 1280 × 720, Lit `SCS_FINAL_TONE_CURVE_HDR`, `always_persist_rendering_state`, 10-12 di riscaldamento + 2)
- `docs/qa/uefn_fix_totem_vicino.png` (3 m, FOV 60) e `uefn_fix_totem_lontano.png` (10 m, FOV 22): "LA SPEZIA / ESTATE IN PIAZZA" e il riquadro
  giallo "CONCERTI AL TRAMONTO" nitidi, nessuno sfarfallio, pannello blu visibile da entrambi i lati. Prova con LOD forzato a 10 m: LOD0 e LOD1
  identici e puliti (forzatura tolta subito, `forced_lod_model` 0). A 10 m con FOV 40 le lettere gialle (~10 px) si sbriciolano: aliasing
  della cattura senza antialiasing temporale, non z-fighting. Oltre ~15 m (soglia 0,08) il LOD2 da 44 tri non ha le scritte (voluto in Blender).
- `uefn_fix_cartello_fronte.png` (camera del §50.J dal lato passeggiata): precedenza bianco con bordo rosso, obbligo a destra blu con freccia.
  `uefn_fix_cartello_retro.png` (dal lato città): retro grigi.
- `uefn_fix_cartelli_altri.png` (due inquadrature affiancate): divieto di sosta (istanza 0 di `Arte_Parcheggio_CartelliDivieto`) blu con bordo e
  barra rossi; obbligo a destra da vicino. Controllati in scratchpad anche i retro del divieto: grigi.
- `uefn_fix_diaz.png`: stessa camera di `uefn_giardini_dopo_sinistra.png` ((1525; −12300; +170), yaw −125, pitch 2, FOV 80): composizione
  identica, asfalto e marciapiedi corretti, nessun piazzale.
- **Riserva sulla luce delle catture:** in questa sessione le catture escono senza illuminazione indiretta (chiome e lati in ombra quasi neri,
  cielo più saturo) anche con 40 catture di riscaldamento, `SCS_FINAL_COLOR_LDR`, viewport realtime acceso (`editor_set_viewport_realtime(True)`)
  e `recapture_sky` sulla SkyLight della sequenza (valori della luce invariati: sole 8,0, cielo 2,5). Confronto con `uefn_luce_schiarita_pin.png`
  (stessa camera): oggi molto più scura. È lo stato di render dell'editor dopo il riavvio, non la luce del gioco: le geometrie e i materiali si leggono.
- Capture e RT rimossi, `collect_garbage`, `r.Streaming.FullyLoadUsedTextures` 0.

### E. Validazione e stato
`ValidateAssets` sui 12 asset + `MI_Incrocio_Props`, `MI_Incrocio_Props_DueFacce` + mappa: **15/15 validi, 0 avvisi**. Salvato dopo ogni passo,
0 pacchetti sporchi. Memory Calculation non ricalcolata (richiede un avvio, lo fa l'utente): impatto trascurabile.

### F. Temporanei e problemi aperti
- ~~34 nuovi `LaSpezia/_Temp/TMPFIX53_*_LOD0/1/2`~~: cancellati (G).
- ~~`MI_Incrocio_Props_DueFacce` senza utilizzatori~~: cancellata (G).
- ~~4 auto nascoste del §52.B~~: rimosse (G).
- Catture senza Lumen in questa sessione (D): da ricontrollare la luce in editor/gioco dall'utente.

### G. Pulizia (2026-11-26, sera, cancellazioni autorizzate esplicitamente dall'utente)
- **Asset:** controllo con l'asset registry (`get_referencers`, riferimenti hard + soft + management) e
  `EditorAssetLibrary.find_package_referencers_for_asset` → **0 referencer** per tutti i 34 `LaSpezia/_Temp/TMPFIX53_*` (StaticMesh) e per
  `LaSpezia/Arte/Incrocio/MI_Incrocio_Props_DueFacce`. Cancellati **35 asset** (34 + 1), nessuna eccezione. Gli altri 68 temporanei di
  `_Temp` non toccati.
- **Auto del §52.B** (individuate per posizione: X −320 e Z −100000 per le istanze, posizione originale per l'attore):
  - attore `Arte_Viale_DiazAuto_19` (−320; −15840; 30), nascosto: **cancellato**;
  - `Arte_VialeLC_Auto_B_v2_Argento`: rimossa l'istanza a (−320; −15300; −100000) (era i4, l'ultima) → **4 istanze**, i0-i3 invariate
    ((620; −19310), (1280; −16780), (1280; −17320), (1280; −18400));
  - `Arte_VialeLC_Auto_C_v2_BluScuro`: rimosse le istanze a (−320; −15570; −100000) e (−320; −16650; −100000) (i0 e i1, le uniche) →
    **HISM vuoto (0 istanze)**; l'attore HISM resta nel livello (cancellarlo richiede una conferma a parte).
  - Indici: nell'Argento nessuno slittamento (tolta l'ultima istanza); nel BluScuro non restano istanze. Gli indici "i4", "i0/i1" del §52.B
    non valgono più: il §52.B resta solo come storico.
- Attori **531 → 530**. `ValidateAssets` sulla mappa 1/1 valida, 0 avvisi; `EditorValidatorSubsystem` VALID sui due HISM. Salvati i 3
  pacchetti di attori esterni toccati, **0 pacchetti sporchi**. Nessuna sessione di gioco.

## 54. Sessione multiplayer aperta (hangout senza fine partita) (2026-11-26, sera)

Richiesta dell'utente: chi entra nell'isola finisce nella sessione condivisa con chi è già dentro, senza fare il gruppo, e la partita
non finisce mai. Toccate **solo** le impostazioni dell'isola. Nessun attore cancellato o aggiunto (530), nessuna sessione di gioco
avviata, nessuna pubblicazione. Chat di prossimità (§52.E: Attenua voce, 5 m + 25 m) invariata.

### A. Lettura completa di `IslandSettings0`
Device `IslandSettings0` (`Device_ExperienceSettings_V2_UEFN_C`, `...LasPezia_Island:PersistentLevel.IslandSettings_0`),
`ListClassicDeviceOptions`: **287 opzioni** lette (dump prima/dopo nello scratchpad della sessione, non versionato). Valori rilevanti:

| Opzione (nome interno / pannello) | Valore prima | Note |
|---|---|---|
| `MaxPlayers` / Giocatori max | 16 | valori ammessi 1-16, 20, 24, 30, 32, 40, 48, 50, 60, 70, 80, 90, 100 (max **100**) |
| `Matchmaking_MinPlayers` / Minimo di giocatori | 1 | 1-100; "si applica solo alle partite pubbliche" |
| `Matchmaking_OvertimePlayerTarget` / Target giocatori fase supplementare | 1 | solo partite pubbliche |
| `Matchmaking_QueueMainDuration` / Durata fase principale coda | 0 s | 0-120 s; solo partite pubbliche |
| `Matchmaking_QueueOvertimeDuration` / Durata fase supplementare coda | 0 s | 0-120 s; solo partite pubbliche |
| `JoinInProgressBehavior` / Comportamento Ingresso in corso | **SpawnDuringNewRound** (GENERAZIONE DURANTE NUOVO ROUND) | con un solo round senza fine chi entrava aspettava un round che non arriva mai |
| `bJoinInProgressAssignedTeamOverride` / Sovrascrivi squadra assegnata durante Ingresso in corso | NO | `JoinInProgressAssignedTeam` = 1 |
| `MMSBackfill` / Riempimento slot giocatori SMM | ABILITATO | il matchmaking riempie gli slot liberi di una sessione in corso |
| `SocialJoining` / Ingresso tramite spazio social | ABILITATO | unirsi a un amico già in partita; "non influenza le partite private" |
| `CreativeMatchmakingPrivacy` / Privacy di matchmaking dell'isola | Public (SOLO PUBBLICHE) | i giocatori non possono scegliere una partita privata: sempre matchmaking pubblico |
| `TeamFillOption` / Opzioni riempimento squadra | MustFill | inattiva (serve Squadre = indice, dimensione ≥ 2) |
| `Teams` / Squadre | **FreeForAll** (TUTTI CONTRO TUTTI) | 102 valori: COOPERATIVA, TUTTI CONTRO TUTTI, PERSONALIZZATA, 2…100 squadre |
| `TeamSize` / Dimensione squadra | Dynamic (DINAMICA) | tooltip: PERSONALIZZATA + DINAMICA blocca il matchmaking (non è il nostro caso) |
| `bAllowFriendlyFire` / Consenti fuoco amico | NO | |
| `TeamRotation` / Rotazione squadra | DISABILITATO | |
| `TotalRounds` / Round totali | 1 | 1-100 |
| `RoundTimeLimit` / Limite di tempo | NESSUNO | |
| `AutoStart` / Avvio automatico | **0** (disattivato) | 0-90 s. Tooltip: disattivato = sui server privati attende l'avvio manuale, sui pubblici conto alla rovescia di **90 s**; "si applica solo alle isole pubblicate" |
| `GameStartCountdown` / Conto alla rovescia avvio del gioco | 0 s | |
| `bForceStartAtMaxPlayers` / Forza inizio con massimo di giocatori | SÌ | `ForceStartDelay` 5 s |
| `bLastStandingEndsGame` / Chi resta in piedi termina la partita | NO | |
| `bAllTeamsMustFinish` / `bEndGameOnMatchPointWin` / `bFastestTimeWin` | NO / NO / DISABILITATO | |
| `GameWinCondition` / Condizione di vittoria partita | MostRoundWins | senza condizioni di fine non scatta |
| `EliminationsToEnd`, `AIEnemyEliminationsToEnd`, `ObjectivesToEnd`, `CollectItemsToEnd`, `StatToEnd` | NO (tutte) | nessuna condizione di fine partita |
| `RoundWinConditionFilter` / Condizione di vittoria del round | NESSUNO | |
| `SpawnLocation` / Luogo di generazione | SpawnPads (PEDANE DI GENERAZIONE) | `SpawnPadSelection` CASUALE |
| `RespawnWaveType` / Tipo di rigenerazione | INDIVIDUALE | `RespawnTime` 1 s |
| `SpawnLimit` / Limite di generazioni | vuoto (illimitato) | `AfterLastSpawnGoTo` = SPETTATORE, mai raggiunto |
| `bOnlyAllowRespawnIfSpawnPadsFound` | NO | |
| `bIsPlayerTriggeredRespawnAllowed` / Consente la rigenerazione manuale | SÌ | |
| `bInvincibility` / Invincibilità | NO | |
| `PickaxeDamagePreset` / Danni del piccone | GIOCATORI E GUARDIE | con squadra unica e fuoco amico NO non colpisce gli altri giocatori |
| `DropAllItemsOverride` / `AllowBuilding` | TIENI / NESSUNO | §47.D |
| `PostGameSpawnLocation` / Luogo di generazione post-partita | AVVIO ISOLA | |

**Device che possono terminare la partita nel livello: nessuno.** Nessun End Game device, Timer, Round Settings, Score Manager né device
Verse (`creative_device`) piazzato. Classi di device presenti: 34 Barriere V2, 9 Personaggi V2 + 1 Generatore di personaggi (NPC),
7 Teletrasporti V2, 8 Acqua V2, 4 Generatori di oggetti V3 (armi/cura del §47), 1 Day Sequence Modifier, 1 Lettore audio, 1 Sequenza
cinematica, 3 pedane di generazione (`BP_Creative_Player_Spawner_Prop_C`, cartella `Device/Spawn`), casse e munizioni (`Tiered_*`).
Pedane: tutte "Sempre", squadra QUALSIASI, Usa come avvio isola SÌ; **`Player 2 Spawn Pad` ha Classe giocatore = CLASSE 4**, mentre
la classe predefinita dell'isola è NESSUNA CLASSE: probabilmente lì non nasce nessuno (si usano le pedane 1 e 3). Non modificata: da
decidere con l'utente (portarla a QUALSIASI).

### B. Modifiche (`SetClassicDeviceOption`)
| Opzione (nome interno / pannello) | Prima | Dopo |
|---|---|---|
| `JoinInProgressBehavior` / Comportamento Ingresso in corso | SpawnDuringNewRound (GENERAZIONE DURANTE NUOVO ROUND) | **SpawnImmediately (GENERAZIONE IMMEDIATA)** |
| `Teams` / Squadre | (TeamType=FreeForAll,TeamIndex=1) TUTTI CONTRO TUTTI | **(TeamType=Cooperative,TeamIndex=1) COOPERATIVA**: tutti nella stessa squadra |
| `AutoStart` / Avvio automatico | 0 (disattivato → 90 s sui server pubblici) | **1 s** |

Restano come erano perché già adatte: `MaxPlayers` 16, `Matchmaking_MinPlayers` 1, `MMSBackfill` e `SocialJoining` ABILITATO, privacy
SOLO PUBBLICHE, `TotalRounds` 1, `RoundTimeLimit` NESSUNO, tutte le condizioni di fine NO, `bAllowFriendlyFire` NO (con la squadra unica
= niente danni fra giocatori), respawn individuale 1 s illimitato sulle pedane. Rilette le 287 opzioni dopo: cambiate solo queste 3;
`TeamSize` resta DINAMICA (irrilevante con COOPERATIVA). Per tornare indietro: `Teams` = `(TeamType=FreeForAll,TeamIndex=1)`,
`JoinInProgressBehavior` = `SpawnDuringNewRound`, `AutoStart` = `0`.

Scelte motivate:
- **Giocatori max 16 (invariato).** Il massimo ammesso è 100. Non alzato senza una prova di prestazioni (livello denso: 530 attori, NPC,
  texture 2-4K) che qui non si può fare; con poco traffico 16 bastano. Se l'utente vuole di più: 20, 24, 32 … (valori ammessi).
- **Squadre COOPERATIVA** invece di "tutti contro tutti": un'unica squadra, quindi niente danni tra giocatori (fuoco amico NO, anche il
  piccone). Guardie/NPC ostili, armi del §47 e danni da caduta restano. Non esiste un'opzione "PvP off" separata; `bInvincibility` non toccata.
- **Avvio automatico 1 s**: la partita parte subito anche con un solo giocatore; da lì chi arriva entra "in corso" e nasce subito.

### C. Cosa NON si controlla dall'editor
- Matchmaking, riempimento (`MMSBackfill`), opzioni `Matchmaking_*` e `AutoStart` valgono **solo sull'isola pubblicata / partite pubbliche**
  (fonte: tooltip delle opzioni, "si applica solo alle partite pubbliche", "si applica solo alle isole pubblicate"; `SocialJoining`: "non
  influenza le partite private"). Le sessioni di modifica e le versioni private / codici di prova non uniscono sconosciuti: ci entrano solo
  i membri del team e gli invitati (conoscenza generale di UEFN, non trovata nella documentazione interna del progetto).
- Quanti giocatori si incontrano dipende dal traffico e dalla regione di matchmaking: il servizio apre un nuovo server quando uno è pieno,
  e giocatori di regioni diverse finiscono su server diversi.
- Quanto resta acceso un server (vuoto o pieno) lo decide Epic, non le impostazioni dell'isola.
- Non provato in gioco (divieto di avvio): la prova la fa l'utente, idealmente sull'isola pubblicata con due account.

### D. Validazione e stato
Salvato il pacchetto del device (`__ExternalActors__/LasPezia_Island/2/47/NXCDMEI8PZPMRV0QIYLWSC`), **0 pacchetti sporchi**.
`ValidateAssets` sulla mappa 1/1 valida, 0 errori, 0 avvisi; `EditorValidatorSubsystem` (MANUAL) su `IslandSettings0`: VALID. Attori 530.

### E. PvP tra giocatori: Squadre di nuovo TUTTI CONTRO TUTTI (2026-11-27)
Decisione dell'utente 2026-11-27: **PvP sì**. Su `IslandSettings0` cambiata **solo** `Teams`:
`(TeamType=Cooperative,TeamIndex=1)` COOPERATIVA → **`(TeamType=FreeForAll,TeamIndex=1)` TUTTI CONTRO TUTTI** (ogni giocatore
è nemico di tutti gli altri, quindi i danni fra giocatori valgono senza bisogno del fuoco amico). Restano `JoinInProgressBehavior` =
SpawnImmediately, `AutoStart` = 1 s, chat di prossimità (Attenua voce, smorzamento 25 m) e tutto il resto. Rilette le 287 opzioni prima
e dopo: l'unica differenza (valore o stato attivo) è `Teams`.

Opzioni che riguardano il danno fra giocatori (lette, **nessuna cambiata**; nessuna impedisce il PvP):

| Opzione (nome interno / pannello) | Valore | Effetto sul PvP |
|---|---|---|
| `bInvincibility` / Invincibilità | NO | i giocatori possono subire danni |
| `bInvincibilityEnabled` / Invincibilità (sezione Modalità Modifica) | NO | solo modalità modifica |
| `bAllowFriendlyFire` / Consenti fuoco amico | NO | irrilevante con TUTTI CONTRO TUTTI (non ci sono compagni) |
| `PickaxeDamagePreset` / Danni del piccone | GIOCATORI E GUARDIE | il piccone colpisce i giocatori... |
| `Enabled` / Inizia con un piccone | **NO** | ...ma i giocatori **non nascono col piccone**: il PvP passa dalle armi dei Generatori di oggetti V3 e delle casse (§47). Per il PvP a mani nude andrebbe portato a SÌ (non toccato, da decidere con l'utente) |
| `WeaponQueryIndex` / Filtro arma danneggia l'utilizzatore | TUTTI | |
| `DamageToDeal` / Danno a sé all'impatto | 0 | |
| `MaxHealth` / `StartingHealthPercentage` | 100 / 100 % | |
| `StartingShieldPercentage` / `MaxShields` | NESSUNO SCUDO / 100 | si parte senza scudo |
| `AllowHealthRecharge` / `AllowShieldRecharge` | NO / NO | niente rigenerazione automatica |
| `HealthSiphonValue` / Salute guadagnata all'eliminazione | 0 | |
| `DropAllItemsOverride` / Oggetti giocatori eliminati | TIENI | chi viene eliminato non perde le armi |
| `EliminationsToEnd` / Eliminazioni per finire | NO | le eliminazioni non chiudono la partita |
| `StatMultiplier` / Punteggio eliminazione | 0 | le eliminazioni non danno punti |
| `bShouldDisplayKillFeed` / Mostra Feed eliminazioni | SÌ | |
| `bFallDamageV2` / Danni da caduta | SÌ, ma opzione non attiva (nascosta da altre impostazioni) | non riguarda il PvP |
| `RespawnWaveType` / `RespawnTime` | INDIVIDUALE / 1 s, illimitato | chi viene eliminato rinasce subito sulle pedane |

Salvato il pacchetto del device (`__ExternalActors__/LasPezia_Island/2/47/NXCDMEI8PZPMRV0QIYLWSC`), **0 pacchetti sporchi**.
`ValidateAssets` sulla mappa 1/1 valida, 0 errori, 0 avvisi; `EditorValidatorSubsystem` (MANUAL) su `IslandSettings0`: VALID. Attori 530.
Nessuna sessione avviata: la prova del PvP la fa l'utente (servono due giocatori). Per tornare alla cooperativa:
`Teams` = `(TeamType=Cooperative,TeamIndex=1)`.

### F. Piccone, giocatori max 32, pedana 2 (2026-11-27, l'utente ha detto "sì a tutto")
`SetClassicDeviceOption` su `IslandSettings0` e sulla pedana; 287 opzioni rilette prima e dopo: cambiate **solo** queste due.

| Device / opzione (nome interno / pannello) | Prima | Dopo |
|---|---|---|
| `IslandSettings0` · `Enabled` / Inizia con un piccone | NO | **SÌ** |
| `IslandSettings0` · `MaxPlayers` / Giocatori max | 16 | **32** (valore ammesso; scelta prudente: livello denso, prestazioni non misurabili da qui) |
| `Player 2 Spawn Pad` · `PlayerClass` / Classe giocatore | `(ClassType=ClassSlot,ClassSlot=4)` CLASSE 4 | **`(ClassType=Any,ClassSlot=1)` QUALSIASI** |

- `PickaxeDamagePreset` resta **GIOCATORI E GUARDIE** (non toccato): col piccone in mano e TUTTI CONTRO TUTTI ci si colpisce anche a mani nude.
- Pedane 1 e 3: già **QUALSIASI** (classe e squadra); tutte e tre: Sempre, squadra QUALSIASI, Usa come avvio isola SÌ, visibili in gioco.
- **Nessun conflitto con 32 giocatori:** `Teams` TUTTI CONTRO TUTTI e `TeamSize` DINAMICA (nessuna dimensione fissa di squadra),
  `TeamFillOption` inattiva, `Matchmaking_MinPlayers` 1 e `Matchmaking_OvertimePlayerTarget` 1 (≤ 32), `bForceStartAtMaxPlayers` SÌ con
  ritardo 5 s (scatta solo a 32), `JoinInProgressBehavior` GENERAZIONE IMMEDIATA, `MMSBackfill` ABILITATO, `AutoStart` 1 s. Il limite
  massimo dell'opzione è 100.
- Da tenere d'occhio: con 32 giocatori e 3 pedane a 3 m l'una dall'altra più giocatori nascono nello stesso punto (Fortnite li sposta);
  se in gioco si incastrano, aggiungere pedane nella fascia palme (non fatto, non richiesto).
- Per tornare indietro: `Enabled` = `False`, `MaxPlayers` = `16`, pedana 2 `PlayerClass` = `(ClassType=ClassSlot,ClassSlot=4)`.
- Salvati i pacchetti di `IslandSettings0` (`__ExternalActors__/LasPezia_Island/2/47/NXCDMEI8PZPMRV0QIYLWSC`) e della pedana 2; validazione nel §55.E.

## 55. Casse e munizioni per il PvP tutti contro tutti (2026-11-27)

Richiesta dell'utente: più casse e munizioni in tutta la mappa. **27 attori nuovi**, tutti nella cartella Outliner **`Gioco/Casse`**. Nessun attore
preesistente toccato o cancellato (le 11 casse del §48 in `Combattimento/Casse` e il `Test_Forziere` del §47 restano dove sono). Nessuna sessione
di gioco, nessuna pubblicazione, nessun commit. Attori nel livello 530 → **557**.

### A. Classi usate
- **Forziere:** `Tiered_Chest_Athena_C` (bottino casuale delle tabelle di Fortnite), duplicato di `Forziere_01_FiancoPanchina`.
- **Cassa di munizioni:** `Tiered_Ammo_Athena_C` (munizioni casuali), duplicato di `Munizioni_01_FiancoPanchina`. Entrambe le classi vengono
  dal playset `PID_019_PG_Props_S_Loot` ("Galleria forziere e munizioni", §47.C/§48.B); nel catalogo dei device non c'è un device "cassa
  munizioni" a sé (`ListDeviceAssets` con Ammo/Chest/Munizion: solo il playset).
- **Generatori di munizioni:** Generatore oggetti (`Device_ItemSpawner_V3_C`, creato da `PlaceDevice` passando la definizione dell'oggetto, come le armi
  del §47) con `/Game/Athena/Items/Ammo/AthenaAmmoDataBulletsMedium` (medie, fucile d'assalto), `AthenaAmmoDataShells` (cartucce, pompa),
  `AthenaAmmoDataBulletsLight` (leggere, pistola). Riferimento verificato nei file OFPA salvati. Prima comparsa **0 s**, rigenerazione **15 s**
  (come le armi), base visibile, abilitati all'avvio. Esistono anche `AthenaAmmoDataBulletsHeavy`, `AthenaAmmoDataRockets`, `AthenaAmmoDataEnergyCell` (non usati).

### B. Metodo di posa
- Coordinate UE (X avanti, Y destra); progetto = (X/100; −Y/100). Piazza Garibaldi: UE = (27500 + 100X, −150000 − 100Y, 30000 + 100Z).
- Ogni punto: trace verticale (canale Visibility) dall'alto → Z del suolo; 9 trace a ±70 uu (dislivello ≤ 4 uu, normale verticale); box di
  ingombro 180 × 180 × 150 uu sopra il suolo libero; distanza da pedane, teletrasporti, NPC e casse esistenti; per la piazza trace orizzontale
  dal centro (punto sul lato della piazza, non dietro le facciate). Scartati e spostati: 2 punti sulle aiuole di bosso (Blocco 1), 1 sul gradino
  del marciapiede del Molo Italia, 1 a 3,6 m dal medikit del §47, 1 sotto la rampa del ponte chiuso dal pianerottolo di Mirabello, 3 punti della
  piazza che risultavano dietro le facciate C, H ed E.
- Corsia del camminamento (Y progetto 80-89, UE −8000..−8900) sempre libera: le casse della passeggiata stanno nel varco centrale della fascia
  palme (UE Y −9610, fra le coppie di palme) o sul prato dei Giardini a Mare (UE Y −10450..−10800), dentro le barriere lato città (UE Y ≈ −11930).
- Duplicazione e posa in una transazione (`duplicate_actor` + `set_actor_location_and_rotation`, `Rotator(roll, pitch, yaw)`): yaw riletti tutti
  uguali a quelli chiesti; i generatori da `PlaceDevice` hanno rispettato lo yaw 90.

### C. Tabella (Outliner `Gioco/Casse`)
| Etichetta | Classe | Posizione UE (X, Y, Z) | Yaw | Suolo / note |
|---|---|---|---|---|
| `Cassa_Passeggiata_01` | `Tiered_Chest_Athena_C` | (24840, −9610, 15) | 90 | `Arte_Pav_FasciaPalme_8m`, varco fra le palme, X 248 m |
| `Cassa_Passeggiata_02` | `Tiered_Chest_Athena_C` | (35240, −9610, 15) | 90 | `Arte_B2_Pav_FasciaPalme_8m`, X 352 m |
| `Cassa_Passeggiata_03` | `Tiered_Chest_Athena_C` | (45640, −9610, 15) | 90 | idem, X 456 m |
| `Cassa_Ponte_01` | `Tiered_Chest_Athena_C` | (−900, 1500, 0) | 0 | `Blockout_Passeggiata_v5`, testata lato passeggiata, molo d'accesso a sinistra della rampa |
| `Cassa_Imbarco_01` | `Tiered_Chest_Athena_C` | (7150, −6000, −34) | 90 | `Arte_Imbarco_Pontile_Imbarco_v2`, pontile dell'imbarco battelli, ~8 m dalla punta |
| `Cassa_MoloItalia_01` | `Tiered_Chest_Athena_C` | (61700, 25300, 0) | −45 | `Arte_B3_Suolo`, secondo braccio, fra la svolta e il faro |
| `Cassa_Garibaldi_01` | `Tiered_Chest_Athena_C` | (27500, −152500, 30000) | 90 | `Garibaldi_Suolo`, davanti ai portici del palazzo G ("Banca del Salvadanaio"), guarda la fontana |
| `Cassa_Garibaldi_02` | `Tiered_Chest_Athena_C` | (28434, −148039, 30000) | −115,5 | idem, davanti alla facciata A, guarda la fontana |
| `Munizioni_Passeggiata_01` | `Tiered_Ammo_Athena_C` | (14500, −10450, 8) | 90 | `Arte_Viale_Prato`, Giardini a Mare |
| `Munizioni_Passeggiata_02` | `Tiered_Ammo_Athena_C` | (22000, −10700, 8) | 90 | idem |
| `Munizioni_Passeggiata_03` | `Tiered_Ammo_Athena_C` | (30440, −10800, 8) | 90 | `Arte_B2_Morin_Prato_Giardini_B2` |
| `Munizioni_Passeggiata_04` | `Tiered_Ammo_Athena_C` | (40000, −10800, 8) | 90 | idem |
| `Munizioni_Passeggiata_05` | `Tiered_Ammo_Athena_C` | (50000, −10800, 8) | 90 | idem |
| `Munizioni_Spawn_01` | `Tiered_Ammo_Athena_C` | (3240, −9610, 15) | 90 | `Arte_Pav_FasciaPalme_8m`, 18 m dalle pedane, 8 m oltre il teletrasporto del §48.E |
| `Munizioni_Ponte_01` | `Tiered_Ammo_Athena_C` | (700, 1500, 0) | 180 | `Blockout_Passeggiata_v5`, testata lato passeggiata, a destra della rampa |
| `Munizioni_Ponte_02` | `Tiered_Ammo_Athena_C` | (−1300, 18900, 0) | 90 | `Arte_Mirabello_Suolo`, testata Mirabello, subito oltre il pianerottolo |
| `Munizioni_Mirabello_01` | `Tiered_Ammo_Athena_C` | (600, 18700, 0) | 180 | `Arte_Mirabello_Suolo`, piazzale |
| `Munizioni_Imbarco_01` | `Tiered_Ammo_Athena_C` | (6000, −9600, 15) | 90 | fascia palme di fronte alla biglietteria |
| `Munizioni_MoloItalia_01` | `Tiered_Ammo_Athena_C` | (56250, 3100, 0) | 0 | `Arte_B3_Suolo`, zona di combattimento del §47, ~6 m oltre il medikit |
| `Munizioni_MoloItalia_02` | `Tiered_Ammo_Athena_C` | (56800, 14000, 0) | 180 | primo braccio, a metà |
| `Munizioni_MoloItalia_03` | `Tiered_Ammo_Athena_C` | (64500, 29600, 12) | −45 | secondo braccio, sul marciapiede (Z 12), 29 m dal forziere del faro |
| `Munizioni_Garibaldi_01` | `Tiered_Ammo_Athena_C` | (26290, −152000, 30000) | 58,8 | davanti alla facciata F (farmacia), guarda la fontana |
| `Munizioni_Garibaldi_02` | `Tiered_Ammo_Athena_C` | (29725, −152000, 30000) | 138 | davanti alla facciata H |
| `Munizioni_Garibaldi_03` | `Tiered_Ammo_Athena_C` | (25574, −148664, 30000) | −34,7 | lato ovest, verso lo sbocco del Viale |
| `MunizioniGen_MoloItalia_Medie` | `Device_ItemSpawner_V3_C` (`AthenaAmmoDataBulletsMedium`) | (56700, 1550, 0) | 90 | accanto a `Test_Arma_FucileAssalto` |
| `MunizioniGen_MoloItalia_Cartucce` | `Device_ItemSpawner_V3_C` (`AthenaAmmoDataShells`) | (56700, 1850, 0) | 90 | accanto a `Test_Arma_FucilePompa` |
| `MunizioniGen_MoloItalia_Leggere` | `Device_ItemSpawner_V3_C` (`AthenaAmmoDataBulletsLight`) | (56700, 2150, 0) | 90 | accanto a `Test_Arma_Pistola` |

**Totali nel livello:** 17 forzieri (8 nuovi + 8 del §48 + `Test_Forziere`) e 19 casse di munizioni (16 nuove + 3 del §48), più 3 generatori di
munizioni e i 4 generatori arma/cura del §47.

### D. Catture (SceneCapture2D unico + render target unico 1280 × 720, Lit `SCS_FINAL_TONE_CURVE_HDR`, `always_persist_rendering_state`, 10 di riscaldamento + 2; rimossi alla fine)
- `docs/qa/uefn_casse_passeggiata.png`: dal camminamento, `Cassa_Passeggiata_02` nel varco fra le palme, corsia libera.
- `docs/qa/uefn_casse_piazza.png`: `Cassa_Garibaldi_01` davanti ai portici del palazzo G, `Munizioni_Garibaldi_01` davanti alla farmacia.
- `docs/qa/uefn_casse_molo.png`: zona del §47; a sinistra i 3 generatori di munizioni (anteprima dei proiettili), al centro le armi, a destra il forziere.

### E. Salvataggio e validazione
- `save_dirty_packages(True, True)`: 31 pacchetti (27 attori nuovi, `IslandSettings0`, pedana 2, 2 oggetti esterni), poi **0 pacchetti sporchi**.
  Nota: `save_dirty_packages(False, True)` salva solo i pacchetti di contenuto, non gli OFPA degli attori (sono pacchetti di mappa).
- `ValidateAssets` sulla mappa: 1/1 valida, 0 errori, 0 avvisi. `EditorValidatorSubsystem` (MANUAL) sui 27 attori nuovi + `IslandSettings0` +
  `Player 2 Spawn Pad`: **29/29 VALID**.

### F. Da provare in sessione (utente)
1. Si nasce col piccone e lo si usa contro un altro giocatore?
2. Le casse si aprono tutte? In particolare `Cassa_Imbarco_01` sul pontile (Z −34) e `Munizioni_MoloItalia_03` sul marciapiede.
3. I generatori del Molo danno munizioni (medie, cartucce, leggere) subito e dopo 15 s?
4. Con molti giocatori: prestazioni, spawn sovrapposti sulle 3 pedane.

### G. Upload di una versione privata dagli strumenti (controllo solo in lettura, nulla eseguito)
Nessun tool di `unreal-mcp` né funzione dell'API Python di UEFN crea o carica una **versione privata** ("Carica su server privato") né pubblica l'isola.
Trovati solo, e **non chiamati**:
- `ValkyrieFortniteToolset.SessionToolset.StartSession` (parametri facoltativi `location`, `rotation`; "Upload the open project and launch a
  play-in-client session"): è **Avvia sessione** (carica il progetto sul server di modifica e avvia il client), vietato dall'utente, non una
  versione privata. Nello stesso toolset `PushChanges` (`bVerseOnly`) rimanda le modifiche a una sessione già connessa.
- `ValkyrieEditor.ValkyrieRevisionControl.CheckIn` (`description`): registra le modifiche su Lore/Perforce (controllo di revisione), non sull'isola.
- API Python: solo la struttura `CreativePublishOptions` (`user_title`, `user_description`, `description_tags`, `activate_link`, `clear_persistent_data`,
  `use_legacy_publish`) e utilità di gioco (`FortCreativeMyIslandUtils.can_publish`, `get_creator_portal_publish_url`), senza una funzione che le usi.
La versione privata si crea solo dall'interfaccia di UEFN (menu di pubblicazione / Creator Portal), a mano dall'utente.

## 56. NPC passanti, poche guardie nemiche, messaggio di benvenuto, inventario veicoli (2026-11-27)

Richieste dell'utente: "aggiungere qualche NPC e qualche NPC nemico (non tanti)", "si possono aggiungere dei veicoli?" (solo inventario e
proposte, **niente piazzato**) e un messaggio di benvenuto del creatore. Nessun attore preesistente toccato o cancellato, nessuna sessione di
gioco avviata, nessuna pubblicazione. Attori nel livello 557 → **583** (+26). Coordinate UE (X avanti, Y destra); progetto = (X/100; −Y/100).
Stato di partenza verificato: nel livello **non c'erano guardie** (i 4 generatori del §48 e il percorso di pattuglia erano stati cancellati il
2026-11-21 su richiesta dell'utente, `docs/decisioni.md`); restavano i 9 Personaggi fermi di `NPC/Popolamento` e `NPC_Prova_Generatore_00` (spento).

### A. Passanti (Generatore di PNG + NPC Character Definition)
Asset nuovi in `LaSpezia/NPC/` (`NPCCharacterDefinition`, creati con `NPCCharacterDefinitionFactory`): `NPCDef_Passante_GiardiniA`, `_GiardiniB`,
`_Garibaldi_1`, `_Garibaldi_2`, `_Mirabello`. Tutti: tipo **Personalizzato** (`CharacterType_Custom`), comportamento **predefinito**
(`CharacterModifier_DefaultBehavior`, `canSwim` NO), modificatori: Estetica (costume Fortnite fisso), Salute **`isVulnerable` NO** (invulnerabili:
sono arredo vivo, non bersagli), Squadra **Neutra** (`teamOption` Neutral: né alleati né nemici di giocatori e guardie). Nessuna arma.

| Attore (Outliner `NPC/Passanti`) | Classe | Posizione UE | Yaw | Definizione / costume |
|---|---|---|---|---|
| `NPC_Passante_GiardiniA` | `Device_CharacterSpawner_C` (`PID_Device_AISpawner_Character`) | (12250, −9610, 15) varco fra i filari di palme, X 122 m | 0 | `CID_A_119_..._M_Golf` |
| `NPC_Passante_GiardiniB` | idem | (32000, −9610, 15), X 320 m | 180 | `CID_801_..._F_GolfSummer` |
| `NPC_Passante_Garibaldi_1` | idem | (27844, −149169, 30000), 9 m a NE della fontana | 180 | `CID_A_455_..._F_SummerStride` |
| `NPC_Passante_Garibaldi_2` | idem | (27156, −150831, 30000), 9 m a SO della fontana | 0 | `CID_A_120_..._M_Golf_B` |
| `NPC_Passante_Mirabello` | idem | (400, 19050, 0), piazzale di Mirabello, corsia libera fra le auto e il pianerottolo | 180 | `CID_826_..._M_FloatillaCaptain` |

Opzioni dei 5 generatori: Contatore 1, generazioni infinite SÌ con timer **30 s** (se un passante sparisce ne torna uno, mai più di 1 per
generatore), non attraverso i muri, luogo del dispositivo SÌ, abilitato all'avvio SÌ, genera quando abilitato SÌ. Lo yaw è stato riletto e
corretto con `set_actor_location_and_rotation` dopo `PlaceDevice`. Suoli verificati con trace: fascia palme Z 15, piazza Z 30000, Mirabello Z 0,
tutti con `CanEverAffectNavigation` = true.

**Percorsi di pattuglia (non usati dai passanti).** Ho prima dato ai passanti un modificatore Percorso di pattuglia e piazzato 18 nodi
`PID_CP_Devices_AIPatrolPath` (`NPC/Passanti/Percorsi`, `NPC_Percorso_<zona>_NN`: Giardini_A 3 nodi a Y −9610 da X 90 a 155 m, avanti e indietro,
gruppo 21; Giardini_B 3 nodi a Y −9610 da X 295 a 345 m, gruppo 22; Garibaldi 8 nodi a ottagono di raggio 9 m intorno alla fontana, circuito,
gruppo 23; Mirabello 4 nodi a rettangolo X −17..4 m · Y 190,5..202 m, circuito, gruppo 25; `patrolPathIndex` = gruppo, `patrolPathPointIndex` 0..n).
**`ValidateAssets` ha respinto le definizioni**: "Modificatori non supportati del tipo `CharacterModifier_PatrolPath_C` per l'identità
`CharacterType_Custom_C`" (il percorso vale solo per le guardie). Tolto il modificatore, le 5 definizioni sono valide. I 18 nodi restano piazzati
(innocui senza IA assegnata; ogni segmento controllato con sweep: nessun ostacolo) per un eventuale `npc_behavior` in Verse (verse-dev:
`NavigateTo` da nodo a nodo); si possono cancellare con conferma. Il percorso B era prima a Y −10200: lo sweep basso ha trovato la fila di
`Arte_B2_Giardini_Morin_PanchinaLunga_Mod` a Y −10118 e l'ho spostato a Y −9610 (anche il generatore).

**Comportamento atteso (da verificare in gioco; in editor non si anima nulla):** il PNG personalizzato col comportamento predefinito gira da sé
intorno al punto di generazione. Il raggio non è un'opzione né del generatore né della definizione (esiste solo `canSwim`, NO), quindi **non è
garantito** che resti nella zona: navmesh e `canSwim` NO dovrebbero tenerlo fuori dall'acqua, ma può finire sulla corsia o lontano. Se in gioco
stanno fermi o si allontanano troppo, le alternative sono (1) un `npc_behavior` Verse con passeggiata fra i nodi già posati, (2) Personaggi
fermi come quelli del §48.

### B. Guardie nemiche (Generatore di guardie, `Gioco/Nemici`)
| Attore | Classe | Posizione UE | Yaw | Guardie |
|---|---|---|---|---|
| `Nemici_Guardie_MoloItalia` | `Device_GuardSpawner_V2_C` (`PID_Device_GuardSpawner_V2`) | (56450, 8000, 0), primo braccio del Molo Italia, 61 m oltre armi e forziere del §47 | −90 (verso la radice) | 3 |
| `Nemici_Guardie_MoloItalia_Faro` | idem | (63300, 27200, 0), secondo braccio, ~50 m prima del faro | −135 | 2 |

Opzioni (uguali salvo dove indicato): tipo **OMBRE**, squadra **ANIMALI SELVATICI E CREATURE** (ostile a tutti i giocatori in TUTTI CONTRO TUTTI),
contatore **3 / 2** (5 guardie al massimo in tutto), generazioni infinite SÌ con **timer 90 s** (una guardia eliminata viene sostituita dopo ~90 s,
non subito), raggio di generazione 6 / 5 m (`UseDeviceSpawnLocation` NO), non attraverso i muri, pattuglia SÌ entro **20 / 12 m** dal generatore,
raggio visivo **40 m** solo se ignare, propagazione dell'allerta SÌ, precisione **MODERATA**, salute 100, scudo 0, barra della salute SÌ,
lasciano l'inventario, abilitati all'avvio, non assoldabili. L'arma dipende dal tipo (Ombre). Distanza dallo spawn (X 17 m): ~340 m a piedi;
nessuna guardia su passeggiata, Mirabello o piazza (lì ci sono i passanti). Il braccio del faro è largo ~25 m con la scogliera sul lato NO: 12 m di
pattuglia restano sul suolo `Arte_B3_Suolo` (trace a passo 2,5 m).
Da verificare in gioco: se col timer a 90 s le prime guardie compaiono subito all'avvio o dopo il primo intervallo (le opzioni non lo dicono).
Per spegnerle senza cancellare: `EnabledAtGameStart` DISATTIVATO.

### C. Messaggio di benvenuto (`Device/UI`)
`UI_Benvenuto_Popup`, Finestra di dialogo popup (`Device_PopUpDialog_V2_C`, `PID_Device_PopupDialog`) a (1100, −10600, −300) (sotto il suolo, non
si vede). Opzioni: Titolo "Benvenuti nella perla sul mare!" (31 caratteri, limite 32); Descrizione "Rispetta gli altri giocatori e sostienimi con
un like e un segui! Ogni settimana arriva un aggiornamento con un nuovo pezzo della città e tante attività." (limite 350); 1 PULSANTE "OK",
pulsante Indietro = PULSANTE 1; **Visualizzazione automatica = AVVIO DEL GIOCO**; timeout SÌ **10 s** con conto alla rovescia; sfondo non
oscurato; abilitato SEMPRE, squadra e classe QUALSIASI.
**Nessun collegamento alle pedane**: il tooltip di Visualizzazione automatica dice "mostra il messaggio di dialogo per tutti i giocatori validi
quando i giocatori entrano in questa fase. Inoltre, mostra per i giocatori che si uniscono nel corso della fase". Quindi compare una volta
all'avvio della partita e una volta a chi entra dopo (ingresso in corso), **non** a ogni rinascita. Un collegamento "On Player Spawned → Show"
lo avrebbe mostrato dopo ogni morte (respawn di 1 s, molto invasivo) e senza Verse non c'è modo di filtrare "solo il primo spawn".
Da verificare in gioco con due giocatori (il secondo entra a partita iniziata).

### D. Inventario dei veicoli (catalogo `ListDeviceAssets` + `Fortnite.digest.verse`; **nessuno piazzato**)
| Device (catalogo) | Classe Verse | Mezzo |
|---|---|---|
| `PID_Device_Boat_Spawner(V2)` | `vehicle_spawner_boat_device` | motoscafo |
| `PID_Device_Surfboard_Spawner(V2)` | `vehicle_spawner_surfboard_device` | tavola da surf (acqua) |
| `PID_Device_Driftboard_Spawner(V2)` | `vehicle_spawner_driftboard_device` | driftboard (hoverboard) |
| `PID_CP_Devices_DirtBike` | `vehicle_spawner_dirtbike_device` | moto da cross |
| `PID_CP_Devices_Sportbike` | `vehicle_spawner_sportbike_device` | moto sportiva |
| `PID_Device_Quadcrasher_Spawner(V2)` | `vehicle_spawner_quadcrasher_device` | quad |
| `PID_Device_ATK_Spawner(V2)` | `vehicle_spawner_atk_device` | kart fuoristrada (ATK) |
| `PID_Device_ShoppingCart_Spawner(V2)` | `vehicle_spawner_shopping_cart_device` | carrello della spesa |
| `PID_Device_BasicCar_Spawner(V2)` | `vehicle_spawner_sedan_device` | berlina Prevalent |
| `PID_Device_SportsCar_Spawner(V2)` | `vehicle_spawner_sports_car_device` | Whiplash |
| `PID_Device_Taxi_Spawner(V2)` | `vehicle_spawner_taxi_device` | taxi |
| `PID_Device_BasicTruck_Spawner(V2)` | `vehicle_spawner_pickup_truck_device` | pickup |
| `PID_CP_Devices_ValetSUVSpawner` | `vehicle_spawner_valet_suv_device` | SUV |
| `PID_CP_Devices_NitroDrifterSedan` | `vehicle_spawner_nitro_drifter_sedan_device` | berlina Nitro Drifter |
| `PID_Device_BigRig_Spawner(V2)` | `vehicle_spawner_big_rig_device` | camion Mudflap |
| `PID_CP_Devices_DelMarVehicleSpawner` | `vehicle_spawner_rocketracing_device` | auto di Rocket Racing |
| `PID_Device_Baller_Spawner(V2)` | `vehicle_spawner_baller_device` | Baller (sfera) |
| `PID_Device_Biplane_Spawner(V2)` | `vehicle_spawner_biplane_device` | biplano Stormwing |
| `PID_CP_Devices_TankSpawner(V2)`, `PID_CP_Devices_ArmoredBattleBusSpawner(V2)`, `PID_CP_Devices_WarBusSpawner`, `PID_CP_Devices_ArmoredTruckSpawner` | `vehicle_spawner_tank_device`, `vehicle_spawner_armored_battle_bus_device` | carro armato, bus corazzati, furgone blindato |
| `PID_Device_Cannon_Spawner(V2)`, `PID_CP_Devices_MountedCannon(V2)`, `PID_CP_Devices_MountedTurret`, `PID_CP_Devices_MountedAntiVehicleTurret(V2)` | `vehicle_spawner_cannon_device`, `vehicle_spawner_heavy_turret_device` | cannoni e torrette fisse |

Accessori: `PID_CP_Devices_ServiceStation`, `PID_Device_FuelPump`, `PID_CP_Devices_VehicleModBoxSpawner`. Nel digest esistono anche Octane,
Choppa, elicottero, UFO, cannone d'assedio, GetAway, ma **non sono nel catalogo** di questo progetto. **Non esistono** bici, monopattini, scooter,
moto d'acqua: i mezzi leggeri sono driftboard, moto da cross, moto sportiva, quad, ATK, carrello.

**Dove avrebbero senso** (misure da trace e sweep di questa sessione):
1. **Golfo (motoscafo, surf).** Acqua V2: 8 volumi, superficie **Z −100**, fondo del volume Z −484 (**3,84 m d'acqua**, §2; correzione: la
   prima stesura diceva "Z −868..−150, ~7 m", erano i limiti della mesh del device), nessun fondale sotto (le trace verticali non colpiscono nulla).
   Specchio libero ~450 × 200 m fra Y 120 e 300 m e X 50-500 m (oltre i pontili della marina, fino al Molo Italia), chiuso dalle barriere d'acqua;
   davanti alla banchina del Blocco 2 (X 300-550 m) l'acqua è libera già dal ciglio (Y 80 m).
   Pro: grande, piatto, nessun incastro. Contro: marina del Blocco 1 (pontili, 544 barche, yacht) e battelli da evitare; serve un punto d'imbarco
   (punta del pontile dell'imbarco battelli o un dito del Molo Italia) da controllare con trace prima di posare; chi scende in mezzo al golfo
   nuota a lungo.
2. **Molo Italia, primo e secondo braccio (auto, quad, ATK, moto).** Strada asfaltata con segnaletica (`docs/qa/uefn_npc_guardie_molo.png`),
   larga ~13 m, lunga ~300 m più il braccio del faro, suolo singolo con collisione. È il posto più naturale per un'auto. Contro: ci sono le
   guardie (combattimento in auto: può piacere) e un'auto con collisione all'imbocco.
3. **Camminamento della passeggiata (driftboard, moto da cross, moto sportiva, quad).** Corsia di 9 m quasi sgombra per 550 m: lo sweep a
   Y −84,5/−88 m trova solo l'àncora monumento a X 225 m; vicino al ciglio (Y −81 m) i New Jersey a X 59-65 m, il portale della marina a
   X 149-152 m e il cannone a X 248-258 m. Pro: lungo, dritto, panoramico. Contro: è la corsia pedonale (CLAUDE.md §2.2) e lo spawn è lì (X 17 m):
   in PvP un mezzo investe chi è appena nato. Fra i filari (fascia palme) tronchi ogni 8 m, panchine, cestini, aiuole a gradino, casse e passanti:
   ci passa un driftboard o una moto, non un'auto. Proposta: 1-2 driftboard o moto da cross a X 60-100 m, lontano dalle pedane.
4. **Viale Italia (lato città): non ora.** È fondale oltre `Barriera_LatoCitta` (Y ≈ 119 m), col traffico finto in sequenza (21 auto animate) e
   collisioni minime; renderlo guidabile vuol dire spostare barriere e adattare il traffico.
5. **Piazza Garibaldi: solo il carrello o niente.** Piazza chiusa a +300 m con pavimenti invisibili in fondo alle vie, dehors e fontana; i veicoli
   non passano dai teletrasporti. Un carrello della spesa è innocuo e divertente, un'auto no.
Per ogni veicolo: memoria in più (rileggere la Memory Calculation dopo un avvio fatto dall'utente) e, in TUTTI CONTRO TUTTI, un mezzo che investe
fa danni agli altri giocatori.

### E. Catture (SceneCapture2D unico + RT unico 1280 × 720, Lit `SCS_FINAL_TONE_CURVE_HDR`, `always_persist_rendering_state`, 10 + 2; rimossi, `collect_garbage`)
`docs/qa/uefn_npc_giardini_a.png` (dal camminamento: anteprima del passante nel varco fra le palme, corsia libera), `uefn_npc_giardini_b.png`,
`uefn_npc_garibaldi.png` (passante a NE della fontana), `uefn_npc_mirabello.png` (fra le auto e il pianerottolo), `uefn_npc_guardie_molo.png`,
`uefn_npc_guardie_faro.png` (zone delle guardie: **l'anteprima dei generatori di guardie non compare nelle catture**, componenti solo editor).

### F. Salvataggio e validazione
`save_dirty_packages(True, True)` dopo ogni passo, alla fine **0 pacchetti sporchi**. `ValidateAssets` su mappa + 5 definizioni: 6/6 valide,
0 errori, 0 avvisi. `EditorValidatorSubsystem` (MANUAL) sui 26 attori nuovi: **26/26 VALID**. Nel registro solo l'errore innocuo noto
`BP_AIPatrolPathComponent.ShouldRenderPath` alla posa dei nodi (§48.C) e, al salvataggio delle 5 definizioni, `LogLinker: Error: Invalid
serialization during save of Export 'NPCDef_Passante_*' ... Object '...Device_CharacterSpawner_C_...' encountered during serialization without
being previously harvested. This will cause the reference to be null at runtime`: sono i delegati `onCharacterModifierModified` /
`onCharacterTypeModified` della definizione, che il generatore collega in editor (`CharacterModeChangedEvent_Event`, `CharacterTypeChangedEvent_Event`)
per aggiornare l'anteprima. Su disco il riferimento diventa nullo, che è quello che serve (in gioco il generatore legge la definizione, non il
contrario); validazione 6/6 comunque valida. Lo stesso messaggio ricompare a ogni salvataggio di una definizione con la mappa aperta.

### G. Da provare in gioco (utente)
1. Il popup compare una volta all'ingresso, si chiude con OK o dopo 10 s, non ricompare dopo una morte; un secondo giocatore che entra dopo lo vede.
2. I passanti camminano? Restano vicino alla loro zona, fuori dall'acqua, senza intralciare la corsia? Le guardie li ignorano?
3. Guardie sul Molo: compaiono subito, vedono a ~40 m, sparano, si sostituiscono dopo ~90 s, non cadono in acqua.

### H. Veicoli piazzati (2026-11-27, scelta dell'utente sulle proposte del §56.D)
8 attori nuovi nella cartella Outliner **`Gioco/Veicoli`**. Attori nel livello 583 → **591**. Nessun attore preesistente toccato, i 18 nodi
`NPC_Percorso_*` lasciati dove sono. `PlaceDevice` ha messo tutti gli spawner a yaw −90 (chiesto 0): corretti a **yaw 0** (asse X = asse della
passeggiata, parallelo al ciglio) con `set_actor_rotation` in transazione e riletti.

| Attore | Classe (catalogo) | Posizione UE | Yaw | Note |
|---|---|---|---|---|
| `Veicolo_Motoscafo_01` | `Device_MotorBoatSpawner_V2_C` (`PID_Device_Boat_SpawnerV2`) | (40000, −5500, −100) | 0 | 25 m davanti alla scaletta B2 di X 400 m |
| `Veicolo_Motoscafo_02` | idem | (45200, −5500, −100) | 0 | davanti alla scaletta di X 452 m |
| `Veicolo_Motoscafo_03` | idem | (50000, −5500, −100) | 0 | davanti alla scaletta di X 500 m, ~56 m a ovest del Molo Italia |
| `Veicolo_Surf_01` | `Device_SurfboardSpawner_V2_C` (`PID_Device_Surfboard_SpawnerV2`) | (30400, −7500, −100) | 0 | 4,5 m dal ciglio, 4 m dalla scaletta di X 300 m |
| `Veicolo_Surf_02` | idem | (35200, −7500, −100) | 0 | accanto alla scaletta di X 348 m |
| `Veicolo_Surf_03` | idem | (40400, −7500, −100) | 0 | accanto alla scaletta di X 400 m |
| `Veicolo_Cross_01` | `Device_DirtBike_C` (`PID_CP_Devices_DirtBike`) | (8000, −8500, 0) | 0 | centro del camminamento, X 80 m |
| `Veicolo_Cross_02` | idem | (9500, −8500, 0) | 0 | X 95 m |

**Scelta del punto in acqua.** Davanti alla banchina del Blocco 2 l'acqua è libera dal ciglio (nessun pontile, yacht o battello: quelli stanno
fra X 89 e 316 m e accanto al Molo Italia da X 559 m). Ho messo i motoscafi a **25 m dal ciglio** (Y 55 m di progetto) invece che a Y 120-300 m:
stessa acqua libera, ma si raggiungono con una nuotata breve o scendendo da una delle scalette (X 400, 452, 500 m) che stanno esattamente
alla loro altezza. Ciglio a Y −7925..−7970 (trace orizzontale a Z −50 sui moduli `Arte_B2_Banchina_Mod4m_v2` e sulle scalette), piano del
camminamento a Z 0, acqua a Z −100: dal mare al camminamento c'è 1 m, si risale anche senza scaletta.
**Verifiche.** Motoscafi: sweep sferico di raggio 6 m da Z +200 a Z −1100 (canali Visibility, WorldStatic, WorldDynamic): nessuna mesh né sotto né
attorno (solo il volume del device Acqua). Surf: raggio 3 e 4 m, nessun contatto (il ciglio è a 4,5 m). Moto: suolo `Arte_Pav_Camminamento` a Z 0
in 9 punti a ±1,5 m · ±0,6 m (dislivello 0), sweep di raggio 2 m lungo 6 m a Z 80: niente palme, panchine, lampioni o bitte; dalla cattura il
camminamento è sgombro fino all'imbarco (biglietteria e NPC della biglietteria a X 68-69 m, 11 m prima della prima moto). Pedane dello spawn a
X 13-17 m: 63 m.
**Moto a Mirabello: non messa.** Il piazzale è di 25 × 20 m, pieno di auto con collisione, con il percorso del passante e lo sbarco del
ponte: una moto lì finirebbe sul ponte pedonale o contro le auto.

Opzioni (`SetClassicDeviceOption`, rilette):
- Tutti: Abilitato SEMPRE, **rigenerazione SÌ**, rigenera quando abilitato SÌ, squadra e classe QUALSIASI, non indistruttibili, **base dello spawner
  non visibile in gioco** (la moto aveva SÌ, portato a NO).
- Motoscafi: tempo di rigenerazione **30 s**, salute 800, **arma del veicolo DISABILITATA** (il motoscafo di Fortnite ha i razzi: in TUTTI
  CONTRO TUTTI li ho spenti per non trasformarlo in un'arma; si riaccende con `Vehicle Weapon Enabled`), consumo di carburante NO.
- Surf: rigenerazione **15 s**, salute 800.
- Moto da cross: rigenerazione **30 s**, salute 550, consumo di carburante NO, variante colore CASUALE, assetto BATTAGLIA REALE ATTUALE,
  distruzione se bloccata sott'acqua SÌ dopo 5 s (così una moto finita in mare torna allo spawner).
- **Il veicolo abbandonato non torna da solo**: lo spawner ricrea il mezzo quando è **distrutto**; non c'è un'opzione "rigenera se lasciato
  lontano" (servirebbe Verse: `RespawnVehicle()` del `vehicle_spawner_device`).

Catture (stesse regole del §56.E, SceneCapture e RT rimossi + `collect_garbage`): `docs/qa/uefn_veicoli_motoscafi.png` (dal camminamento verso
il golfo con le scalette), `uefn_veicoli_surf.png`, `uefn_veicoli_cross.png` (camminamento a X 80-95 m con l'imbarco sullo sfondo).
**L'anteprima dei veicoli non compare nelle catture** (come per le guardie, componenti solo editor): le foto mostrano solo che le zone sono libere.
Validazione: `EditorValidatorSubsystem` (MANUAL) 8/8 VALID, `ValidateAssets` sulla mappa 1/1, 0 errori; **0 pacchetti sporchi**. Nel registro nessun
errore dai veicoli.

Da provare in gioco (utente):
4. I motoscafi galleggiano dove sono stati messi (Z −100) e si salgono nuotando dalla scaletta? Con 3,84 m d'acqua non toccano il fondo del volume?
5. Le tavole da surf si prendono dal ciglio con un salto? Le moto partono sul camminamento senza scivolare in acqua (1 m di salto, nessun parapetto)?
6. Un mezzo lasciato in giro resta lì finché qualcuno non lo distrugge: se dà fastidio, serve Verse (o un Timer + `Respawn Vehicle` da evento).

## 57. Correzioni dopo la prova dell'utente: veicoli vicino allo spawn, diagnosi guardie, più NPC e guardie, fondale del mare (2026-11-27, sera)

Richieste dell'utente dopo la prova in gioco (sessione delle 18:08-18:14). Nessuna sessione avviata da qui, nessuna pubblicazione, nessun attore
preesistente cancellato (spostati solo i 6 mezzi d'acqua del §56.H). Attori nel livello 591 → **598**.

### A. Motoscafi e tavole da surf vicino allo spawn (spostati, non ricreati)
Acqua libera più vicina alle pedane (X 13-17 m, Y 94-100 m di progetto): lo specchio fra il molo d'accesso al ponte (radice, X ≤ ~12 m) e il
pontile dell'imbarco battelli (X ≥ ~66 m), davanti al ciglio del Blocco 1 (Y −80 m). Griglia di sweep sferici (raggio 1,5 m, da Z +6 a Z −4,5 m)
ogni 10 m × 8 m su X −10..100 m, Y −76..+76 m: libero fra X 20 e 60 m su tutta la profondità; a X 10 m c'è il `Arte_Dettagli_Pontiletto_Sud` (Y 4-76 m),
a X 70-80 m il pontile e il battello dell'imbarco, da X 90 m i pontili della marina. Ciglio (trace orizzontale a Z −50) a Y −8024..−8031,
**scaletta** `Arte_Banchina_Scalette_v2` a X 4400.

| Attore | Prima | Ora (UE) | Distanza dalle pedane |
|---|---|---|---|
| `Veicolo_Motoscafo_01` | (40000, −5500, −100) | **(2600, −6300, −100)** | ~33 m |
| `Veicolo_Motoscafo_02` | (45200, −5500, −100) | **(4100, −6300, −100)**, 17 m davanti alla scaletta di X 44 m | ~41 m |
| `Veicolo_Motoscafo_03` | (50000, −5500, −100) | **(5600, −6300, −100)**, ~11 m prima del pontile dell'imbarco | ~50 m |
| `Veicolo_Surf_01` | (30400, −7500, −100) | **(3500, −7550, −100)**, 4,8 m dal ciglio | ~27 m |
| `Veicolo_Surf_02` | (35200, −7500, −100) | **(3950, −7550, −100)** | ~30 m |
| `Veicolo_Surf_03` | (40400, −7500, −100) | **(4850, −7550, −100)**, accanto alla scaletta | ~38 m |

Yaw 0 (parallelo al ciglio), opzioni invariate (§56.H). Sweep di verifica: motoscafi raggio 5 m, surf 3 m, da Z +4 a Z −12 m: **nessuna mesh**.
Dal camminamento al mare 1 m di salto; si risale dalla scaletta di X 44 m o dal bordo. Cattura `docs/qa/uefn_fix2_veicoli_spawn.png`
(dalla fascia palme vicino alle pedane verso lo specchio d'acqua: le anteprime dei mezzi non si vedono nelle catture, §56.H).

### B. "I nemici non attaccano e non si muovono": diagnosi
**[ERRATA, vedi §57.G: la partita era avviata]** **Causa più probabile, con prova dal registro del client della prova** (`%LOCALAPPDATA%\FortniteGame\Saved\Logs\FortniteGame.log`, solo lettura):
**la partita non è mai partita, la sessione è rimasta in pre-partita per tutta la prova.** Alle 18:09:28 il client riceve i tag
`Minigame.UIExtension.PreGame` e `Minigame.UIExtension.Warmup` e aggiunge `UIScene_Minigame_Pregame`/`UIScene_Minigame_Joining`; queste
scene vengono rimosse solo alle 18:14:24, all'uscita, e nel registro non c'è nessun passaggio alla fase di gioco. L'avvio automatico di 1 s
(§54) vale solo sull'isola pubblicata (tooltip di `AutoStart`, §54.C): in una sessione UEFN la partita parte solo quando la si avvia dal menu.
In pre-partita (modalità Creativa) le guardie e i PNG vengono generati ma non entrano in combattimento: le guardie si vedono nel registro
(`CR_BP_HenchmanPlayerPawn_C`, 2 generate alle 18:11:33 e 18:11:52 quando l'utente si è avvicinato al Molo) e così i passanti
(`CR_BP_CustomNPC_Pawn_C`, 7 creazioni). Questa spiegazione è coerente con entrambi i sintomi, ma **in editor non la posso confermare** (il
registro del server non arriva al client): la prova decisiva la fa l'utente avviando la partita.
Nella stessa sessione il popup di benvenuto è comparso alle 18:09:30 (`Widget_CrDynamicModalDialog_V2`), cioè già in pre-partita.

**Altre cause controllate ed escluse dai dati dell'editor:**
- *Navmesh.* In UEFN non serve un NavMeshBoundsVolume: l'opzione `bNavMeshVisualizationEnabled` dell'isola dice "La NavMesh verrà generata solo
  quando l'isola ha almeno un Generatore IA posizionato" (ce ne sono 14: 11 Generatori di PNG e 3 di guardie); la navigazione si genera in gioco attorno alle IA (invoker
  `FortAutoDetectNavInvokerClass_C`, agente UEFN/guardie `UEFNMedium`/`HMedium` raggio 42, altezza 150). Suoli di Molo Italia, Mirabello,
  Piazza Garibaldi, camminamento e fascia palme: `CanEverAffectNavigation` SÌ, collisione Query Only che **blocca** Pawn, PawnAI (`ECC_FCC_OBJECT_PAWN_AI`),
  Vehicle e Visibility, collisione semplice (convessi), `bHasNavigationData` SÌ su tutte le 292 mesh di progetto. `bUseAutomaticUGCNavigation`
  NO nelle impostazioni del mondo = navigazione classica (quella nuova è per Scene Graph).
  Il messaggio `LogCreativeAI: Warning: Was not able to assign this NPC has no NavSys!` (9 volte nel registro, una per IA) è del **client**, che non
  ha un sistema di navigazione (l'IA gira sul server): non è un errore del livello.
- *Acqua.* I volumi Acqua V2 sono rilevanti per la navigazione (area `FortAthenaNavArea_Water`) e stanno da Z −484 a −100 sotto **tutta** la
  terraferma di Blocco 1-2, Mirabello e Molo Italia (le scatole arrivano fino a Y −119,5 m e passano sotto il molo); la terra è 1 m sopra.
  Con il modificatore d'area normale (espanso di una cella in altezza) la terra non viene marcata come acqua. Resta un dubbio: se Fortnite
  espandesse l'area dell'acqua di un'intera altezza d'agente (150 uu), la terra fino a Z +50 risulterebbe "acqua" e le IA terrestri non ci
  camminerebbero. **Test discriminante per l'utente**: a partita avviata, i passanti di Piazza Garibaldi (fuori da ogni volume d'acqua, a Z 30000)
  camminano e quelli della fascia palme e di Mirabello no? Solo in quel caso la correzione è abbassare il pelo dell'acqua (Acqua V2
  "Percentuale verticale" 100 → ~75 %, superficie da Z −100 a ~−190) o ridisegnare i volumi: è una scelta visiva dell'utente (pelo a −1,0 m,
  decisione 2026-11-19), non fatta. Il device "Modificatore di navigazione" (`PID_Device_Nav_Modifier`) offre solo BLOCCA/EVITA, non serve.
- *Squadra.* "Animali selvatici e creature" è la squadra ostile a tutti i giocatori (come la fauna in TUTTI CONTRO TUTTI); un indice di squadra
  esplicito non è più sicuro: in TUTTI CONTRO TUTTI ogni giocatore ha una sua squadra e un indice potrebbe coincidere con quello di un giocatore.
  **Lasciata invariata.**
- *Percezione/allerta/pattuglia.* Pattuglia SÌ entro 12-20 m (non serve un percorso), visibilità 40 m solo se ignare, allerta SÌ, precisione
  moderata: valori normali, invariati.

**Cosa deve fare l'utente nella prossima prova:** dopo l'ingresso nella sessione, avviare la partita dal menu di UEFN (Avvia partita / Inizia
gioco), poi andare al Molo Italia o a Mirabello. Se le guardie restano ferme anche a partita avviata, guardare i passanti di Piazza Garibaldi
(test dell'acqua qui sopra) e mandare il registro del client di quella prova.

### C. Più passanti in Piazza Garibaldi e più guardie
**Passanti in piazza: 2 → 7** (`NPC/Passanti`, stessi parametri del §56.A: Personalizzato, comportamento predefinito, invulnerabili, Neutri, 1 per
generatore, sostituzione 30 s). 5 definizioni nuove duplicate da `NPCDef_Passante_Garibaldi_1`:

| Attore | Posizione UE | Yaw | Costume |
|---|---|---|---|
| `NPC_Passante_Garibaldi_3` | (29000, −151300, 30000) | 135 | `CID_A_121_..._M_Golf_C` |
| `NPC_Passante_Garibaldi_4` | (26100, −148700, 30000) | −45 | `CID_328_..._F_Tennis` |
| `NPC_Passante_Garibaldi_5` | (27500, −153600, 30000) | 90 | `CID_A_122_..._M_Golf_D` |
| `NPC_Passante_Garibaldi_6` | (27500, −147900, 30000) | −90 | `CID_468_..._F_TennisWhite` |
| `NPC_Passante_Garibaldi_7` | (29800, −150000, 30000) | 180 | `Character_CasualCherie` |
Ogni punto: suolo `Garibaldi_Suolo` a Z 30000 e sweep di raggio 1,5 m fino a 2,5 m d'altezza libero. Scartati due punti che finivano nei portici
e nelle facciate F e A e uno accanto a moto e scooter parcheggiati. Cattura `docs/qa/uefn_fix2_garibaldi.png`.

**Guardie: 5 → 11** (`Gioco/Nemici`, tutte Ombre, squadra Animali selvatici e creature, infinite con timer 90 s, visibilità 40 m, precisione moderata):
- `Nemici_Guardie_MoloItalia` contatore 3 → **4**; `Nemici_Guardie_MoloItalia_Faro` 2 → **3**.
- Nuovo `Nemici_Guardie_Mirabello` (`Device_GuardSpawner_V2_C`) a **(−800, 20200, 0)**, yaw −90 (verso lo sbarco del ponte), contatore **4**,
  raggio di generazione 4 m, pattuglia **12 m** (resta sul piazzale fra le auto e il multipiano), non attraverso i muri. Distanza dalle pedane in
  linea d'aria ~290 m, a piedi ~300 m passando dal ponte; con 40 m di vista non vedono né lo spawn né la passeggiata. Il passante di Mirabello
  è Neutro: le guardie non lo attaccano. Cattura `docs/qa/uefn_fix2_guardie_mirabello.png`.

### D. Fondale del mare
Prima sotto l'acqua non c'era nulla: le trace verticali dal pelo dell'acqua non colpivano niente fino a −30 m e chi andava a fondo cadeva fuori mappa.
- Mesh nuova `LaSpezia/Arte/Mare/SM_Morin_FondaleMare` creata con GeometryScript: **8 lastre** (`append_box`, spessore 1 m, origine alla base)
  che ricalcano esattamente in pianta gli 8 volumi Acqua V2 (letti da `FortWaterBodyCubeVolumeComponent`), UV a proiezione di scatola in metri,
  96 triangoli, niente Nanite. **Collisione semplice: 8 box** (uno per lastra, scritti in `AggGeom.BoxElems`, `CTF_USE_SIMPLE_AS_COMPLEX`).
  Prima versione scartata: un'unica lastra 1500 × 690 m sporgeva nelle zone senz'acqua (X 600-1320 m · Y −125..60 m e X −180..340 m · Y 310-565 m)
  e dall'alto si vedeva una lastra marrone a −4,9 m (cattura di controllo); con le 8 lastre il fondale c'è solo sotto l'acqua.
- Materiale `LaSpezia/Arte/Mare/MI_Morin_FondaleMare`: istanza di `M_Morin_Master_Pav` con le texture di `MI_Pav_Terra` (terra), `Tinta`
  (0,30; 0,29; 0,22) verde-fango scuro, `Tile_m` 3, `Roughness_Mult` 1,2.
- Attore **`Arte_Mare_Fondale`** (`FortStaticMeshActor`, Outliner `Arte/Mare`) a (0, 0, −590): piano superiore a **Z −490** (6 cm sotto il fondo dei
  volumi a −484), estensione X −171..1313,8 m · Y −119,5..556,8 m come l'acqua. Collisione `BlockAll` Query Only (blocca Pawn, PawnAI, Vehicle,
  Visibility), **`CanEverAffectNavigation` NO** (le IA non devono trovare un percorso sul fondo del mare), ombre spente.
- **Controllo dei buchi:** trace verticali ogni 10 m su tutta l'estensione: dentro l'acqua (da Z −150 a −2000) **0 vuoti** (6.712 sul fondale, il
  resto banchine, moli, scogliere, blockout e battelli che stanno sopra); fuori dall'acqua (dall'alto) **0 punti** in cui si vede il fondale. Sotto
  il Molo Italia, i pontili e Mirabello il fondale è continuo. Fra il fondo dei moli (Z −300) e il fondale (Z −490) resta uno spazio di ~1,9 m
  in acqua: ci si passa a nuoto, ma non si cade.
- Nota (preesistente, non toccata): oltre le barriere lato mare, dove finiscono i volumi d'acqua (es. X −171..341 m · Y 310-557 m), non c'è né acqua
  né terreno: dall'alto si vede il bordo dell'acqua (`uefn_fix2_fondale_alto.png`, in alto al centro).
- Catture `docs/qa/uefn_fix2_fondale.png` (sott'acqua a Z −2,5 m: fondale fangoso e scafi della marina) e `uefn_fix2_fondale_alto.png`.

### E. Salvataggio e validazione
`save_dirty_packages(True, True)` dopo ogni passo, **0 pacchetti sporchi**. `ValidateAssets` su mappa, mesh, materiale e 5 definizioni nuove:
**8/8 valide**, 0 errori. `EditorValidatorSubsystem` (MANUAL) sui 22 attori di veicoli, passanti, guardie e fondale (nuovi, spostati o modificati): **22/22 VALID**. Nel registro solo il noto
`LogLinker: Error: Invalid serialization ... NPCDef_Passante_Garibaldi_3..7` (delegati di anteprima dell'editor, §56.F). SceneCapture e RT rimossi,
`collect_garbage`. Un `PID_Device_Nav_Modifier` piazzato per leggerne le opzioni è stato rimosso subito (creato in questo task, mai salvato).

### F. Seconda prova dell'utente (19:40-19:44) — DIAGNOSI ERRATA, vedi §57.G
Letto (solo lettura) il registro del client di questa prova, `%LOCALAPPDATA%\FortniteGame\Saved\Logs\FortniteGame.log` (aperto 20:40, sessione
19:41-19:44). Registri del server non raggiungibili su disco (il server della sessione è remoto; il registro dell'editor non contiene righe di gioco).
Righe chiave:
- `19:41:03 LogFort: MatchState changed previous=EnteringMap current=InProgress` e `19:41:05 HandleGamePhaseChanged ... NewPhase = EAthenaGamePhase::None`:
  è solo il caricamento della mappa, non l'avvio del gioco.
- `19:41:59 New MinigameUIExtensionTags: (... "Minigame.UIExtension.PreGame" ... "Minigame.UIExtension.Warmup" ...)` e `Adding scene: UIScene_Minigame_Pregame`:
  si entra in **pre-partita**. Gli stessi tag sono ripetuti alle 19:42:00, 19:42:01, 19:44:04, 19:44:06; `Removing scene: UIScene_Minigame_Pregame`
  arriva solo alle **19:44:38, all'uscita**. Nessun passaggio alla fase di gioco.
- `19:43:47` e `19:43:58`: l'utente apre il menu (`WBP_Exit_Settings_Combined_Panel`, `Focused desired target Button_StartGame`, il pulsante
  **AVVIA PARTITA** è quello evidenziato) e lo richiude dopo 1,6 s e 2,5 s **senza premerlo** (`InputMode: Menu -> Game`, nessun cambio di fase dopo).
- In tutto il registro **nessuna guardia vera**: zero `CR_BP_HenchmanPlayerPawn_C` (nella prova delle 18:08 ce n'erano 2). Ci sono solo 3 passanti
  (`CR_BP_CustomNPC_Pawn_C`, 19:42:34 e 19:43:34). Nessun evento di danno sulle IA.

**Causa (certa per questa prova): la partita non è stata avviata.** "Avviare la sessione" (Launch Session) carica l'isola in modalità
creativa/pre-partita; l'avvio automatico di 1 s vale solo sull'isola pubblicata (§54.C). I Generatori di guardie hanno "Abilitato all'avvio
del gioco": in pre-partita non generano guardie. Le "guardie immobili che non muoiono" viste dall'utente sono quindi le **anteprime
olografiche dei generatori** (in pre-partita i dispositivi sono visibili come in editor: non sono personaggi, non si muovono e non prendono danni).
Anche i passanti in pre-partita restano inerti.

Impostazioni ricontrollate e **non cambiate** (non sono la causa): `bInvincibility` NO, `PickaxeDamagePreset` GIOCATORI E GUARDIE, `Teams`
TUTTI CONTRO TUTTI, guardie `Invulnerable` NO (salute 100), squadra Animali selvatici e creature. **Nel livello non ho cambiato nulla**: non
c'è un'opzione che faccia partire le guardie in pre-partita, né un'opzione dell'isola che avvii la partita da sola in una sessione UEFN.

**Cosa deve fare l'utente:** entrare nella sessione, aprire il menu (Esc) e premere **AVVIA PARTITA** (il primo pulsante, già evidenziato),
aspettare il conto alla rovescia, poi andare al Molo Italia o a Mirabello. Le guardie compaiono con un piccolo effetto; se non ci sono subito,
aspettare fino a 90 s (timer di generazione, §56.B: non è documentato se la prima ondata arrivi subito). Le anteprime olografiche dei
generatori in gioco spariscono.

**Se a partita avviata le IA restano ferme** (solo allora) la causa probabile diventa l'acqua sotto la terraferma (§57.B). Opzioni senza
toccare il pelo dell'acqua, da scegliere con l'utente:
1. **Restringere i volumi Acqua V2 al solo mare**: `Acqua_Golfo_Device` e `_B2` oggi arrivano fino a Y −119,5 m sotto passeggiata e giardini;
   ridurre la profondità della zona perché finiscano al ciglio (Y −80 m). Sistema la passeggiata e Mirabello, non il Molo Italia.
2. **Spezzare `_B2` e `_B3` attorno al Molo Italia** in più volumi (a est e a ovest del primo braccio, attorno al braccio del faro, che è
   inclinato di 45°: servono volumi ruotati o una scaletta di rettangoli). Più device, bordi da controllare con catture.
3. In alternativa, solo per le guardie, spostarle su terreno senz'acqua sotto (oggi solo Piazza Garibaldi lo è).

### G. Correzione della diagnosi e terza prova (20:47-20:52): guardie che non compaiono
**La diagnosi "pre-partita" del §57.B e del §57.F è sbagliata.** Lo screenshot dell'utente della prova delle 20:51 mostra nel menu
"Termina partita" sotto "Opzioni modalità Creativa": la partita era avviata, anche nelle prove precedenti. Nelle sessioni UEFN il client
riceve i tag `Minigame.UIExtension.PreGame`/`Warmup` e la scena `UIScene_Minigame_Pregame` anche a partita avviata: non indicano la fase.
I paragrafi "Causa" del §57.B e del §57.F non valgono più.

**Registro della terza prova** (`FortniteGame.log`, aperto 20:47:58; orari del registro 19:48-19:52):
- 0 righe `CR_BP_HenchmanPlayerPawn`: nessuna guardia è arrivata al client. Un solo passante (`CR_BP_CustomNPC_Pawn_C_2147482646`, 19:49:25,
  costume "Ferro fustigatore" = `CID_A_119`, applicato: `is applying variants from a live loadout`).
- Nessun errore o avviso dei Generatori di guardie o di PNG; l'unico avviso IA è `LogCreativeAI: ... has no NavSys!` del client (normale).
- Prove precedenti: 18:08 → 2 guardie arrivate al client alle 18:11:33 e 18:11:52 (~3 min dopo l'avvio); 19:41 → 0 guardie.

**Causa certa delle guardie che non compaiono (o compaiono col contagocce): il timer di generazione a 90 s.** Descrizioni delle opzioni
del device (lette con `ListClassicDeviceOptions`): `SpawnCount` "Quando il generatore si attiva, produrrà **una guardia per volta**";
`SpawnTimer` "Imposta il **tempo minimo tra le generazioni** di Guardie" (predefinito di un generatore nuovo: **3 s**). Con 90 s ogni
generatore crea una guardia ogni 90 s: per avere le 4 guardie del Molo servivano 4-6 minuti, e le prove sono durate 3-4 minuti. Torna con la
prova delle 18:08 (prime 2 guardie dopo ~3 min). In più il client riceve le guardie solo quando il giocatore è abbastanza vicino (rilevanza di
rete), quindi senza andare al Molo Italia o a Mirabello non se ne vede nessuna.
**Modifica:** `SpawnTimer` **90 → 10 s** su `Nemici_Guardie_MoloItalia`, `_MoloItalia_Faro`, `Nemici_Guardie_Mirabello` (prima ondata
completa in ~30-40 s, guardia eliminata sostituita dopo ~10 s, come nel §48). Generazione a timer SÌ, infinite SÌ, abilitati all'avvio SÌ,
`Invulnerable` NO, salute 100: invariati. Limite dell'isola: 90 IA nemiche attive (siamo a 11). Salvato, 0 pacchetti sporchi.

**"NPC immobili che non muoiono quando gli spari"**: con ogni probabilità sono i **9 dispositivi Personaggio** del §48 (`NPC/Popolamento`:
3 seduti al dehors, `NPC_Prova_00` vicino allo spawn, 2 alla biglietteria, 1 al chiosco del Molo, 2 sul ponte). Sono statue con un idle
animato: per costruzione non camminano, non hanno salute e non prendono danni. Non sono guardie.

**Guardie generate ma ferme (prova delle 18:08):** causa non certa. Resta l'ipotesi dell'acqua sotto la terraferma (§57.B), con le opzioni
del §57.F (restringere i volumi al mare, spezzarli attorno al Molo). Da decidere dopo una prova con il timer corretto.

**Passanti che non si muovono:** causa non certa, nessuna modifica. Indizio: Epic fornisce tre definizioni d'esempio in `/NPCDefault/CharacterDefinitions/`:
`CharacterDefinition_Default` (tipo Personalizzato, comportamento predefinito, come i nostri), `CharacterDefinition_Idle` e
`CharacterDefinition_RandomMovement` (tipo **Partecipante** con un comportamento Verse `RandomMovement_NPCCharacterBehavior` nel
modificatore `CharacterModifier_GuardVerseBehavior`). L'esistenza di una definizione apposta per "movimento casuale" fa pensare che il
comportamento predefinito del tipo Personalizzato **non** faccia passeggiare il PNG. Proposta (da approvare): una definizione di prova
basata su `CharacterDefinition_RandomMovement` su un solo passante, oppure un `npc_behavior` Verse (verse-dev) che usi i nodi già posati.

**Cosa deve provare l'utente:** avviare la partita come sempre, andare **subito** al Molo Italia (primo braccio) o a Mirabello e restarci
almeno 1 minuto: devono comparire le guardie (effetto di generazione, barra della salute), una ogni ~10 s fino a 4/3/4. Controllare se si
muovono, sparano e muoiono. Se compaiono ma restano ferme, mandare il registro e decidere sui volumi d'acqua.

### H. Guardie spostate a metà passeggiata (2026-11-27, dopo la quarta prova)
Prova dell'utente con il timer a 10 s: le guardie compaiono, ma quelle del Molo Italia finivano **in mare** ai piedi del molo. Richiesta: "mettile
a metà passeggiata". I due generatori del Molo sono stati **spostati e rinominati** (non ricreati); Mirabello invariato. Attori 598 (invariati).

**Perché sul Molo finivano in acqua (verificato con trace):** il punto di comparsa era sulla terra (cerchio di 6 m e di 5 m: 49/49 e 33/33 punti
sul suolo del molo), ma la **pattuglia** si misura dal generatore e copriva l'acqua: sul primo braccio, largo ~13 m, il cerchio di 20 m aveva
**247 punti su 553 fuori dalla terraferma** (185 sopra il fondale cioè in mare, 62 sulla scogliera sotto Z −0,6 m); sul braccio del faro il cerchio
di 12 m ne aveva 41 su 197 (39 in mare). La superficie dei volumi Acqua V2 ha collisione che blocca i Pawn ed è rilevante per la navigazione (area
`FortAthenaNavArea_Water`), quindi le guardie trovano punti di pattuglia anche sull'acqua e ci finiscono dentro.
**Mirabello** (`Nemici_Guardie_Mirabello`, raggio 4 m, pattuglia 12 m): 20/20 e 197/197 punti sulla terraferma, **nessun rischio**, non toccato.

| Attore (prima → ora) | Posizione UE | Yaw | Guardie | Comparsa / pattuglia |
|---|---|---|---|---|
| `Nemici_Guardie_MoloItalia` → **`Nemici_Guardie_Passeggiata_A`** | (56450, 8000, 0) → **(26500, −10550, 8)**, prato dei Giardini a Mare, X 265 m | 90 | 4 | 6 → **3 m** / 20 → **10 m** |
| `Nemici_Guardie_MoloItalia_Faro` → **`Nemici_Guardie_Passeggiata_B`** | (63300, 27200, 0) → **(31000, −10550, 8)**, X 310 m | 90 | 3 | 5 → **3 m** / 12 → **10 m** |

Resto invariato (Ombre, Animali selvatici e creature, timer 10 s, infinite, visibilità 40 m, precisione moderata). Punti scelti 4,3 m a lato città
della fila di panchine lunghe (Y −10118): **25 m dal ciglio** (Y −8000) e **13,8 m dalla barriera lato città** (Y −11930), quindi un cerchio di 10 m
non arriva né al mare né alla barriera. Verifica: trace ogni 1 m su un cerchio di **11 m** (pattuglia + margine) attorno a ciascun generatore,
**377/377 punti sulla terraferma** (prato, fascia palme, aiuole, panchine, vialetti), tutti fra Y −11800 e −8000. Distanze: 250 m dalle pedane (X 17 m),
170 m dalle moto (X 80-95 m), > 200 m dai mezzi in acqua (X 26-56 m). Vicino ci sono `Munizioni_Passeggiata_03` (30440, −10800) e il passante
`NPC_Passante_GiardiniB` (neutrale). Validazione 3/3 VALID, 0 pacchetti sporchi.
Cattura `docs/qa/uefn_guardie_passeggiata.png` (dal ciglio a X 287 m verso i giardini: camminamento, fascia palme, prato dove pattugliano;
l'anteprima dei generatori non si vede nelle catture).
Da provare (utente): a metà passeggiata compaiono 7 guardie in ~40 s, restano sul prato e sulla fascia palme, non vanno in acqua; vedono a 40 m,
quindi chi passa sul camminamento (Y 80-89 m, ~15-25 m) viene notato.

## 58. Distributori di armi e munizioni al ristorante d'angolo; "scrivanie" vicino al parcheggio (2026-11-28)

Richieste dell'utente. Nessuna sessione di gioco avviata, nessuna pubblicazione, nessun attore cancellato. Attori nel livello 626 → **628**.

### A. Le "due scrivanie" vicino alle auto: erano i device Verse
Nei giardini/parcheggio dietro le pedane (UE X 2500-3100, Y −11000..−11300) ci sono **5 device Verse** (`VerseDevice_C`), il cui modello
(una console grigia di ~2,5 × 1,2 × 1,6 m, simile a una scrivania) era **visibile in gioco** (opzione "Visibile in gioco" ABILITATO, predefinito):
| Attore | Posizione UE | Cartella | Funzione |
|---|---|---|---|
| `Progressione_Manager` | (2500, −11000, 15) | `Gioco/Progressione` | PILA, reputazione, pannello |
| `Noleggio_Manager` | (2500, −11300, 15) | `Gioco/Noleggio` | noleggio veicoli |
| `Boss_Faro_Manager` | (2800, −11000, 15) | `Gioco/Boss` | boss del faro |
| `NPC_Faro_Baciccia_Manager` | (3100, −11000, 15) | `NPC/Informatori` | guardiano del faro |
| `Boss_Garibaldi_Manager` | (3100, −11300, 15) | `Gioco/Boss` | boss di Piazza Garibaldi |
Sono su due file (Y −11000 e −11300): da lontano sembrano due "scrivanie". **Cambiato solo** `VisibleInGame` → **DISABILITATO** su tutti e 5
(`SetClassicDeviceOption`, riletto; "Abilitato all'avvio" resta ABILITATO, posizione e collegamenti invariati: la logica non cambia).
I due Concessori `Boss_Faro_Premio` (2800, −11300) e `Boss_Garibaldi_Premio` (3400, −11300) sono invisibili in gioco per costruzione (nessuna
opzione di visibilità): non sono loro. Gli altri device della zona sono già a posto (pulsanti, personaggi e pedane visibili di proposito; volume,
moto, percorsi NPC e teletrasporti già invisibili).

### B. Distributori automatici (`PID_Device_VendingMachine` → `Device_VendingMachine_V2_C`, Outliner `Gioco/Distributori`)
| Attore | Posizione UE | Yaw | Oggetti (slot 1 / 2 / 3) | Costo |
|---|---|---|---|---|
| `Distributore_Armi` | (−500, −10780, 1) | 180 | pistola `WID_Pistol_SemiAuto_Athena_UC_Ore_T03` / fucile a pompa `WID_Shotgun_Standard_Athena_UC_Ore_T03` / fucile d'assalto `WID_Assault_Auto_Athena_UC_Ore_T03` (tutte **non comuni**) | 20 legno / 30 pietra / 40 metallo |
| `Distributore_Munizioni` | (−300, −10780, 1) | 180 | munizioni leggere ×60 / cartucce ×15 / medie ×60 (`AthenaAmmoData*`) | 10 legno / 10 pietra / 10 metallo |

- **Dove:** lato nord del ristorante d'angolo (`Arte_Molo_Edificio_A1A2`), spalle al muro (Y −10673..−10689, 38-48 cm di aria), schermo verso
  il vicolo pavimentato fra il ristorante e il dehors vetrato (`Arte_Incrocio_DehorsVetrato_v2`, Y −11136). Fuori dal camminamento e dalla strada di
  servizio, lontano dall'imbocco del ponte (~107 m), non coprono il dehors del ristorante (tavoli e fioriere a X 50-450, Y −9850..−10850) né il
  dehors vetrato. Passaggio libero davanti: **3,0 m** (≥ 3 m dei passaggi secondari). Dalle pedane ~18 m; si vedono dalla strada di servizio e
  dall'incrocio (`docs/qa/uefn_distributori_dalla_strada.png`), non dalle pedane (le copre l'edificio).
- **Verifiche:** 9 trace verticali per distributore → suolo `Arte_Molo_Pav_Masselli_01` a Z 1,0 (dislivello 0), base a Z 1; box del modello
  (1,2 × 1,1 × 2,3 m) senza sovrapposizioni; trace orizzontali verso muro e dehors vetrato. Schermo verso −Y verificato in cattura.
- **Come si caricano gli oggetti:** il device non ha un campo nel pannello; gli oggetti stanno in `Minigame_Spawner_Component.ToSpawnList`
  (lo stesso campo che `PlaceDevice` riempie per i Generatori oggetti del §55). Scritti da Python con `modify()` + `set_editor_property` in transazione:
  `SetProperties` dello strumento MCP sull'array **perdeva elementi** (2 su 3 armi, 1 su 3 munizioni). Verificato nei file OFPA salvati (3 WID e 3 munizioni).
- **Economia:** il device accetta solo legno, pietra, metallo o oro, costo **minimo 1** (non esiste "gratis"). L'isola ha raccolta stile Battaglia
  reale, risorse max 500, contatori di legno/pietra/metallo visibili, oro nascosto e nessuna fonte d'oro (`GoldSiphonValue` 0). Nel livello **non ci sono
  oggetti raccoglibili col piccone** (gli unici BuildingActor sono casse, forzieri e device): i materiali possono arrivare solo dai forzieri, se il loro
  bottino ne contiene. Il device non può usare la PILA (Verse espone solo `SpawnItem`, `CycleToNextItem`, `Enable/Disable`, `ItemSpawnedEvent`).
  Si cambia oggetto colpendo il distributore col piccone.
- Altre opzioni: abilitato all'avvio SÌ, tempo di interazione 0 s, modello PREDEFINITO, squadra/classe QUALSIASI, munizioni delle armi predefinite
  (danno munizioni del tipo se il giocatore non ne ha).
- Catture (Capture "Lit" 1024 × 576 del set di strumenti, nessun attore temporaneo): `docs/qa/uefn_distributori_vicino.png`,
  `docs/qa/uefn_distributori_dalla_strada.png`.
- Salvataggio `save_dirty_packages(True, True)`: 8 pacchetti (2 distributori, 5 device Verse, 1 oggetto esterno), **0 sporchi**. `EditorValidatorSubsystem`
  (MANUAL) sui 7 attori toccati: **7/7 VALID**.

### C. Da provare in gioco (utente)
1. Le due "scrivanie" vicino al parcheggio non si vedono più; PILA, noleggio, boss e Baciccia funzionano come prima.
2. I distributori mostrano gli oggetti e i prezzi; col piccone si passa da un oggetto all'altro.
3. Si riescono a raccogliere legno/pietra/metallo (dai forzieri)? Se no, i distributori non sono usabili: vedi proposte in PLAN.md.
4. Quante munizioni dà un acquisto (impostate 60/15/60: il valore del campo potrebbe essere ignorato dal device).

## 59. Piazza Verdi in UEFN: tranche 1 corretta + tranche 2 Buren (2026-11-28, uefn-builder)

Sorgenti: `exports/piazza_verdi/` (35 asset × LOD0/1/2 = 105 FBX), CSV `verdi_posizioni.csv` (29 righe, tutto in T, yaw 0) e
`verdi_buren_posizioni.csv` (49 righe), texture `blender/textures/piazza_verdi/`. Scheda `ref/piazza_verdi.md` §15. Nessun attore né asset
preesistente cancellato o modificato. Nessun device, teletrasporto o barriera creato. Attori **659 → 719** (+60).
Memoria di sistema (impegno libero, `FreeVirtualMemory`): **7,22 GB all'inizio** (UEFN 17,18 GB privati, Blender chiuso) → minimo 4,87 GB →
**5,31 GB alla fine** (UEFN 18,47 GB). Salvataggio dopo ogni gruppo di ~10 asset.

### A. Collocazione
- **T = (−50000, 130000, 30000) uu** (LUF: Forward −50000, Left −130000, Up 30000). Locale (X; Y; Z) m → UE = (−50000 + 100·X, 130000 − 100·Y,
  30000 + 100·Z); yaw UE = −yaw locale (già nelle colonne `ue_*` dei CSV). Controllo di T già fatto in precedenza (PLAN): valido.
- **Come vederla in editor:** Outliner → cartella `Arte/PiazzaVerdi` → selezionare `Verdi_Suolo_Centro` (o `Verdi_Poste`) e premere **F**
  (inquadra). Oppure portare la camera a LUF (Forward −50000, Left −131900, Up 30170) = punto d'arrivo proposto (0; −19) sul marciapiede
  davanti al fronte D, e guardare verso le Poste (yaw UE −90). Dall'alto: (Forward −62500, Left −130000, Up 32000), pitch −15, verso +X.

### B. Asset (`LaSpezia/Arte/PiazzaVerdi/{Facciate,Fondali,Suolo,Poste,Buren,Verde,Texture,Materiali}`)
- Metodo §12/§49: LOD0 `StaticMeshToolset.ImportFile` col nome finale (materiali/texture off, combine on); `_LOD1/_LOD2` come
  `LaSpezia/_Temp/TMPV_<asset>_LOD1/2`; MI sugli slot (dest + temporanei, per nome di slot) con `StaticMesh.set_material(i, mi)`
  (**non** `set_editor_property('static_materials')`: non applica le MI, e `set_lod_from_static_mesh` rimappa allora tutto sullo slot 0);
  `remove_lods` + `set_lod_from_static_mesh(dest, i, tmp, 0, True)`. Per il portale (FacciaA e FacciaB con la stessa MI Specchio) durante
  l'unione lo slot FacciaB porta temporaneamente `MI_Verdi_Buren_Arancio`, poi torna Specchio. Verifica sezione per sezione: **35/35 con tutte
  le sezioni dei LOD1/2 sullo slot omonimo del temporaneo, 0 slot inutilizzati**. Use Simple Collision As Complex, soglie 1,0/0,2/0,08,
  MinLOD Low/Medium 2 su portali, colonne, vasca e aranci.
- **Triangoli totali 102 074 / 58 855 / 14 165** (LOD0/1/2), identici a PLAN.md: facciate A 3407, B 112, C 3334, D 7205, E 10354, F 5843,
  G 5804, I 4724, L 5067, M 6232, N 3224, O 4149; fondali Azeglio 2648, Chiodo 3540, Colli 1334, Micca 2610, RetroPoste 2178, TommaseoN 2986,
  TommaseoS 3700, Torretto 1946, Veneto 4362, XXSettembreN 3548, XXSettembreS 3358; Poste 4063 / 2763 / 1129; suolo Centro 418, Est 334,
  Ovest 1092, TestataE 182, TestataO 140; portale 56 / 32 / 24; colonna 74, colonna vasca 74, vasca centrale 28; aranci A/B 1974 / 958 / 286.
- **Collisioni:** convessi = UCX degli FBX per ogni asset (contati nei file): Poste 22, Suolo Ovest 36, Centro 20, TestataE/O 7, Est 5,
  portale 3, vasca 4, facciate 1-4, fondali 1-3, colonne e aranci 1 (tronco). Nessuna collisione per-poligono, nessun convesso automatico.
- **Nanite (importante, vale per ogni import futuro):** `ImportFile` crea le mesh con dati Nanite e il solo `nanite_settings.enabled = False`
  non basta: le mesh restano disegnate come Nanite e **Nanite ignora `LDMaxDrawDistance`** (la piazza si vedeva in cielo dallo spawn).
  Correzione: `SetNaniteEnabled(False)` sui 35 asset e **`disallow_nanite = True` su tutti i 60 componenti `Verdi_*`** (prova: Poste con
  cull 10 m disegnata da 45 m finché Nanite è attivo, sparisce con Nanite escluso).

### C. Materiali (`PiazzaVerdi/Materiali`: 27 MI nuove; 4 texture costanti 8 × 8 nuove)
- Riusate senza copie: `MI_Garibaldi_{Acqua, Asfalto, Bugnato_Crema, Bugnato_Grigio, Cubetti, Dettagli, Ringhiere, Intonaco_<9 colori>}`,
  `MI_Fondale_Colline_{N,NE,O,SO}`, `MI_Morin_Prato`, `MI_Albero_Platano_Corteccia`. Acqua delle vasche (Suolo Ovest e vasca centrale) =
  `MI_Garibaldi_Acqua` della fontana di Garibaldi.
- Nuove su `M_Morin_Master_PBR` (`Macro_Int` 0): `MI_Verdi_{LastreScure, Tattile, Buren_Righe, Buren_Microforata, Graniglia, Travertino,
  Calcestruzzo, Marciapiede, TravertinoConci, Mattoni, Poste, Coppi}` (D/N/ORM proprie), `MI_Verdi_Intonaco_{CremaRosa, Rosso, Salmone}`
  (D propria + `T_Garibaldi_Intonaco_N/ORM`), `MI_Verdi_BugnatoLiscio_{Grigio, Sabbia}` (D propria + `T_Garibaldi_BugnatoLiscio_N/ORM`);
  `MI_Verdi_Arancio_Chioma` su `M_Morin_Master_PBR_Masked` (D con alfa).
- **Tinte piene dei portali** (il master non ha Metallic scalare): D = `T_Verdi_Costante_Bianco_D`, N = `T_Verdi_Costante_Piatta_N`,
  ORM = `T_Verdi_Costante_ORM_Metallo` (1,1,1) o `_ORM_Dielettrico` (1,1,0); colore = `Tinta` (sRGB → lineare), roughness = `Roughness_Mult`.
  `MI_Verdi_Buren_Specchio` (235,236,238) metallo r 0,03 · `_Profilo` (200,202,204) metallo r 0,30 · `_Arancio` (225,70,35) · `_Verde`
  (40,165,50) · `_Giallo` (245,205,30) · `_Blu` (30,140,215) r 0,22 · `_NeroOpaco` (14,14,15) r 0,75 (lo specular 0,1 del .blend non è
  esprimibile col master) · `_Bianco` (238,238,234) r 0,30 · `_VetroVerde` (22,120,70) r 0,12. PNG delle costanti in
  `blender/textures/piazza_verdi/T_Verdi_Costante_*.png`.
- Texture: 44 dalla cartella (non importata `T_Verdi_BugnatoLiscio_Bruno_D`: nessuno slot la usa) + 4 costanti; D sRGB (Compress Without
  Alpha tranne `Arancio_Chioma_D`), N Normalmap (gruppo WorldNormalMap, senza flip), ORM Masks; LODBias 0; 2048 px (1024 per Righe,
  Microforata, Tattile, Coppi).

### D. Posa (Outliner `Arte/PiazzaVerdi/{Facciate,Fondali,Suolo,Poste,Buren,Verde}`)
- 29 `FortStaticMeshActor` `Verdi_<Facciata|Fondale|Suolo>_*`, `Verdi_Poste` in T, yaw 0 (duplicati di `Garibaldi_Arredo_Rastrelliera_00`,
  profilo FortStaticMesh, Static, `override_materials` vuoti, `LDMaxDrawDistance` 40000).
- 24 `Verdi_Buren_Portale_<E01..E10, O01..O10, N01..N04>` singoli, materiali per istanza dal CSV su tutti e 4 gli slot (filare E faccia
  interna = slot A, filare O = slot B, come da CSV); N01-N04 yaw UE −90. `Verdi_Buren_Colonna_CT1/CT2`, `Verdi_Buren_ColonnaVasca_CV1/CV2`
  (Z 29910,5), `Verdi_Vasca_Centrale_VC` (Z 29910).
- Aranci: 2 HISM `Verdi_Aranci_A` / `_B` (duplicati di `Garibaldi_Arredi_Albero_LatifogliaA` + `clear_instances`, attore in T, 10 istanze
  ciascuno, `InstanceEndCullDistance` 40000, Z 30003, yaw dal CSV).
- **Fondali Veneto e Chiodo: `Hidden in Game` = SÌ** (attori `Verdi_Fondale_Veneto`, `Verdi_Fondale_Chiodo`). Con il terreno DEM fino a
  5,9 km le loro sfere d'ingombro hanno raggio ~3,5 km: la distanza di taglio (centro − raggio) è negativa o ~200 m da qualunque punto
  dell'isola, quindi nessun `LDMaxDrawDistance` può nasconderli dalla passeggiata (si vedevano due file di case sospese nel cielo a ovest
  dello spawn). In editor restano visibili. Per riattivarli: togliere "Nascosto nel gioco" (vedi problemi aperti).
- Verifica d'invisibilità dallo spawn (1700, −9600, 2 m), cattura puntata sulla piazza a 1,49 km: **solo cielo** dopo le correzioni.

### E. Verifiche (trace in editor)
- Suolo: corsie e marciapiedi Z 0; **cavea −0,90** (879 campioni su 1 m nel settore centrale), gradone −0,45, rampe intermedie; vasche O:
  collisione a **−0,30** (acqua visiva −0,15, fondo −0,45), muro-seduta +0,50, piattaforme 0; vasca centrale: bordo −0,78; fioriere +0,25;
  Poste fino a +5,0 (zoccolo/scalinata). Testate E/O 0.
- Portali: luce libera a 1,0 e 2,3 m (trace lungo X nel centro di E01, N01 e dei filari a X 41; 46,8; 93,2; −44; −96,2: nessun impatto),
  montanti colpiti a Y ±1,55 dal centro, architrave a +2,85. Colonne di testa e della vasca colpite; aranci: tronco colpito, chioma senza collisione.
- **Prova di riempimento** (BFS a 1 m dall'arrivo (0; −19), gradino ≤ 0,5 m, trace orizzontali a +0,5/+1,2): 14 171 celle raggiungibili
  (X −135…+140, Y −47…+43), nessuna fuga oltre ±260 × ±140 m, ma **240 celle di bordo senza suolo** = gli **sbocchi delle vie senza
  pavimento né chiusura** (i fondali non hanno collisione di suolo né muro di fondo, come Garibaldi prima delle barriere): Via Chiodo (X −136,
  Y −12…+7), Tommaseo S (X −108…−96, Y −41) e N (Y +44), d'Azeglio (X −45…−34, Y −39), Torretto (X −45…−31, Y +35…+39; oltre il bordo la
  scalinata parte a +1,0), Micca (X +31…+41, Y −39), Colli (X +30…+42, Y +36), XX Settembre S (X +95…+113, Y −48) e N (Y +43), Veneto e
  angolo SE della testata E (X +115…+141, Y −48…+8). Oltre il bordo si cade nel vuoto (sotto c'è il mare, 300 m più in basso).
- **Fessure fra suolo e facciate** (bordo del suolo prima del muro UCX, misurato a passi di 5 cm): **D 0,21-0,80 m** (X −30…+30: il muro è
  leggermente ruotato, il suolo finisce a Y −23,40), **I fino a 0,65 m** (Y +20, X 43…), **F fino a 0,40 m** (X −96, Y +20…+30),
  **E fino a 0,30 m**. In cattura non si notano, ma un giocatore può infilarci un piede.
- `ValidateAssets` su `PiazzaVerdi` (110 asset) + mappa: **111/111 validi, 0 avvisi**. `EditorValidatorSubsystem` (MANUAL) sui 60 attori
  `Verdi_*`: **60/60 VALID**. Salvataggio finale: **0 pacchetti sporchi**.

### F. Catture (Capture "Lit" 1600 × 900, `r.Streaming.FullyLoadUsedTextures 1`, doppio render)
`docs/qa/uefn_verdi_generale.png` (dalla testata O, 20 m, verso NE), `docs/qa/uefn_verdi_buren.png` (filare E da X 38, 1,6 m: stessa
inquadratura di `arte_verdi_buren_confronto.png`), `docs/qa/uefn_verdi_poste.png` (dall'arrivo (0; −19) verso le Poste).
- **Specchi:** nelle catture riflettono solo cielo e ambiente (cromo lucido), non la piazza: le catture fuori schermo non hanno i riflessi
  Lumen/SSR della vista di gioco. Credibili come acciaio lucido da lontano; da vicino meno della foto (dove riflettono palazzi e alberi).
  Da verificare in gioco con Lumen: se restano "cromati", provare roughness 0,05-0,08 o un Reflection Capture locale.
- **Colori:** arancio/verde/giallo/blu corretti in BaseColor; al sole leggibili (l'arancio tende al rosso), in ombra quasi neri perché le
  catture hanno poca luce indiretta (come le facciate in ombra, vedi Garibaldi §49). Nero opaco OK.

### G. Temporanei e problemi aperti
- Temporanei: **70** `LaSpezia/_Temp/TMPV_SM_Verdi_*_LOD1/2`, **nessun referencer**: eliminabili con conferma dell'utente.
- (blender-artist) **Fondali Veneto e Chiodo**: separare il terreno DEM lontano in mesh compatte (o "finte lontane" entro ~300 m dal centro)
  così da poterli nascondere con `LDMaxDrawDistance`; finché sono nascosti in gioco, in fondo a Via Chiodo e Via Veneto si vede il cielo.
- (blender-artist) Fessure suolo/facciata D (fino a 0,80 m), I (0,65), F (0,40), E (0,30): allungare il marciapiede fino al muro o allineare gli UCX.
- (uefn-builder, dopo la decisione sullo sblocco) Barriere di fondo e pavimenti invisibili nelle 10 vie (come Garibaldi §49 D) e soffitto a
  +32 m; oppure pavimento UCX nei fondali (blender-artist). Senza, chi arriva in piazza può cadere dagli sbocchi.
- Nessuna prova in gioco (vietato avviare sessioni): riflessi degli specchi, colori in ombra e Memory Calculation da leggere dopo un avvio
  dell'utente.

## 60. Componenti dei device spostati via Python, baracchino di Gianni, rimorchiatore Testardo, ripari e casse al faro (2026-11-28, uefn-builder)

Nessuna sessione di gioco avviata, nessun attore né asset cancellato, nessuna pubblicazione. Attori **752 → 781** (+29: 10 baracchino, 2 Gianni, 1 Testardo, 12 ripari, 4 forzieri).
Memoria di sistema (impegno libero, `FreeVirtualMemory`): **7,95 GB all'inizio** (UEFN 18,47 GB privati) → **7,08 GB alla fine** (UEFN 18,72 GB).
Salvataggio dopo ogni gruppo di lavoro; alla fine **0 pacchetti sporchi**.

### A. Bug dei componenti rimasti indietro: diagnosi e regola
- **Meccanismo (riprodotto):** in tutti i device di Fortnite (196 attori controllati) il `BoundingBoxComponent` ha come genitore il componente radice,
  ma **non compare nell'elenco dei figli** (`AttachChildren`) della radice. Quando la radice si sposta, il motore aggiorna solo i figli in elenco: il
  `BoundingBoxComponent` resta con la trasformazione mondo vecchia. Succede sia con `set_actor_location` / `set_actor_location_and_rotation`
  di Python sia con lo strumento MCP `ActorToolset.SetActorTransform` (provato su `NPC_Gianni_Bottegaio`: radice in (2505, −7605, −30), box ancora in
  (1650, −10350, 15)). Gli altri componenti (mesh, widget, capsula d'interazione, ChildActor del personaggio) seguono.
- **Controllo su tutto il livello** (posizione mondo di ogni componente contro genitore × trasformazione relativa, socket compresi): disallineati solo
  `Distributore_Armi` e `Distributore_Munizioni` (box a Z 1, attore a Z −1000). Gli altri scarti trovati sono componenti con **rotazione assoluta**
  voluta (sfere di raggio, anteprime "EditOnly": 101 casi) e gli agganci a socket dei segnalini: non sono errori. Cartelloni `NPC_*_Nome`,
  concessori `Negozio_Concessore_*`, segnalini `*_Segnalino` e device del negozio vecchio: **allineati** (oggi). I file OFPA salvati di Gino, Nonna Pina,
  Baciccia, Nando, Gianni, distributori e pulsanti del negozio contengono già la posizione nuova (letti i double della posizione nei `.uasset`).
- **Correzione applicata:** distributori riallineati (box a Z −1000, riletto). Gianni, i nuovi cartellone/segnalino, i ripari spostati e i forzieri
  nuovi controllati dopo la correzione: 0 componenti disallineati.
- **Regola per spostare un device via Python** (da usare sempre):
  1. dentro `unreal.ScopedEditorTransaction`, `actor.modify()` e `set_actor_location_and_rotation(loc, rot, False, True)` (teleport);
  2. per **ogni** componente con genitore: `c.modify()`, leggere la posizione relativa **copiando i numeri** (`x, y, z = float(r.x), float(r.y), float(r.z)`:
     il `Vector` restituito da `get_editor_property('relative_location')` è un riferimento vivo e cambia col primo `set`), poi
     `c.set_relative_location(Vector(x, y, z + 0.25), False, True)` e subito `c.set_relative_location(Vector(x, y, z), False, True)`: la piccola
     variazione costringe il motore a ricalcolare la trasformazione mondo anche dei componenti fuori elenco;
  3. verifica: per ogni componente senza socket né `absolute_location`, `genitore.get_world_transform().transform_location(relativa)` deve coincidere con
     `get_world_location()` (scarto < 1 uu). `SetActorTransform` dell'MCP **non basta** da solo; il pannello Dettagli/gizmo non è stato provato.

### B. Baracchino "Er Baracchin de Gianni" (`exports/baracchino/`, scheda `ref/baracchino.md` §7)
- **Asset** (`LaSpezia/Arte/Baracchino`, metodo §12/§13: LOD0 `ImportFile` col nome finale, `_LOD1/_LOD2` in `_Temp/TMPB_*`, MI sugli slot con
  `StaticMesh.set_material`, `remove_lods` + `set_lod_from_static_mesh`): tri LOD0/1/2 = scheda: `SM_Morin_Pontone` 1082/540/360 (3 UCX),
  `SM_Morin_Baracchino` 380/190/56 (9 UCX), `SM_Morin_Passerella` 262/131/50 (3), `SM_Morin_CassaArmi` 112/56/46, `SM_Morin_CassettaPesce_Munizioni`
  120/68/18, `SM_Morin_ReteSugheri` 860/358/92, `SM_Morin_Lanterna` 312/202/162, `SM_Morin_Salvagente` 576/384/64 (1 UCX ciascuno). Bbox = Blender
  (scala 1:1, nessuna rotazione). Sezioni di LOD1/2 sugli slot giusti. Nanite off, Use Simple Collision As Complex, soglie 1,0/0,2/0,08, MinLOD Low/Medium
  0 su pontone/casotto/passerella, 1 sui prop.
- **Materiali:** nuove `MI_Morin_Baracchino` e `MI_Morin_Baracchino_Tavole` su `M_Morin_Master_PBR` (`Macro_Int` 0) con `T_Morin_Baracchino_{D,N,ORM}`
  e `T_Morin_Baracchino_Tavole_{D,N,ORM}` (2048; D sRGB senza alfa, N Normalmap/WorldNormalMap, ORM Masks, LODBias 0). Slot `M_Morin_Imbarco_Legno`
  → `MI_Morin_Imbarco_Legno` esistente (nessuna copia).
- **Posa** (Outliner `Arte/Baracchino`, 10 `FortStaticMeshActor` duplicati da `Arte_Arredi_Gazebo`, `disallow_nanite` sì): `Arte_Baracchino_Pontone`,
  `_Casotto`, `_Passerella`, `_CassaArmi_00`, `_Cassetta_00..02`, `_Rete_00`, `_Lanterna_00`, `_Salvagente_00` dal CSV. **Unica deroga:** passerella a
  **Z −2** (CSV 0), vedi verifiche.
- **Verifiche (trace in editor):**
  - Profilo della passerella a 1 cm su tre file (X 22,65 / 23,2 / 23,75 m): camminamento 0 → ciglio −0,5 → piastra → rampa → piano −30. Con la posa
    del CSV la piastra era a **+2,0** (gradino 2,5 cm sul ciglio) e la rampa finiva a **−25,9** sopra il piano a −30 (**gradino 4,1 cm**): l'UCX
    della rampa non arriva al piano. Abbassata la passerella di 2 cm: piastra a 0,0 (0,5 cm sul ciglio), salto finale **2,1 cm**. Correzione vera in
    Blender (UCX della rampa fino a −30, poi passerella di nuovo a Z 0).
  - New jersey: `Arte_Dettagli_NJPlastica_Bianca` istanza 0 finisce a X 22,30 m, la passerella inizia a X 22,50: **20 cm liberi**, nessuno spostamento.
  - Corsia del camminamento (capsula r 34, X 19,6-30 m, Y 84-88,6): libera; nessun pezzo nuovo oltre il ciglio verso la città.
  - Linea di vista: 4680 raggi dalle 3 pedane verso il volume delle antenne: **0** colpiscono attori del baracchino.
  - Piano del pontone a −30 su X 21-27 / Y 75-79 m; acqua a −100.
  - **Scaletta di risalita: nessuna collisione propria.** Il fianco ovest del pontone è una parete verticale (X 20,94 m) dall'acqua al piano: si risale
    solo se Fortnite fa scavalcare un bordo di 70 cm dall'acqua. Da provare in gioco; se non funziona, blender-artist aggiunge UCX a gradini
    sulla scaletta (≤ 35 cm l'uno) o un piano inclinato sommerso.
- **Gianni:** `NPC_Gianni_Bottegaio` spostato a **(2505, −7605, −30) yaw −90** con la regola di A (box, mesh, capsula e personaggio verificati sul posto;
  suolo sotto i piedi −30 = pontone; nessuna compenetrazione con il casotto; tetto a +2,27 m). Interazione: dal punto (2505, −7810, −30) i trace a 0,9 e 1,2 m
  colpiscono la `InteractCapsule` di Gianni oltre il banco (fronte del banco a Y −77,50 m, alto ~1,0 m sul piano): **raggiungibile**, il vano del banco non
  la blocca. Percorso della capsula del giocatore dalla rampa al punto d'interazione libero (fascia Y −77,9 m); la striscia davanti al banco è 1,5 m.
- **Nome e segnalino** (cartella `NPC/Negozio`, duplicati di quelli di Gino, poi riallineati come in A):
  `NPC_Gianni_Nome` (Cartellone) testo **"Gianni"**, in (2505, −7700, 89) **yaw −10** (si legge da yaw −100: da chi arriva dalla passerella e dal
  camminamento lato spawn), scritta a ~2,0 m dal piano, dentro il vano sopra il banco; `NPC_Gianni_Segnalino` (Indicatore mappa) in (2505, −7605, 210),
  icona **SHOPPING** (borsa della spesa), colore icona e testo **oro** (1,0; 0,72; 0,08), testo "Er Baracchin de Gianni", mappa ENTRAMBI. Il manager
  `Negozio_Gianni_Manager` non è stato toccato.
- Catture: `docs/qa/uefn_baracchino.png` (dal camminamento), `docs/qa/uefn_baracchino_spawn.png` (dalla pedana 2 verso il ponte). Nella cattura Lit il
  fronte del casotto è quasi nero: è in controluce (sole alle spalle, lato mare) e le catture fuori schermo hanno poca luce indiretta (come §49/§59);
  in BaseColor colori e scritte (insegna, lavagna dei prezzi in PILA) sono giusti. Da guardare in gioco con Lumen.

### C. Rimorchiatore "Testardo"
- `SM_MoloItalia_Rimorchiatore_Testardo` in `Arte/MoloItalia` (LOD0 + `_Temp/TMPT_*_LOD1/2`): tri **2504/1960/160**, bbox 30,0 × 10,8 × 16,1 m
  (= Ostinato v2), 2 UCX, slot unico `M_MoloItalia_Tinte` → `MI_MoloItalia_Tinte` (come l'Ostinato; il nome è geometria, non texture), Nanite off,
  Simple as Complex, soglie e MinLOD (Low/Medium 2) copiati dall'Ostinato v2.
- `Arte_B3_Rimorchiatore_Testardo` (duplicato dell'Ostinato, cartella `Arte/MoloItalia/barche`) in **(61724,49; 23847,42; −103) yaw 46,3821**; collisione
  verificata (ponte a +0,97 m, tuga a +6,17 m).
- `Arte_B3_Rimorchiatore_Ostinato` **nascosto** in gioco (`Hidden in Game`) e in editor (componente non visibile), collisione dell'attore e del componente
  **spenta**; non cancellato.
- Ricerca "NATO"/"OSTINATO": l'unica mesh con quel nome è `SM_MoloItalia_Rimorchiatore_Ostinato_v2`, usata solo dall'attore nascosto; nessuna texture con
  quel nome (le scritte sono geometria). Cattura `docs/qa/uefn_testardo.png`: "TESTARDO" leggibile per intero a centro nave.

### D. Faro: ripari e casse (zona del "Capo delle Ombre", ramo 2 del Molo Italia)
Terna di lavoro: origine nel faro (67860, 32710), s lungo l'asse del ramo (yaw 46,38°, s < 0 verso la radice), t trasversale (t > 0 lato scogliera).
Molo: strada a Z 0 da t −11 a 0 m (oltre t −11 si cade in acqua), marciapiede a +0,12 da t 0 a +4,5 m, poi scogliera. Boss a s −12,6 t −3,3; scorta a
s −20,4 t −3,3.
- **10 gruppi di ripari, 12 attori** (Outliner `Arte/MoloItalia/Ripari`; prop di Fortnite con **`is_invulnerable` = SÌ** perché non si distruggano a colpi,
  e new jersey del progetto):

| Attore | Tipo | s, t (m) | Alto | Note |
|---|---|---|---|---|
| `Faro_Riparo_Barriera_01` | `Apollo_TaskForce_Barrier_01` (barriera in calcestruzzo 2,6 m) | −80, −8 | 0,96 | di traverso |
| `Faro_Riparo_Cassonetto_01` | `Utility_Dumpster_01` | −60, +2,3 (marciapiede) | 1,75 | lungo l'asse |
| `Faro_Riparo_Container_01` | `Apollo_Industrial_ShippingContainer_01` (6,1 × 2,5 m) | −56, −7,9 | 2,94 | di traverso, a filo del bordo ovest |
| `Faro_Riparo_NewJersey_01/02` | `SM_Morin_NewJersey` (stesse MI del molo) | −40, −3,5 / −1,5 | 0,81 | coppia di traverso |
| `Faro_Riparo_Casse_01` | `BP_Container_Boxes_D` (casse di legno) | −35,5, +2,3 | 1,59 | marciapiede |
| `Faro_Riparo_Barriera_02/03` | barriera in calcestruzzo | −26, −8 / +2,5 | 0,96 | ingresso dell'arena |
| `Faro_Riparo_Cassonetto_02` | cassonetto | −23,8, −4,9 | 1,75 | di traverso, 11 m dal boss |
| `Faro_Riparo_Container_02` | container | −17, −9,7 | 2,94 | lungo l'asse, a filo del bordo ovest, fianco del boss |
| `Faro_Riparo_NewJersey_03/04` | new jersey | −6, −8,5 / −6,5 | 0,81 | oltre il boss, verso il faro |

- **Casse:** 4 forzieri nuovi, duplicati di `Forziere_07_FiancoPanchinaMolo` (stessa classe `Tiered_Chest_Athena_C` e stesse impostazioni di bottino),
  cartella `Combattimento/Casse`: `Forziere_08_FaroContainer` (s −59, t −8), `Forziere_09_FaroNewJersey` (−42, −2,5), `Forziere_10_FaroBarriera`
  (−28, +2,5, marciapiede), `Forziere_11_FaroTestata` (−4, +2,5).
- **Verifiche:** sovrapposizioni con altri attori nessuna (overlap e griglie di trace; spostati `Casse_01` e `Cassonetto_01` lontano dai new jersey del
  marciapiede e `Container_02` a filo del bordo, per non lasciare fessure); passaggio: per ogni sezione ogni 1 m da s −90 a −2 la striscia libera più larga
  (capsula) è **≥ 5,8 m** (minimo a s −20, dove ci sono anche i new jersey e il forziere esistenti); nessun riparo sugli spawner del boss e della scorta.
  Linee di tiro dal boss (occhi a 1,5 m) verso il punto 0,8 m dietro ogni riparo: container, cassonetti e casse coprono a 0,6/1,0/1,5 m; barriere e new
  jersey sono **mezze coperture** (coprono a 0,6 m, non a 1,0 m: ci si accuccia); Barriera_01 e Container_01 sono già coperti da ripari più vicini al boss.
- Cattura `docs/qa/uefn_faro_ripari.png` (dalla radice del ramo 2, 9 m d'altezza, verso il faro).

### E. Validazione, temporanei
- `EditorValidatorSubsystem.is_object_valid` (MANUAL) sui 33 attori nuovi o toccati: **33/33 VALID**; `is_asset_valid` sui 17 asset nuovi (cartella
  Baracchino + Testardo): **17/17 VALID**.
- Temporanei nuovi in `LaSpezia/_Temp` (non cancellati, nessun referencer): `TMPB_SM_Morin_{Pontone, Baracchino, Passerella, CassaArmi,
  CassettaPesce_Munizioni, ReteSugheri, Lanterna, Salvagente}_LOD1/LOD2` (16) e `TMPT_SM_MoloItalia_Rimorchiatore_Testardo_LOD1/LOD2` (2).
  `_Temp` contiene ora 156 asset in tutto.

### F. Da provare in gioco (utente)
1. Distributori e device spostati in passato: niente più cartelli o box "fantasma" al posto vecchio.
2. Si scende dalla passerella senza scalini, si parla con Gianni dal punto davanti al banco, il nome "Gianni" si legge arrivando dal camminamento,
   sulla minimappa c'è la borsa dorata.
3. Dopo un tuffo vicino al pontone ci si riesce ad arrampicare sul fianco/scaletta (bordo 70 cm). Se no: UCX a gradini (blender-artist).
4. Al faro: ripari utili contro il boss e la scorta, nessun incastro fra ripari e bordo, le guardie non restano bloccate dietro i container;
   i 4 forzieri nuovi danno lo stesso bottino degli altri.

## 61. Audit editor/disco (OFPA) e Piazza Verdi "sospesa" (2026-11-28 sera, uefn-builder)

Nessuna sessione di gioco avviata, nessun attore né asset cancellato, nessuna pubblicazione, nessun commit. Attori 805 (794 pacchetti OFPA).
Memoria (`FreeVirtualMemory`): 7,70 GB all'inizio (UEFN 18,74 GB privati, client Fortnite chiuso) → 6,76 GB alla fine.

### A. Metodo
1. **Copia di sicurezza** di tutti i 794 OFPA prima di toccare qualsiasi cosa, nella cartella temporanea della sessione (`ofpa_prima`, 10,2 MB; può
   essere svuotata a fine sessione).
2. Controllo diretto sui file: per ogni attore i 3 double della `RelativeLocation` del componente radice cercati nel `.uasset` (come verse-dev) e la
   presenza nel name table delle proprietà booleane chiave (`bHidden`, `bHiddenInGame`, `bVisible`, `bDisallowNanite`, `bActorEnableCollision`,
   `bCanBeDamaged`): un bool viene scritto solo se diverso dal predefinito, quindi "nome presente" = valore non predefinito su disco.
3. **Risalvataggio completo dallo stato dell'editor**: in 9 transazioni da 100 attori, `actor.modify()` + `modify()` su **tutti** i componenti; verificato
   che ogni pacchetto risultasse sporco (805/805); `EditorLoadingAndSavingUtils.save_packages`. Un risalvataggio senza modifiche è deterministico (cambiano
   solo GUID e hash dell'intestazione, provato su `Verdi_Poste`), quindi ogni altra differenza fra copia e file nuovo = stato dell'editor mai salvato.
4. Confronto proprietà per proprietà (parser dei tag UE5, fuori dall'editor) fra la copia e i file nuovi, per tutti i 794 file.

### B. Risultato
- **Posizioni: nessuna discrepanza.** 544 attori con radice fuori dall'origine: tutte le posizioni dell'editor erano già su disco (prima e dopo). Unici
  scarti: `LevelBounds` (ricalcolato dal motore) e la posizione relativa interna degli 8 `BP_FortWaterBodyCubeVolume_C` (costruzione del device).
- 372 file erano stati salvati con la versione precedente di UEFN (fino al 21/11, changelist 60598086; ora 60809112): le loro differenze sono solo di
  formato (delegati, distanze di taglio calcolate, limiti in cache). Nessuna proprietà voluta persa.

| Attore / gruppo | Proprietà | Editor | Disco prima | Disco dopo |
|---|---|---|---|---|
| Piazza Verdi: 58 `FortStaticMeshActor` (facciate, fondali, suolo, Poste, Buren) + 2 HISM aranci | `disallow_nanite` | SÌ | **SÌ** (già salvato) | SÌ |
| `Verdi_Fondale_Veneto`, `_Chiodo` | Nascosto in gioco, `LDMaxDrawDistance` 40000 | SÌ | **SÌ** | SÌ |
| Portali di Buren (24) | `OverrideMaterials` | come CSV | uguale (nessuna differenza) | uguale |
| `Faro_Riparo_*` (8 prop di Fortnite: barriere, cassonetti, container, casse) | `can_be_damaged` | **SÌ** (danneggiabili) | SÌ (predefinito) | **NO** (corretto) |
| `Faro_Riparo_*` | `is_invulnerable` | NO | – | NO: valore calcolato, il salvataggio lo rimette a False. **Non usarlo** |
| `Faro_Riparo_NewJersey_01..04` | `can_be_damaged` | NO | NO | NO (mesh statiche del progetto) |
| `Verdi_Riparo_Fioriera_01..08` | `can_be_damaged` | NO | **NO** (già salvato) | NO |
| `Verdi_Riparo_Fioriera_01..08` | piante generate dal prop (seme, mesh dei socket) | presenti | assenti | salvate (solo estetica) |
| `Arte_B3_Rimorchiatore_Ostinato` | nascosto; collisione attore e componente | nascosto / spenta | **uguale** | uguale |
| `Arte_B3_Rimorchiatore_Testardo` | posizione (61724,49; 23847,42; −103) | | uguale | uguale |
| `NPC_*_Nome`, `*_Segnalino`, `NPC_Gianni_*`, concessori, negozio vecchio, distributori (Z −1000) | posizione, yaw | | uguale | uguale |
| Cartelloni, segnalini, popup (`PropertyData`) | testo | | stesso testo, formato vecchio | stesso testo in formato `NSLOCTEXT` (solo formato) |
| `Boss_Garibaldi_Manager` | campi Verse `EscortSpawner2`/`UseEscortSpawner2` e collegamenti agli eventi delle guardie | presenti (Tappa 6) | **assenti** | salvati |
| `NPC_Verdi_Gegia_Segnalino`, `NPC_Verdi_Carlin_Segnalino` | `MiniMapData.bIsVisible` | NO (all'avvio) | **predefinito (SÌ)** | NO |
| Baracchino (10 attori, `Arte_Baracchino_Passerella` a Z −2), `Forziere_08..11` | posizione, flag | | uguale | uguale |
| 13 device Verse (`*_Manager`) | Visibile in gioco | NO | **NO** | NO |
| Device Verse, premi dei boss, barriere e teletrasporti di Garibaldi, `Luce_OraDelGiorno` | collisione dei componenti, stato di gioco (`PlayingStateTracker`, `DaySequenceDeviceVerseState`, `AllowBoundsTransition`) | predefinito | stato salvato durante sessioni passate | predefinito: stato di runtime che il device ricalcola all'avvio. Opzioni dei device (ora del giorno, nebbia, sole, Visibile in gioco) invariate |

Salvataggio finale: **0 pacchetti sporchi**. Ricontrollo dal disco: 0 posizioni diverse, 58/58 mesh di Verdi con `bDisallowNanite`, fondali Veneto/Chiodo
con `bHidden`, `Boss_Garibaldi_Manager` con `EscortSpawner2`, 8/8 ripari del faro con `bCanBeDamaged`.

### C. Regola (vale per tutti gli agenti)
1. Ogni scrittura via Python su attori o componenti va **dentro `unreal.ScopedEditorTransaction`** e **dopo `modify()`** sull'attore **e** su ogni componente
   toccato. Senza `modify()` il pacchetto OFPA non diventa sporco: il salvataggio lo salta, l'editor dice "0 pacchetti sporchi" e in gioco arriva lo stato vecchio.
2. Prima di salvare: `unreal.EditorLoadingAndSavingUtils.is_package_dirty(actor.get_outermost())` deve essere True per ogni attore modificato.
3. Dopo il salvataggio **rileggere dal disco** `Documents/Fortnite Projects/LasPezia_Island/Content/__ExternalActors__/<percorso del pacchetto>.uasset`
   (posizione = 3 double della `RelativeLocation`; bool = nome della proprietà presente nel file se diverso dal predefinito). Una data del file più vecchia
   della modifica è un campanello d'allarme.
4. Prop di Fortnite indistruttibili: **`can_be_damaged = False`** ("Can be Damaged" nel pannello Dettagli), non `is_invulnerable`.
5. Per i device classici preferire `DeviceToolset` (opzioni utente) o `ObjectToolset.SetProperties`, sempre con il controllo del pacchetto sporco.

### D. Piazza Verdi "sospesa in aria" (catture Lit 1600 × 900 in editor, `r.Streaming.FullyLoadUsedTextures 1`)
Dalla passeggiata (Verdi a 1,5-1,8 km, 300 m più in alto, sopra il mare: T = (−50000, 130000, 30000)):
- `docs/qa/uefn_verdi_sospesa_spawn.png` (spawn → T, pitch 11°), `_spawn_alto.png` (campo 100°, +15°), `_finepasseggiata.png` (X 550 m), `_faro.png`:
  **solo cielo** nella direzione della piazza; nessuna casa sospesa visibile dalla passeggiata (Nanite escluso e fondali Veneto/Chiodo nascosti funzionano).
Da dentro (quota della piazza):
- `_dentro_chiodo.png`: Via Chiodo finisce con un **bordo netto di asfalto contro il cielo**; oltre, una collina lontana che parte **sotto** il livello della
  strada (il fondale Chiodo è nascosto in gioco). È l'effetto "sospesa".
- `_bordo_chiodo_basso.png` (dal fondo di Via Chiodo, 35° verso il basso): oltre il bordo il terreno DEM e il golfo **300 m più in basso**.
- `_dentro_veneto.png`: in fondo a Via Veneto, oltre l'ultimo portale, strada aperta sul cielo (fondale nascosto).
- `_dentro_xxsettembre_s.png`, `_dentro_tommaseo_s.png`: **chiusi** dai fondali (case in fondo alla via): qui l'illusione regge.
- `_alto_ovest.png` (35 m sopra il centro, verso Chiodo) e `_alto_sud.png` (verso XX Settembre e il mare): la piazza è un'isola di palazzi con golfo e
  colline 300 m sotto; i fondali sono quinte sottili con il vuoto dietro.

### E. Proposte (blender-artist, poi uefn-builder); nessuna modellazione fatta
1. **Fondali Chiodo e Veneto separati in due pezzi**: (a) case vicine compatte entro ~150 m dal centro della piazza (raggio d'ingombro piccolo, quindi
   `LDMaxDrawDistance` 40000 basta a nasconderle dalla passeggiata) da togliere da "Nascosto in gioco"; (b) colline lontane come pezzo a sé (punto 3).
2. **Anello di città bassa attorno alla piazza** (300-400 m di raggio, a quota piazza): tetti e strade low poly (≤ 5k tri per pezzo, tessere di ~150 m così
   ognuna ha un raggio piccolo e si taglia da lontano), con una **"gonna" verso il basso** sul bordo esterno: chi guarda oltre i palazzi o dal fondo di una
   via vede tetti, non il golfo 300 m sotto.
3. **Orizzonte**: colline come anello di quinte attorno a T con raggio ≤ 800 m e `LDMaxDrawDistance` ~60000: da dentro sempre visibili, dalla passeggiata
   (≥ 1,5 km) tagliate. In alternativa spostare T più lontano (≥ 5 km) per un orizzonte più ampio (richiede di spostare tutti gli attori di Verdi e le
   destinazioni dei teletrasporti).
4. **Nebbia locale** (uefn-builder): secondo device Day Sequence Modifier con `Blending` = Volume attorno a Verdi (nebbia più densa, `FogHeightFalloff` più
   alto) per sfumare orizzonte e vuoto sotto la piazza. Da provare dopo 1-3: da sola non nasconde il bordo di Via Chiodo.
5. Sbocchi aperti: restano le barriere della Tappa 6 (`Verdi_Barriera_*`); con l'anello di città gli sbocchi possono finire contro facciate di testata.

## 62. Anello di Piazza Verdi, "Er Noleggio de Gino", pontone e passerella v2 di Gianni (2026-11-28 sera, uefn-builder)

Nessuna sessione di gioco avviata, nessun attore né asset cancellato, nessuna pubblicazione, nessun commit. Attori **805 → 864** (+59: 49 anello, 8 noleggio,
pontone e passerella v2). Memoria (`FreeVirtualMemory`): **14,87 GB all'inizio** (UEFN 16,46 GB privati) → **12,33 GB alla fine** (UEFN 18,43 GB; virtuale
totale 39,85 GB dopo il nuovo file di paging). Alla fine **0 pacchetti sporchi** (mappa e contenuti).

### A. Crash dell'editor e riapertura
- Subito dopo i primi due import di prova (non ancora salvati) UEFN si è chiuso con `EXCEPTION_ACCESS_VIOLATION` (lettura 0x18) dentro uno script Python
  che chiamava `StaticMeshEditorSubsystem.has_vertex_colors` su una mesh appena importata (più `agg_geom` di una mesh vecchia). Causa più probabile:
  `has_vertex_colors` legge i dati di render mentre la mesh è ancora in compilazione asincrona. **Non usarla** subito dopo un import; il colore vertice si
  controlla a vista (cattura BaseColor/Lit). Perso solo il lavoro non salvato (i 2 import di prova), rifatti.
- Riapertura: l'eseguibile lanciato con il `.uefnproject` come argomento si è fermato al **pannello Home** (riga di comando vuota nel log, nessuna mappa:
  0 attori, mondo `Untitled`). Aperto il progetto da *I miei progetti → LasPezia_Island → Apri*; poi 805 attori.

### B. Anello di Piazza Verdi (`exports/piazza_verdi/verdi_anello_posizioni.csv`, 49 asset)
- **Import:** `AssetImportTask` + **`FbxFactory` esplicita** (automated, `replace_existing` False, materiali/texture off, combine on, niente collisione
  generata, **`vertex_color_import_option = REPLACE`**: le tessere di città usano `M_Fondale_Facciate` col colore vertice, che `ImportFile` scarta).
  LOD0 col nome finale in `LaSpezia/Arte/PiazzaVerdi/Anello`, `_LOD1/_LOD2` in `_Temp/TMPV3_<asset>_LOD1/2`, poi `remove_lods` +
  `set_lod_from_static_mesh` (§12/§13). Salvataggio dopo ogni asset.
- **Triangoli LOD0/1/2 = CSV su 49/49** (totale 47 766 / 33 289 / 23 447). Bbox dei LOD1/2 uguali al LOD0 (città: ±70 uu in Z). Case Chiodo
  2900/1460/876 (2 UCX, come il fondale vecchio), Veneto 3722/2718/1080 (2 UCX); città 22 tessere 382-1890 tri; colline 800/400/160 o 400/200/80.
- **Materiali:** slot `M_X` → `MI_X` esistente (nessuna MI nuova): `MI_Garibaldi_*`, `MI_Verdi_Marciapiede`, `MI_Garibaldi_Asfalto`, `MI_Morin_Prato`,
  `MI_Fondale_Facciate` (colore vertice), `MI_Fondale_Colline_<settore>`. Nessuno slot senza MI. Colore vertice visibile nelle catture (facciate tinte).
- **Impostazioni asset:** Nanite off (`SetNaniteEnabled` false dello strumento, non solo la proprietà), soglie 1,0/0,2/0,08, Simple as Complex,
  **MinLOD Low/Medium 0** (l'import mette 2), città e colline **senza collisione** (`remove_collisions`), case con i loro UCX.
- **Attori** (cartella `Arte/PiazzaVerdi/Anello`, 49 `FortStaticMeshActor` duplicati da `Verdi_Fondale_Micca`, etichetta = colonna `nome`): tutti in
  T = (−50000, 130000, 30000), yaw 0, scala 1; **`disallow_nanite` SÌ**; Static; città e colline profilo **NoCollision**, collisione attore spenta,
  `CanCharacterStepUpOn` No; case `FortStaticMesh` con collisione; *Cast Shadow* sì su case e città, **no sulle colline**. `Verdi_Fondale_Chiodo/_Veneto`
  restano nascosti (non toccati); le `_Case` sono visibili.
- **Scarto dal CSV: `LDMaxDrawDistance` di 28 pezzi ridotta.** Le distanze del CSV valgono per `r.ViewDistanceScale` = 1, ma in Fortnite la distanza di
  taglio è moltiplicata per la scala della qualità "Distanza visiva": letta in editor cambiando `sg.ViewDistanceQuality` e ripristinandolo: Bassa 1,0,
  Media 1,33, **Alta 2,0, Epica 2,0** (Cinematografica 10). L'editor è su Alta (2,0). Con i valori del CSV dallo spawn e dalla fine della passeggiata si
  vedevano le colline come nastri nel cielo e alcuni palazzi (`docs/qa/uefn_verdi_anello_spawn_ldcsv_vds2.png`, `_finepasseggiata_ldcsv_vds2.png`).
  Nuovo valore = min(CSV, (`dist_min_morin` meno raggio)/2 − 20 m, arrotondato a 5 m): così nulla compare dalla Morin fino a scala 2,0, e a scala 2,0
  ogni pezzo resta visibile da tutta la piazza (`dist_max_piazza` ≤ 2 × LD per 49/49). Valori applicati con `set_cull_distance` (aggiorna anche
  `CachedMaxDrawDistance`):

| Pezzo | LD CSV → nuova (uu) | | Pezzo | LD CSV → nuova (uu) |
|---|---|---|---|---|
| CittaBassa_B5 | 55000 → 48500 | | Colline_12 | 65000 → 42500 |
| CittaBassa_C6 | 50000 → 43500 | | Colline_13 | 65000 → 40000 |
| CittaBassa_D6 | 50000 → 39000 | | Colline_14 | 60000 → 37500 |
| CittaBassa_E5 | 55000 → 36000 | | Colline_15 | 60000 → 35500 |
| CittaBassa_F3 | 55000 → 54000 | | Colline_16 | 60000 → 34000 |
| CittaBassa_F4 | 55000 → 46500 | | Colline_17 | 60000 → 34000 |
| Colline_01 | 80000 → 70000 | | Colline_18 | 55000 → 34500 |
| Colline_02 | 80000 → 75500 | | Colline_19 | 55000 → 35500 |
| Colline_06 | 75000 → 70000 | | Colline_20 | 60000 → 36000 |
| Colline_07 | 80000 → 64000 | | Colline_21 | 65000 → 37500 |
| Colline_08 | 75000 → 56500 | | Colline_22 | 70000 → 40000 |
| Colline_09 | 75000 → 50500 | | Colline_23 | 80000 → 45500 |
| Colline_10 | 70000 → 46500 | | Colline_24 | 80000 → 53500 |
| Colline_11 | 70000 → 44000 | | Colline_25 | 75000 → 61500 |

  Gli altri 21 pezzi (case, 16 tessere di città, Colline_03/04/05) hanno la LD del CSV. **Conseguenza:** con Distanza visiva Bassa (1,0) 22 settori di
  colline e 5 tessere (B5, C6, D6, E5, F4) possono spegnersi visti dai punti più lontani della piazza (dal centro restano quasi tutti), con Media (1,33)
  16 colline (09-24) e la tessera E5. Soluzione vera in Blender
  (sotto, "Problemi aperti").
- **Catture** (Lit 1600 × 900, `r.Streaming.FullyLoadUsedTextures 1`, editor su Distanza visiva Alta = scala 2,0):
  - dalla passeggiata verso T: `docs/qa/uefn_verdi_anello_spawn.png` (spawn, campo 90°), `_spawn_largo.png` (100°, +15°), `_finepasseggiata.png`
    (X 550 m), `_faro.png`: **solo cielo** nella direzione della piazza;
  - da dentro: `_dentro_chiodo.png` (fondo di Via Chiodo) e `_dentro_veneto.png` (fondo di Via Veneto): le vie finiscono contro le case, niente
    bordo contro il cielo; `_alto_ovest.png` (35 m sopra il centro, verso Chiodo): tetti di città bassa, alberi dei Giardini e colline al posto del
    vuoto; `_alto_sud.png` (verso −Y, cioè verso la Morin): palazzi della città bassa fino all'orizzonte, colline ai lati.
  - Un test con gli attori dell'anello nascosti temporaneamente (`set_is_temporarily_hidden_in_editor`, poi ripristinato) ha confermato che i nastri nel
    cielo erano solo pezzi dell'anello.

### C. "Er Noleggio de Gino" e v2 di Gianni (`exports/baracchino/baracchino_noleggio_posizioni.csv`)
- **Asset** (`LaSpezia/Arte/Baracchino`, stesso metodo: FbxFactory senza colore vertice, LOD1/2 `_Temp/TMPN_*`): tri LOD0/1/2 e UCX —
  `SM_Morin_BaracchinoNoleggio` 380/190/56 (9 UCX, bbox = `SM_Morin_Baracchino`), `SM_Morin_Casco` 206/134/74 (1), `SM_Morin_PannelloChiavi` 90/44/10 (1),
  `SM_Morin_TavolaSurf` 113/56/36 (1), `SM_Morin_Tanica` 56/28/**52** (1; il LOD2 ha più triangoli del LOD1: da sistemare in Blender, innocuo),
  `SM_Morin_CimaRotolo` 576/240/144 (1), `SM_Morin_Pontone_v2` 1082/540/360 (**5 UCX**: 3 + 2 gradini), `SM_Morin_Passerella_v2` 262/131/50 (3).
  Bbox di pontone e passerella v2 identiche alle v1. Nanite off, Simple as Complex, soglie 1,0/0,2/0,08, MinLOD Low/Medium 0 su casotto/pontone/passerella,
  1 sui prop (come §60.B). `SM_Morin_Salvagente` **riusato** (nessun FBX nuovo, atlante di Gianni).
- **Texture e MI:** `T_Morin_BaracchinoNoleggio_{D,N,ORM}` e `T_Morin_BaracchinoNoleggio_Tavole_{D,N,ORM}` da `blender/textures/baracchino/` (2048; D sRGB
  senza alfa, N Normalmap, ORM Masks non sRGB, **LODBias 0** messo dopo che la ricompressione era finita); `MI_Morin_BaracchinoNoleggio` e
  `MI_Morin_BaracchinoNoleggio_Tavole` = copie di `MI_Morin_Baracchino(_Tavole)` (`M_Morin_Master_PBR`, `Macro_Int` 0) con le texture nuove.
- **Posa** (10 `FortStaticMeshActor` duplicati da `Arte_Baracchino_Salvagente_00`, `disallow_nanite` SÌ, `unreal.Rotator(roll, pitch, yaw)` dal CSV):
  in `Arte/Baracchino/Noleggio` `Arte_Noleggio_Casotto` (2440, −9295, 15) yaw 180, `_Casco_00/01`, `_PannelloChiavi_00`, `_TavolaSurf_00` (pitch 72),
  `_Salvagente_00`, `_Tanica_00`, `_Cima_00`; in `Arte/Baracchino` `Arte_Baracchino_Pontone_v2` (2400, −7700, −30) e `Arte_Baracchino_Passerella_v2`.
- **Vecchi nascosti, non cancellati:** `Arte_Baracchino_Pontone` e `_Passerella`: Nascosto in gioco, componente non visibile, collisione attore e
  componente spenta (come l'Ostinato, §60.C).
- **Scarto dal CSV: `Arte_Baracchino_Passerella_v2` a Z −2 (CSV 0).** Trace a 1 cm su tre file (X 22,65 / 23,2 / 23,75 m) con la posa del CSV:
  camminamento 0 → ciglio −0,5 → **piastra +2,0 (gradino 2,5 cm)** → rampa continua → piano del pontone −30 (la correzione della rampa funziona: niente
  salto finale). La piastra della v2 è rimasta 2 cm troppo alta. A Z −2: 0 → −0,5 → 0,0 → rampa → −30, **salto massimo 0,5 cm** su tutte e tre le file.
- **Gradini di risalita del pontone v2:** trace verticali sul fianco ovest: piano −100 (X 20,15-20,55 m), −65 (X 20,55-20,95), poi il piano −30;
  larghezza circa 60 cm (Y 77,85-78,45 m). Alzate 35 cm.
- **Corsia e vista:** casotto e prop fra Y −90,8 e −94,1 m (cordolo a 89,2): **corsia del camminamento libera**. Aiuole vicine (istanze HISM a X 18,6-22,2 e
  26,6-30,2 m): tavola da surf a 7 cm, cima a 15 cm, nessuna sovrapposizione; nessuna sovrapposizione con altri attori. **Linea di vista:** 5400 raggi
  dagli occhi sulle pedane di spawn (X 13,5-16,5 · Y 95-99 m, Z 1,85 m) al volume delle antenne, contro i box d'ingombro dei 10 attori nuovi: **0 colpiti**.
- **Gino** (`NPC_Info_Gino`, regola §60.A): **(2485, −9300, 15) yaw 90**; `NPC_Info_Gino_Nome` (Cartellone) in **(2485, −9205, 134) yaw 170** (come
  Gianni ribaltato di 180°: dentro il vano, scritta a ~2 m dal piano); `NPC_Info_Gino_Segnalino` in **(2485, −9300, 255)** yaw 90. Componenti verificati:
  0 disallineati. Personaggio (`Character_Mannequin`) dietro il banco, 0,9 m dal retro, nessuna compenetrazione. `NPC_Info_Gino_Dialogo` (popup, nessuna
  presenza in gioco) lasciato a (3240, −9230).
- **Interazione:** in editor la `InteractCapsule` di Gino **non aveva stato fisico** (nessun trace la colpiva, né nel punto nuovo né in quello vecchio);
  ricreato con `set_collision_enabled` (spento/riacceso) + `set_capsule_size` con gli stessi valori (r 27,9, mezza altezza 94). Dopo: dal punto
  (2485, −9080, 15) i trace di interazione (`FCC_TRACE_INTERACTION`) e di visibilità a 1,05 / 1,2 / 1,35 / 1,5 m sopra il suolo colpiscono la capsula
  di Gino (Y −92,7 m) oltre il banco; a 0,9 m colpiscono la ribalta del banco (alta ~1 m). In gioco la capsula la crea il device: da confermare.
- **Catture:** `docs/qa/uefn_noleggio_gino.png` (dal camminamento lato spawn), `_fronte.png` (di fronte al banco, Gino visibile dietro la ribalta),
  `_basecolor.png` (insegna "ER NOLEGGIO DE GINO", lavagna "NOLEGGIO IN PILA", casco, pannello chiavi, tavola, tendone bianco-verde). In Lit il casotto è
  in ombra delle palme e controluce (come §60.B); il cartellone col nome non compare nelle catture fuori schermo (widget).

### D. Salvataggio, disco, validazione, temporanei
- Pacchetti sporchi controllati prima di ogni salvataggio (tutti True); alla fine `save_dirty_packages`: 0 mappa, 0 contenuti.
- **Rilettura dal disco** dei 64 OFPA nuovi o toccati (`__ExternalActors__/.../*.uasset`): i 3 double della posizione trovati in **64/64**; `bDisallowNanite`
  presente in 61/61 mesh (49 anello + 12 baracchino); `LDMaxDrawDistance` presente nei 49 dell'anello; `bActorEnableCollision` (= spenta) nei 47 pezzi
  senza collisione e nei 2 vecchi nascosti; `bHidden`/`bVisible` nei 2 vecchi nascosti.
- `EditorValidatorSubsystem` (MANUAL): **64/64 attori VALID**, **65/65 asset VALID** (49 anello, 8 mesh, 6 texture, 2 MI).
- **Temporanei nuovi** in `LaSpezia/_Temp` (114, nessun referencer, non cancellati): `TMPV3_SM_Verdi_{CittaBassa_*, Colline_*, Fondale_Chiodo_Case,
  Fondale_Veneto_Case}_LOD1/LOD2` (98) e `TMPN_SM_Morin_{BaracchinoNoleggio, Casco, PannelloChiavi, TavolaSurf, Tanica, CimaRotolo, Pontone_v2,
  Passerella_v2}_LOD1/LOD2` (16). `_Temp` contiene ora 270 asset. Le `TMPV3_` hanno Nanite acceso (import FbxFactory), irrilevante: non sono usate.

### E. Problemi aperti
1. **(blender-artist)** Anello: per tenere tutte le colline visibili da dentro anche con Distanza visiva Bassa/Media, il rapporto fra distanza dalla Morin
   e distanza massima dalla piazza deve arrivare a **≥ 2** per ogni pezzo (oggi minimo 1,30 sulle colline verso la passeggiata): colline verso la Morin più
   vicine alla piazza (r_out < 400 m su quel lato) oppure spostare T più lontano. Ricalcolare le LD con la scala 2,0 nel CSV.
2. **(blender-artist)** `SM_Morin_Passerella_v2`: UCX della piastra 2 cm più basso, così si torna a Z 0. `SM_Morin_Tanica`: LOD2 (52 tri) > LOD1 (28).
3. **(utente, in gioco)** Parlare con Gino dal punto davanti al banco; nome "Gino" leggibile dal camminamento (yaw 170 da confermare); minimappa;
   discesa dalla passerella v2 senza scalini; risalita dal mare sui gradini del pontone v2; piazza Verdi chiusa dall'anello e nulla nel cielo dalla
   passeggiata, provando anche Distanza visiva Bassa e Media.
4. **(verse-dev)** Menu del noleggio su Gino; i tre punti noleggio vecchi (`Noleggio_Pannello_*`, `_Pulsante_*`, `_Cartello_*`) sono ancora attivi.

## 63. Cartello del varco di Piazza Verdi e mappa/minimappa incompleta (2026-11-28 sera, uefn-builder)

Nessuna sessione di gioco avviata, nessun attore né asset cancellato, nessuna pubblicazione, nessun commit. Attori **865 → 872** (+7: 3 controller della
mappa, 1 device Acqua V2 col suo `BP_FortWaterBodyCubeVolume_C`, 1 fondale del mare, 1 cartellone). Alla fine **0 pacchetti sporchi** (mappa e contenuti).

### A. Cartello "PIAZZA VERDI" sul varco
- `zone_gate.verse` (letto): il volume `Verdi_Varco_Volume` (56300, −11670, 100) porta al teletrasporto chi ha sbloccato Verdi; agli altri mostra
  "STRADA CHIUSA / Piazza Verdi si apre a chi sconfigge il Signore delle Ombre in Piazza Garibaldi". Nessun "parla con Nando": il cartello dice solo dove.
- **`Verdi_Varco_Cartello`** (Outliner `PiazzaVerdi/Andata`): duplicato di `NPC_Gianni_Nome` (Cartellone, stesso stile dei nomi NPC: Noto Sans bianco,
  contorno spesso, sfondo trasparente, DUE LATI), testo **"PIAZZA VERDI"**, dimensione 24, distanza di visualizzazione **INFINITO**, moltiplicatore di
  risoluzione 2, **scala 2**. Posizione **(56300, −11990, 140) yaw 60**: sul bordo lato viale delle strisce magiche, pannello del testo da 1,77 a 4,27 m
  (centro ~3,0 m), largo ~5 m; si legge guardando con yaw −30 (chi arriva dal camminamento da SO: −57° da 30 m, −2° dallo spawn).
  Il campo Testo **non accetta a capo**: niente seconda riga; niente frecce (il cartellone è a due lati, una freccia laterale punterebbe al contrario
  dal retro, e non è verificato che Noto Sans abbia i glifi). Le strisce a terra dicono già "VAI VERSO PIAZZA VERDI".
- Verifiche: componenti riallineati (§60.A, 0 disallineati); 1525 trace sul piano del pannello: nessun altro attore lo interseca; corsia del camminamento
  (Y −80..−89 m) a 31 m; linea di vista verso le antenne non interessata (il cartello è a 563 m, dalla parte opposta). Il `ToolPickingBox` ignora i Pawn
  (come i nomi NPC). Cattura `docs/qa/uefn_cartello_varco_verdi.png` (CaptureViewport da ~30 m, X 550 m · Y −90 m, yaw −55): **il testo del cartellone
  non compare** nelle catture (widget, come §62.C); si vedono il volume blu del varco e le strisce. Da confermare in gioco.

### B. Diagnosi della mappa
- **Nessun controller della mappa nel livello** (865 attori: 0 `Device_MapController`). C'è solo `WorldPartitionMiniMap` (serve al pannello World Partition
  dell'editor, non al gioco). Nelle Impostazioni isola non ci sono opzioni sull'area della mappa.
- **Cosa fa Fortnite senza controller** (dai log del client `FortniteGame/Saved/Logs`, tutte le sessioni dal 23/11): il client crea a runtime
  `SceneCapture_CreativeMinimap` e registra `minimaptransform = 1/704000`, offset 0,5: la minimappa predefinita è un quadrato di **7,04 km centrato
  sull'origine**, catturato a **2048 px** (`Fort.Scalability.MinimapCaptureResolution`), cioè **3,4 m per pixel**. Il giocabile principale (~900 m) occupa
  ~260 px; il resto è fondale DEM, colline e **vuoto azzurro**: oltre gli 8 volumi Acqua V2 il golfo non ha né acqua né terreno, e la cattura lì vede
  solo il cielo. Cattura dell'area predefinita: `docs/qa/uefn_mappa_predefinita_7km.png` (Piazza Verdi è l'anello nel golfo a destra, Garibaldi sopra la città).
- **Cause dei tratti "tutto blu"** (in ordine di peso):
  1. **Zone a teletrasporto fuori dal giocabile**: Piazza Verdi (−500, 1300 m) è sopra il golfo vuoto, Garibaldi (280, −1470 m) sopra la città DEM.
     Il loro contenuto è caricato per celle (`is_spatially_loaded`, `Fort.WP.LoadingRange` 27500 = 275 m dal giocatore, letto nel log): quando la
     minimappa viene catturata (all'avvio, giocatore alle pedane) Verdi e Garibaldi non sono caricati, quindi lì la minimappa mostra il golfo vuoto o la
     città DEM 300 m sotto, non la piazza.
  2. **Golfo senz'acqua** a sud di Mirabello: X −171..341 m · Y 310..557 m (problema noto, §57.D) dentro il riquadro del giocabile: dall'alto vuoto.
  3. **Streaming** in generale: la cattura è fatta dal client con quello che ha caricato. In editor (simulazione: nascosti gli attori a più di 275 m dalle
     pedane, poi rimostrati, `docs/qa/uefn_mappa_sim_streaming.png`) spariscono i volumi d'acqua del Blocco 2-3 (fondale marrone al posto del mare) e i
     pezzi del Molo Italia; la passeggiata resta (attori grandi con limiti che partono dall'origine). Se UEFN genera gli HLOD li usa al posto delle celle
     scaricate: non verificabile in editor.
- Distanze di taglio: nell'area principale solo poche mesh hanno `LDMaxDrawDistance` (viale ~172 m, Molo Italia ~120 m in cache, device); i fondali di
  Verdi hanno LD 200-750 m ma sono fuori dal riquadro principale. Non è la causa principale.

### C. Correzioni (editor)
Tre `Device_MapController_C` (Outliner `Device/Mappa`, tutti "Abilitato all'avvio" SÌ, scala 1, yaw 0). Unità di "Dimensione casella" = **512 uu**
(10 → 51,2 m, letto dal volume del device); il volume parte 2,56 m sotto il device e sale di `Altezza` × 512 uu; la telecamera di cattura sta in cima al
volume e guarda in basso (alto dell'immagine = +X, come nelle catture).

| Attore | Posizione | Casella | Altezza | Attivazione | Priorità | Area catturata |
|---|---|---|---|---|---|---|
| `Mappa_Controller_Principale` | (27000, 7000, 20000) | 190 (972,8 m) | 1 | automatica | 1 | X −216..756 m · Y −416..556 m: passeggiata, ponte, Mirabello, marina, Molo Italia e faro, viale e fondale vicino; telecamera a Z 202,6 m (sopra tutto il giocabile) |
| `Mappa_Controller_PiazzaVerdi` | (−50000, 130000, 29000) | 157 (803,8 m) | 100 | **in zona** (`ActivateOnTrigger`) | 10 | piazza + anello ±400 m; volume Z 287..799 m (piazza a 300 m), telecamera a 799 m |
| `Mappa_Controller_PiazzaGaribaldi` | (20490, −152280, 29000) | 133 (681 m) | 100 | **in zona** | 10 | piazza e fondali X −136..545 m · Y −1863..−1182 m; volume Z 287..799 m |

- Risoluzione della minimappa principale: 2048 px su 973 m = **0,47 m/px** (prima 3,4). Anteprime (cattura ortografica in editor con tutto caricato):
  `docs/qa/uefn_mappa_principale.png`, `uefn_mappa_verdi.png`, `uefn_mappa_garibaldi.png`.
- I volumi di Verdi e Garibaldi non toccano il giocabile (Z ≥ 287 m e lontani in pianta) e non si toccano fra loro. Quando il giocatore entra nella zona
  (teletrasporto d'arrivo dentro il volume) il controller si attiva solo per lui e, uscendo (teletrasporto di ritorno), si disattiva: torna il principale.
- **Acqua a sud di Mirabello:** `Acqua_Golfo_Device_Mirabello_Mare` (duplicato di `_B2_Mare`, stesse opzioni, **Zone Width 100** = massimo) in
  (8500, 43366, −484): volume **X −17100..34100 · Y 31054..55678 · Z −484..−100**, bordi comuni con `Acqua_Golfo_Device` (Y 31054) e `_B2_Mare` (X 34100),
  nessuna sovrapposizione. Sotto, `Arte_Mare_Fondale_Mirabello` (duplicato di `Arte_Mare_Fondale`, mesh `/Engine/BasicShapes/Cube` scala 512 × 246,24 × 1,
  `MI_Morin_FondaleMare`, piano a Z −490, BlockAll Query Only, ombre spente, `CanEverAffectNavigation` NO): senza fondale l'acqua nuova era molto più chiara
  (rettangolo visibile). Zona oltre le barriere lato mare: non raggiungibile. Resta senz'acqua la striscia X −216..−171 m sul bordo ovest del riquadro.
- Controllo dal piazzale di Mirabello verso il mare: acqua continua fino all'orizzonte.

### D. Salvataggio, disco, validazione
- Pacchetti degli attori nuovi sporchi prima del salvataggio (7/7, il volume d'acqua è nel pacchetto del device) + 1 `__ExternalObjects__` = cartella
  Outliner `Device/Mappa`. `save_dirty_packages`: 0 mappa, 0 contenuti.
- **Rilettura dal disco** (6 OFPA, data 18:18-18:19): 3 double della posizione presenti 6/6; nei controller i valori 190/157/133, 100, 1/10 e i nomi delle
  opzioni; testo "PIAZZA VERDI" e scala 2 nel cartellone; `Zone Width` 100 nell'acqua; scala 512/246,24 e `bCanEverAffectNavigation` nel fondale.
- `EditorValidatorSubsystem.is_object_valid` (MANUAL): **7/7 VALID**.
- Avviso innocuo: piazzare/modificare un controller in editor stampa "Accesso nullo ... CurrentMinigame (ActivateOrDeactivateForAll)" (il device cerca
  la partita, che in editor non c'è); le opzioni vengono comunque scritte.
- Nota: `Arte_Mare_Fondale` (§57.D) ha in editor `CanEverAffectNavigation` = **SÌ**, non NO come scritto in §57; non toccato.

### E. Per verse-dev (solo se la prova dell'utente lo richiede)
Con `ActivateOnTrigger` non serve Verse. Se in gioco la minimappa di Verdi o Garibaldi risultasse ancora vuota (cattura fatta prima che le celle della zona
siano caricate), il rimedio è attivarla da Verse un attimo dopo l'arrivo:
- `zone_gate_device` (Verdi): aggiungere `@editable ZoneMap:map_controller_device`; in `OnGateEntered`, ramo CONCESSO, dopo `ArrivalTeleporter.Teleport(Player)`
  → `spawn` di una funzione `<suspends>` che fa `Sleep(2.0)` e poi `ZoneMap.Activate(Player)`; in `OnReturnEntered`, dopo `ReturnTeleporter.Teleport(Player)`
  → `ZoneMap.Deactivate(Player)`. Collegare `ZoneMap` a `Mappa_Controller_PiazzaVerdi` e, sul device, mettere "All'attivazione" (ActivateOnTrigger) a NO.
- Stesso schema per Garibaldi in `boss_faro.verse` (varco Garibaldi) con `Mappa_Controller_PiazzaGaribaldi`.
- API dal digest: `map_controller_device.Activate(Agent)`, `Deactivate(Agent)`, `Activate()`, `Deactivate()`, `Enable()`, `Disable()`, `SetCaptureBoxSize(Size:float)` (25-2500 m).

### F. Da provare in gioco (utente)
1. Minimappa e mappa grande sulla passeggiata, al faro, a Mirabello: tutta l'area visibile, niente tratti blu dove c'è terra, dettaglio maggiore di prima.
   Controllare anche l'orientamento (il controller ha yaw 0: deve restare come prima).
2. Entrare in Piazza Verdi e in Piazza Garibaldi: la minimappa deve passare alla piazza (non golfo blu); tornando sulla passeggiata, di nuovo la mappa principale.
3. Se un tratto lontano del giocabile principale resta vuoto **all'avvio** ma compare dopo esserci passati, è lo streaming (B.3): proposta (non applicata,
   modifica estesa) = togliere "caricato per celle" (`is_spatially_loaded`) ai pavimenti/moli lontani, oppure attivare il controller principale da Verse dopo
   qualche secondo; prima va riletta la Memory Calculation.
4. Cartello "PIAZZA VERDI": leggibile arrivando dal camminamento e da vicino, dimensione giusta, non si vede il retro scritto al contrario.
5. Acqua nuova a sud di Mirabello: stesso colore del resto del golfo vista dal ponte e da Mirabello.

## 64. "Materiale verde" su Viale Italia: colline NE sopra l'asfalto (2026-11-28 sera, uefn-builder)

Segnalazione dell'utente (in gioco): "in Viale Italia c'è del materiale verde sulla terra che compare". Nessuna sessione di gioco avviata, nessun attore
né asset cancellato, nessuna pubblicazione, nessun commit. Attori 872 (invariati). Coordinate UE (uu); Y città negativa.

### A. Metodo
- Raccolta di **tutti i triangoli di render** (LOD0, LOD1, LOD2 di ogni mesh, istanze HISM comprese, `ProceduralMeshLibrary.get_section_from_static_mesh`
  + trasformazioni mondo) delle superfici in X −50..620 m · Y −110..−155 m · Z −0,6..+0,6 m: 31.263 triangoli, materiale per sezione.
  Le strade e i marciapiedi sono No Collision, quindi i line trace non li vedono: al loro posto "multi-trace" verticale software su griglia 0,5-1 m
  (quota di ogni superficie in ogni punto, per LOD). Superfici verdi considerate: `MI_Fondale_Colline_NE/_N` (tinta 0,34/0,52/0,38), `MI_Morin_Prato_Mondo`,
  `MI_Morin_Prato`, `M_Blockout_Verde`, siepi, bosso, fiori.
- Catture SceneCapture in editor (1600 × 900, `r.Streaming.FullyLoadUsedTextures 1`, doppio render), Lit e BaseColor.

### B. Causa
- **`Arte_Fondale_Colline_NE`** (`SM_Fondale_Colline_NE_v3`, DEM delle colline, 10 × 7,5 km, sempre caricato, No Collision, LOD0 7652 tri, verde
  `MI_Fondale_Colline_NE`) **attraversa il piano del viale nel Blocco 2**: sotto il viale ha triangoli di ~30 m che salgono verso la città
  (−0,65 m a Y −120 m, +0,38 m a Y −150 m). Sulla carreggiata lato città e sul marciapiede lato città (Y −128..−145 m) **da X 420 a 575 m** la collina
  sta **fino a 15 cm sopra l'asfalto** (Z 2) e sopra il marciapiede (Z 15): 5.658 punti a 0,5 m (~1.400 m²) con la collina in vista, altri 2.179 entro 5 cm
  (lampeggio/z-fighting lungo le linee in cui il pendio taglia l'asfalto). Vicino al varco di Verdi (X 562-565 m) era anche sopra le strisce magiche (Z 3,5).
  Non è un problema di LOD: con raggio dei limiti di ~6 km la mesh è sempre al LOD0 su PC (MinLOD 0, Mobile 2).
- Catture **prima**: `docs/qa/uefn_viale_verde_prima_3_sulviale_X430_Lit.png` (carreggiata lato città tutta verde oltre lo spartitraffico),
  `_5_alto_X480_Lit.png` (dall'alto: solo la carreggiata lato mare è asfalto), `_2_giardini_X450_obliqua_Lit.png`, `_1_giardini_X400_Lit.png`,
  `_4_lontano_X250_Lit.png` (da 150-200 m il verde si confonde col prato), ciascuna anche `_BaseColor`.
- Non causa (verificato): `Blockout_Fondale_v5` (X ≤ 330 m) e `Blockout_Fondale_B2_Terreno` (X 330-580 m), verdi `MI_Morin_Prato_Mondo`, sono piatti a
  **Z 0, 2 cm sotto l'asfalto** su tutto il viale (in tutti i LOD della strada): nessuna superficie verde sopra l'asfalto nel Blocco 1 e nell'incrocio.
  `Arte_Fondale_Colline_N` arriva a 0,7-5 cm sotto il marciapiede lato città solo su ~8 m² a X 415-420 m, Y −144..−145 m (non toccato).
  Strade e terreni del blockout sono "caricati per celle" ma con limiti grandi (dall'origine), quindi restano caricati (§63.B.3).

### C. Correzione (un solo attore, reversibile)
Abbassare la collina di 25 cm in blocco avrebbe sommerso ~2,4 ha di terra attorno al Molo Garibaldi (X 1100-1300 m, terra a −0,85..−0,40 m, acqua a −1,00 m,
§37). Quindi **leggera inclinazione** attorno all'asse Y, con quota invariata a X 1200 m:
- `Arte_Fondale_Colline_NE`: posizione **(518000, 48000, 0) → (518000, 48000, 159,2)**, rotazione **pitch 0 → 0,0229183°** (pendenza 0,4 mm/m), yaw/roll 0,
  scala 1. Effetto in quota: **−35 cm a X 330 m, −30 cm a X 460 m, −25 cm a X 575 m, 0 a X 1200 m**, +32 cm a 2 km, +3,5 m a 10 km (colline lontane alte
  centinaia di metri: invisibile). Spostamento orizzontale ≤ 13 cm in cima alle colline.
- Verifiche dopo (triangoli rigenerati dalla trasformazione nuova):
  - Viale X 250-620 m: **0 punti** della collina sopra strada/marciapiedi/arredi al LOD0 e LOD1, nessuno entro 5 cm; margine minimo 5 cm sotto l'asfalto.
  - Acqua (9 volumi): nessuna terra sommersa al Molo Garibaldi; sommersi ~4.000 m² a X 300-600 m, Y −100..0 m (sotto la passeggiata del Blocco 2 e le
    macchie verdi sull'acqua del §35.A, che quindi spariscono).
  - Edifici di fondale appoggiati sulla collina (`Citta_NE_01`, `Citta_Colle_04`, `Citta_Colle_07`): 0 vertici di base scoperti.
  - Altre superfici X 330-1400 m: nessuna nuova copertura della collina; z-fighting risolti su 277 punti di strada e 9 di `Arte_B3_Suolo_Radice`;
    l'unico effetto collaterale è lo spostamento di qualche metro della linea in cui la collina esce dal prato piatto `Blockout_Fondale_B2_Terreno`
    oltre il viale (Y < −145 m, verde su verde, zona non giocabile).
- Scrittura in `ScopedEditorTransaction` con `modify()` su attore e componenti; pacchetto OFPA `7/R6/TWRA82DB463UZ4A30VLLO7` sporco prima del salvataggio.
- Catture **dopo** dagli stessi punti: `docs/qa/uefn_viale_verde_dopo_{1..5}_*_{Lit,BaseColor}.png` (carreggiata lato città di nuovo asfalto con strisce,
  marciapiede lato città visibile) + `uefn_viale_verde_dopo_6_mare_B2_X500_Lit.png` (acqua del Blocco 2 pulita).

### D. Salvataggio, disco, validazione
- `save_dirty_packages`: poi **0 pacchetti sporchi** (mappa e contenuti). Rilettura dal disco del `.uasset` (18:38:18): double 518000, 48000, **159,2**
  della posizione e **0,0229183** del pitch presenti. `EditorValidatorSubsystem.is_object_valid` (MANUAL): attore e `SM_Fondale_Colline_NE_v3` VALID.

### E. Problemi aperti
- **(blender-artist, correzione definitiva)** In `SM_Fondale_Colline_NE_v3` (tutti e tre i LOD) portare i vertici con X 330-600 m e Y Blender 100-170 m
  (sotto `Blockout_Fondale_B2_Terreno` e il viale) a **Z ≤ −0,40 m**, con raccordo verso le quote reali oltre Y Blender 170 m; oppure eliminare le facce
  con X < 600 m e Y Blender 0-300 m, già coperte dal terreno piatto del Blocco 2 (lo stesso suggerito nel §35.A per il lato mare). LOD2 oggi è fino a 17 cm
  sopra la strada a X 540-580 m (conta solo su Mobile, MinLOD 2). Dopo il reimport: **riportare l'attore a (518000, 48000, 0), pitch 0**.
- `Arte_Fondale_Colline_N`: 0,7-5 cm sotto il marciapiede lato città a X 415-420 m (~8 m²); non visibile in cattura, da tenere d'occhio.

### F. Da provare in gioco (utente)
1. Viale Italia del Blocco 2 (X 420-575 m, fra il chiosco ottagonale e il varco di Verdi) dai Giardini a Mare e dalla passeggiata, da vicino e da
   150-200 m: carreggiata lato città e marciapiede in asfalto, nessuna chiazza verde che compare o lampeggia muovendo la telecamera.
2. Colline NE e profilo verso il Molo Garibaldi e il faro: nessun cambiamento visibile; terra attorno alla nave da crociera ancora fuori dall'acqua.
3. Acqua del Blocco 2 vicino all'angolo del Molo Italia: niente più forme verdi a pelo d'acqua (§35.A).

## Ripari di Piazza Garibaldi (2026-11-30)

Task 7 (uefn-builder). Nessuna sessione di gioco avviata, nessun attore cancellato. Attori **1045 -> 1055** (+10). Salvataggio con `modify()` su attori e componenti, 10/10 pacchetti sporchi prima, **0 pacchetti sporchi** dopo; i 10 `.uasset` OFPA presenti su disco con data aggiornata.

### A. Asset (`LaSpezia/Garibaldi/Arredi`, metodo §12 con Nanite off)
| Asset | Tri LOD0/1/2 | Bbox (uu) | Convessi | Slot -> MI |
|---|---|---|---|---|
| `SM_Garibaldi_Gazebo_Mercato` | 444 / 222 / 92 | X +-167 · Y +-165 · Z 0..293 | 7 (4 pali, 2 banconi, 1 tetto) | `M_Molo_TendaRighe` -> `MI_Molo_TendaRighe`, `M_Morin_Imbarco_Legno` -> `MI_Morin_Imbarco_Legno` |
| `SM_Garibaldi_Gazebo_Mercato_Lungo` | 572 / 286 / 130 | X +-267 · Y +-165 · Z 0..293 | 7 | idem |
- FBX da `exports/piazza_garibaldi/` (FBX senza texture incorporate: nessuna texture nuova, CREDITS invariato). LOD0 col nome finale, `_LOD1/_LOD2` come temporanei `LaSpezia/_Temp/TMP7_*` (4, da cancellare con conferma), MI messe sugli slot per nome prima della copia, `remove_lods` + `set_lod_from_static_mesh(..., True)`, Use Simple Collision As Complex, soglie 1,0/0,2/0,08.
- Orientamento verificato con trace: a yaw 0 i banconi (alti 1,1 m: trace pieno a +1,10 m, vuoto a +1,20 m) stanno sui lati **UE +Y (lungo) e UE -X (corto)**, angolo della L verso 135 gradi. Per puntare il bancone verso il bersaglio T = (27800; -151000; zona fontana/boss): yaw Mercato = angolo(T) - 135, Lungo = angolo(T) - 90 (lato lungo verso T).

### B. Attori (`FortStaticMeshActor`, duplicati da `Garibaldi_Arredo_Panchina_00`, Outliner `Arte/Garibaldi/Ripari`, Z 30000, scala 1, mobilita Static, `can_be_damaged` False, `LDMaxDrawDistance` 40000, nessun override di materiale)
| Attore | Mesh | X | Y | Yaw |
|---|---|---|---|---|
| `Garibaldi_Riparo_Gazebo_01` | SM_Garibaldi_Gazebo_Mercato | 26750 | -148600 | 158,6 |
| `Garibaldi_Riparo_Gazebo_02` | idem | 28050 | -148550 | 129,2 |
| `Garibaldi_Riparo_Gazebo_03` | idem | 26550 | -151450 | -115,2 |
| `Garibaldi_Riparo_Gazebo_04` | idem | 29100 | -152350 | -1,1 |
| `Garibaldi_Riparo_GazeboLungo_01` | SM_Garibaldi_Gazebo_Mercato_Lungo | 29400 | -150350 | 112,1 |
| `Garibaldi_Riparo_Fioriera_01` | SM_Morin_Fioriera | 26943 | -147975 | -74,2 |
| `Garibaldi_Riparo_Fioriera_02` | SM_Morin_FiorieraB | 29900 | -149500 | -144,5 |
| `Garibaldi_Riparo_Fioriera_03` | SM_Morin_FiorieraC | 28900 | -149450 | -125,4 |
| `Garibaldi_Riparo_Fioriera_04` | SM_Morin_Fioriera | 28467 | -152450 | 114,7 |
| `Garibaldi_Riparo_Fioriera_05` | SM_Morin_FiorieraB | 26500 | -152800 | 54,2 |

### C. Controlli
- **Metodo di scelta:** griglia di trace verticali a 100 uu (13 431 punti), cattura dall'alto (`docs/qa/uefn_garibaldi_ripari.png`; `Prima` in scratchpad) per escludere gli interni degli edifici (le facciate hanno collisione solo sui muri: i punti "liberi" sotto i tetti non sono piazza), poi spazzata con box (Visibility, semplice) per ogni posizione.
- **Base:** terreno sotto il centro Z 30000,0 su 10/10; bbox in Z parte da 30000,0 (tolleranza +-2 rispettata).
- **Collisioni (trace orizzontali):** gazebo: banconi pieni fino a +1,10 m su entrambi i lati, tetto a +2,9 m; fioriere: collisione a +1,0 m. Spazzata box con 80 uu di margine: **libero 10/10** (nessun prop, facciata o NPC).
- **Corridoio libero:** distanza minima tra bbox di due ripari **346 uu (3,46 m)**; dalla linea arrivo -> fontana: Fioriera_01 3,43 m, Gazebo_02 3,94 m, Gazebo_01 4,29 m, gli altri > 14 m. Nessun riparo tra l'arrivo e la fontana sulla linea.
- **Distanze dai vincoli (bbox, uu):** volume `garibaldi_fontana` 161 (Gazebo_01), volume `garibaldi_totem` 170 (Lungo), Cassa_02 109 (Gazebo_02), Cassa_01 719, Munizioni_01 295 / _02 448 / _03 927, generatore boss 367, scorta boss 430, totem 628, piattaforma fontana 542-801, arrivo 469, Bacheca 975, Nando 878: nessuna sovrapposizione.
- **Linea di vista al boss** (trace a +1,0 m verso il generatore): libera da 8 ripari su 10; Fioriera_01 (a nord) e Fioriera_02 (dietro il Lungo) hanno in mezzo fontana o un altro riparo, cioe fanno da riparo a chi viene da nord.
- **Sbocchi:** nessun riparo oltre il perimetro della piazza (X 26100-30500, Y -147975..-152800); gli sbocchi di Prione, Viale, Spallanzani, Fiume e Torino restano liberi, il varco dell'arrivo anche. Primo tentativo di Fioriera_03 a (30200; -151600) scartato: era dietro la facciata H (trace a +2,8 m a 4 m).
- Catture (SceneCapture, Lit): `docs/qa/uefn_garibaldi_ripari.png` (dall'alto, 1600 x 900), `uefn_garibaldi_ripari_arrivo.png` (dall'arrivo, occhi a 1,70 m, verso la fontana). Riserva sulla luce come al §53.D (render dell'editor senza GI completa).
- Aperto: `LaSpezia/_Temp/TMP7_*` (4 asset temporanei, nessun referencer) da cancellare con conferma. Memory Calculation non rilevata (richiede avvio del gioco, vietato): peso aggiunto stimato < 0,2 MB (6 FBX 26-49 KB, nessuna texture).

## Sfide: Rush e Regata (2026-12-01)

Task 4 del piano Sfide (uefn-builder). Nessuna sessione di gioco avviata, nessun attore né asset cancellato. Attori **1054 -> 1111** (+57).
Build Verse **0 errori** (solo gli 8 avvisi noti di `passante_behavior.verse`). Salvataggio: 61 pacchetti mappa + 9 di contenuto sporchi, poi **0**;
57 file OFPA nuovi in `__ExternalActors__` (riletti dal disco: un file per ogni attore `Sfide_*`, riferimenti dell'hub e voci `Checkpoints_*` / `CheckpointBeacons_*` presenti).

### A. Asset (`LaSpezia/Sfide`, metodo §12, Nanite off)
| Asset | Tri LOD0/1/2 | Bbox (uu) | Collisione | Materiale |
|---|---|---|---|---|
| `SM_Sfide_Anello` | 1024 / 512 / 160 | X ±250 · Y ±250 · Z −17..33 (anello piatto, foro 4 m) | 12 convessi (UCX), semplice come complessa | `MI_Sfide_Anello` (`M_Morin_Master_PBR`, BaseColor `T_Sfide_Anello_D` 128 × 8 a bande, Roughness_Mult 0,7) |
| `SM_Sfide_Ancora` | 668 / 336 / 166 | X ±29,5 · Y ±22,2 · Z 0,2..78 | **nessuna** (tolto il convesso automatico, come da Blender) | `MI_Sfide_Ancora` (`M_Morin_Master_Emissivo`, Colore 1,0/0,70/0,15, Emissivo 0,35, Roughness 0,3) |
- Soglie LOD 1,0 / 0,2 / 0,08, MinLOD Low/Medium 2. `IsNaniteMesh` dell'MCP risponde True anche per mesh con Nanite spento (anche per il gazebo di Garibaldi): fa fede `nanite_settings.enabled = False`.
- Temporanei `LaSpezia/_Temp/TMP_Sfide_{Anello,Ancora}_LOD{1,2}` (4): da cancellare solo con conferma. L'import FBX ha creato `exports/sfide/SM_Sfide_Anello.fbm/` (texture estratta dall'FBX): non committata.

### B. Device Verse (`VerseDevice_C`, Visibile in gioco NO)
| Attore | Posizione | Collegamenti (riletti) |
|---|---|---|
| `Sfide_Hub` (`challenge_hub_device`, `Gioco/Sfide/Hub`) | (2650, −11150, 15) | Progression `Progressione_Manager`, Quests `Missioni_Manager`, Rental `Noleggio_Manager`, TestMode `ModalitaProva_Manager` |
| `Sfide_Rush` (`challenge_course_device`, `Gioco/Sfide/Rush`) | (3250, −11150, 15) | Hub `Sfide_Hub`, Kind Rush, Title "MORIN RUSH", StartVolume `Sfide_Rush_Partenza`, Checkpoints `Sfide_Rush_Tappa_01..09`, CheckpointBeacons `Sfide_Rush_Faro_01..09` (9/9, stesso ordine), MaxSeconds 180, RequireBoat false |
| `Sfide_Regata` (`challenge_course_device`, `Gioco/Sfide/Regata`) | (3550, −11150, 15) | Hub `Sfide_Hub`, Kind Regata, Title "REGATA", StartVolume `Sfide_Regata_Partenza`, Checkpoints `Sfide_Regata_Tappa_01..10`, CheckpointBeacons `Sfide_Regata_Faro_01..10` (10/10), MaxSeconds 240, RequireBoat true |
- **Array di device:** `SetDeviceProperty` rifiuta `[]volume_device` e `[]beacon_device` (come per `Popups`, vedi `docs/design_progressione.md`). Scritti da Python:
  per ogni voce `unreal.new_object(volume_device | beacon_device, oggetto_verse, '__verse_0xFA6B308F_Checkpoints_<i>' | '__verse_0xC3DD29CC_CheckpointBeacons_<i>')`,
  `SavedActor` = attore, poi `set_editor_property` della lista sull'oggetto `...Progressione-challenge_course_device_0`, in transazione con `modify()`.
  I nomi `__verse_0x..._*` si leggono dal messaggio d'errore di `SetDeviceProperty`. Riletti con `GetDeviceProperties` (risolvendo `SavedActor`). Stessa via per `AnchorVolumes` della Caccia (Task 5).

### C. Volumi e segnalatori
- **Volume** (`PID_CP_Devices_Volume`): Larghezza/Profondità in tessere da 512 uu, Altezza in unità da 384 uu; il volume parte da Z attore −192.
  Visibile in gioco NO, eventi giocatore e veicolo attivi (predefiniti).
- **Segnalatori** (`PID_Device_Beacon`) configurati come `Obiettivo_Faro_*`: Segnalatore PARTICELLA, stile FASCIO DI LUCE, Visibilità squadra NESSUNO
  (li accende Verse con `AddToShowList`), colore diretto: Rush azzurro (0,2; 0,85; 1,0), Regata rosso-arancio (1,0; 0,3; 0,1), per distinguerli dai fasci oro
  degli obiettivi. Rush 3 m sotto il suolo, Regata a Z −300 (2 m sotto il pelo dell'acqua).

### D. Morin Rush (a piedi, `Gioco/Sfide/Rush`)
| Attore | Centro (X, Y) | Volume (m) | Z volume | Note |
|---|---|---|---|---|
| `Sfide_Rush_Partenza` | (300, −500) | 6 × 6 × 3 | −49..251 | imbocco del ponte, masselli del molo d'accesso (suolo Z 1) |
| `Sfide_Rush_Tappa_01..06` | X 3000, 13000, 24000, 34000, 44000, 53000; Y −8450 | 9 × 9 × 4 | −50..350 | camminamento (Y −8000..−8900, suolo Z 0): copre tutta la corsia |
| `Sfide_Rush_Tappa_07` | (56250, −500) | 9 × 9 × 4 | −50..350 | radice del Molo Italia |
| `Sfide_Rush_Tappa_08` | (56600, 20000) | 9 × 9 × 4 | −50..350 | gomito fra i due rami del molo |
| `Sfide_Rush_Tappa_09` (arrivo) | (67400, 32600) | 9 × 9 × 4 | −38..362 | faro rosso (suolo Z 12) |
- `Sfide_Rush_Faro_01..09` negli stessi X, Y a suolo −300. Cartello `Sfide_Rush_Cartello` (tabellone "MORIN RUSH - a piedi fino al faro", stile dei cartelli del noleggio,
  distanza visuale 6) a (300, −500, 330); segnalino mappa `Sfide_Rush_Segnalino` "Morin Rush" a (300, −500, 250).
- Percorso ~1,15 km. Sweep a capsula (r 40, +1 m) fra le tappe: liberi salvo il monumento all'ancora (X 225 m, si aggira), `Test_Forziere` vicino alla tappa 7
  (per questo spostata a Y −500) e i ripari del ramo 2 (`Faro_Riparo_Barriera_03`), voluti.

### E. Regata (motoscafo, `Gioco/Sfide/Regata`)
Superficie Acqua V2 **Z −100** (volume −484..−100, Altezza zona 1,0; vedi §56), fondale Z −490. Anelli `SM_Sfide_Anello` come `FortStaticMeshActor` (duplicati da
`Arte_Noleggio_Casotto`, mobilità Static, `can_be_damaged` False), **in piedi** (roll 90, yaw = rotta − 90) e **scala 2**: diametro 10 m, foro 8 m, centro sul pelo (Z −100),
sommità 5 m sopra l'acqua, foro libero fino a +4 m. Volume nel foro 7 × 7 × 6,5 m (Z −350..300), yaw = rotta.
| # | Centro (X, Y) | Rotta (yaw) | Zona |
|---|---|---|---|
| Partenza | (4100, −4800) | volume 12 × 12 × 6 m, Z −350..250 | davanti al noleggio di Gino, 15 m oltre i motoscafi (Y −6300) |
| 1 | (10500, −500) | 0 | davanti alle teste dei pontili del porticciolo |
| 2 | (12000, 6000) | 90 | lungo il pontile lungo della marina (barche da X 13800) |
| 3 | (3500, 10300) | 180 | verso la campata libera del ponte (Y 9000-12000, 4,5 m d'aria sotto l'impalcato) |
| 4 | (−5000, 6000) | −90 | specchio a ovest del ponte: giro e ritorno sotto la stessa campata |
| 5 | (15500, 20000) | 90 | canale fra Mirabello e la marina, verso nord |
| 6 | (30000, 25500) | 0 | lungo il pontile esterno della marina (Y 23000) |
| 7 | (62500, 30500) | 60 | lato ovest del faro |
| 8 | (68300, 34300) | 0 | a nord della testata (scogli fino a Y ~33600, barriera Y 35128) |
| 9 | (70300, 30000) | −90 | lato est del faro (barriera X 72128); poi si torna attorno alla testata |
| 10 (arrivo) | (6000, −1500) | −117 | 37 m dalla partenza |
- `Sfide_Regata_Faro_01..10` al centro di ogni anello, Z −300. Cartello `Sfide_Regata_Cartello` ("REGATA - in motoscafo, giro del golfo") a (4100, −4800, 300), segnalino `Sfide_Regata_Segnalino` "Regata".
- **Controlli:** per ogni anello trace lungo la rotta a Z −60/+100/+250 liberi (il foro è davvero il foro), trace dall'alto sul tubo a Z 402, fondale −490 sotto il centro.
  Sweep a sfera r 250 a Z −20 e r 120 a Z +150 lungo la rotta con punti di passaggio (campata del ponte, canale, testata del faro): **nessun urto**.
  La campata Y 13500-15500 **non** è navigabile (barche ormeggiate ai due lati) e Y ≤ 8500 è sopra il terrapieno: si usa solo Y 9000-12000.
  Controllo visivo su catture dall'alto (15 uu/pixel, pixel classificati acqua/non acqua): nessuna barca, pontile o scoglio entro 8 m da un anello; la rotta è libera salvo l'impalcato (sopra).
  **Le barche ormeggiate e i pontili ai lati del ponte non hanno collisione** (trace verticali li attraversano): un motoscafo ci passa dentro.
- Percorso ~1,9 km. Catture: `docs/qa/uefn_sfide_rush.png`, `docs/qa/uefn_sfide_regata.png` (SceneCapture Lit ortografica dall'alto, città in alto, nord-est a destra; tappe e rotta disegnate sopra).

### F. Da provare in gioco (utente)
1. Rush: dal cerchio all'imbocco del ponte si parte, il fascio azzurro indica la tappa successiva, arrivo al faro entro 3 minuti (percorso ~1,15 km: al passo lento è al limite).
2. Regata: col motoscafo di Gino nel volume di partenza; i 10 anelli si attraversano senza urtare il tubo; sotto il ponte (campata Y 9000-12000) passa il motoscafo col pilota.
3. Leggibilità dei cartelli e dei segnalini sulla mappa.

## Sfide: Caccia alle ancore (2026-12-01)

Task 5 del piano Sfide (uefn-builder). Nessuna sessione di gioco avviata, nessun attore né asset cancellato. Attori **1111 -> 1174** (+63).
Build Verse **0 errori** (solo gli 8 avvisi noti di `passante_behavior.verse`). Salvataggio: 66 pacchetti mappa sporchi, poi **0 / 0**; 63 file OFPA nuovi
(il file di `Sfide_Caccia` contiene 30 voci `AnchorVolumes_*` e 30 `AnchorProps_*`).

### A. Ancora come `creative_prop`: Blueprint `BuildingProp`
- Un `StaticMeshActor`/`FortStaticMeshActor` **non** è un `creative_prop`. In UEFN un mesh personalizzato diventa prop creando una **classe Blueprint con
  genitore `BuildingProp`** e assegnando il mesh nei suoi valori predefiniti. Fatto da Python:
  `BlueprintFactory` (`parent_class = unreal.BuildingProp`) -> `LaSpezia/Sfide/BP_Sfide_Ancora`; sul CDO `static_mesh = SM_Sfide_Ancora`,
  `can_be_damaged False`, `no_collision`/`no_pawn_collision`/`no_camera_collision`/`no_weapon_collision`/`no_projectile_collision` True, profilo del
  `StaticMeshComponent` `NoCollision`; `BlueprintEditorLibrary.compile_blueprint`, salvato. Gli attori posati sono `BP_Sfide_Ancora_C` (`isinstance BuildingProp`),
  collisione del mesh **NO_COLLISION** (riletta).
- **Nascoste all'avvio:** le nasconde Verse (`OnBegin` -> `HideAllAnchors()`, poi `Show()` solo delle 12 attive al VIA, `Hide()` a presa e a fine gara).
  Nessuna opzione "nascosto all'avvio" impostata sull'attore (con `hidden in game` il `Show()` di Verse potrebbe non bastare). Possibile un istante visibili
  al caricamento prima di `OnBegin`: da guardare in gioco.
- Scala attori **1,5** (ancora alta ~1,2 m, sollevata 30 cm dal suolo, yaw variato), materiale `MI_Sfide_Ancora` oro emissivo del Task 4.

### B. Collegamenti (`Sfide_Caccia`, `challenge_hunt_device`, `Gioco/Sfide/Caccia`, (3850, −11150, 15), Visibile in gioco NO)
- Hub `Sfide_Hub`, StartVolume `Sfide_Caccia_Partenza`, ActiveCount 12, DurationSeconds 90 con `SetDeviceProperty`.
- Array: `SetDeviceProperty` rifiuta sia `volume_device` sia il Blueprint come `Devices_creative_prop` ("not valid ... for property"). Scritti come nel Task 4:
  `unreal.new_object(/CRD_Volume/_Verse.volume_device, oggetto, '__verse_0xF6C5AAB6_AnchorVolumes_<i>')` e
  `unreal.new_object(/VerseDevices/_Verse/VNI/VerseDevices.Devices_creative_prop, oggetto, '__verse_0xFB558897_AnchorProps_<i>')`, `SavedActor` = attore,
  liste assegnate a `...Progressione-challenge_hunt_device_0` in transazione con `modify()`.
- **Riletti** con `GetDeviceProperties` (risolvendo `SavedActor`): 30/30, voce i = `Sfide_Caccia_Volume_<i>` e `Sfide_Caccia_Ancora_<i>`, stessa X/Y. Riletti anche dopo la Build.

### C. Partenza e cartello
- `Sfide_Caccia_Partenza` (duplicato di `Sfide_Rush_Partenza`): (4050, −9950), **4 × 4 × 3 m** (0,78125 tessere), Z −35..265, nel corridoio fra le aiuole
  delle palme subito dietro il gazebo (il `Missioni_Volume_gazebo` finisce a Y −9614: nessuna sovrapposizione). Sta dentro `Zona_Sicura_Spawn` (mutatore dello spawn).
- `Sfide_Caccia_Cartello` (duplicato di `Sfide_Rush_Cartello`): "CACCIA ALLE ANCORE - 90 s, a piedi" a (4050, −9950, 345). Nessun segnalino mappa (non richiesto).
- Componenti dei device controllati col §60.A: 0 disallineati.

### D. Punti ancora (`Gioco/Sfide/Caccia/Volumi` e `/Ancore`)
Volume 0,5 × 0,5 tessere × 0,651 (2,56 × 2,56 × 2,5 m), Z suolo −50..suolo +200 (attore a suolo +142). Ancora a suolo +30. Suolo da line trace.
| # | X, Y | Suolo (Z) | Zona |
|---|---|---|---|
| 01 | 1300, −8150 | Blockout_Passeggiata (0) | camminamento lato mare |
| 02 | 2100, −8800 | Camminamento (0) | lato città, 3,3 m prima della tappa Rush 1 |
| 03 | 5000, −8780 | Camminamento (0) | lato città |
| 04 | 6500, −9050 | FasciaPalme (15) | corridoio anteriore palme |
| 05 | 7500, −8200 | Camminamento (0) | lato mare |
| 06 | 8000, −9650 | FasciaPalme (15) | corridoio fra i filari |
| 07 | 9500, −11300 | Pav_Chiosco (15) | piazzola del chiosco |
| 08 | 9500, −9050 | FasciaPalme (15) | corridoio anteriore |
| 09 | 10000, −8780 | Camminamento (0) | lato città |
| 10 | 11500, −9650 | FasciaPalme (15) | fra i filari |
| 11 | 11800, −10350 | Viale_Prato (8) | prato Giardini a Mare |
| 12 | 13300, −10450 | Viale_Prato (8) | prato |
| 13 | 14000, −9050 | FasciaPalme (15) | corridoio anteriore |
| 14 | 14500, −11450 | Viale_Prato (8) | prato, dietro le siepi |
| 15 | 15500, −8200 | Camminamento (0) | lato mare |
| 16 | 16500, −10500 | Viale_Prato (8) | prato |
| 17 | 16500, −9650 | FasciaPalme (15) | fra i filari |
| 18 | 18000, −8780 | Camminamento (0) | lato città |
| 19 | 19000, −11450 | Viale_Prato (8) | prato, dietro le siepi |
| 20 | 19000, −9050 | FasciaPalme (15) | corridoio anteriore |
| 21 | 20000, −10975 | Viale_Prato (8) | varco fra le siepi di bosso |
| 22 | 20500, −8200 | Camminamento (0) | lato mare |
| 23 | 21000, −10500 | Viale_Prato (8) | prato |
| 24 | 21500, −9650 | FasciaPalme (15) | fra i filari |
| 25 | 22300, −8780 | Camminamento (0) | lato città |
| 26 | 23000, −11450 | Viale_Prato (8) | prato, dietro le siepi |
| 27 | 23500, −9050 | FasciaPalme (15) | corridoio anteriore |
| 28 | 24000, −9650 | FasciaPalme (15) | fra i filari |
| 29 | 25000, −10600 | Viale_Prato (8) | prato (bordo B2) |
| 30 | 25000, −8700 | Camminamento (0) | lato città |
- **Controlli:** trace verticale su ogni punto (suolo = pavimentazione/prato, mai `Arte_Pav_Aiuole` né `Arte_Viale_AiuoleBosso`); box trace 2,5 × 2,5 m da
  suolo +25 a +260: **nessun ostacolo** (scartati e spostati i punti su new jersey/palo cartelli, scritta "La Spezia", cannone, fioriere, panchine,
  auto, palme, forzieri/munizioni, edifici e NPC del molo d'accesso). Nessuna sovrapposizione con volumi esistenti (tappe Rush, `Missioni_Volume_gazebo`,
  barriere lato città Y −11802..−12058); solo `Zona_Sicura_Spawn` contiene partenza e punti 01-03.
- Camminamento: solo ai lati (Y −8150/−8200 lato mare, −8700/−8800 lato città), alternati, mai in fila al centro; nessuno entro 3 m dalle tappe Rush (X 3000, 13000, 24000).
- Distanza minima fra due punti 5,7 m; dalla partenza 15-210 m. 12 punti a caso su 30 in 245 m × 35 m: giro ~500-700 m, di corsa in 90 s.
- Cattura `docs/qa/uefn_sfide_caccia.png`: SceneCapture Lit ortografica dall'alto (città in alto, nord-est a destra, 13,7 uu/px), cerchi rossi = punti ancora,
  quadrato azzurro = partenza, quadrati blu = tappe Rush 1-3 (disegnati in Python puro sul PNG).

### E. Da provare in gioco (utente)
1. All'avvio le 30 ancore non si vedono; entrando nel cerchio dietro il gazebo parte il conto, al VIA compaiono 12 ancore dorate.
2. Passandoci dentro l'ancora sparisce e il conteggio sale; a 90 s fine, ancore nascoste, premi.
3. Le ancore non bloccano e non si distruggono (`can_be_damaged` False, nessuna collisione).
