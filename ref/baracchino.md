# Baracchino del pescatore (negozio a PILA): scheda di progetto

Decisione dell'utente (2026-11-28): il negozio a PILA diventa un **baracchino del pescatore su un piccolo pontone**
ormeggiato al bordo banchina vicino allo spawn, con un **NPC bottegaio**. Sostituisce i cartelloni del negozio
(nascosti in gioco, non cancellati). Elemento inventato, non esiste nella Morin reale: deve però sembrare credibile lì.

## 1. Perché un pontone
- Il camminamento sul ciglio (Y 80-89 m, CLAUDE.md §2.2) deve restare libero per almeno 8 m: un chiosco sul ciglio lo strozzerebbe.
- Il pontone sta in acqua, attaccato al ciglio, raggiunto da una passerella: si vede dal camminamento e dalle pedane, non occupa la corsia.

## 2. Posizione [S] (da fissare con trace in Blender/UEFN)
- Vicino allo spawn (pedane a circa UE (1300-1400, −9400…−10000)), sul lato mare del camminamento.
- Evitare: punti noleggio motoscafo (UE X 2900) e surf (X 4700) con le loro zone di comparsa in acqua, scalette della banchina
  (una a X 43,7-44,3 m), bitte, imbocco del ponte (origine) e la sua linea di vista dallo spawn (pilastro 2 e linea di vista, CLAUDE.md §3).
- Proposta di partenza: X 8-20 m, fra l'imbocco del ponte e il noleggio motoscafi; verificare in `ref/banchina.md`, `ref/sezione.md`,
  `docs/uefn_arte.md` (banchina v2, noleggio) e nel livello.
- Quote: camminamento Z 0, superficie dell'Acqua V2 Z −100 uu (−1,0 m). Piano del pontone circa Z −0,30…−0,50 m (gradino ≤ 40 cm dalla
  passerella, o passerella in leggera pendenza: niente gradini > 40 cm senza rampa, CLAUDE.md §3).

## 3. Composizione
- **Pontone:** circa 6 × 4 m, galleggianti/cassoni scuri, piano in doghe di legno consumate, parabordi, cime ai pali/bitte, 2 pali d'ormeggio.
- **Passerella:** circa 1,2-1,5 m di larghezza, corrimano in legno o tubo, dal ciglio al pontone.
- **Baracchino:** circa 2,8 × 2,0 m, alto 2,6 m (+ tetto), legno dipinto bianco con fasce azzurre, un po' scrostato; banco di vendita con
  ribalta verso la passerella; tendone a righe bianco-azzurre (o bianco-rosse) sopra il banco.
- **Dettagli:** cassette di legno da pesce impilate (contengono la merce: munizioni e armi in casse anonime, nessun marchio), reti da pesca
  appese, galleggianti di sughero, una lanterna, un salvagente rosso (accento rosso della palette, CLAUDE.md §2.4), una lavagna con i prezzi
  in PILA scritta a gesso (testo nella texture: "PISTOLA 50 · FUCILE A POMPA 100 · FUCILE D'ASSALTO 150 · MUNIZIONI LEGGERE 15 · CARTUCCE 15 ·
  MUNIZIONI MEDIE 20 PILA"), insegna di legno dipinta a mano col nome inventato **"ER BARACCHIN DE GIANNI"** (dialetto spezzino, decisione dell'utente
  2026-11-28; il bottegaio si chiama semplicemente **Gianni**, niente "Sciù"); niente marchi reali.
- **NPC bottegaio:** dietro il banco, grembiule, spazio di ~1 m dietro il banco per il Personaggio.

## 4. Gioco
- Interazione: "Parla con Gianni" sul Personaggio → menu del negozio in Verse UI (fatto da verse-dev).
- Il pontone deve avere collisioni semplici (UCX), nessun punto in cui ci si incastra, e se si cade in acqua si risale (scaletta sul lato del pontone).
- Nessun ostacolo sulla corsia; nessun oggetto che copra l'antenna del ponte dallo spawn.

## 5. Budget (CLAUDE.md §4)
- Baracchino + pontone + passerella: pezzo unico o piccolo kit, **≤ 8-10k tri LOD0**, LOD1/LOD2, texture 2048 (asset vicino alla corsia).
- Prop (cassette, reti, lanterna, salvagente): ≤ 4k ciascuno, istanziabili.
- Naming: `SM_Morin_Baracchino`, `SM_Morin_Pontone`, `SM_Morin_Passerella`, `SM_Morin_CassettaPesce`, ecc.

## 6. Riferimenti
- Nessuna foto reale (oggetto inventato). Riferimenti di stile: barche e casotti dei pescatori liguri; materiali coerenti con la banchina e
  l'imbarco già fatti (`exports/imbarco/`, `exports/banchina_v2/`). Texture: Poly Haven CC0 o procedurali; niente Google.

## 7. Realizzazione v1 (blender-artist, 2026-11-28)
File: `blender/arte_baracchino.blend`, `blender/scripts/morin_baracchino.py`, FBX in `exports/baracchino/`, posa in
`exports/baracchino/baracchino_posizioni.csv` (coordinate UE). Render: `docs/qa/arte_baracchino.png`, `docs/qa/arte_baracchino_spawn.png`.

**Posizione scelta [S → fissata]** (coordinate di progetto, m; UE = X·100, −Y·100, Z·100):
- Pontone 6 × 4 m centrato in (24,0; 77,0), cioè X 21-27, Y 75-79: 1,3 m d'acqua fra il pontone e il paramento (Y 80,31), tenuto da due
  puntoni d'acciaio. Piano a **Z −0,30** (UE −30): 30 cm sotto il camminamento, 70 cm sopra l'Acqua V2 (Z −1,00, UE −100).
- Passerella 1,4 m a X 22,5-23,9 (asse 23,2): piastra di 2 cm sul ciglio, poi rampa di 2,0 m fino al pontone (dislivello 0,28 m, ~8°),
  corrimano a 1,0 m. Nessun gradino oltre 2 cm.
- Il punto proposto (X 8-20) non va: fino a X 19,2 c'è la testata del molo d'accesso, e a X 12-15 il ciglio è attraversato dalla linea di vista
  spawn → antenne. Sul ciglio a X 16,5-22,3 ci sono i new jersey in plastica `DET_NJPlastica_00..03` e il palo dei cartelli (X 19,0): la passerella
  parte subito a est. Bitta 00 (X 26) usata per la cima d'ormeggio; pannello del noleggio motoscafi (X 29) libero; mezzi in acqua a ≥ 8 m
  (surf 01 (35; 75,5), motoscafo 01 (26; 63)); scalette a X 44 e 92 lontane. Corsia del camminamento (Y 80,5-88,9) intatta.
- Linea di vista: 32 raggi dalle 3 pedane (e da X 14,08) alle due antenne (Z 5-30 m): nessuno colpisce il baracchino; il casotto è ≥ 13,6°
  a sinistra delle antenne viste dallo spawn.

**Composizione:** casotto 2,8 × 1,9 m (gronda 2,70/2,45 m, falda verso il mare) sul lato mare/est del pontone, banco con ribalta e tendone
a righe bianco-azzurre verso la città (la striscia libera davanti al banco è profonda 1,5 m); insegna su due ritti sopra la gronda; lavagna
a destra del vano; salvagente sul fianco ovest (verso la passerella e lo spawn); lanterna sul banco; cassette, cassa e rete sul lato mare a ovest.
Scaletta di risalita sulla testata ovest del pontone (Y locale 0,95-1,45), pali d'ormeggio sul lato mare.

**Personaggio "Gianni"**: UE (2505, −7605, −30), yaw −90 (guarda verso +Y di Blender = verso la città e il banco), 0,55 m dietro il piano
interno del banco, 1,1 m davanti alle mensole. Punto d'interazione davanti al banco: UE (2505, −7810, −30), yaw 90.

## 8. Secondo baracchino: noleggio veicoli di Gino (richiesta dell'utente, 2026-11-28 sera)
- Stessa famiglia del baracchino di Gianni (casotto in legno dipinto, tendone, insegna dipinta a mano, lavagna a gesso), ma
  **riconoscibile come diverso**: tinta bianco-verde (o bianco-rossa), insegna **"ER NOLEGGIO DE GINO"**, lavagna "NOLEGGIO IN PILA:
  MOTOSCAFO 80 · SURF 20 · MOTO DA CROSS 40", dettagli a tema: casco da moto appeso, tavola da surf appoggiata, salvagenti, cima, una
  tanica, chiavi appese a un pannello.
- NPC: **Gino il noleggiatore** (già esistente, `NPC_Info_Gino` a UE (3240, −9030, 15)) dietro il banco. In seguito verse-dev farà un menu
  del noleggio come quello di Gianni; i tre punti noleggio attuali (pannelli + pulsanti) saranno sostituiti/nascosti.
- **Posizione [S]:** vicino ai punti di comparsa dei mezzi (motoscafo e surf in acqua a X ~26-47 m, moto sul camminamento a X ~87 m) e a
  Gino. Due opzioni, scegliere quella che rispetta i vincoli: (a) nella **fascia palme** (Y 89-102 m) fra due aiuole vicino a Gino, faccia
  verso il camminamento; (b) su un secondo pontone. Vincoli: corsia ≥ 8 m libera, nessun ostacolo sulle zone di comparsa dei mezzi,
  linea di vista spawn → antenne libera, distanza visiva chiara dal baracchino di Gianni (X 21-27) perché non si confondano.
- Budget e naming come §5: `SM_Morin_BaracchinoNoleggio` (+ prop `SM_Morin_Casco`, `SM_Morin_TavolaSurf`, ecc.), riuso dei prop di Gianni.

## 9. Realizzazione del noleggio di Gino (blender-artist, 2026-11-28 sera)
File: `blender/arte_baracchino.blend` (copia di sicurezza `blender/arte_baracchino_pre_noleggio.blend`), script
`blender/scripts/morin_baracchino_noleggio.py`, FBX in `exports/baracchino/`, posa in `exports/baracchino/baracchino_noleggio_posizioni.csv`
(coordinate UE, con yaw/pitch/roll). Render: `docs/qa/arte_baracchino_noleggio.png`, `docs/qa/arte_baracchino_noleggio_gianni.png`.

**Posizione scelta: opzione (a), fascia palme** (coordinate di progetto, m; UE = X·100, −Y·100, Z·100):
- Casotto centrato in **(24,4; 92,95)**, muri X 23,0-25,8 · Y 92,0-93,9, a terra sulla fascia (Z 0,15 da ray cast su `V5_Fascia_00/01`),
  **banco verso il camminamento** (−Y, casotto di Gianni ruotato di 180°). È il varco fra le aiuole F1_01 (X 18,6-22,2) e F1_02 (X 26,6-30,2):
  l'**unico varco libero** della fascia fra X 18 e 70 m (gli altri: lampione + panchina + Gino a X 30-35, gazebo a X 38-42, panchina a X 46-51,
  rastrelliera a X 54-58, lampione + panchina a X 62-67). Prop fino a X 22,3 e 26,45 (aiuole a 0,1-0,15 m), retro a Y 93,9 (corridoio fra i
  filari Y 94,1-98,1 libero).
- **Opzione (b) scartata:** lo specchio d'acqua X 20-60 m è occupato dalle zone di comparsa di motoscafi (X 26, 41, 56; Y 63) e surf (X 35, 39,5,
  48,5; Y 75,5); a X 58-66 il pontone starebbe a 2 m dal pontile dell'imbarco, e un secondo pontone col casotto sarebbe identico a Gianni.
- **Corsia:** nulla oltre il cordolo (Y 89,2): il tendone sporge fino a Y 90,8 a 2,1-2,7 m d'altezza, il cliente sta sulla striscia della
  fascia davanti alle aiuole (Y 89,2-91,1). Camminamento Y 80,5-88,9 intatto.
- **Linea di vista spawn → antenne:** 162 raggi (9 punti d'occhio sulle pedane X 13,5-16,5 · Y 95-99, 18 punti sulle antenne Z 5-30 m)
  contro i 9 oggetti posati: **0 colpiti** (il casotto è a est delle pedane, le antenne a ovest-sud-ovest).
- **Distinguibile da Gianni:** Gianni sta in acqua su pontone, bianco-azzurro; Gino a terra fra le palme, bianco-verde, insegna con tavola da
  surf ed elica, caschi e tavola da surf ai fianchi; i due banchi sono a 17 m, ai due lati del camminamento (render `_gianni`).

**Personaggio "Gino"** (oggi `NPC_Info_Gino` a (3240, −9030, 15)): da spostare a **UE (2485, −9300, 15), yaw 90** (guarda il camminamento,
come oggi), 0,9 m dietro il banco. **Punto d'interazione:** UE (2485, −9080, 15), yaw −90, 0,75 m davanti alla ribalta. Il cartellone col nome
va sopra il Personaggio (Z ~250, sotto l'insegna che sta a 2,95-3,65 m: meglio Z 230 o spostato di lato).

**Composizione:** casotto `SM_Morin_BaracchinoNoleggio` (stessa geometria e UCX di `SM_Morin_Baracchino`, atlante e perlinato verdi);
casco rosso sul banco e uno appeso al fianco est sopra il salvagente (`SM_Morin_Salvagente`, riuso), tanica e rotolo di cima a terra sul
fianco est; pannello delle chiavi numerate e tavola da surf appoggiata sul fianco ovest (verso lo spawn).

**Correzioni del baracchino di Gianni (nomi nuovi, stessa mesh, stessa posa):** `SM_Morin_Passerella_v2` — UCX della rampa fino a Z −0,30
(0,25 m oltre l'appoggio): con la posa a **Z 0** niente gradino; `SM_Morin_Pontone_v2` — 2 UCX a gradini davanti alla scaletta ovest (Y locale
0,90-1,50): piani a −0,65 e −1,00 assoluti (alzate 0,35 m) fino al piano −0,30. Righe `_v2` nel CSV del noleggio.
