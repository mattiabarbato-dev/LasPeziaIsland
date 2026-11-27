# Progressione: Pila (valuta), reputazione, noleggio, quest, boss

Richiesta dell'utente del 2026-11-27. Si riapre il lavoro sulla modalità di gioco, che CLAUDE.md §1 dava come rimandata.
Si costruisce in Verse (verse-dev) e con i device (uefn-builder), una tappa alla volta. Ogni tappa la prova l'utente.

## Obiettivo del gioco
Liberare la città dalle Ombre e diventare **Spezzino Vero**. Le Ombre si sconfiggono per guadagnare PILA (la valuta) e reputazione; con la PILA si
noleggiano i mezzi, salendo di livello si sbloccano quartieri e zone della città (Piazza Garibaldi per prima, col boss del faro).

## Regola dei testi (decisione dell'utente, 2026-11-27): regole di pubblicazione Epic
- Linguaggio per tutte le età: "eliminare", "sconfiggere"; mai "uccidere", "morte", "sangue".
- Si può chiedere like, segui e preferiti, ma **mai premiarli** (niente PILA, reputazione o oggetti in cambio).
- La PILA non è mai legata a soldi veri né a V-Buck: non si compra, non si vende, non si scambia fuori dal gioco.
- Niente alcol, tabacco, azzardo, politica, religione (anche nei nomi dei luoghi parodia e nei dialoghi).
- Vale per testi Verse, popup, cartelloni, dialoghi degli NPC e nomi delle quest.

## Decisioni dell'utente (2026-11-27)
- **Salvataggio:** la Pila (i soldi), reputazione e sblocchi restano salvati tra una partita e l'altra (dati persistenti Verse).
- **Veicoli:** noleggio a ogni uso, pagato in Pila. I veicoli liberi di oggi diventano a noleggio.
- **Piazza Garibaldi:** si sblocca per ogni giocatore **sconfiggendo il boss del faro** (decisione del 2026-11-27, sera; prima era la quest "Benvenuto in città").
- Restano in vigore il PvP tutti contro tutti, la sessione aperta e il piccone.

## Sistemi
1. **Pila (valuta).** "La pila" in spezzino sono i soldi (decisione dell'utente 2026-11-27, prima si chiamava "ancore d'oro"). Contatore visibile a schermo.
   Si guadagnano così (valori iniziali, da bilanciare):
   - guardia eliminata: 10
   - quest: 50-150
   - boss: 500
2. **Reputazione (esperienza).** Punti per ogni azione e 4 livelli, ciascuno con un premio:
   - **Turista:** livello iniziale.
   - **Foresto:** 500 punti.
   - **Spezzino:** 1500 punti.
   - **Spezzino Vero:** 4000 punti.

   Premi proposti: sconto sul noleggio, arma iniziale migliore, titolo nel messaggio a schermo.
   Si valuta anche il device Accolades, che dà XP Fortnite vera.
3. **Noleggio veicoli.** Un banco di noleggio vicino allo spawn, con prezzi iniziali:
   - surf: 20
   - moto da cross: 40
   - motoscafo: 80

   Pagando, il veicolo compare nel suo punto. Se il giocatore non ha abbastanza Pila, appare un messaggio.
4. **Quest degli NPC.** Alcuni passanti diventano committenti, con dialogo e obiettivo tracciato a schermo. Prima serie:
   - "Benvenuto in città": parla con il committente vicino allo spawn ed elimina 3 guardie sulla passeggiata. (Non sblocca più Piazza Garibaldi: ora la sblocca il boss del faro.)
   - Ancore sparse: raccogli N ancore (oggetti da raccogliere, non la valuta) lungo il lungomare.
   - Giro in barca: porta il motoscafo fino al faro del Molo Italia.
5. **Boss del faro.** Una guardia speciale sul Molo Italia, con tanta vita, una scorta e un'arma forte.
   - Ricompensa: arma rara, 500 di Pila e tanta reputazione.
   - Ricomparsa con tempo lungo.
6. **Sblocco di Garibaldi.** Il teletrasporto delle strisce funzionerà solo per chi ha sconfitto il boss del faro; per gli altri, un messaggio spiega cosa fare. **Da attivare solo insieme al boss (tappa 4):** bloccarlo prima lo terrebbe chiuso per sempre.

## Tappe
1. Pila e reputazione: dati persistenti, interfaccia a schermo, guadagno per ogni guardia eliminata.
2. Noleggio veicoli.
3. Quest degli NPC e sblocco di Garibaldi.
4. Boss del faro.

## Regole
Valgono per tutto il lavoro:
- Non avviare mai il gioco: i test li fa l'utente.
- Salvare dopo ogni passo.
- Non cancellare attori senza conferma.

## Tappa 1 - implementazione (2026-11-27, verse-dev)
Pila (valuta, nel codice `Anchors`) e reputazione per ogni giocatore, salvate tra una partita e l'altra, con pannello a schermo e ricompensa per ogni guardia
eliminata. Nessuna sessione avviata e nessun attore cancellato: aggiunto solo `Progressione_Manager` (attori 598 → 599).

### File Verse (cartella `Content/Progressione/` del progetto, modulo Verse `Progressione`)
| File | Responsabilità |
|---|---|
| `progression_data.verse` | Costanti di bilanciamento, classe persistente `progression_data`, la `weak_map` salvata, funzioni di lettura e scrittura, livelli |
| `progression_hud.verse` | Classe `progression_hud`: pannello per ogni giocatore (canvas + stack_box + text_block) e due avvisi temporanei |
| `progression_manager.verse` | Device `progression_manager`: ingresso e uscita dei giocatori, ascolto delle guardie, API pubblica per le tappe 2-4 |

### Costanti (in cima a `progression_data.verse`; si cambiano lì e si ricompila)
- `GuardAnchorReward` = 10 · `GuardReputationReward` = 25 (per guardia eliminata da un giocatore).
- `ReputationThresholds` = 0 / 500 / 1500 / 4000 · `ReputationLevelNames` = Turista / Foresto / Spezzino / Spezzino Vero.
- Tetti: `MaxAnchors` 999 999, `MaxReputation` 9 999 999, `MaxCompletedQuests` 64, `MaxQuestIdLength` 32.
- `QuestId_BenvenutoInCitta` = `"benvenuto"` (pronto per la tappa 3).

### Dati persistenti
`var SavedProgression:weak_map(player, progression_data)` a livello di modulo: Fortnite la salva da sola per ogni giocatore.
`progression_data` è `class<final><persistable>` (nessun campo `var`, tutti con valore predefinito):

| Campo | Tipo | Uso |
|---|---|---|
| `Version` | int (1) | versione della struttura, per migrazioni future |
| `Anchors` | int | Pila (la valuta; il nome del campo resta `Anchors`, mai rinominare un campo persistable) |
| `Reputation` | int | punti reputazione (il livello si ricava dalle soglie, non si salva) |
| `GaribaldiUnlocked` | logic | sblocco di Piazza Garibaldi (tappa 3) |
| `CompletedQuests` | []string | identificatori brevi delle quest completate (tappa 3) |
| `GuardsEliminated` | int | contatore totale di guardie eliminate (statistiche, quest future) |

- **Estensione:** per le tappe successive si **aggiungono** campi con un valore predefinito (es. `BossKills:int = 0`) e si aggiorna il
  costruttore `MakeProgressionData`; mai togliere o rinominare un campo, né cambiarne il tipo (i salvataggi esistenti diventerebbero illeggibili
  e la pubblicazione verrebbe rifiutata). Se cambia il *significato* di un campo si aumenta `ProgressionDataVersion` **e** il letterale di
  `Version` nella classe (un valore predefinito che legge la costante di modulo crea un ciclo nel linker, errore 9000).
- **Limiti:** un solo `weak_map` persistente usato (UEFN ne ammette pochi per isola); il record più grande possibile (64 quest × 32 caratteri + 5
  numeri) sta sotto i 3 KB, molto lontano dal tetto per giocatore (dell'ordine di 128 KB). I tetti in Verse impediscono che cresca senza limite.
- Ogni modifica crea un record nuovo con `BuildProgressionData(...)`, che riceve **tutti** i campi in modo esplicito. Il costruttore di copia
  `MakeProgressionData<constructor>` della prima versione è stato tolto: era la causa del bug descritto sotto. Quando si aggiunge un campo
  va aggiunto anche a `BuildProgressionData` e alle sue chiamate.

### Correzione 1 (2026-11-27): il totale restava fermo a 10 ancore / 25 rep
**Sintomo (prova dell'utente):** dopo 4-5 guardie il pannello mostrava sempre "10 ancore" e "25 rep".
> **Rettifica (correzione 2):** la causa scritta qui sotto **era sbagliata**. La causa vera del totale fermo a 10/25 è la stessa della
> correzione 2: `if (not SetProgressionData[Player, NewData]): return false` in `ApplyChange` annullava la scrittura. Il costruttore di copia
> è stato comunque tolto (la costruzione esplicita è più chiara), ma non è dimostrato che fosse difettoso.
**Causa:** il record veniva riscritto ogni volta con i valori vecchi. Nella prima versione di `ApplyChange` (`progression_manager.verse`)
il record nuovo era un archetipo con costruttore di copia:
```verse
NewData := progression_data:
    Anchors := NewAnchors              # 0 + 10
    Reputation := NewReputation        # 0 + 25
    GuardsEliminated := NewGuards
    MakeProgressionData<constructor>(Old)   # assegna Anchors := Src.Anchors (= 0) ecc.
```
Il compilatore impone i campi prima della chiamata al costruttore (errore 3690). Ho dato per scontato che quei campi avessero la precedenza,
ma il costruttore riassegnava `Anchors`, `Reputation` e `GuardsEliminated` con i valori di `Old`, cioè 0.
Come lo si deduce dal codice: il pannello veniva aggiornato solo **dopo** una `SetProgressionData` riuscita, quindi la scrittura non falliva;
mostrava il valore *calcolato* `Old.Anchors + 10` = 10, quindi a ogni eliminazione `Old.Anchors` letto dalla weak_map era 0. L'unico punto
che poteva rimettere 0 nel record scritto era il costruttore di copia. L'evento invece arrivava ogni volta (`Subscribe`
permanente su tutti e 3 i generatori, nessun `Await`): il "+10" ricompariva a ogni guardia.
Nota: la scrittura e la rilettura dei dati persistenti nella sessione dell'utente non sono state osservate direttamente (il gioco non si avvia
da qui); i nuovi log lo confermeranno alla prossima prova.
**Correzione:**
- `progression_data.verse`: `MakeProgressionData<constructor>` tolto, al suo posto `BuildProgressionData(InAnchors, InReputation,
  InGaribaldiUnlocked, InCompletedQuests, InGuardsEliminated)` che imposta tutti i campi esplicitamente. Usato in `ApplyChange`,
  `UnlockGaribaldi`, `CompleteQuest`.
- `progression_manager.verse`: `WriteAndVerify` scrive, **rilegge** dalla weak_map e confronta Pila, reputazione e guardie; se qualcosa non
  torna scrive un `ERRORE` nel registro. `ApplyChange` aggiorna il pannello con il valore **riletto**, non con quello calcolato.
- Log nel registro Verse a ogni eliminazione:
  `[Progressione] guardia eliminata n. N da giocatore #k` (oppure `senza giocatore (nessuna ricompensa)`) e poi
  `[Progressione] giocatore #k: pila A -> B (atteso C), rep R -> S (atteso T), guardie G, scrittura OK|FALLITA`.
- Build 0 errori; collegamenti ai 3 generatori invariati; mappa e device validi; salvato, 0 pacchetti sporchi.

### Avvisi animati al centro e barra del livello (2026-11-27, richiesta dell'utente)
`progression_hud.verse` è stato riscritto; `progression_manager.verse` chiama `ShowGain`/`ShowSpend` con le quantità **rilette** dalla weak_map.
La riga temporanea "+10 PILA +25 rep" del pannello in alto a sinistra è stata tolta.

**Cosa permette l'API UI di Verse (verificato nel digest):** i widget non hanno scala né trasformazioni di rendering (niente `SetRenderScale`).
Ci sono `text_base.SetTextSize`, `SetTextOpacity`, `text_block.SetShadowOpacity`, `color_block.SetDesiredSize/SetOpacity/SetColor`,
`widget.SetVisibility`. Le animazioni sono quindi fatte così:
- *ingrandimento* = `SetTextSize` passo per passo;
- *dissolvenza* = `SetTextOpacity` + `SetShadowOpacity`. Questi accettano solo un float "raffinato" fra 0 e 1, quindi si sceglie il letterale più
  vicino da una tabella a passi di 0,05 (`OpacitySteps`, `OpacityAt`);
- *salita* = un `color_block` trasparente sotto il testo, in un `stack_box` ancorato in basso: crescendo in altezza spinge il testo in su;
- passo delle animazioni `FrameTime` = 0,033 s (~30 fotogrammi al secondo), in `spawn` separati; un **token** per ogni animazione fa terminare
  quella vecchia appena ne parte una nuova (nessun testo sovrapposto).

**1. Avviso di guadagno (centro, base al 38 % dell'altezza, sopra il mirino):**
- "+10 PILA" (oro, 46 px) e sotto "+25 rep" (crema, 30 px). La valuta a schermo si chiama "Pila" (vedi sotto).
- Comparsa 0,2 s: dimensione 60 % → 115 % → 100 % e opacità 0 → 1. Sosta 1,2 s. Uscita 0,5 s: sale di 70 px e svanisce.
- Uccisioni ravvicinate: se l'avviso è ancora a schermo i valori **si sommano** ("+20 PILA / +50 rep", "+30 ...") e l'animazione
  riparte da capo.
- Spesa (tappa 2): stesso avviso "-40 PILA" in rosso chiaro, senza sommarsi ai guadagni.

**2. Barra di avanzamento nel pannello (sotto la riga del livello):**
- Sfondo scuro 230 × 8 px (opacità 0,6) e riempimento oro largo in proporzione alla reputazione **dentro il livello attuale**
  (es. Foresto 500-1500: 1000 rep = metà barra). Al livello massimo la barra è piena.
- A ogni guadagno il riempimento scorre in ~0,45 s con rallentamento finale.
- Al salto di livello: la barra si riempie fino in fondo, pausa 0,25 s, si svuota e riparte verso il nuovo valore.
- Al rientro di un giocatore la barra parte già al valore salvato, senza animazione.

**3. Salto di livello:** "NUOVO LIVELLO: Foresto!" grande (54 px, oro) al centro, al 24 % dell'altezza (sopra l'avviso di guadagno). Comparsa
0,3 s (dimensione 40 % → 115 % → 100 % + dissolvenza in entrata), sosta 2,5 s, uscita 0,6 s (si ingrandisce del 10 % e svanisce).

Verifiche: build 0 errori, 0 avvisi; collegamenti ai 3 generatori e `HudAnchorX/Y` invariati; mappa e device validi; salvato, 0 pacchetti sporchi;
599 attori. Le animazioni non sono state viste: si verificano solo in gioco (utente).
Limite: la dimensione del testo che cambia rifà l'impaginazione a ogni passo; con 32 giocatori è lavoro solo lato client di ciascuno, ma se
in prova l'animazione scatta si può ridurre a 20 fotogrammi al secondo (`FrameTime` 0,05).

### Device piazzato
| Attore | Classe | Posizione UE | Cartella |
|---|---|---|---|
| `Progressione_Manager` | `VerseDevice_C` (`Progressione-progression_manager`) | (2500, −11000, 15), giardini dietro le pedane | `Gioco/Progressione` |

Proprietà @editable impostate:
- `GuardSpawnerPasseggiataA` → `Nemici_Guardie_Passeggiata_A` · `GuardSpawnerPasseggiataB` → `Nemici_Guardie_Passeggiata_B` ·
  `GuardSpawnerMirabello` → `Nemici_Guardie_Mirabello`.
- `ExtraGuardSpawners` (vuoto): per generatori futuri (es. boss del faro), da riempire dal pannello Dettagli.
- `HudAnchorX` 0,012 · `HudAnchorY` 0,30: angolo in alto a sinistra del pannello, in frazioni dello schermo.

Perché tre campi singoli e non un array: lo strumento MCP `SetDeviceProperty` rifiuta gli **array** di riferimenti a device
("is not valid guard_spawner_device"), mentre accetta lo stesso attore in un campo singolo. Il tentativo con l'array aveva lasciato un
elemento segnaposto non collegato; il campo è stato rinominato e il segnaposto è sparito. Dal pannello Dettagli l'array funziona normalmente.

### Funzionamento
- `OnBegin`: si iscrive a `EliminatedEvent` dei generatori; per i giocatori già presenti e per ogni `PlayerAddedEvent` (anche ingresso in corso)
  carica il record e crea il pannello. `PlayerRemovedEvent` toglie il pannello dalla mappa interna (i dati restano salvati).
- Guardia eliminata: se `Source` del `device_ai_interaction_result` è un `player` → +10 Pila, +25 reputazione, +1 `GuardsEliminated`.
  Eliminazioni senza giocatore (ambiente, altre IA) non danno nulla.
- Pannello (sempre visibile, non cattura l'input): "Pila: N" in oro, sotto "Livello - reputazione / soglia successiva rep"
  (al livello massimo solo la reputazione). La riga piccola di guadagno è stata sostituita dall'avviso centrale animato (sotto).
  Posizione: bordo sinistro, al 30 % dell'altezza: lontano dalla barra della vita (in basso a sinistra) e dalla minimappa (in alto a destra).
- Salita di livello: scritta grande al centro (28 % dell'altezza) "Nuovo livello: Foresto!" per 5 s, e segnale `LevelUpEvent`.

### API per le tappe 2-4 (metodi pubblici di `progression_manager`)
Le tappe successive ricevono il device con `@editable Progression:progression_manager = progression_manager{}`.

| Metodo | Effetto |
|---|---|
| `GetAnchors(Player):int`, `GetReputation(Player):int`, `GetLevel(Player):int` | lettura (livello 0-3) |
| `HasAnchors[Player, Amount]` | riesce se basta la Pila (non la toglie) |
| `SpendAnchors(Player, Amount):logic` | toglie la Pila se basta: `true` pagato, `false` niente da fare (noleggio, tappa 2) |
| `AddAnchors(Player, Amount)`, `AddReputation(Player, Amount)`, `AddReward(Player, Anchors, Reputation)` | guadagni (quest, boss) |
| `UnlockGaribaldi(Player)`, `IsGaribaldiUnlocked[Player]` | sblocco della piazza (tappa 3) |
| `CompleteQuest(Player, QuestId):logic`, `IsQuestCompleted[Player, QuestId]` | quest completate (tappa 3) |
| `LevelUpEvent:event(tuple(player, int))` | per i premi di livello |

### Verifiche fatte (in editor, senza avviare il gioco)
- Build Verse (`BuildAll`): **0 errori, 0 avvisi**. Errori incontrati e causa: `text_block` costruito come valore predefinito di un campo
  (ha effetto `transacts`: i widget ora si creano in `MakeProgressionHud`); campi interni in una classe pubblica (3593: la classe del pannello
  ora è interna al modulo); chiamata `no_rollback` in una condizione `if` (3512); ordine dei campi nell'archetipo (3690); ciclo del linker (9000).
- Validazione: mappa `LasPezia_Island` 1/1 valida; `EditorValidatorSubsystem` (MANUAL) su `Progressione_Manager` e sui 3 generatori: 4/4 VALID.
- Salvato con `save_dirty_packages(True, True)`: 0 pacchetti sporchi.

### Da provare (utente)
1. Avviare la sessione e la partita: in alto a sinistra deve comparire "Pila: 0" e "Turista - 0 / 500 rep".
2. Eliminare una guardia (metà passeggiata X 265-310 m o Mirabello): "+10 PILA +25 rep" per qualche secondo, totale aggiornato.
3. 20 guardie → 500 rep: scritta "Nuovo livello: Foresto!" al centro.
4. Uscire e rientrare (o ricominciare la sessione): Pila e reputazione devono restare. Provare anche l'ingresso di un secondo giocatore a
   partita in corso: deve vedere il suo pannello con i suoi valori.
5. Controllare che il pannello non copra nulla di importante; se serve spostarlo, cambiare `HudAnchorX/Y` dal pannello Dettagli.
6. Nel registro Verse (Output Log) all'avvio deve comparire "[Progressione] avviata: 3 generatori di guardie in ascolto".

### Limiti noti
- **Persistenza nelle sessioni UEFN:** in modifica i dati persistenti possono essere tenuti per sessione o azzerati dall'editor; la prova certa
  del salvataggio tra partite è sulla versione privata o pubblicata (che fa solo l'utente).
- Conta solo chi dà il **colpo finale** (`Source`): niente ricompensa condivisa per chi ha solo ferito la guardia.
- Nessuna protezione contro il farming: le guardie ricompaiono ogni 10 s e ogni eliminazione paga. Se serve, si aggiunge un limite per minuto.
- Il livello mostra il nome ma non dà ancora premi (tappa 2, tramite `LevelUpEvent` / `GetLevel`).
- Il pannello è in coordinate fisse (frazioni dello schermo): su schermi molto stretti potrebbe toccare altri elementi del HUD.

### Valuta rinominata in "Pila" (2026-11-27, richiesta dell'utente)
"La pila" in spezzino sono i soldi. Cambiati **solo i testi visibili** e i commenti, in `progression_hud.verse`:
- pannello: `Pila: N` (minuscole, più leggibile nel testo piccolo);
- avviso centrale: `+10 PILA` (maiuscolo, come un'insegna); spesa: `-N PILA`;
- registro: `[Progressione] giocatore #k: pila A -> B (atteso C), ...`.
**Invariati di proposito:** il campo persistente `Anchors` (rinominare un campo `persistable` renderebbe illeggibili i salvataggi
già fatti e la pubblicazione verrebbe rifiutata), le costanti (`GuardAnchorReward`, `MaxAnchors`) e le funzioni pubbliche
(`AddAnchors`, `SpendAnchors`, `HasAnchors`, `GetAnchors`): nel codice "Anchors" vuol dire "Pila".
Build 0 errori, collegamenti invariati, mappa valida, salvato (0 pacchetti sporchi).

### Correzione 2 (2026-11-27): dopo la correzione 1 restava tutto a 0
**Sintomo (prova dell'utente, registro dell'editor `UnrealEditorFortnite.log`, LogVerseFramework, 20:45):**
```
[Progressione] guardia eliminata n. 1 da giocatore #1
[Progressione] giocatore #1: ERRORE rilettura: nessun record dopo la scrittura
[Progressione] giocatore #1: pila 0 -> 0 (atteso 10), rep 0 -> 0 (atteso 25), guardie 0, scrittura FALLITA
```
(uguale per le guardie 2 e 3). Le eliminazioni arrivano tutte; la scrittura sparisce.

**Causa (certa, confermata dal registro):** in `WriteAndVerify` (`progression_manager.verse`) la scrittura stava dentro un `not`:
```verse
if (not SetProgressionData[Player, NewData]):   # SBAGLIATO
    ...
```
In Verse `not expr` riesce se `expr` fallisce, ma **annulla sempre gli effetti di `expr`**, anche quando `expr` riesce (altrimenti `not`
avrebbe effetti proprio nel caso in cui "fallisce"). `SetProgressionData` eseguiva `set SavedProgression[Player] = Data`, riusciva, e il
`not` la annullava: la rilettura subito dopo non trovava nessun record ("nessun record dopo la scrittura"). Il registro lo dimostra: la scrittura
non dà errore (nessun "ERRORE scrittura"), ma il record non esiste.
Lo stesso `if (not SetProgressionData[...]): return false` c'era nella **prima versione di `ApplyChange`**: la scrittura veniva annullata e il
pannello mostrava il valore calcolato `0 + 10`. Questa è la causa vera anche del primo sintomo (vedi la rettifica nella correzione 1).

**Correzione:**
```verse
Written:logic = if (SetProgressionData[Player, NewData]) then true else false
if (not Written?): ...   # il not agisce solo su una logic già calcolata
```
Il ramo `then` di un `if` riuscito conserva gli effetti. Controllati tutti gli altri `not` del codice: `not HasAnchors[...]`, `not Ok?`,
`not NoticeIsSpend?` leggono soltanto e restano. Le altre scritture usano già `if (...)` diretto (`set Huds[...]`, `set Kept[...]`).
**Regola per le tappe successive:** mai mettere dentro un `not` (né in una condizione il cui esito viene poi scartato) un'espressione
che modifica stato: `set` su weak_map/mappe/var, chiamate che spendono Pila o aggiornano la UI.
Log `[Progressione]` mantenuti. Build 0 errori; collegamenti invariati; mappa valida; salvato (0 pacchetti sporchi).

### Titolo "GUARDIA ELIMINATA!" nell'avviso centrale (2026-11-27, richiesta dell'utente)
L'avviso centrale esisteva già, ma nelle prove non si vedeva perché la scrittura veniva annullata (correzione 2) e `ApplyChange` usciva
prima di mostrarlo. Ora, **per ogni guadagno scritto con successo**, compare al centro:
```
GUARDIA ELIMINATA!        <- bianco, 40 px (titolo)
+10 PILA                  <- oro, 46 px
+25 rep                   <- crema, 30 px
```
con la stessa animazione (comparsa 0,2 s con ingrandimento e dissolvenza, sosta 1,2 s, salita e dissolvenza 0,5 s).
- **Uccisioni ravvicinate** (avviso ancora a schermo, stesso titolo): "GUARDIA ELIMINATA! x2" / "+20 PILA" / "+50 rep", poi "x3"... e
  l'animazione riparte. Con un titolo diverso (es. una quest completata mentre l'avviso della guardia è ancora a schermo) l'avviso riparte da zero.
- **Titolo come parametro** per le tappe future: `progression_hud.ShowGain(Anchors, Reputation, Title)`; titolo vuoto = nessun titolo.
  Costanti in `progression_data.verse`: `TitleGuardEliminated` "GUARDIA ELIMINATA!", `TitleQuestCompleted` "QUEST COMPLETATA!",
  `TitleBossDefeated` "BOSS SCONFITTO!".
- API: nuovo `AddRewardWithTitle(Player, Anchors, Reputation, Title)`; `AddReward`, `AddAnchors`, `AddReputation` mostrano l'avviso senza titolo;
  la spesa ("-N PILA", rosso chiaro) non ha titolo. `ApplyChange` ha un parametro `Title` in più (interno).
- Se la scrittura fallisce non compare nessun avviso, ma nel registro c'è la riga `ERRORE` (come nella correzione 2).
Build 0 errori; collegamenti invariati; mappa valida; salvato (0 pacchetti sporchi).

## Popup di benvenuto, livello "Spezzino Vero" e NPC informatori (2026-11-27, sera)
**Livelli:** l'ultimo si chiama **Spezzino Vero** (era "Leggenda del Golfo"): cambiata solo la stringa in `ReputationLevelNames`
(`progression_data.verse`). Soglie invariate 0 / 500 / 1500 / 4000; la reputazione salvata non cambia. Build 0 errori.

**Popup `UI_Benvenuto_Popup`** (`Device_PopUpDialog_V2_C`): titolo invariato "Benvenuti nella perla sul mare!". Il campo Descrizione accetta
al massimo **350 caratteri** e va a capo con `<cr>`; il testo richiesto (394 caratteri) è stato accorciato a 339 mantenendo tutti i punti:
> La città è in mano alle Ombre: sconfiggile per guadagnare PILA e reputazione. Con la PILA noleggi motoscafi, moto e surf; salendo di livello
> sblocchi nuovi quartieri.
> Obiettivo: liberare La Spezia e diventare SPEZZINO VERO!
> Rispetta gli altri e, se l'isola ti piace, lascia un like e segui: ogni settimana un nuovo pezzo di città.

Chiusura automatica 10 → **20 s** (conto alla rovescia visibile), pulsante OK. Il like e il segui sono solo richiesti, non premiati.
Nota: il primo tentativo con un a capo grezzo (`\n`) passato via Python ha fatto cadere la connessione MCP (editor rimasto attivo, nessuna modifica
applicata); con `<cr>` e lo strumento `SetClassicDeviceOption` diretto è andato a buon fine.

**NPC informatori (`NPC/Informatori`)** — tre device per NPC, solo device classici (niente Verse):
| Attore | Classe | Posizione UE | Yaw | Ruolo |
|---|---|---|---|---|
| `NPC_Info_Gino` | `Device_Character_V2_C` (Personaggio) | (3240, −9030, 15) | 90 (verso camminamento e mare) | costume MARINO (CID_366), inattività "Waiting" |
| `NPC_Info_Gino_Dialogo` | `Device_PopUpDialog_V2_C` | (3240, −9230, 15) | | titolo "Gino il noleggiatore" |
| `NPC_Info_Gino_Nome` | `Device_Billboard_V2_C` (Cartellone) | (3240, −9030, 250) | | "Gino il noleggiatore" |
| `NPC_Info_NonnaPina` | `Device_Character_V2_C` | (2200, −9610, 15) | 180 (verso le pedane) | costume FIORE DEL SOGNO (CID_193), inattività "Standing_B" |
| `NPC_Info_NonnaPina_Dialogo` | `Device_PopUpDialog_V2_C` | (2400, −9610, 15) | | titolo "Nonna Pina" |
| `NPC_Info_NonnaPina_Nome` | `Device_Billboard_V2_C` | (2200, −9610, 250) | | "Nonna Pina" |

- Gino è sulla fascia palme a 1,3 m dal cordolo (Y −89 m): il camminamento (Y 80-89 m) resta libero; è fra le aiuole di X 28,4 e 36,4 m,
  davanti ai motoscafi e ai surf (X 26-56 m). Nonna Pina è fra i due filari della prima coppia di palme (X 22 m), 8 m davanti alle pedane
  (X 13-14 m), girata verso di loro. Suolo verificato con trace (Z 15, fascia palme), nessun ostacolo entro 1,5 m.
- **Interazione:** Personaggio con "Tipo di interazione" SEND EVENT ONLY, prompt "Parla con Gino" / "Parla con Nonna Pina", tempo 0 s.
  Collegamento `OnInteractedWith` → `Show` del rispettivo Popup (mostrato solo a chi interagisce): titolo = nome, testo = frase, pulsante OK,
  chiusura dopo 15 s, nessuna apertura automatica. Testi:
  - Gino: "Vuoi fare un giro? Motoscafi, moto da cross e tavole da surf si noleggiano con la PILA. Sconfiggi le Ombre per guadagnarla!"
  - Nonna Pina: "Al faro del Molo Italia si nasconde il capo delle Ombre. Sconfiggilo e si aprirà la strada per Piazza Garibaldi!"
- Il Personaggio non ha salute né IA: non è ostile e non si può eliminare. Collisione personaggio attiva (non lo si attraversa).
- **Nome sopra la testa:** il Personaggio non ha un'opzione nome; c'è un Cartellone a 2,35 m dal suolo, testo bianco 20 con contorno spesso,
  a due facce, distanza di visualizzazione 4 (valore del menu, unità non documentata: da regolare in prova).
- Non c'era un NPC esistente nel posto giusto (`NPC_Prova_00` è a X 3 m dietro le pedane): creati nuovi, nessuno toccato o cancellato. Attori 599 → 605.
- Catture `docs/qa/uefn_informatori_gino.png`, `_nonnapina.png`, `_panoramica.png`: mostrano i punti (liberi, fuori corsia) ma **non** i
  personaggi né i cartelloni, che come i generatori sono anteprime solo editor e non compaiono nelle SceneCapture.
- Validazione: 6/6 attori VALID, mappa valida, salvato (0 pacchetti sporchi).
  (Nota: i Cartelloni sono widget di testo; nelle SceneCapture compaiono in modo incoerente, una volta fuori posto, altre volte per niente.
  La loro resa va controllata in gioco.)

## Tappa 2 - noleggio veicoli (2026-11-27, verse-dev)
Gli 8 mezzi di `Gioco/Veicoli` non sono più liberi: si noleggiano con la PILA da 3 pulsanti, uno per tipo.

### API Verse dei vehicle spawner (verificata nel digest `Fortnite.digest.verse`, classe `vehicle_spawner_device`)
Esistono: `Enable()`, `Disable()`, `RespawnVehicle()`, `DestroyVehicle()`, `AssignDriver(Agent)`, il campo `Vehicle:?fort_vehicle`, gli eventi
`AgentEntersVehicleEvent(agent)`, `AgentExitsVehicleEvent(agent)`, `SpawnedEvent(fort_vehicle)`, `DestroyedEvent()`. Classi concrete usate:
`vehicle_spawner_boat_device`, `vehicle_spawner_surfboard_device`, `vehicle_spawner_dirtbike_device`.
**Non controllabile:** non c'è modo di riservare un mezzo a un solo guidatore né di far scendere qualcuno. Con il PvP aperto un altro giocatore
può salire su un mezzo noleggiato: riceve l'avviso "MEZZO A NOLEGGIO - Questo mezzo l'ha noleggiato un altro giocatore", ma non viene fermato.

### Meccanica
- **Avvio:** il device disabilita gli 8 spawner; con "Distruggi il veicolo quando disabilitato" SÌ i mezzi spariscono (all'inizio della partita
  potrebbero vedersi per un istante). "Abilita rigenerazione" messa a **NO** sugli 8 spawner: un mezzo distrutto non ricompare più da solo.
- **Pulsante** (tasto Interagisci, 0,5 s): testo "Noleggia motoscafo - 80 PILA" / "Noleggia tavola da surf - 20 PILA" /
  "Noleggia moto da cross - 40 PILA" (scritto da Verse e anche nell'opzione del pulsante come riserva).
- **Pagamento riuscito** (`SpendAnchorsWithTitle`, nuovo): avviso centrale "NOLEGGIO MOTOSCAFO / -80 PILA" (rosso chiaro); lo spawner libero si
  abilita ("Rigenera il veicolo quando abilitato" SÌ, altrimenti `RespawnVehicle`) e dopo 0,3 s il giocatore viene messo alla guida (`AssignDriver`).
- **PILA insufficiente:** "PILA INSUFFICIENTE / Ti servono 80 PILA (ne hai 35)"; nessuna spesa.
- **Tutti i mezzi del tipo in uso:** "NOLEGGIO PIENO / Tutti i motoscafi sono in uso: riprova tra poco"; nessuna spesa.
- **Un noleggio attivo per giocatore per tipo:** chi ripreme il pulsante mentre ha già il suo mezzo viene rimesso alla guida **senza pagare**
  ("Hai già un motoscafo a noleggio: eccolo!"). Si possono avere insieme un motoscafo, un surf e una moto.
- **Fine noleggio** (il mezzo torna disponibile; avviso "NOLEGGIO TERMINATO / Il motoscafo è tornato al noleggio"):
  - mezzo distrutto (`DestroyedEvent`);
  - noleggiatore fuori dal mezzo per **45 s** di fila (`RentAbandonSeconds`; risalendo il conteggio riparte);
  - noleggiatore uscito dalla partita.
  Alla fine: `DestroyVehicle()` + `Disable()`. Il posto si libera **prima** di distruggere il mezzo, così il `DestroyedEvent` che ne segue non chiude
  due volte. Nessun rimborso (il noleggio è "a ogni uso", come deciso).
- Il pagamento è fuori da qualsiasi `not` o condizione scartata (lezione della correzione 2).
- Log: `[Noleggio] avviato: 8 mezzi, tutti al noleggio`, `[Noleggio] Motoscafo_01: noleggio iniziato`, `... noleggio finito (mezzo lasciato)`.

### Costanti (in cima a `vehicle_rental.verse`)
`RentPriceSurf` 20 · `RentPriceCross` 40 · `RentPriceBoat` 80 · `RentAbandonSeconds` 45,0.
Nuove funzioni pubbliche in `progression_manager`: `SpendAnchorsWithTitle(Player, Amount, Title):logic`, `ShowMessage(Player, Title, Line)`;
nel pannello `ShowSpend(Anchors, Title)` e `ShowInfo(Title, Line)` (avviso centrale senza importi).

### File e attori
- Nuovo `Content/Progressione/vehicle_rental.verse`: classe `rental_slot` (uno spawner) e device `vehicle_rental_device`.
- Attori nuovi in `Gioco/Noleggio` (612 attori in tutto, nessuno cancellato; spawner dei veicoli non spostati):

| Attore | Classe | Posizione UE | Yaw | Note |
|---|---|---|---|---|
| `Noleggio_Manager` | `VerseDevice_C` (`vehicle_rental_device`) | (2500, −11300, 15) | 0 | giardini dietro le pedane |
| `Noleggio_Pulsante_Motoscafo` | `Device_Button_V2_C` | (2900, −8080, 0) | −90 | bordo banchina, X 29 m, davanti ai motoscafi (X 26-56 m) |
| `Noleggio_Pulsante_Surf` | `Device_Button_V2_C` | (4400, −8080, 0) | −90 | bordo banchina, X 44 m, davanti ai surf |
| `Noleggio_Pulsante_Moto` | `Device_Button_V2_C` | (8750, −9030, 15) | 90 | fascia palme fra le aiuole di X 84,4 e 92,4 m, fra le due moto |
| `Noleggio_Cartello_Motoscafo/_Surf/_Moto` | `Device_Billboard_V2_C` | sopra i pulsanti (Z 1,9-2,05 m) | | "NOLEGGIO MOTOSCAFI - 80 PILA" ecc., oro, due facce |

  I pulsanti sul bordo banchina stanno a 0,8 m dal ciglio: il camminamento libero resta 8,2 m (≥ 8 m). Suolo verificato con trace, nessun ostacolo
  entro 1,2 m. Raggio d'interazione 2 m.
- Collegamenti di `Noleggio_Manager`: `Progression` → `Progressione_Manager`; `BoatButton/SurfButton/CrossButton` → i 3 pulsanti;
  `Boat1-3` → `Veicolo_Motoscafo_01-03`, `Surf1-3` → `Veicolo_Surf_01-03`, `Cross1-2` → `Veicolo_Cross_01-02` (campi singoli: lo strumento
  MCP non scrive array di riferimenti a device).
- Verifiche: build 0 errori; 15 attori (8 spawner + 7 nuovi) VALID; mappa valida; salvato, 0 pacchetti sporchi.
- Catture `docs/qa/uefn_noleggio_motoscafi_surf.png`, `_moto.png`, `_panoramica.png`: mostrano i punti; mezzi, pulsanti e cartelloni non sono
  affidabili nelle SceneCapture (anteprime solo editor e widget di testo).

### Da provare (utente)
1. All'inizio della partita **nessun mezzo** in acqua né sul camminamento (al massimo un lampo di un istante).
2. Pulsante motoscafo con meno di 80 PILA: "PILA INSUFFICIENTE / Ti servono 80 PILA (ne hai N)", la PILA non cambia.
3. Con abbastanza PILA: "NOLEGGIO MOTOSCAFO / -80 PILA", il motoscafo compare e ci si ritrova alla guida. Pannello: PILA scalata.
4. Ripremere il pulsante con il motoscafo già noleggiato: si torna alla guida, **nessuna** spesa.
5. Scendere e allontanarsi per 45 s: il motoscafo sparisce, "NOLEGGIO TERMINATO". Poi si può noleggiare di nuovo (pagando).
6. Stesso giro per surf (20) e moto (40); con due giocatori, noleggiare tutti e 3 i motoscafi e controllare "NOLEGGIO PIENO" per il quarto.
7. Distruggere un mezzo noleggiato: torna disponibile, niente ricomparsa automatica.
8. Controllare dove compaiono i cartelloni e se si leggono (in caso, regolare quota e "Distanza visuale").

### Limiti noti
- Un altro giocatore può salire sul mezzo noleggiato (nessuna API per impedirlo): riceve solo l'avviso.
- `AssignDriver` su surf e moto non è documentato in dettaglio: se il giocatore non finisce alla guida, il mezzo compare comunque al suo posto e
  il noleggio dura finché ci si sale (i 45 s partono subito: se non ci si sale in tempo il mezzo torna al noleggio).
- Nessun rimborso se il mezzo viene distrutto subito.
- Il pulsante è condiviso: la pausa fra due attivazioni (`ResetDelay`) vale per tutti, quindi è lasciata a 0.
- Il premio di livello "sconto sul noleggio" non è ancora attivo (si può aggiungere usando `GetLevel` in `GetPrice`).
