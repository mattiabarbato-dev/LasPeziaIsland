# Missioni e armeria — piano di implementazione (passo 2)

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** missioni date dagli NPC, con premi in PILA, reputazione e sblocco di armi, e armeria vasta (36 armi + munizioni)
nel negozio di Gianni, dove le armi sbloccate si comprano in PILA a ogni uso.

**Architecture:**
- Il catalogo (missioni, articoli) è codice Verse puro in due file di dati.
- `quest_manager` ascolta gli eventi di gioco (guardie eliminate per zona, punti raggiunti, noleggi, boss sconfitti), tiene la
  missione attiva nei dati persistenti e apre il pannello missioni.
- Il negozio di Gianni legge il catalogo armi e le missioni completate per sapere cosa è sbloccato.
- Tutta la UI usa `shop_widgets.verse`.

**Tech Stack:** Verse (UEFN), device Fortnite (character, item granter, volume, guard spawner), Python dell'editor via
`unreal-mcp` per piazzare e verificare.

**Spec:** `docs/superpowers/specs/2026-11-29-esperienza-gioco-design.md` (sezioni 5.1, 5.2, 5.7).

## Global Constraints
- Sorgenti in `C:/Users/matti/Documents/Fortnite Projects/LasPezia_Island/Content/Progressione/`, path Verse
  `/705655d7-c848-4957-8e94-8a1c399ddeea/Progressione/`; dopo ogni task ricopiarli in `verse/Progressione/` del repository.
- `progression_data`: campi nuovi solo IN FONDO e con valore predefinito; non rinominare né togliere campi.
- Mai scrivere `if (not SetProgressionData[...])` (annulla la scrittura): usare lo schema `WriteAndVerify`.
- Tutto si paga in PILA; niente armi gratis dal negozio. I boss continuano a regalare la loro arma (decisione 5.7).
- Testi: "eliminare", mai "uccidere"; niente premi per like o follow; testi corti e concreti.
- Mai avviare il gioco o una sessione. Non cancellare attori o file senza un sì dell'utente (gli attori vecchi si nascondono o disattivano).
- Device nuovi nella cartella dell'Outliner `Gioco/Missioni` o `Gioco/Negozio`; i concessori nascosti sotto la mappa (Z −5000).
- Punto di ritorno: tag `backup-2026-11-29-pre-missioni` + copia `LasPezia_Island_backup_2026-11-29_pre-missioni/`.

## Differenza dalla spec (da segnalare all'utente)
I forzieri Fortnite non mandano eventi a Verse: il tipo di missione "apri N casse" **non si può contare**. Lo sostituiscono
"raggiungi un punto" e "noleggia un mezzo".

## Verifica (vale per ogni task)
Verse non ha un sistema di test automatici richiamabile qui. Ogni task si verifica con:
- (a) `VerseToolset.BuildAll` a **0 errori**;
- (b) controlli in editor via Python (rilettura delle proprietà dei device, conteggi);
- (c) la lista di prova per l'utente nel Task 6.

Commit locale (non push) dopo ogni task verificato.

## Review Focus
1. **Giocatore con salvataggio vecchio** (campi nuovi assenti): deve partire con `ActiveQuest = ""`, nessun errore. Lo
   controlla il Task 1 (rilettura di `GetProgressionData` su un giocatore nuovo nel log `[Missioni]`).
2. **Missione attiva che diventa impossibile** (missione rimossa dal catalogo o zona non più valida): il pannello la mostra
   come "non disponibile" e permette ABBANDONA. Task 3, test di `FindQuest` che fallisce su id sconosciuto.
3. **Due giocatori sulla stessa guardia o sullo stesso boss:** il progresso va solo a chi ha eliminato la guardia o
   danneggiato quella vita del boss (regola `Fought`). Task 4.
4. **PILA insufficiente o arma bloccata nel negozio:** il pulsante non compra e dice perché ("MANCANO 40" / "BLOCCATA").
   Non si paga mai per un'arma bloccata. Task 5.
5. **Menu aperto con il controller:** si chiude sempre con CHIUDI e allontanandosi (CloseDistance) e non lascia il
   giocatore senza comandi. Task 3 e Task 5 riusano `WatchClose`.

---

### Task 1: Dati persistenti e API delle missioni in `progression_manager`

**Files:**
- Modify: `progression_data.verse` (campi nuovi, `BuildProgressionData`)
- Modify: `progression_manager.verse` (API missione attiva, evento guardia per zona, obiettivo)

**Interfaces:**
- Produces:
  - campi `ActiveQuest<public>:string = ""` e `ActiveQuestProgress<public>:int = 0`, in fondo a `progression_data`;
  - `BuildProgressionData(...)` con due parametri finali `InActiveQuest:string, InActiveQuestProgress:int`
    (aggiornare tutte le chiamate esistenti passando i valori vecchi);
  - in `progression_manager`:
    - `SetActiveQuest<public>(Player:player, QuestId:string):logic` (azzera il progresso);
    - `SetActiveQuestProgress<public>(Player:player, Progress:int):logic`;
    - `ClearActiveQuest<public>(Player:player):logic`;
    - `GuardEliminatedEvent<public>:event(tuple(player, guard_zone))`, con
      `guard_zone := enum{Passeggiata, Mirabello, Faro, Garibaldi, Verdi, Notte}`, segnalato da `OnGuardEliminated` secondo il
      generatore (Passeggiata A/B → Passeggiata, Mirabello → Mirabello, BossEscort → Faro, GaribaldiEscort → Garibaldi,
      VerdiEscortO/E → Verdi, Extra → Notte);
    - `SetQuestObjective<public>(Player:player, Line:string):void` e `ClearQuestObjective<public>(Player:player):void`
      (mappa `[player]string` in memoria, non salvata). Con una riga di missione impostata, `UpdateObjective` mostra quella;
      altrimenti mostra il passo della storia.
- `MaxCompletedQuests` passa da 64 a 96.

- [ ] **Step 1:** aggiungere campi e parametri, aggiornare ogni chiamata a `BuildProgressionData` (6 punti in `progression_manager.verse`).
- [ ] **Step 2:** implementare le API e il segnale per zona: un gestore per generatore, piccola classe `guard_zone_handler{Owner, Zone}`
  come `gianni_buy_handler`.
- [ ] **Step 3:** BuildAll → 0 errori.
- [ ] **Step 4:** in editor verificare che `Progressione_Manager` abbia ancora tutti i generatori collegati (`GetDeviceProperties`).
- [ ] **Step 5:** copia nel repository e commit locale `Missioni: dati persistenti e API`.

### Task 2: Catalogo delle missioni e delle armi

**Files:**
- Create: `quest_catalog.verse`, `armory_catalog.verse`

**Interfaces:**
- Produces:
  - `quest_kind := enum{EliminateGuards, ReachPoint, RentVehicle, DefeatBoss}`;
  - `quest_def := class<final>{Id:string, Giver:quest_giver, Title:string, Line:string, Kind:quest_kind, Zone:guard_zone,
    PointId:string, Target:int, RewardAnchors:int, RewardReputation:int, UnlocksItem:string, RequiresQuest:string, RequiresZone:?unlock_zone}`;
  - `quest_giver := enum{NonnaPina, Gino, Nando, BachecaVerdi}`;
  - `QuestCatalog()<transacts>:[]quest_def`;
  - `FindQuest(Id:string)<transacts><decides>:quest_def`;
  - `armory_item := class<final>{Id:string, Category:int, Name:string, Rarity:int, Price:int, UnlockQuest:string}`, dove
    `UnlockQuest = ""` vuol dire sbloccata dall'inizio e `"boss_faro"` / `"boss_garibaldi"` / `"boss_verdi"` vuol dire
    sbloccata dal boss;
  - `ArmoryCatalog()<transacts>:[]armory_item`;
  - `ArmoryCategoryNames:[]string = array{"PISTOLE","MITRAGLIETTE","A POMPA","D'ASSALTO","PRECISIONE","ESPLOSIVI","MUNIZIONI"}`;
  - `RarityNames:[]string = array{"Comune","Non comune","Raro","Epico","Leggendario","Mitico"}`.

**Armeria (36 armi, id = nome del WID senza prefisso e suffisso; rarità del WID tra parentesi; prezzo in PILA):**

| Categoria | Articoli (sblocco) |
|---|---|
| PISTOLE | Pistol_SemiAuto (UC, 50, iniziale) · Pistol_SemiAuto_Suppressed (UC, 60) · Pistol_SixShooter (R, 90) · DualPistol_SemiAuto (VR, 140) · Pistol_HandCannon (VR, 160) · Pistol_Scoped (SR, 220) |
| MITRAGLIETTE | Pistol_AutoHeavy (UC, 80) · Pistol_RapidFireSMG (UC, 90) · Pistol_BurstFireSMG (R, 120) · Pistol_Scavenger (R, 130) · Pistol_AutoHeavyPDW (VR, 180) · Pistol_AutoHeavySuppressed (SR, 260) |
| A POMPA | Shotgun_Standard (UC, 100, iniziale) · Shotgun_Combat (R, 150) · Shotgun_Charge (VR, 200) · Shotgun_BreakBarrel (VR, 210) · Shotgun_AutoDrum (SR, 300) · Shotgun_HighSemiAuto (SR, 320) |
| D'ASSALTO | Assault_Auto (UC, 150, iniziale) · Assault_PistolCaliber_AR (R, 190) · Assault_Heavy (R, 200) · Assault_Suppressed (VR, 260) · Assault_Surgical (VR, 270) · Assault_LMG (SR, 380) |
| PRECISIONE | Sniper_BoltAction_Scope (UC, 160) · Sniper_NoScope (R, 200) · Sniper_Crossbow (VR, 250) · Sniper_Suppressed_Scope (VR, 280) · Assault_Surgical_Thermal (SR, 360) · Sniper_Heavy (SR, 420) |
| ESPLOSIVI | Launcher_Snowball (UC, 120) · Launcher_Egg (R, 160) · Launcher_Pumpkin (R, 200) · Launcher_Grenade (R, 260) · Launcher_Rocket (VR, 350) · Launcher_Military (SR, 480) |
| MUNIZIONI (iniziali) | leggere 15 · medie 20 · cartucce 15 · pesanti 25 · razzi 40 |

Le armi dei boss si sbloccano anche nel negozio:
- Assault_Auto **VR** "del Capo delle Ombre" (300, `boss_faro`);
- l'arma leggendaria di Garibaldi (450, `boss_garibaldi`, stesso WID del suo `Boss_Garibaldi_Premio`);
- Assault_Heavy **SR** "della Regina" (450, `boss_verdi`).

Totale: 39 armi + 5 munizioni. Il mitico è rimandato alla Notte (passo 4).

**Missioni (30). Sbloccano ognuna un'arma non iniziale, nell'ordine della tabella. Premi: PILA/rep.**

| # | Id | Chi | Testo (Title — Line) | Tipo, obiettivo | Premio | Sblocca |
|---|---|---|---|---|---|---|
| 1 | np1 | NonnaPina | Primi passi — Elimina 5 Ombre sulla passeggiata | Guardie Passeggiata 5 | 30/50 | Pistol_SemiAuto_Suppressed |
| 2 | np2 | NonnaPina | Il ponte bianco — Raggiungi il centro del Ponte Thaon di Revel | Punto `ponte` | 30/50 | Launcher_Snowball |
| 3 | np3 | NonnaPina | Pulizia a Mirabello — Elimina 6 Ombre a Porto Mirabello | Guardie Mirabello 6 | 50/80 | Pistol_AutoHeavy |
| 4 | np4 | NonnaPina | Il gazebo — Raggiungi il gazebo dei Giardini a Mare | Punto `gazebo` | 30/50 | Pistol_RapidFireSMG |
| 5 | np5 | NonnaPina | Ronda serale — Elimina 15 Ombre sulla passeggiata | Guardie Passeggiata 15 | 80/120 | Sniper_BoltAction_Scope |
| 6 | gi1 | Gino | Primo giro — Noleggia il motoscafo | Noleggio Boat | 40/60 | Pistol_SixShooter |
| 7 | gi2 | Gino | Onde del golfo — Noleggia la tavola da surf | Noleggio Surf | 40/60 | Launcher_Egg |
| 8 | gi3 | Gino | Fuori strada — Noleggia la moto da cross | Noleggio Cross | 40/60 | Pistol_BurstFireSMG |
| 9 | gi4 | Gino | Il faro dal mare — Raggiungi la testata del Molo Italia | Punto `faro` | 60/90 | Shotgun_Combat |
| 10 | np6 | NonnaPina | Il Capo delle Ombre — Sconfiggi il Capo delle Ombre al faro | Boss faro | 150/200 | Assault_PistolCaliber_AR |
| 11 | np7 | NonnaPina | La scorta del faro — Elimina 8 Ombre al faro | Guardie Faro 8 | 100/150 | Sniper_NoScope |
| 12 | gi5 | Gino | I Piccioni — Raggiungi la terrazza dei Piccioni | Punto `piccioni` | 50/80 | Pistol_Scavenger |
| 13 | na1 | Nando | Benvenuto a Garibaldi — Raggiungi il monumento a Garibaldi | Punto `garibaldi_monumento` (richiede Garibaldi) | 60/90 | Assault_Heavy |
| 14 | na2 | Nando | Piazza sicura — Elimina 8 Ombre in Piazza Garibaldi | Guardie Garibaldi 8 | 120/180 | Launcher_Pumpkin |
| 15 | na3 | Nando | La fontana — Raggiungi la fontana di Piazza Garibaldi | Punto `garibaldi_fontana` | 60/90 | Shotgun_Charge |
| 16 | na4 | Nando | Ronda in piazza — Elimina 15 Ombre in Piazza Garibaldi | Guardie Garibaldi 15 | 180/250 | Pistol_AutoHeavyPDW |
| 17 | na5 | Nando | Il Signore delle Ombre — Sconfiggi il Signore delle Ombre | Boss Garibaldi | 250/350 | DualPistol_SemiAuto |
| 18 | na6 | Nando | Il varco di Verdi — Raggiungi il varco per Piazza Verdi in fondo alla passeggiata | Punto `verdi_varco` | 60/90 | Launcher_Grenade |
| 19 | bv1 | BachecaVerdi | Gli archi di Buren — Raggiungi gli archi di Piazza Verdi | Punto `verdi_archi` (richiede Verdi) | 80/120 | Sniper_Crossbow |
| 20 | bv2 | BachecaVerdi | Guardiani degli specchi — Elimina 10 Ombre in Piazza Verdi | Guardie Verdi 10 | 200/300 | Shotgun_BreakBarrel |
| 21 | bv3 | BachecaVerdi | La cavea — Raggiungi la cavea della Regina | Punto `verdi_cavea` | 80/120 | Assault_Suppressed |
| 22 | bv4 | BachecaVerdi | Ronda tra gli archi — Elimina 20 Ombre in Piazza Verdi | Guardie Verdi 20 | 300/400 | Pistol_HandCannon |
| 23 | bv5 | BachecaVerdi | La Regina degli Specchi — Sconfiggi la Regina degli Specchi in squadra | Boss Verdi | 400/600 | Assault_Surgical |
| 24 | np8 | NonnaPina | Veterano della passeggiata — Elimina 40 Ombre sulla passeggiata | Guardie Passeggiata 40 | 250/350 | Sniper_Suppressed_Scope |
| 25 | gi6 | Gino | Giro del golfo — Raggiungi Porto Mirabello in motoscafo | Punto `mirabello_pontile` | 80/120 | Launcher_Rocket |
| 26 | na7 | Nando | Il ritorno del Signore — Sconfiggi di nuovo il Signore delle Ombre | Boss Garibaldi | 300/400 | Pistol_Scoped |
| 27 | np9 | NonnaPina | Il ritorno del Capo — Sconfiggi di nuovo il Capo delle Ombre | Boss faro | 200/300 | Shotgun_AutoDrum |
| 28 | bv6 | BachecaVerdi | Specchi in frantumi — Sconfiggi di nuovo la Regina degli Specchi | Boss Verdi | 500/700 | Assault_LMG |
| 29 | bv7 | BachecaVerdi | Difensore di Verdi — Elimina 40 Ombre in Piazza Verdi | Guardie Verdi 40 | 400/500 | Shotgun_HighSemiAuto |
| 30 | na8 | Nando | Leggenda di Garibaldi — Elimina 40 Ombre in Piazza Garibaldi | Guardie Garibaldi 40 | 400/500 | Assault_Surgical_Thermal |

Restano senza missione 3 armi (Pistol_AutoHeavySuppressed, Sniper_Heavy, Launcher_Military). Andranno alle missioni del
capitolo notturno (passo 4). Fino ad allora restano bloccate con "Sblocca: Notte delle Ombre".

**Regole delle catene:**
- `RequiresQuest` è la missione precedente dello stesso NPC (np2 richiede np1, ecc.).
- Le missioni di Nando richiedono la zona Garibaldi (`RequiresZone`), quelle della Bacheca richiedono Verdi.
- np6 richiede np5. Il primo boss resta comunque battibile anche senza missione: la storia non dipende dalle missioni.

- [ ] **Step 1:** scrivere i due file con i valori delle tabelle; WID completo = `/Game/Athena/Items/Weapons/WID_<Id>_Athena_<rarità>_Ore_T03.WID_<Id>_Athena_<rarità>_Ore_T03`
  (rarità: C, UC, R, VR, SR); gli id restano corti (≤ 32 caratteri, regola `MaxQuestIdLength`).
- [ ] **Step 2:** BuildAll → 0 errori.
- [ ] **Step 3:** verificare in editor con Python che ogni WID del catalogo esista nell'asset registry. Scrivere l'elenco
  degli assenti; un assente si sostituisce con un'arma della stessa categoria e rarità della lista in `scratchpad/wid.txt`.
- [ ] **Step 4:** commit locale `Missioni: catalogo missioni e armeria`.

### Task 3: `quest_manager` e pannello missioni

**Files:**
- Create: `quest_manager.verse`
- Modify: `shop_widgets.verse` (righe più lunghe con testo che va a capo, se serve)

**Interfaces:**
- Consumes: Task 1 (API missione attiva, `GuardEliminatedEvent`, `SetQuestObjective`), Task 2 (`QuestCatalog`, `FindQuest`),
  `shop_widgets` (`MakeShopButton`, `MakeShopRow`, `MakeShopColumn`, `MakeShopPanel`).
- Produces:
  - device `quest_manager_device` con `@editable` `Progression` e `GiverNonnaPina`, `GiverNando`, `GiverBachecaVerdi`
    (`character_device`);
  - `OpenFor<public>(Player:player, Giver:quest_giver):void`, che Gino chiamerà dal suo menu;
  - `NotifyPointReached<public>(Player:player, PointId:string):void`;
  - `NotifyRental<public>(Player:player, Kind:int):void`;
  - `NotifyBossDefeated<public>(Player:player, BossId:string):void` (`"boss_faro"`, `"boss_garibaldi"`, `"boss_verdi"`).
- Pannello di un NPC:
  - titolo con il nome dell'NPC e una riga per missione: titolo, stato, pulsante;
  - stati: DISPONIBILE → ACCETTA; ATTIVA → ABBANDONA, con il progresso "3/5"; COMPLETATA → ✓ grigio;
    BLOCCATA → "Prima: <titolo>" o "Sblocca Piazza Garibaldi" (o Verdi) grigio;
  - accettare una missione con un'altra attiva la sostituisce, con conferma "Sostituisce: <titolo>" sul pulsante, al secondo clic;
  - chiusura: CHIUDI, oppure allontanandosi o restando fermi (riusare lo schema `WatchClose` di `gianni_menu`).
- Completamento:
  - `AddRewardWithTitle(Player, RewardAnchors, RewardReputation, "MISSIONE COMPLETATA!")`;
  - `CompleteQuest(Player, Id)` e `ClearActiveQuest`;
  - messaggio "Sbloccata da Gianni: <nome arma>";
  - log `[Missioni] <tag>: completata <id>`.
- Riga OBIETTIVO con missione attiva: `"<Title>: <Line> (3/5)"`, aggiornata a ogni progresso.

- [ ] **Step 1:** scrivere il device (stato, gestori per pulsante come `gianni_buy_handler`, pannello).
- [ ] **Step 2:** BuildAll → 0 errori.
- [ ] **Step 3:** commit locale `Missioni: quest_manager e pannello`.

### Task 4: Fonti degli eventi (guardie, punti, noleggi, boss)

**Files:**
- Modify: `boss_faro.verse`, `boss_encounter.verse`: per ogni premiato chiamare `Quests.NotifyBossDefeated(Player, BossId)`
  (nuovo `@editable Quests:quest_manager_device`; `BossId` `@editable` in `boss_encounter`, fisso `"boss_faro"` nel faro).
- Modify: `gino_rental.verse`:
  - dopo un `RentFor` riuscito chiamare `Quests.NotifyRental(Player, Kind)`;
  - aggiungere al menu il pulsante "MISSIONI DI GINO", che chiude il menu e chiama `Quests.OpenFor(Player, quest_giver.Gino)`.
- Create: `quest_points.verse` con `quest_point_device`, che ha `@editable Volume:volume_device`, `PointId:string`,
  `Quests:quest_manager_device`; su `AgentEntersEvent` chiama `NotifyPointReached`.
- Il progresso delle guardie arriva da `GuardEliminatedEvent` (Task 1). Conta solo se la zona della missione attiva coincide.

- [ ] **Step 1:** scrivere le modifiche.
- [ ] **Step 2:** BuildAll → 0 errori.
- [ ] **Step 3:** commit locale `Missioni: fonti degli eventi`.

### Task 5: Armeria nel negozio di Gianni

**Files:**
- Modify: `gianni_shop.verse`. Al posto dei 6 articoli fissi, il menu legge `ArmoryCatalog()`. Ha una barra di 7 schede
  (le categorie) con pulsanti piccoli in fila. Ogni scheda mostra le sue righe su due colonne: 3 + 3 armi; munizioni 3 + 2.
- Concessori: un `item_granter_device` per articolo, collegato per **id**. Siccome lo strumento MCP non scrive array di
  device, si aggiungono campi `@editable Granter_<Id>` (44 campi) generati dal catalogo, più una funzione `GranterFor(Id)<decides>`.
- Stato di ogni riga:
  - sbloccata e PILA sufficiente → COMPRA (oro);
  - sbloccata e PILA scarsa → "MANCANO N" (grigio);
  - bloccata → "BLOCCATA" (grigio), con sotto "Sblocca: <titolo missione>", "Batti <boss>" o "Notte delle Ombre".
- Comprare un'arma bloccata non paga e non dà niente.
- Lo sblocco vale se `UnlockQuest = ""`, oppure se `IsQuestCompleted[Player, UnlockQuest]`. Per le armi dei boss, `CompleteQuest`
  con id `"boss_faro"` / `"boss_garibaldi"` / `"boss_verdi"`, chiamato dai boss alla vittoria (Task 4).

- [ ] **Step 1:** generare i campi e il menu a schede.
- [ ] **Step 2:** BuildAll → 0 errori.
- [ ] **Step 3:** in editor piazzare i 38 concessori nuovi a Z −5000 in `Gioco/Negozio/Armeria`, copiando le opzioni da
  `Negozio_Concessore_Pistola` (Ricezione: giocatore attivatore, TIENI TUTTO) e impostando `itemListData[0].itemDefinition`
  al WID. Collegare tutti i campi `Granter_<Id>` di `Gianni_Shop`. Rileggere ogni concessore e ogni campo: **44/44 collegati**.
- [ ] **Step 4:** salvare (0 pacchetti sporchi) e commit locale `Armeria: 44 articoli nel negozio di Gianni`.

### Task 6: Posa in editor, collegamenti e lista di prova

**Files:** nessun Verse nuovo; attori in `Gioco/Missioni`.

- [ ] **Step 1:** piazzare `Missioni_Manager` (quest_manager_device) e collegare `Progression` e i tre NPC.
  - Nonna Pina: togliere il collegamento `OnInteractedWith → Show` verso `NPC_Info_NonnaPina_Dialogo`. Il popup resta, ma
    scollegato e non cancellato. Il suo dialogo ora è il pannello missioni.
  - Nando: lo stesso, dove ha un popup collegato.
  - BachecaVerdi: un nuovo `character_device` all'arrivo di Verdi, vicino a (−50000, 131500, 30000), con cartellone "BACHECA DELLE MISSIONI".
- [ ] **Step 2:** piazzare 11 volumi `quest_point` con i punti verificati con trace del terreno:
  - `ponte` (centro ponte), `gazebo`, `faro` (testata Molo Italia, vicino a (67400, 32600));
  - `piccioni` (terrazza, (59100, 5450, 300)), `mirabello_pontile`;
  - `garibaldi_monumento`, `garibaldi_fontana`;
  - `verdi_varco` (56300, −11670), `verdi_archi`, `verdi_cavea` (vicino a (−52200, 130000));
  - il punto 11 è di riserva.
  Volumi di circa 6 × 6 × 4 m.
- [ ] **Step 3:** collegare `Quests` in `Boss_Faro_Manager`, `Boss_Garibaldi_Manager`, `Boss_Verdi_Manager`, `Noleggio_Gino_Manager`;
  impostare `BossId` su Garibaldi e Verdi. Rileggere tutto.
- [ ] **Step 4:** BuildAll 0 errori, salvare (0 sporchi), contare gli attori, aggiornare `docs/design_progressione.md`
  (sezione "Missioni e armeria") e la memoria, copia del Verse, commit locale.
- [ ] **Step 5:** consegnare all'utente questa lista di prova:
  1. Nonna Pina apre il pannello; ACCETTA np1; la riga OBIETTIVO mostra "Primi passi: … (0/5)".
  2. 5 Ombre sulla passeggiata → MISSIONE COMPLETATA, +30 PILA; da Gianni la pistola silenziata passa da BLOCCATA a COMPRA.
  3. Con 2 giocatori: l'eliminazione conta solo per chi elimina.
  4. Da Gianni: le 7 schede si scorrono; un'arma bloccata non si compra; con poca PILA compare "MANCANO N".
  5. Gino → MISSIONI DI GINO → gi1 → noleggio del motoscafo → completata.
  6. Chiusura dei menu con il controller (CHIUDI e allontanandosi).
  7. Un giocatore con salvataggio vecchio entra senza errori; nel log compare `[Missioni]`.
