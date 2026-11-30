# Correzioni console (menu col popup, ripari, scrivania, modalita prova) — piano

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** tutti i menu utilizzabili col controller tramite `popup_dialog_device` comandato da Verse; ripari indistruttibili a Piazza Garibaldi; niente scrivania sopra la fontana; modalita prova senza pausa dei progressi.

**Architecture:** un modulo Verse nuovo (`popup_menu.verse`) assegna a ogni giocatore un popup di una riserva e mostra "pagine" (titolo, descrizione, pulsanti) inoltrando i clic a un gestore. I quattro menu (Gino, missioni, Gianni, modalita prova) tengono la logica di gioco attuale e sostituiscono solo i widget con pagine del popup.

**Tech Stack:** Verse (UEFN), dispositivi Fortnite Creative, Blender (gazebo), MCP `unreal-mcp` e `blender`.

**Spec:** `docs/superpowers/specs/2026-11-30-correzioni-console-design.md`

## Global Constraints
- Mai avviare il gioco (Launch Session, Play, PIE): le prove le fa l'utente, su console e PC.
- Non cancellare attori senza conferma esplicita: cio che non serve si nasconde.
- Sorgenti Verse in `C:\Users\matti\Documents\Fortnite Projects\LasPezia_Island\Content\Progressione\`; dopo ogni compilazione riuscita copiarli in `verse/Progressione/` del repo.
- Popup: titolo <= 32 caratteri, descrizione <= 350, testo pulsante <= 24. `SetButtonCount` non agisce su un popup aperto: Hide → imposta → Show.
- Testi: italiano, conformi alle regole Epic ("eliminare", non "uccidere"); tutto si paga in PILA.
- Logica di gioco invariata: pagamento PRIMA del concessore (`SpendAnchorsWithTitle` poi `GrantItem`), noleggi via `vehicle_rental_device.RentFor`, missioni via `quest_manager_device.Accept/Abandon`.
- Un agente alla volta per server MCP. Ogni task termina con: compilazione Verse OK (Build Verse via `unreal-mcp`, 0 errori), editor salvato, conteggio attori riportato.

## Review Focus
1. Due giocatori nello stesso menu nello stesso momento: ciascuno vede solo i propri testi (popup diversi). → Task 2, verifica 3.
2. Giocatore che esce dall'isola con il popup aperto: il suo popup torna nella riserva e il successivo che entra lo riceve pulito. → Task 2, verifica 4.
3. Piu giocatori dei popup della riserva (riserva esaurita): il menu non si apre e compare un messaggio ("Riprova tra poco"), niente errori. → Task 2, verifica 5.
4. Saldo cambiato mentre il popup e aperto (acquisto, premio): la pagina successiva mostra il saldo nuovo e un acquisto senza PILA non consegna niente. → Task 5, verifica 3.
5. Popup chiuso con il tasto Indietro del controller o per timeout a meta inserimento del codice: lo stato del giocatore si azzera (cifre inserite perse, nessun blocco). → Task 6, verifica 3.

---

### Task 0: Ricognizione in editor (uefn-builder)

**Files:** nessuno; risultati annotati in `docs/design_progressione.md`, nuova sezione "Menu col popup (2026-11-30)".

**Interfaces:**
- Produces: `PopupMaxButtons` (numero massimo di pulsanti del Popup, atteso 6), `IslandMaxPlayers` (massimo giocatori dell'isola), nome dell'attore "scrivania" sopra la fontana di Garibaldi, se il Popup ha un'opzione di chiusura col tasto Indietro e un'opzione di timeout.

- [ ] **Step 1:** verificare che `unreal-mcp` risponda; se no, fermarsi e chiedere all'utente di aprire UEFN.
- [ ] **Step 2:** piazzare un `popup_dialog_device` di prova in `_Temp`, leggere le opzioni: numero massimo di pulsanti, chiusura (dismiss), timeout. Annotare i valori. Lasciare l'attore in `_Temp` (non cancellare).
- [ ] **Step 3:** leggere nelle Impostazioni isola il massimo di giocatori.
- [ ] **Step 4:** trovare gli attori nel box X 26800..28200, Y −150700..−149300, Z 30000..31500 (fontana di Garibaldi); per ognuno classe e "Visibile in gioco". Cattura dall'alto in `docs/qa/uefn_fontana_garibaldi_scrivania.png`.
- Verifica: i 4 valori sono scritti nella sezione nuova di `docs/design_progressione.md`.

### Task 1: Scrivania nascosta + modalita prova senza pausa dei progressi

**Files:**
- Modify: `Content/Progressione/test_mode.verse` (righe 12-13 commento, 117-118 e 129-132)
- Modify: `docs/decisioni.md` (voce 2026-11-30), `docs/design_progressione.md` ("Modalita prova", punto "Progressi in pausa")

- [ ] **Step 1 (uefn-builder):** sull'attore trovato nel Task 0, `VisibleInGame` = DISABILITATO (come `docs/uefn_arte.md` §58.A); rileggere l'opzione. Niente spostamenti.
- [ ] **Step 2 (verse-dev):** in `test_mode.verse` togliere le due chiamate `Progression.SetProgressFrozen`; messaggi: attivazione "Attiva: invulnerabile e munizioni infinite", disattivazione "Disattivata". `progression_manager.verse` resta invariato (funzione inutilizzata).
- [ ] **Step 3:** Build Verse. Atteso: 0 errori.
- [ ] **Step 4:** aggiornare i due documenti; nel log decisioni: "2026-11-30: la modalita prova non mette piu in pausa i progressi (decisione dell'utente, annulla quella del 2026-11-29)".
- [ ] **Step 5:** salvare l'editor, copiare il Verse nel repo, commit `Modalita prova: i progressi contano; scrivania della fontana nascosta`.

### Task 2: Modulo `popup_menu.verse` + riserva di popup

**Files:**
- Create: `Content/Progressione/popup_menu.verse`
- Editor: `IslandMaxPlayers` attori `Menu_Popup_01..NN` (`popup_dialog_device`), cartella Outliner `Gioco/Menu`, accanto ai manager (zona X 2500-3400, Y −11000..−11300, Z 15), "Visibile in gioco" non applicabile; timeout del dispositivo 60 s se l'opzione esiste. Un attore `Menu_Popup_Manager` (il device Verse), "Visibile in gioco" DISABILITATO.

**Interfaces:**
- Produces:
  - `PopupMaxButtons:int` (costante = valore del Task 0)
  - `popup_page<public> := class<final>: Title<public>:string; Description<public>:string; Buttons<public>:[]string`
  - `popup_menu_handler<public> := interface: OnPopupButton<public>(Player:player, Index:int):void; OnPopupClosed<public>(Player:player):void`
  - `popup_menu_device<public> := class(creative_device)` con `@editable Popups:[]popup_dialog_device` e:
    - `ShowPage<public>(Player:player, Page:popup_page, Handler:popup_menu_handler):logic` — false se la riserva e esaurita (mostra "Riprova tra poco" con `Progression.ShowMessage`); tronca testi ai limiti; se il giocatore aveva un altro gestore, a quello arriva `OnPopupClosed` prima.
    - `ClosePage<public>(Player:player):void` — nasconde, chiama `OnPopupClosed`, libera il gestore (il popup resta assegnato al giocatore).
    - `IsShowing<public>(Player:player)<transacts><decides>:void`
  - Funzione di paginazione `PopupListPage(Title:string, Description:string, Labels:[]string, PageIndex:int, HasBack:logic):popup_list_page` con `popup_list_page := class<final>: Page:popup_page; FirstItem:int; ItemCount:int; MoreIndex:int; BackIndex:int; CloseIndex:int` (indici dei pulsanti fissi, −1 se assenti). Regola: in coda sempre [ALTRI se ci sono altri elementi] [INDIETRO se HasBack] [CHIUDI]; gli elementi riempiono i pulsanti restanti; ALTRI dall'ultima pagina torna alla prima.

- [ ] **Step 1:** scrivere il modulo. Assegnazione: al `PlayerAddedEvent` (e pigramente in `ShowPage`) il primo popup libero; al `PlayerRemovedEvent` si libera. Ogni popup si iscrive una volta a `RespondingButtonEvent`, `DismissedEvent`, `TimeOutEvent`; l'evento si inoltra al gestore del giocatore che ha quel popup. `DismissedEvent`/`TimeOutEvent` = `OnPopupClosed`. Testi via `ShopLabelText` di `shop_widgets.verse`.
- [ ] **Step 2:** Build Verse. Atteso: 0 errori.
- [ ] **Step 3 (uefn-builder):** piazzare i popup e il manager, collegare l'array `Popups` e il campo `Progression`; rileggere i collegamenti.
- [ ] **Step 4:** salvare, copiare il Verse, commit `Menu col popup: modulo comune e riserva di popup`.
- Verifiche per l'utente (in fondo al piano): 3, 4, 5 del Review Focus.

### Task 3: Noleggio di Gino col popup

**Files:** Modify `Content/Progressione/gino_rental.verse` (togliere `gino_menu` e i widget; `gino_rental_device` riceve `@editable Menu:popup_menu_device`).

**Interfaces:**
- Consumes: Task 2 (`ShowPage`, `ClosePage`, `popup_menu_handler`).
- Pagina unica: titolo "ER NOLEGGIO DE GINO"; descrizione: "La tua PILA: N" + una riga per mezzo (`GinoRowNames`: nome, prezzo, stato Disponibile/E gia tuo/Tutti fuori/Ti mancano N); pulsanti: per mezzo "<Nome> <prezzo>" o "RIPRENDI <Nome>", poi "MISSIONI DI GINO", "CHIUDI" (5 pulsanti).
- Clic su mezzo → stessa logica di `Rent` (RentFor, NotifyRental, chiusura se riuscito, altrimenti ri-mostra la pagina aggiornata). "MISSIONI DI GINO" → `ClosePage` poi `Quests.OpenFor(Player, quest_giver.Gino)`.

- [ ] **Step 1:** convertire. Rimuovere `WatchClose`/`IsTooFar` se non piu usati.
- [ ] **Step 2:** Build Verse, 0 errori. Collegare `Menu` su `Noleggio_Gino_Manager`, rileggere.
- [ ] **Step 3:** salvare, copiare, commit `Gino: menu del noleggio col popup`.

### Task 4: Pannelli missioni col popup

**Files:** Modify `Content/Progressione/quest_manager.verse` (togliere `quest_menu` e i widget; `@editable Menu:popup_menu_device`; `OpenFor` e i tre `OnTalk*` aprono la pagina elenco).

**Interfaces:**
- Consumes: Task 2 (`PopupListPage`).
- Produces: `OpenFor<public>(Player:player, Giver:quest_giver):void` invariato nella firma (usato da Gino).
- Pagina elenco (paginata): titolo `QuestGiverName(Giver)`; descrizione: saluto (`QuestGiverGreeting`) + "Missione attiva: ..." / "Nessuna missione attiva"; pulsante per missione: titolo accorciato a 24 con segno di stato in testa ("✓" fatta, "▶" in corso, "🔒" bloccata se il font lo regge, altrimenti "OK"/">"/"X").
- Pagina missione: descrizione = riga della missione, premio "+N PILA, +N rep", stato o motivo di blocco (`BlockReason`), avanzamento "x/y" se in corso. Pulsanti secondo lo stato: disponibile e nessuna attiva → ACCETTA; disponibile con un'altra attiva → "SOSTITUISCI" (descrizione: "Sostituisce: <attiva>"); in corso → ABBANDONA; poi INDIETRO, CHIUDI.
- Se la missione attiva non esiste piu (`IsStale`): nella pagina elenco un pulsante "ABBANDONA VECCHIA".

- [ ] **Step 1:** convertire. `RefreshOpenMenu(Player)` ri-mostra la pagina corrente se `Menu.IsShowing[Player]`.
- [ ] **Step 2:** Build Verse, 0 errori. Collegare `Menu` su `Missioni_Manager`, rileggere.
- [ ] **Step 3:** salvare, copiare, commit `Missioni: pannelli col popup`.

### Task 5: Negozio di Gianni col popup

**Files:** Modify `Content/Progressione/gianni_shop.verse` (togliere `gianni_menu` e i widget; `@editable Menu:popup_menu_device`).

**Interfaces:**
- Consumes: Task 2.
- Pagina schede (paginata con `PopupListPage`, 7 schede `ArmoryCategoryNames`): descrizione "La tua PILA: N".
- Pagina scheda (paginata, HasBack): pulsante per articolo "<Nome breve> <prezzo>" (<= 24); nome breve = `Def.Name` troncato, oppure campo `ShortName` aggiunto ad `armory_item` se i troncamenti non si capiscono (scelta del costruttore, elencare i nomi risultanti nel report).
- Pagina articolo (HasBack): descrizione = nome, rarita, prezzo, saldo, stato (sbloccata / `GianniLockText` / "Ti mancano N"); pulsanti: COMPRA (solo se sbloccata e PILA sufficiente), INDIETRO, CHIUDI. COMPRA = logica attuale di `Buy`, poi ri-mostra la pagina articolo col saldo nuovo.

- [ ] **Step 1:** convertire.
- [ ] **Step 2:** Build Verse, 0 errori. Collegare `Menu` sul manager del negozio di Gianni, rileggere.
- [ ] **Step 3:** salvare, copiare, commit `Gianni: negozio col popup`.
- Verifica utente 3 (Review Focus 4): comprare fino a finire la PILA, la pagina mostra il saldo nuovo e COMPRA sparisce.

### Task 6: Codice della modalita prova col popup

**Files:** Modify `Content/Progressione/test_mode.verse` (togliere `test_mode_pad`, i gestori e `MakeTestModePad`; `@editable Menu:popup_menu_device`; tenere `TryCode`, `Activate`, `Deactivate`, blocco dopo 3 errori, `SecretCode` solo in editor).

**Interfaces:**
- Consumes: Task 2.
- Stato per giocatore: cifre inserite (string), pagina (0, 1, 2).
- Con 6 pulsanti (adattare se `PopupMaxButtons` e diverso, sempre con CHIUDI raggiungibile in <= 2 pressioni):
  - pagina 0: `0 1 2 3 4` + `ALTRO` (→ pagina 1)
  - pagina 1: `5 6 7 8 9` + `ALTRO` (→ pagina 2)
  - pagina 2: `CIFRE 0-4`, `CIFRE 5-9`, `CANCELLA`, `CHIUDI`
  - descrizione: "* * _ _ _ _" + riga di stato ("Codice non valido", "Bloccato per N s").
  - Alla sesta cifra si verifica subito (`TryCode`): giusto → chiude; sbagliato → azzera e scrive l'errore.
  - Da attivi il pulsante della sirena apre: descrizione "Modalita prova attiva", pulsanti DISATTIVA, CHIUDI.
- `OnPopupClosed` azzera cifre e pagina.

- [ ] **Step 1:** convertire.
- [ ] **Step 2:** Build Verse, 0 errori. Collegare `Menu` su `ModalitaProva_Manager`, rileggere (il `SecretCode` resta quello impostato).
- [ ] **Step 3:** salvare, copiare, commit `Modalita prova: codice col popup`.

### Task 7: Ripari a Piazza Garibaldi

**Files:**
- Blender (blender-artist): `blender/piazza_garibaldi.blend`, export `exports/piazza_garibaldi/SM_Garibaldi_Gazebo_Mercato.fbx` (+ variante 3x5 m se utile), regole FBX di CLAUDE.md §4.
- UEFN (uefn-builder): attori in Outliner `Arte/Garibaldi/Ripari`.

**Interfaces:**
- Consumes: `ref/piazza_garibaldi.md` (gazebo bianchi a falde ~3x3 e ~3x5 m, a O e NO della fontana); fioriere-riparo di Verdi.
- Gazebo: <= 4k triangoli LOD0, 2 LOD (50 % e 15 %), texture 2048, UCX semplici (pali + tetto, piu un pannello basso o bancone che copra fino a ~1,2 m: deve fare da riparo).
- In UEFN: **StaticMeshActor** (indistruttibili per natura; non usare oggetti da costruzione, che richiedono `is_invulnerable`, che non resta al salvataggio). Fioriere: la mesh delle fioriere di Verdi come StaticMeshActor.
- Disposizione: 6-10 ripari nell'arena fra arrivo del teletrasporto (26900, −146900) e portici a sud della fontana; corridoio libero >= 3 m fra i ripari; niente sulla linea arrivo-fontana; niente sopra i volumi missione `garibaldi_fontana`/`garibaldi_totem` ne sulle casse e sui generatori del boss. Trace verticali: base a Z 30000 ± 2.

- [ ] **Step 1 (blender-artist):** modello, LOD, UCX, export; riportare triangoli e dimensioni.
- [ ] **Step 2 (uefn-builder):** import (metodo `docs/uefn_arte.md` §12, disallow_nanite), posa, trace, cattura dall'alto `docs/qa/uefn_garibaldi_ripari.png`; riportare attori.
- [ ] **Step 3:** `docs/CREDITS.md` se servono texture nuove; salvare, commit `Garibaldi: ripari (gazebo del mercato e fioriere)`.

### Task 8: Documentazione e lista prove

**Files:** Modify `docs/design_progressione.md` (sezione "Menu col popup (2026-11-30)": popup per giocatore, attori, come aggiungere una pagina; aggiornare "Missioni e armeria" e "Modalita prova"), `PLAN.md` (stato), memoria di progetto.

- [ ] **Step 1:** scrivere la sezione e la lista prove per l'utente:
  1. Gino, Nonna Pina, Bacheche, Gianni, sirena: aprire, scorrere, chiudere col controller; nessun blocco.
  2. Tasto Indietro del controller e attesa del timeout: il menu si chiude e si riapre pulito.
  3. Due giocatori allo stesso menu insieme: ognuno vede i propri testi.
  4. Un giocatore esce con il menu aperto; chi entra dopo usa i menu normalmente.
  5. Comprare fino a finire la PILA; noleggiare; accettare, sostituire e abbandonare una missione.
  6. Codice col controller; codice sbagliato 3 volte → blocco; DISATTIVA; PILA e reputazione salgono in modalita prova.
  7. Fontana senza scrivania; i ripari fermano i colpi del Signore delle Ombre e non si rompono.
- [ ] **Step 2:** commit `Docs: menu col popup, ripari, lista prove`. Niente push finche l'utente non ha provato.
