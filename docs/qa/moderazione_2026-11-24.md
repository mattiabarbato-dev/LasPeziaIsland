# Moderazione Epic, 2026-11-24: inventario (Fase 1, sola lettura)

**Rifiuto:** isola 2347-2467-8118, regola 1.15.4 ("References to alcohol, tobacco, illegal drugs, or drug-taking are not
permitted in any form"). Asset segnalato: `/Content/LaSpezia/Arte/Blocco2/T_Morin_ChioscoOtt_v3_D`.
**Esito della Fase 1:** la causa del rifiuto è confermata: "SPRITZ" compare due volte nella texture segnalata. Ho trovato
**altre due texture con bottiglie da bar** (usate e visibili) e **4 casi dubbi** su cui deve decidere l'utente.
Tabacco: **nessun riferimento trovato**. Marchi reali: nessun logo copiato; ci sono **parodie** (già approvate dall'utente)
e **due emblemi istituzionali / un nome reale** da valutare.
Nessuna modifica al progetto UEFN, ai file di `blender/`, `exports/` o `ref/`. Scritti solo questo report e la cartella
`docs/qa/moderazione_2026-11-24/` (ritagli e CSV).

## 1. Come è stato fatto il controllo

| Passo | Metodo | Risultato |
|---|---|---|
| Server MCP | `blender` (Blender 5.3, add-on aggiornato) e `unreal-mcp` (editor aperto su `LasPezia_Island`) | entrambi rispondono (2° tentativo, dopo l'apertura delle app) |
| Inventario | Asset Registry di UEFN, cartella `/<progetto>/LaSpezia/` ricorsiva: 621 asset | 222 texture, 94 materiali (11 Material + 83 MI), 296 mesh, 7 suoni, 1 sequenza, 1 attenuazione |
| Usato / orfano | grafo delle dipendenze (riferimenti hard + soft) a partire dal livello e dai 397 pacchetti attore OFPA | usato = raggiungibile dal livello, **anche se l'attore è nascosto** |
| Sorgente | tag `AssetImportData` di ogni texture → file su disco | 222/222 sorgenti esistono |
| UEFN = disco? | export PNG da UEFN delle 84 texture colore (`_D`, `_E`, `MacroVar`) e confronto con la sorgente (PSNR) | **84/84 identiche** (PSNR infinito): quello che ha visto Epic è quello che c'è in `blender/textures/` |
| Ricerca per nome | nomi di asset e percorsi sorgente con le parole del task + estese (bicchier, glass, bevand, prosecc, bollic, aquil…); script in `blender/scripts/` | vedi §3 |
| Controllo visivo | **Read a piena risoluzione** delle 25 texture colore con insegne, scritte, menu, scaffali, bandiere, auto, facciate; le altre 59 (materiali: pietra, legno, prato, foglie, colline, asfalto) **in fogli di anteprima a 640 px** con il nome di ogni texture | vedi §2 |
| Normal e ORM | non aperte una a una: contengono il rilievo delle stesse forme del `_D` (stesso atlante), nessuna immagine leggibile a sé | si correggono insieme al `_D` |
| Metadati raggiungibili | `LasPezia_Island.uefnproject`, `.uplugin`, `Resources/Icon128.png`, device con testi nel livello, file Verse | puliti (§4) |

## 2. Tabella dei casi

| asset | sorgente | usato/orfano | problema | regola | azione proposta |
|---|---|---|---|---|---|
| `Arte/Blocco2/T_Morin_ChioscoOtt_v3_D` (**segnalata da Epic**) | `blender/textures/blocco2/T_Morin_ChioscoOtt_v3_D.png` (script `morin_chiosco_ott_v3.py`) [SV] | **usato**, visibile (`Arte_B2_ChioscoOttagonale`) | (a) fascia "FOCACCIA · GELATI · **SPRITZ**"; (b) lavagna del menu: riga "**SPRITZ 5,00**"; (c) insegna "IL GABBIANO INGORDO / **BAR** · GELATI · FOCACCIA"; (d) scaffale con ~70 **bottiglie da bar** colorate. Ritagli 01-04 | 1.15.4 alcol (a, b, d certi; c "BAR" probabile) | `_v4`: "SPRITZ" → "GRANITE" (fascia) e "GRANITA 3,00" (menu); "BAR" → "CAFFÈ"; scaffale → vaschette di gelato / coni / barattoli. Rifare anche `_N` e `_ORM` (stesso atlante). Nome, colori, insegna e forma invariati |
| `Arte/Blocco2/T_Morin_ChioscoOtt_v3_N`, `_ORM` | `blender/textures/blocco2/` | usato | rilievo delle stesse bottiglie e scritte | 1.15.4 (derivato) | rigenerare `_v4_N/_ORM` con il `_D` |
| `Arte/Chiosco/T_Morin_Chiosco_D` (+ `_N`, `_ORM`) | `blender/textures/chiosco/` (script `morin_chiosco.py`, "mensole con bottiglie") [SV] | **usato**, visibile (`Arte_Chiosco_Chiosco`, chiosco v1 della passeggiata) | vetrina con 2 mensole di **bottiglie etichettate** (forme da vino/liquore). Ritaglio 05 | 1.15.4 alcol (probabile: bottiglie da bar senza scritte) | `_v2`: mensole con barattoli/vaschette o tazze; rigenerare `_N/_ORM` |
| `Arte/Molo/T_Molo_RistoranteC_D` (+ `_N`, `_ORM`) | `blender/textures/molo/` (script `morin_ristorante_c.py` riga 185 e 295: "parete interna con mensole e **bottiglie**") | **usato**, visibile (`Arte_Molo_Edificio_C_v2`) | dietro il bancone 3 mensole di bottiglie stilizzate (rettangoli rossi, verdi, marroni senza collo). Ritaglio 06 | 1.15.4 (dubbio visivo, ma lo script le dichiara bottiglie) | `_v2`: piatti, vasetti, libri o stoviglie, nella stessa palette |
| `Arte/Marina/T_Morin_Marina_D` | `blender/textures/marina/` (script `morin_marina.py` riga 113) | **usato**: nome di barca "**BOLLICINA** / LA SPEZIA" su `SM_Morin_Barca_Gommone_Nero` (14 istanze) e `_Prua` (6) | in italiano "bollicine" indica comunemente lo spumante. Ritaglio 07 | 1.15.4 (**dubbio**: allusione indiretta) | **decide l'utente.** Proposta prudente: rinominare (es. "SCHIUMA", "CORALLINA") in `_v2` |
| `Arte/Blocco2/T_Morin_Bandiere_D` | `blender/textures/blocco2/` (script `morin_blocco2_v2.py`) | **usato** (`Arte_B2_Bandiera_Aquile`) | bandiera "**FORZA AQUILE**" con aquila nera: richiama lo Spezia Calcio (soprannome "Aquile"). Aquila disegnata da noi (script: "aquila ORIGINALE"). Ritaglio 08 | CLAUDE.md §5 (marchi) e possibile regola Epic sui marchi/IP di terzi (**dubbio**, non alcol) | **decide l'utente**: tenere (nessun logo copiato), oppure togliere il testo / sostituirlo con una bandiera neutra |
| `Arte/Blocco2/T_Morin_Bandiere_D` (stemma) | stesso atlante | usato (`SM_Morin_Bandiera_Comune`) | stemma del Comune "semplificato dalla blasonatura pubblica". Ritaglio 09 | emblema istituzionale (**dubbio basso**) | decide l'utente; nessuna azione proposta se il Comune ha dato l'autorizzazione (dichiarata il 2026-11-19 per le foto) |
| `Arte/Dettagli/T_Molo_Dettagli_D` | `blender/textures/dettagli/` [SV] | usato | (a) targa "La Sirena del Golfo dei Poeti – **Aidyn Zeinalov**" (nome reale dell'autore della statua); (b) fascia del cestino **ritagliata da foto**, con il rilievo dello stemma e della scritta del Comune. Ritagli 10-11 | persona reale / emblema da foto (**dubbio basso**, non alcol) | decide l'utente; il menu dello stesso atlante ("Menù del giorno": muscoli, trofie, frittura, acciughe, mesciua) è **senza alcol** |

### Parodie già approvate (informativo, nessuna azione proposta)
- "Navigazione **GOLFO dei POETASTRI**" (biglietteria e battelli, `T_Morin_Imbarco_v2_D`, `T_Morin_Bigl_Schermo_D`): parodia
  della compagnia reale dei battelli; il logo (timone con piccione) è nostro.
- "**ASSONNAUTICA** LA SPEZIA" (`T_Morin_Marina_Ingresso_D`), "PORTO TURISTICO Vento Contrario", "CIRCOLO NAUTICO VENTO CONTRARIO",
  nave "**PICCIONISSIMA**", ristoranti "Risto LISCHERIA", "dai pescatori PIGRI", "CONSORZIO RETI BUCATE", "IL GABBIANO INGORDO".
  Rispettano la regola dell'utente (attività commerciali → parodie). Nessun logo reale riprodotto.

### Controllati e puliti
Tutte le altre texture colore, cioè 76 delle 84. Insegne e cartelli senza riferimenti vietati: segnaletica stradale e
parcheggio (forme standard, nessun marchio), facciate, palazzi di fondale, nave da crociera, auto (targhe vuote, nessun logo),
bandiera italiana. Materiali: pietra, legno, prato, foglie, colline, asfalto, ruggine, corten, macro-variazioni.
Nessuna persona riconoscibile, targa, interfaccia Street View o filigrana nelle texture.
Tabacco: nessuna "T" dei Tabacchi, sigaretta, posacenere o distributore in nessuna texture o nome.

## 3. Ricerca per nome
- **Nomi degli asset UEFN** che contengono le parole del task: nessuna texture o mesh con bar, birra, vino, spritz, cocktail,
  enoteca, pub, tabacc, sigar, bottigl o calic. Compaiono solo nomi neutri: `chiosco` (6 mesh, 3 MI, 7 texture),
  `insegna` (`SM_Molo_Insegna_PescatoriPigri`, `_RetiBucate`, controllate: OK), `menu` (`SM_Molo_CavallettoMenu`: lavagna illeggibile, OK),
  `dehors` (`SM_Molo_DehorsRighe`, `SM_Molo_DehorsVetrato_v2`, `T_Morin_Dehors_*`: solo materiali, OK). Con i termini estesi:
  `SM_Morin_Bandiera_Aquile` (§2).
- **Sorgenti** (`blender/scripts/`): "SPRITZ" e "BAR · GELATI · FOCACCIA" in `morin_chiosco_ott_v3.py` (righe 38, 216, 250);
  "scaffali con bottiglie" (righe 576-578, sono **mesh** dello scaffale con la regione di texture "scaffale"); "mensole con bottiglie" in
  `morin_chiosco.py` (155) e `morin_ristorante_c.py` (185, 295); "BOLLICINA" in `morin_marina.py` (113); "FORZA AQUILE" in
  `morin_blocco2_v2.py`. Nessuna bottiglia o bicchiere modellato come mesh a sé: le bottiglie sono solo dipinte nelle texture.

## 4. Metadati raggiungibili
- `LasPezia_Island.uefnproject`: titolo "LasPezia_Island", **descrizione vuota**, keyArt `Resources/Icon128.png`.
- `Icon128.png`: immagine di default (piazzale vuoto e cielo). Pulita.
- Verse: **nessun file `.verse`** nel progetto. Device nel livello: 21 barriere, 9 personaggi + 1 generatore,
  4 generatori di oggetti, 8 acqua, audio, sequenza, giorno/notte, impostazioni: **nessun testo personalizzato**.
- **Non raggiungibili da qui**: titolo, descrizione, tag, miniature e screenshot della pagina di rilascio nel **Creator Portal**.
  Vanno ricontrollati dall'utente. Il reel `docs/video/Reel_Morin_27s.mp4` non mostra il chiosco e ha testi neutri,
  ma il controllo resta a carico dell'utente prima di caricare qualsiasi materiale promozionale.

## 5. Orfani e versioni vecchie (candidati alla Fase 2, punto 3: **nessuna cancellazione senza conferma**)
Nessun asset orfano contiene riferimenti vietati. Elenco completo nel CSV.
- **Texture orfane (13):** `Blocco2/T_Morin_ChioscoOtt_v3_Vetro_D` (512, grigio uniforme, pulita: il suo MI usa altro);
  `Texture_v2/T_Ponte_Legno_v2_D/N/ORM`, `T_Pav_Cubetti_v2_D/N/ORM` e `T_Morin_Prato_v2_D/N/ORM` (sostituite dalle v3);
  `Viale/T_Viale_Segnaletica_D/N/ORM` (sostituita dalla v2).
- **Mesh orfane (72):** `Dettagli/SM_Molo_FiorieraAntracite` (v1), `Chiosco/SM_Morin_Sedia`, `Chiosco/SM_Morin_Tavolino`,
  `Marina/SM_Morin_Marina_Portale` (v1) e **68 mesh temporanee in `_Temp/`** (`TMPD_`, `TMPIV2_`, `TMPMI_`, `TMPV2_`, `TMPMC_`:
  sorgenti dei LOD già copiati).
- **Suoni orfani (2):** `Audio/A_Viale_Clacson_02`, `_05`.
- **Versioni vecchie ancora usate** (entrambe le versioni referenziate dal livello): `SM_Molo_Edificio_C` (attore nascosto) + `_v2`;
  `SM_Morin_Biglietteria` + `_v2`; `SM_Morin_PontileImbarco` + `_v2`; `SM_Morin_Cestino` + `_v2`; `SM_Morin_Marina_Passerella` + `_v2`;
  `SM_Pav_FasciaPalme_Fine` + `_v2`; `MI_Morin_Imbarco` + `_v2` con `T_Morin_Imbarco_D/N/ORM` + `_v2`; `T_Pav_Lastre_*` + `_v2`.
  Sono pulite, ma Epic controlla **ogni** asset: dopo la correzione vanno tolte anche le versioni con problemi (§2), non solo nascoste.
- **Materiali:** 94, tutti usati e tutti creati in UEFN (nessuna sorgente esterna). Quelli da ripuntare in Fase 2:
  `MI_Morin_ChioscoOtt_v3`, `MI_Morin_Chiosco`, il MI del ristorante C (atlante `T_Molo_RistoranteC`) ed eventualmente
  quelli di marina e bandiere.

## 6. Decisioni per l'utente prima della Fase 2
1. **"BOLLICINA"** (nome di barca, 20 istanze): rinominare? Proposta: sì, per prudenza (account con una violazione).
2. **"FORZA AQUILE"** (bandiera tifosa, richiama lo Spezia Calcio): tenere, togliere il testo o sostituire la bandiera?
3. **Stemma del Comune** (bandiera e rilievo del cestino da foto) e **nome dell'autore della Sirena** sulla targa: tenere?
4. **Testi sostitutivi del chiosco**: va bene "GRANITE" al posto di "SPRITZ" e "CAFFÈ" al posto di "BAR"?
5. Le **bottiglie** dei due ristoranti (chiosco v1 e ristorante C): sostituirle con barattoli, vaschette o stoviglie?

## Allegati
- `docs/qa/moderazione_2026-11-24/01…11_*.png`: ritagli dei casi (dalle sorgenti, identiche agli asset UEFN).
- `docs/qa/moderazione_2026-11-24/inventario_texture_materiali.csv`: 316 righe (222 texture + 94 materiali) con asset, sorgente,
  usato/orfano, confronto UEFN↔sorgente ed esito.

## 7. Esito della verifica dopo la correzione (qa-tester)

Verifica del 2026-11-24, in sola lettura, su `unreal-mcp` (editor aperto su `LasPezia_Island`, il server ha risposto al primo
tentativo). Nessuna modifica, salvataggio o cancellazione in UEFN né nel repo, a parte questa sezione. Gli export PNG e i render
sono nella scratchpad della sessione, non nel repo.

### 7.1 Riferimenti rotti: **ok**
- Asset Registry, radice `/705655d7-…/` ricorsiva: **1138 pacchetti** (621 asset in `LaSpezia/`, 435 `__ExternalActors__`,
  78 `__ExternalObjects__`, 4 alla radice: livello `LasPezia_Island`, HLOD layer, GameFeatureData, `_Verse`).
- Dipendenze hard e soft di tutti i 1138 pacchetti che puntano dentro la radice del progetto: **1983**; quelle verso un pacchetto
  che non esiste: **0**.
- Le 9 texture eliminate (`T_Morin_ChioscoOtt_v3_D/N/ORM`, `T_Morin_Chiosco_D/N/ORM`, `T_Molo_RistoranteC_D/N/ORM`):
  **nessuna esiste** come asset; nel registro **0 ObjectRedirector** in tutta la radice.
- Disco (`…\LasPezia_Island\Content\`): nessun `.uasset` con quei nomi. `LaSpezia/` contiene **621 `.uasset`**, uguale al registro.
  L'unico file `ChioscoOtt_v3` rimasto è `T_Morin_ChioscoOtt_v3_Vetro_D` (vetro grigio uniforme, già pulito e orfano, gruppo B del §5).
- I tre MI puntano alle texture nuove (letto dai parametri, parent `M_Morin_Master_PBR`):
  `MI_Morin_ChioscoOtt_v3` → `T_Morin_ChioscoOtt_v4_D/N/ORM`; `MI_Morin_Chiosco` → `T_Morin_Chiosco_v2_D/N/ORM`;
  `MI_Molo_RistoranteC` → `T_Molo_RistoranteC_v2_D/N/ORM`. Nessun parametro texture vuoto.
- Inventario invariato nei numeri: 621 asset, **222 texture** (−9 vecchie, +9 nuove), 94 materiali, 296 mesh.

### 7.2 Validazione dei contenuti (`AssetToolset.ValidateAssets`): **ok**
- 621 asset di `LaSpezia/`: **621 validi, 0 non validi, 0 errori, 43 avvisi, 0 saltati.**
- I 43 avvisi sono tutti del tipo noto "mesh statica complessa con un solo LOD" (`ValkyrieValidator_StaticMesh`): 7 colline del
  fondale, 28 mesh temporanee in `_Temp/`, `SM_Morin_Marina_PontileLargo`, `_Circolo`, `SM_Mirabello_Multipiano`, `_Passerella`,
  `_Pianerottolo_v2`, `_Fondale_v2`, `SM_Ponte_Parapetti`, `SM_Blockout_Fondale_v5`. **Nessun avviso nuovo**, nessuno sulle 9 texture nuove.
- Livello, HLOD layer e GameFeatureData validati a parte: 3 validi, 0 errori, 0 avvisi (`_Verse` non è validabile dallo strumento).
- Nota: il riferimento indicava "631 validi"; oggi lo strumento conta 621 asset in `LaSpezia/` (o 624 con i 3 pacchetti radice).
  Nessun asset risulta mancante (§7.1), quindi la differenza sembra solo di perimetro del conteggio, non un problema.

### 7.3 Ricerca per nome: **ok**
Ricerca senza distinzione di maiuscole sul percorso di tutti i 621 asset di `LaSpezia/`.
| parola | risultati | giudizio |
|---|---|---|
| bar | 57 | **innocui**: 39 per la cartella o il nome `Imbarco` (incluso `PontileImbarco` in `_Temp/`), 18 `SM_Morin_Barca_*` (barche della marina); `SM_Banchina_Parabordo` rientra nei 39 (cartella Imbarco). Nessun "bar" come locale |
| chiosco | 26 | **innocui**: mesh, MI e texture dei chioschi (`ChioscoOtt_v3`, `ChioscoOtt_v4_*`, `Chiosco_v2_*`, `_Vetro`), arredi della cartella `Chiosco/` (fioriere, ombrellone, sedie, sgabello, tavoli, `T_Morin_Dehors_*`), pavimentazioni `SM_Pav_Chiosco`, `SM_Pav_Piazzetta_Chiosco_B2` |
| insegna | 6 | **innocui**: `SM_Molo_Insegna_PescatoriPigri`, `_RetiBucate` e i loro LOD in `_Temp/` (parodie approvate) |
| menu | 3 | **innocui**: `SM_Molo_CavallettoMenu` e LOD (lavagna con scarabocchi illeggibili) |
| dehors | 8 | **innocui**: `MI/T_Morin_Dehors_*` (vimini, legno, tessuti), `SM_Molo_DehorsVetrato_v2`, `SM_Molo_DehorsRighe` e LOD |
| birra, beer, vino, wine, spritz, cocktail, enoteca, pub, tabacc, sigar, bottigli, calic, bicchier, glass, alcol, liquor, prosecc, amaro | **0** | — |

### 7.4 Controllo visivo delle texture: **ok**
Export da UEFN con `TextureToolset.ExportPng` di **tutte le 84 texture colore** (222 Texture2D meno 138 `_N`/`_ORM`; nessuna
`_R`/`_AO`/`_Mask`/`_H` presente), 84/84 esportate senza errori.
- **15 lette a piena risoluzione** (2048 o 1024 px, ingrandimento dei dettagli dove serviva): `T_Morin_ChioscoOtt_v4_D`, `T_Morin_Chiosco_v2_D`,
  `T_Molo_RistoranteC_v2_D`, `T_Molo_Dettagli_D`, `T_Morin_Imbarco_v2_D`, `T_Morin_Bigl_Schermo_D`, `T_Morin_Marina_D`,
  `T_Morin_Marina_Ingresso_D`, `T_Morin_Bandiere_D`, `T_MoloItalia_NaveCrociera_v2_D`, `T_Incrocio_Props_D`, più
  `T_Morin_Imbarco_D` (v1, ancora usata), `T_Molo_Facciate_D`, `T_Morin_Dehors_D`, `T_Morin_Auto_v3_D`.
- **69 in 12 fogli di anteprima** ffmpeg (6 per foglio a 640 px, nome scritto sopra ogni texture): pietra, lastre, cubetti, asfalto,
  cemento, legno, corten, ghisa, ruggine, prato, foglie, cortecce, oleandri, palme, pini, colline del fondale, palazzi e facciate di
  fondale, tende, cartelli di parcheggio, segnaletica, emissive delle auto, macro-variazioni.

Esito per le tre texture corrette:
- `T_Morin_ChioscoOtt_v4_D`: fascia "FOCACCIA · GELATI · GRANITE"; insegna "IL GABBIANO INGORDO / CAFFÈ · GELATI · FOCACCIA";
  menu "FOCACCIA, FARINATA, PANIGACCI, GRANITA, CAFFE', GELATO"; scaffale con **vaschette di gelato, coni e barattoli**;
  frigo "BIBITE FRESCHE" con lattine a rettangoli colorati (accettato dall'utente). Nessun "SPRITZ", nessun "BAR", nessuna bottiglia.
- `T_Morin_Chiosco_v2_D`: due mensole con **barattoli, vaschette e pile di bicchierini di carta** (ingrandimento 2×: nessun collo di
  bottiglia, nessuna etichetta da vino o liquore).
- `T_Molo_RistoranteC_v2_D`: tre mensole con **piatti, ciotole impilate e barattoli**; lavagna con scarabocchi illeggibili. Nessuna bottiglia.

Tutte le altre: nessuna bottiglia, bicchiere da vino o birra, spina, insegna Bar/Pub/Enoteca, menu con alcolici, tabacco, logo
o marchio reale, persona riconoscibile, targa leggibile (auto con targhe vuote; "SP 0000" è un segnaposto), interfaccia Street View o
filigrana. Presenti solo gli elementi già decisi dall'utente: "BOLLICINA", "FORZA AQUILE", stemma del Comune (bandiera e fascia del
cestino), targa "Aidyn Zeinalov", parodie (GOLFO dei POETASTRI, ASSONNAUTICA, Vento Contrario, PICCIONISSIMA, LISCHERIA, PIGRI,
RETI BUCATE, GABBIANO INGORDO). I nomi di barca "MESCIUA" e "SGABEO" sono piatti spezzini senza alcol; il quadrato a spicchi
rossi e bianchi accanto al tricolore in `T_Morin_Imbarco_v2_D` è un salvagente.

### 7.5 Rendering: **ok**
- Immagini già presenti `post_chioscoOtt_1/2`, `_fascia_GRANITE`, `_insegna_CAFFE`, `_interno`, `_scaffale`, `post_chiosco_1/2`,
  `post_ristoranteC_1/2`: guardate `post_chioscoOtt_1`, `_interno`, `post_chiosco_1`, `post_ristoranteC_1`.
- **Render nuovi** (`RenderToolset.RenderLevelActors`, 1024 px, ombre attive) degli attori `Arte_B2_ChioscoOttagonale` (3 viste),
  `Arte_Chiosco_Chiosco` (2) e `Arte_Molo_Edificio_C_v2` (1): attori visibili, mesh `SM_Morin_ChioscoOttagonale_v3`, `SM_Morin_Chiosco`,
  `SM_Molo_Edificio_C_v2` con i MI corretti. In scena: poster GELATI, menu con GRANITA e CAFFE', insegna "IL GABBIANO INGORDO",
  vetrina del "Chiosco del Golfo" con barattoli e bicchierini, mensole del ristorante "AL MUSCOLO STANCO" con piatti e ciotole.
  Nessuna bottiglia né scritta di alcolici visibile.

**Esito: nessun riferimento ad alcol/tabacco/marchi.**
