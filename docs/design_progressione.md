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
- (Superato dalla revisione del 2026-11-28 qui sotto: ora chi sale su un mezzo non suo viene fatto scendere.)

## Tappa 2 - revisione: niente mezzi gratis, punti noleggio leggibili (2026-11-28, verse-dev)
Richiesta dell'utente dopo la prova: "togli i veicoli che si possono prendere liberamente senza pagare" e "gli oggetti dove interagire per i
noleggi non si capisce cosa sono e sembrano incastrati nel terreno". Nessuna sessione avviata, nessun attore cancellato. Attori 628 → **631**.

### Veicoli guidabili nel livello (censimento completo per classe)
Gli unici veicoli guidabili sono gli **8 spawner di `Gioco/Veicoli`**, tutti già collegati a `Noleggio_Manager`. Tutte le altre "auto" sono mesh
statiche non guidabili: `Arte/Parcheggio`, `Arte/Mirabello`, `Arte/MoloItalia/auto`, `Arte/VialeLatoCitta` (attori `Actor` con HISM),
`Garibaldi_Arredi_Moto` (HISM di `SM_Garibaldi_Moto`) e il traffico di Viale Italia `Arte_Viale_Traffico_00..20` (`FortStaticMeshActor` animati
da `Device_Cinematica_TrafficoViale`, profilo senza collisione: decorativi, non guidabili). Nessun altro device veicolo nel livello.

**Perché si prendevano gratis:** gli 8 spawner avevano "Abilitato durante la fase" = **SEMPRE**: il mezzo compariva da solo a inizio partita
(anche in pre-partita, quando il Verse non gira ancora) e restava prendibile finché `OnBegin` del noleggio non lo disabilitava; inoltre chiunque
poteva salire su un mezzo noleggiato da un altro (la tappa 2 credeva che non esistesse un'API per far scendere qualcuno: esiste,
`fort_vehicle.RemoveAgent`, modulo `/Fortnite.com/Vehicles`).

| Spawner | Prima | Ora |
|---|---|---|
| `Veicolo_Motoscafo_01..03`, `Veicolo_Surf_01..03`, `Veicolo_Cross_01..02` | fase SEMPRE | fase **NESSUNA** (il mezzo non esiste finché qualcuno non paga); resto invariato (rigenerazione NO, distruggi se disabilitato SÌ, collegamenti invariati) |

### Verse (`vehicle_rental.verse`, solo questo file)
- `using { /Fortnite.com/Vehicles }`; nuova funzione `IsAgentIn`; `rental_slot` ha il campo `Price` e il flag `SpawnedSinceStart` (da `SpawnedEvent`).
- **Regola d'accesso** (`CanStay` + `Enforce`): sul mezzo può stare il noleggiatore; un passeggero solo se il noleggiatore è a bordo e il passeggero
  non è alla guida; senza noleggio nessuno. Chi non ha diritto viene fatto scendere con `RemoveAgent` e vede "MEZZO A NOLEGGIO / Questo mezzo
  l'ha noleggiato un altro giocatore" oppure "MEZZO A NOLEGGIO / Noleggialo al cartello NOLEGGIO: N PILA". Controllo all'ingresso
  (`AgentEntersVehicleEvent`), quando scende il noleggiatore e ogni secondo durante il noleggio (copre il cambio di posto).
- **Mezzo comparso senza noleggio** (non dovrebbe più succedere): chi sale viene fatto scendere, il mezzo distrutto e lo spawner spento.
- **Avvio del noleggio:** `Enable()`; dopo 0,3 s, se non c'è il mezzo, `RespawnVehicle()` e altri 0,7 s. Se il mezzo non è ancora comparso
  (né `Vehicle` né `SpawnedEvent`) il posto si chiude e la **PILA viene restituita** (`AddAnchors`): "NOLEGGIO NON RIUSCITO / Il motoscafo non è
  disponibile: PILA restituita". Log `[Noleggio] Motoscafo_01: noleggio finito (mezzo non comparso, PILA restituita)`.
- `End` ora usa `Release` (azzera il posto, distrugge il mezzo, spegne lo spawner) chiamata **fuori** dalla condizione dell'`if`: una funzione
  con effetti non si può chiamare in un contesto di fallimento.
- Prezzi invariati: surf 20, moto 40, motoscafo 80 PILA. Build **0 errori, 0 avvisi**; copia in `verse/Progressione/vehicle_rental.verse`.

### Punti noleggio
Prima: il Pulsante V2 era una piastrina bianco-blu di ~25 cm a terra (base alla quota del suolo: banchina Z −0,5, fascia palme Z 15, verificato
con trace; non era sotto terra ma sembrava incastrato) e sopra c'era solo testo oro su fondo trasparente a 1,9-2,05 m.
Ora ogni punto è un **cartello di noleggio**: pannello informativo del progetto (`SM_Viale_PannelloParco`, 2,2 × 3,05 m, due pali, collisione
`FortStaticMesh` Query Only come il gazebo) + cartellone a fondo blu notte pieno sul vetro + pulsante **invisibile** ai piedi del cartello.

| Attore | Prima | Ora (UE) | Note |
|---|---|---|---|
| `Noleggio_Pannello_Motoscafo` (nuovo, dup. di `Arte_Viale_PannelloParco`) | — | (2900, −8070, −0,5) yaw 0 | 40 cm dal ciglio (Y −8030), fra le bitte di X 26 e 38 m |
| `Noleggio_Pannello_Surf` (nuovo) | — | (4700, −8070, −0,5) yaw 0 | spostato da X 44 a **47 m**: a X 43,7-44,3 m c'è una scaletta |
| `Noleggio_Pannello_Moto` (nuovo) | — | (8750, −9040, 15) yaw 180 | fascia palme, faccia verso il camminamento |
| `Noleggio_Cartello_Motoscafo` | (2900, −8080, 190), testo trasparente | (2900, −8074, 153) yaw 0 | widget 300 × 125 cm, Z 1,72-2,96 m, 5 cm davanti al vetro |
| `Noleggio_Cartello_Surf` | (4400, −8080, 190) | (4700, −8074, 153) yaw 0 | idem |
| `Noleggio_Cartello_Moto` | (8750, −9030, 205) | (8750, −9036, 168,5) yaw 180 | widget Z 1,87-3,12 m |
| `Noleggio_Pulsante_Motoscafo` | (2900, −8080, 0), visibile | (2900, −8095, −0,5), **invisibile** | raggio d'interazione 2 m invariato |
| `Noleggio_Pulsante_Surf` | (4400, −8080, 0), visibile | (4700, −8095, −0,5), **invisibile** | |
| `Noleggio_Pulsante_Moto` | (8750, −9030, 15), visibile | (8750, −9010, 15), **invisibile** | |

- Cartelloni: "NOLEGGIO MOTOSCAFI - 80 PILA", "NOLEGGIO SURF - 20 PILA", "NOLEGGIO MOTO - 40 PILA"; Burbank, dimensione 19, oro su blu notte
  (R 0,01 G 0,04 B 0,15, opaco), contorno leggero, bordo NO, due lati, distanza visuale 6, risoluzione ×2. Il device non accetta a capo.
- Testo d'interazione (da Verse e nell'opzione del pulsante): "Noleggia motoscafo - 80 PILA", "Noleggia tavola da surf - 20 PILA",
  "Noleggia moto da cross - 40 PILA".
- Corsia libera dal pannello verso la città: **8,4 m** (trace a 0,5 e 1,5 m), ≥ 8 m. Impronte libere (trace orizzontali a 5 quote).
- Punti di comparsa dei mezzi verificati: moto sul camminamento (Z 0, libero 5 × 2,4 m), motoscafi e surf sull'acqua senza pontili o barche sopra.
- Catture: `docs/qa/uefn_noleggio_v2_motoscafi_surf.png` (cartello surf leggibile su una riga);
  `docs/qa/uefn_noleggio_v2_moto_testo_precedente.png` (cartello moto con il testo lungo, poi accorciato perché andava a capo tagliando la "N").
  Le catture finali non sono state rifatte: memoria virtuale libera scesa a 0,8 GB (editor a 16,5 GB), rischio di crash.
- Salvato due volte, 0 pacchetti sporchi.

### Da provare (utente)
1. A inizio partita (anche in pre-partita) **nessun mezzo** in acqua né sul camminamento.
2. I tre cartelli si vedono e si leggono su **una riga** (soprattutto "NOLEGGIO MOTOSCAFI - 80 PILA": se va a capo e taglia lettere, abbassare
   "Dimensione testo" a 17-18).
3. Avvicinandosi ai piedi del cartello compare "Noleggia ... - N PILA"; il pulsante non si vede.
4. Noleggio pagato: il mezzo compare e si è alla guida. **Se invece appare "NOLEGGIO NON RIUSCITO" e la PILA torna**, la fase NESSUNA impedisce
   a `Enable()` di accendere lo spawner: rimettere "Abilitato durante la fase" = SEMPRE sugli 8 spawner (il Verse li spegne all'avvio e toglie
   comunque chi sale senza pagare; resterebbe solo la comparsa di un istante a inizio partita).
5. Con due giocatori: il secondo sale sul mezzo noleggiato dal primo → viene fatto scendere (avviso). Con il noleggiatore alla guida il secondo può
   salire come passeggero; se il noleggiatore scende, il passeggero viene fatto scendere.

### Limiti noti
- `RemoveAgent` non è stato provato in gioco; se non facesse scendere, resta l'avviso a schermo come prima.
- Il pannello ha una sola collisione convessa (lastra 2,2 m × 9 cm × 3,05 m): non si passa fra i pali.

## Tappa 4 - boss del faro (2026-11-27, verse-dev)
Un boss, "IL CAPO DELLE OMBRE", sulla testata del ramo 2 del Molo Italia con una scorta di 3 Ombre. Chi lo danneggia riceve PILA, reputazione e un'arma
epica e sblocca **per sé** Piazza Garibaldi. Il boss ricompare dopo 5 minuti. Nessuna sessione avviata, nessun attore cancellato.

### API verificate nel digest (`Fortnite.digest.verse`, `Verse.digest.verse`)
- `guard_spawner_device`: `Enable()`, `Disable()`, `Reset()` (riapre il limite totale), `Spawn()`, `SpawnedEvent(agent)`,
  `DamagedEvent(device_ai_interaction_result)` (`Source` = chi ha fatto danno, `false` se non è un agente), `EliminatedEvent`; campi `var`
  `InitialHealth`/`MaxHealth` (1-10000), `InitialShield`/`MaxShield` (1-10000 in Verse, 0-1000 nelle opzioni), `Accuracy`
  (`guard_spawner_accuracy.VeryHigh`), `VisibilityRange` (cm), `ShowHealthBar`, `Invincible`. "Changing properties will only affect newly
  spawned guards". **Nessuna opzione per l'arma**: l'arma dipende dal Tipo di guardia (Ombre).
- `item_granter_device.GrantItem(Agent)`; `teleporter_device`: `Enable/Disable`, `Teleport(Agent)` ("Teleport Agent to this device"),
  `Activate(Agent)`, `EnterEvent`; `volume_device.AgentEntersEvent(agent)`; `GetSimulationElapsedTime()`, `Floor[]`.

### Meccanica
- **Avvio:** i due generatori hanno "Abilitato all'avvio" DISATTIVATO. `boss_faro_device` imposta le statistiche del boss, abilita la scorta, poi
  `Reset` + `Enable` + `Spawn` del boss; se dopo 5 s il boss non c'è ritenta (`[Boss] ATTENZIONE ...`).
- **Vita del boss:** ogni `SpawnedEvent` apre una "vita" nuova (contatore `BossLife`) e svuota la lista dei danneggiatori.
- **Danni:** `DamagedEvent` con `Source` giocatore → il giocatore entra nella lista (una voce per giocatore; log solo al primo colpo).
- **Sconfitta:** una sola volta per vita (`BossAlive`). Il colpo finale entra comunque nella lista. Ogni giocatore della lista ancora in partita riceve
  `RecordBossDefeat` (+1 al campo persistente `BossDefeats`), `AddRewardWithTitle(500 PILA, 500 rep, "BOSS SCONFITTO!")`, l'arma (`GrantItem`) e
  `UnlockGaribaldi`. Dopo ~2,4 s "ARMA EPICA / Il fucile d'assalto del Capo delle Ombre è tuo"; la prima volta, dopo altri 2,4 s,
  "PIAZZA GARIBALDI SBLOCCATA / Attraversa le strisce dorate vicino allo spawn, sul lato città" (l'avviso centrale è uno solo: i messaggi vanno in coda).
  Chi non ha partecipato vede "IL CAPO DELLE OMBRE È STATO SCONFITTO / Tornerà al faro tra 5 minuti".
- **Ritirata e ricomparsa:** alla sconfitta si disabilitano boss e scorta ("Rimuovi le guardie alla disattivazione" SÌ: la scorta sparisce e il faro
  resta libero); dopo `BossRespawnSeconds` si riparte da "Avvio". Alla ricomparsa (non all'inizio della partita) tutti vedono
  "IL CAPO DELLE OMBRE È TORNATO AL FARO / Sconfiggilo sul Molo Italia: PILA, reputazione e un'arma epica".
- **Premio da guardia:** il generatore del boss **non** è collegato al `Progressione_Manager` (nessun +10/+25 in doppio); la scorta sì, col campo nuovo
  `GuardSpawnerBossEscort` (campo singolo: lo strumento MCP non scrive array di device). Ogni guardia della scorta dà il premio normale.
- **Varco di Garibaldi:** `Garibaldi_Teletrasporto_Andata_0/_1` restano piazzati con "Fasi abilitate" **NESSUNA** (prima TUTTE) e `Disable()` da Verse.
  Il volume `Garibaldi_Varco_Volume` sulle fenditure: se `IsGaribaldiUnlocked` → `Garibaldi_Teletrasporto_Arrivo.Teleport(Player)` (stesso arrivo di
  prima); altrimenti "STRADA CHIUSA / Sconfiggi il Capo delle Ombre al faro del Molo Italia", al massimo una volta ogni 5 s per giocatore.
  Il ritorno (`_Ritorno_0/1/2` → `_Destinazione`) è invariato e libero per tutti.
  Altri ingressi controllati: nessun altro dei 7 teletrasporti ha come destinazione il gruppo H; a piedi la barriera `Garibaldi_Varco_Fondo` chiude il
  fondo del varco; la piazza è a Z 300 m e non si raggiunge altrimenti.
- Log `[Boss]`: avvio, comparsa (vita n.), danno da giocatore #k, sconfitta e numero di premiati, premiato #k (sblocco NUOVO/già fatto),
  ricomparsa fra N s, teletrasporto CONCESSO/NEGATO; in più `[Progressione] ... boss sconfitti A -> B` e `Piazza Garibaldi sbloccata`.

### Costanti (in cima a `boss_faro.verse`)
`BossAnchorReward` 500 · `BossReputationReward` 500 · `BossRespawnSeconds` 300,0 · `BossMaxHealth` 4000,0 · `BossMaxShield` 1000,0 ·
`BossVisibilityRange` 4000,0 cm · `GateMessageCooldown` 5,0 s · testi (`BossReturnedTitle`, `GateClosedLine`, ...).
Salute: 4000 + 1000 di scudo (50 volte una guardia normale), non il massimo assoluto 10000 + 1000: con un'arma epica a un giocatore solo
servirebbero diverse centinaia di colpi. Per il massimo basta `BossMaxHealth` 10000,0 (Verse lo applica prima di ogni comparsa).

### Dati persistenti
Aggiunto **solo** il campo `BossDefeats:int = 0` in `progression_data` (nessun campo tolto, rinominato o cambiato di tipo). `BuildProgressionData` ha il
parametro `InBossDefeats` e tutte le chiamate passano `Old.BossDefeats`. `WriteAndVerify` controlla anche `BossDefeats` e `GaribaldiUnlocked`.
`UnlockGaribaldi` ora restituisce `logic` (true solo al primo sblocco); nuove `RecordBossDefeat(Player):int` e `GetBossDefeats(Player)`; `PlayerTag` pubblica.
Nessuna scrittura dentro `not` o condizioni scartate (i `not` nuovi leggono soltanto: `not BossAlive?`, `not Damagers[...]`, `not Player.IsActive[]`).

### File e attori
- Nuovo `Content/Progressione/boss_faro.verse` (device `boss_faro_device`); modificati `progression_data.verse`, `progression_manager.verse`.
- Attori nuovi (612 → **617**), cartella `Gioco/Boss` salvo il volume (`Garibaldi/Andata`):

| Attore | Classe | Posizione UE | Yaw | Note |
|---|---|---|---|---|
| `Boss_Faro_Generatore` | `Device_GuardSpawner_V2_C` | (67227, 31573, 0) | −134 (verso la radice del braccio) | sull'asse del ramo 2, 13 m prima del faro (67860, 32710) |
| `Boss_Faro_Scorta` | `Device_GuardSpawner_V2_C` | (66692, 31008, 0) | −134 | sull'asse, 8 m prima del boss |
| `Boss_Faro_Premio` | `Device_ItemGranter_V2_C` | (2800, −11300, 15) | 0 | giardini dietro le pedane (la posizione non conta: l'arma va nell'inventario) |
| `Boss_Faro_Manager` | `VerseDevice_C` (`boss_faro_device`) | (2800, −11000, 15) | 0 | accanto a `Progressione_Manager` |
| `Garibaldi_Varco_Volume` | `Device_Volume_C` | (1525, −12180, 100) | 0 | zona X 1371-1679 · Y −12308..−12052 · Z −92..292 (larghezza 0,6 · profondità 0,5 · altezza 1) |

- **Opzioni del boss:** Ombre, cosmetico **MIDA OMBRA** (per distinguerlo dalle altre Ombre), squadra ANIMALI SELVATICI E CREATURE, contatore 1,
  generazioni infinite NO, limite totale 1, a timer SÌ (1 s), usa la posizione del device SÌ, pattuglia **NO**, salute 4000/4000, scudo 1000/1000,
  precisione **MOLTO ELEVATA**, barra della salute SÌ, vista 40 m (solo se ignaro), non assoldabile, lascia l'inventario SÌ, rimuovi alla
  disattivazione SÌ, abilitato all'avvio NO.
- **Opzioni della scorta:** Ombre, stessa squadra, contatore 3, infinite SÌ, timer 30 s, raggio di comparsa **2 m**, pattuglia SÌ **2,5 m** (il minimo),
  salute 150, scudo 50, precisione ELEVATA, barra SÌ, vista 40 m, rimuovi alla disattivazione SÌ, abilitato all'avvio NO.
- **Arma:** `WID_Assault_Auto_Athena_VR_Ore_T03` (fucile d'assalto **epico**), quantità 1, in `PickupItemList.itemListData`. Concessore: giocatore
  attivatore, **TIENI TUTTO** (il predefinito LIBERA INVENTARIO avrebbe svuotato l'inventario del premiato), oggetto attuale, condizione sempre, non a
  ciclo, a terra se l'inventario è pieno (raccoglibile solo dal premiato), 60 munizioni di riserva, audio SÌ.
- **Collegamenti di `Boss_Faro_Manager`:** `Progression` → `Progressione_Manager`; `BossSpawner` → `Boss_Faro_Generatore`; `EscortSpawner` →
  `Boss_Faro_Scorta`; `RewardGranter` → `Boss_Faro_Premio`; `GateVolume` → `Garibaldi_Varco_Volume`; `ArrivalTeleporter` →
  `Garibaldi_Teletrasporto_Arrivo`; `OldGateTeleporter0/1` → `Garibaldi_Teletrasporto_Andata_0/_1`.
  `Progressione_Manager.GuardSpawnerBossEscort` → `Boss_Faro_Scorta` (gli altri campi invariati, riletti).
- Modificati: `Garibaldi_Teletrasporto_Andata_0/_1` "Fasi abilitate" TUTTE → **NESSUNA**.

### Verifica dell'acqua (lezione del §57.H di `docs/uefn_arte.md`)
Trace verticali (Visibility, da Z +30 m a −30 m). "Terraferma" = colpisce `Arte_B3_Suolo` (o arredi) sopra Z −0,6 m; scogliera, fondale e vuoto = fuori.
- Larghezza calpestabile del ramo 2 vicino al faro (trace ogni 10 cm sulla perpendicolare all'asse, 7 sezioni): **15,5 m** costanti, asse a ~46°.
- Boss (comparsa sul punto del device, nessuna pattuglia): cerchio di **7 m** a passo 0,5 m, **613/613** punti sulla terraferma (6 m: 441/441).
- Scorta (2 m di comparsa + 2,5 m di pattuglia + margine): cerchio di **7,5 m** a passo 0,5 m, **709/709** sulla terraferma.
- Nessun ostacolo entro 1,2 m di raggio fra 0,2 e 2,6 m d'altezza sui due punti; suolo a Z 0 (0,12 m sui cordoli).

### Come tornare alla situazione di prima (varco libero per tutti)
1. `Garibaldi_Teletrasporto_Andata_0/_1`: "Fasi abilitate" → TUTTE.
2. In `Boss_Faro_Manager` svuotare `OldGateTeleporter0/1` (altrimenti Verse li disabilita all'avvio).
3. `Garibaldi_Varco_Volume` può restare: con i teletrasporti accesi chi ha già sbloccato viene portato in piazza dal volume, gli altri dalla fenditura.

### Verifiche
- Build Verse `BuildAll`: **0 errori, 0 avvisi**. Errori incontrati: 3588 "Ambiguous identifier" su una variabile `Last` (in Verse `Last` è anche
  l'estensione `operator'.Last'` degli array: rinominata `LastShown`); avviso 2000 "Unreachable code" in `WriteAndVerify` con la condizione dell'`if`
  spezzata su due righe (la riga di continuazione non è stata presa come parte della condizione; causa esatta non confermata): riscritta con due `logic`.
- Salvataggio `save_dirty_packages(True, True)` riuscito alle 22:54:54 locali (registro: pacchetti `__ExternalActors__` salvati).
- **Crash di UEFN subito dopo** (22:55:02): "Out of video memory trying to allocate a rendering resource", memoria di sistema esaurita (15,1 / 16,2 GB
  fisici, 110 MB di memoria virtuale libera) mentre era aperto anche un client Fortnite da 2,4 GB. In quel momento stava partendo la mia chiamata di
  validazione manuale (`EditorValidatorSubsystem`) degli attori nuovi; la validazione automatica al salvataggio era appena finita. Non posso escludere
  che la chiamata abbia dato il colpo finale, ma la causa è la memoria esaurita.
- **Verifica dopo il crash** (UEFN riaperto dall'utente): **non si è perso nulla**. 617 attori, i 5 nuovi presenti con posizioni e cartelle
  giuste; collegamenti di `Boss_Faro_Manager` e `Progressione_Manager.GuardSpawnerBossEscort` riletti; opzioni di boss, scorta, concessore
  (TIENI TUTTO, arma nella lista), volume e teletrasporti d'andata (NESSUNA) rilette; i 3 file .verse su disco intatti; build di nuovo 0 errori;
  `ValidateAssets` sulla mappa 1/1 valida; mappa non sporca. La validazione al salvataggio delle 22:54:55 aveva dato `FortValidator_FortExposedActors`
  1 validato, 0 non validi. La validazione manuale attore per attore (`EditorValidatorSubsystem`) non è stata ripetuta, per non rifare la chiamata in
  corso al momento del crash.

### Da provare (utente)
1. Andare al faro del Molo Italia: un boss con l'aspetto di Mida Ombra e la barra della salute (5000 fra salute e scudo), 3 Ombre poco prima.
2. Le guardie non devono finire in acqua (prima di combattere restano ferme o nel raggio di 2,5 m).
3. Eliminare una guardia della scorta: "GUARDIA ELIMINATA! +10 PILA +25 rep" come le altre.
4. Sconfiggere il boss in due: entrambi vedono "BOSS SCONFITTO! +500 PILA +500 rep", poi "ARMA EPICA", poi (la prima volta) "PIAZZA GARIBALDI
   SBLOCCATA". Il fucile epico deve essere nell'inventario **senza** perdere le altre armi. La scorta sparisce.
5. Prima di sconfiggerlo, entrare nel varco delle strisce: niente teletrasporto, "STRADA CHIUSA" (non più di una volta ogni 5 s). Dopo: teletrasporto in piazza.
   Il ritorno dal Prione deve funzionare per tutti.
6. Dopo 5 minuti: "IL CAPO DELLE OMBRE È TORNATO AL FARO" a tutti, boss e scorta di nuovo al faro.
7. Uscire e rientrare: la piazza resta sbloccata (persistenza; prova certa sulla versione privata).
8. Registro: righe `[Boss]` (avviato, comparso, danno, sconfitto, premiato, CONCESSO/NEGATO).

### Limiti noti
- L'arma del boss non si sceglie: dipende dal tipo Ombre (nessuna opzione né API). La precisione è al massimo.
- In combattimento le guardie inseguono i giocatori e possono comunque uscire dal cerchio verificato: il molo è largo 15,5 m e il bordo resta un rischio.
- Chi fa danno solo con veicoli o oggetti senza agente come sorgente non viene contato (`Source` vuoto).
- Il premio va a chi è in partita al momento della sconfitta; chi ha fatto danno ed è uscito non riceve nulla.
- `itemListData` del concessore è stato scritto via proprietà (`templateObjectData` vuoto): se in gioco l'arma non arriva, riassegnarla dal pannello Dettagli.
- La zona del volume è stretta (2,6 × 3 m) e copre solo le fenditure: chi resta fermo dentro non riceve altri messaggi finché non esce e rientra.

## Tappa 5 - guardiano del faro e boss di Piazza Garibaldi (2026-11-27, verse-dev)
Dopo la sconfitta del Capo delle Ombre compare accanto al faro **Baciccia il guardiano**, che indica il prossimo boss: **IL SIGNORE DELLE OMBRE**,
in Piazza Garibaldi con una scorta di 5 Ombre. Nessuna sessione avviata, nessun attore cancellato, `boss_faro.verse` non modificato.

### API verificate nel digest (`Fortnite.digest.verse`)
- `character_device`: `InteractedWithEvent(agent)`, `Enable()`, `Disable()`, `Show()`, `Hide()`, `PlayEmote()`.
- `popup_dialog_device`: `Show(Agent)`, `Hide(Agent)`, `SetDescriptionText(message)` (max 350 caratteri), `SetTitleText` (max 32).
- `billboard_device`: `ShowText()`, `HideText()`, `SetText(message)`.
- `guard_spawner_device` e `item_granter_device` come nella tappa 4. Un evento (`EliminatedEvent`, `SpawnedEvent`) accetta più ascoltatori:
  il guardiano ascolta il generatore del boss del faro senza toccare `boss_faro_device`.

### Meccanica - guardiano del faro (`faro_keeper.verse`, device `faro_keeper_device`)
- **Avvio:** personaggio `Disable` + `Hide`, nome `HideText`. Log `[Guardiano] avviato`.
- **Comparsa:** `Boss_Faro_Generatore.EliminatedEvent` → `Show` + `Enable` + `ShowText`. **Scomparsa:** `SpawnedEvent` (il boss ritorna, dopo 5 minuti)
  → di nuovo nascosto. Scelta: il personaggio è visibile a tutti allo stesso modo (nessuna API per giocatore), quindi esce solo mentre il molo è
  sicuro e non resta mai accanto a un boss attivo; a ogni sconfitta ricompare.
- **Dialogo** (tasto Interagisci, "Parla con Baciccia", 0 s): Verse sceglie il popup per giocatore (nessun cambio di testo globale, niente conflitti
  fra due giocatori che parlano insieme). Titolo "Baciccia, guardiano del faro", pulsante OK, chiusura dopo 20 s.
  - Piazza sbloccata (`DialogUnlocked`, 306 caratteri): "Bravo, socio! Hai sconfitto il Capo delle Ombre e il mio faro torna a splendere. Ma il loro capo vero,
    il Signore delle Ombre, si è preso Piazza Garibaldi: è molto più forte e ha una scorta numerosa. Ci arrivi dalle strisce dorate a inizio
    passeggiata, vicino allo spawn, sul lato città. Portati gli amici!"
  - Piazza non sbloccata (`DialogLocked`, 251 caratteri): "Il Capo delle Ombre è stato sconfitto, ma non da te, socio. Il prossimo boss è in Piazza Garibaldi:
    le strisce dorate a inizio passeggiata, vicino allo spawn, si aprono solo per chi ha sconfitto il Capo delle Ombre. Quando torna al faro, fatti valere!"
- Il personaggio non ha salute né IA (non ostile, non eliminabile), collisione attiva. Log `[Guardiano]` a comparsa, scomparsa e dialogo.

### Meccanica - boss di Piazza Garibaldi (`boss_encounter.verse`, device riusabile `boss_encounter_device`)
Stesso schema del faro (comparsa, vita, lista danneggiatori, premio una volta per vita a chi è ancora in partita, ritirata della scorta, ricomparsa),
ma tutto si configura dalle proprietà del device (statistiche, premio, tempi, testi): per un boss futuro basta piazzarne un altro.
- **Avvio:** Verse imposta le statistiche di **boss e scorta** (salute, scudo, precisione MOLTO ELEVATA, vista, barra della salute) e poi abilita i
  generatori (entrambi "Abilitato all'avvio" DISATTIVATO); controllo dopo 5 s con nuovo tentativo come al faro.
- **Sconfitta:** a ogni danneggiatore `AddRewardWithTitle(1000 PILA, 1000 rep, "BOSS SCONFITTO!")` + arma; dopo 2,4 s "ARMA LEGGENDARIA / Il fucile
  d'assalto del Signore delle Ombre è tuo". Nessuno sblocco di zona e nessun contatore persistente (non servono ancora).
- **Avvisi solo a chi può arrivarci** (`AnnounceOnlyIfGaribaldiUnlocked` SÌ): "IL SIGNORE DELLE OMBRE È STATO SCONFITTO / Tornerà in Piazza
  Garibaldi tra 5 minuti" a chi non ha partecipato; alla ricomparsa "IL SIGNORE DELLE OMBRE È TORNATO / Sconfiggilo in Piazza Garibaldi: 1000 PILA,
  1000 rep e un'arma leggendaria".
- **Premio da guardia:** la scorta dà il premio normale (+10 PILA, +25 rep) tramite il campo nuovo `Progressione_Manager.GuardSpawnerGaribaldiEscort`;
  il generatore del boss non è collegato (niente premio doppio).
- Log `[BossGaribaldi]`: avviato (con statistiche e premio), comparso (vita n.), danno da giocatore #k, sconfitto e premiati, premiato #k, ricomparsa.

### Proprietà di `Boss_Garibaldi_Manager` (i predefiniti nel codice sono già i valori voluti)
`BossHealth` 10000 · `BossShield` 1000 · `EscortMaxHealth` 300 · `EscortMaxShield` 150 · `VisibilityRange` 4000 cm · `AnchorReward` 1000 ·
`ReputationReward` 1000 · `RespawnSeconds` 300 · `AnnounceOnlyIfGaribaldiUnlocked` SÌ · `LogTag` "BossGaribaldi" · `PlaceName` · testi
(`ReturnedTitle/Line`, `DefeatedTitle`, `RewardTitle/Line`). Il boss del faro ha ancora le sue costanti in cima a `boss_faro.verse`.
Nota di compilazione: `BossMaxHealth`, `BossReturnedTitle`, ecc. sono già costanti di modulo in `boss_faro.verse` (stessa cartella = stesso modulo
`Progressione`); Verse non ammette un campo di classe con lo stesso nome di una definizione di modulo visibile (errori 3588/3532 "ambiguous"),
quindi i campi del device nuovo si chiamano `BossHealth`, `ReturnedTitle`, ecc.

### File e attori
- Nuovi `Content/Progressione/boss_encounter.verse`, `faro_keeper.verse`; modificato `progression_manager.verse` (solo il campo
  `GuardSpawnerGaribaldiEscort`, aggiunto alla lista dei generatori ascoltati). `progression_data.verse` invariato (nessun campo persistente nuovo).
- Attori nuovi (617 → **626**):

| Attore | Classe | Posizione UE | Yaw | Cartella / note |
|---|---|---|---|---|
| `NPC_Faro_Baciccia` | `Device_Character_V2_C` | (68300, 32400, 0) | −134 (verso la radice del braccio, da dove si arriva) | `NPC/Informatori`; costume LUPO DI MARE (`CID_373_..._Pirate01`), inattività Standing_A, emote Saluta, interazione SOLO EVENTO |
| `NPC_Faro_Baciccia_Nome` | `Device_Billboard_V2_C` | (68300, 32400, 235) | −134 | "Baciccia il guardiano" (stile del cartellone di Gino) |
| `NPC_Faro_Baciccia_Dialogo` | `Device_PopUpDialog_V2_C` | (68200, 32200, 0) | | popup per chi ha sbloccato la piazza |
| `NPC_Faro_Baciccia_DialogoChiuso` | `Device_PopUpDialog_V2_C` | (68000, 32300, 0) | | popup per chi non l'ha sbloccata |
| `NPC_Faro_Baciccia_Manager` | `VerseDevice_C` (`faro_keeper_device`) | (3100, −11000, 15) | 0 | `NPC/Informatori`, giardini accanto agli altri manager |
| `Boss_Garibaldi_Generatore` | `Device_GuardSpawner_V2_C` | (28100, −151800, 30000) | 99 (verso l'arrivo del teletrasporto) | `Gioco/Boss`; piazza, fra la fontana e i portici del palazzo G |
| `Boss_Garibaldi_Scorta` | `Device_GuardSpawner_V2_C` | (27500, −151600, 30000) | 99 | `Gioco/Boss`; 6,3 m dal boss verso la fontana |
| `Boss_Garibaldi_Premio` | `Device_ItemGranter_V2_C` | (3400, −11300, 15) | 0 | `Gioco/Boss`; l'arma va nell'inventario, la posizione non conta |
| `Boss_Garibaldi_Manager` | `VerseDevice_C` (`boss_encounter_device`) | (3100, −11300, 15) | 0 | `Gioco/Boss` |

- Creati duplicando `NPC_Info_Gino(_Nome/_Dialogo)` e `Boss_Faro_Generatore/_Scorta/_Premio` (stesse opzioni di partenza). **Attenzione:** duplicando
  il popup di Gino si era copiato anche il collegamento "Gino `OnInteractedWith` → `Show`" verso i due popup nuovi (parlando con Gino sarebbe uscito
  il testo di Baciccia): **rimossi** entrambi; il collegamento originale di Gino verso il suo popup è intatto (riletto).
- **Opzioni del boss:** come al faro (Ombre, Animali selvatici e creature, 1 guardia, limite totale 1, infinite NO, usa posizione del device SÌ,
  pattuglia NO, rimuovi alla disattivazione SÌ, abilitato all'avvio NO) con cosmetico **OMBRA AMMANTATA** (`cid_317_..._winterghoul`, diverso da
  Mida Ombra del faro), salute 10000/10000, scudo 1000/1000 (il massimo delle opzioni), precisione MOLTO ELEVATA.
- **Opzioni della scorta:** contatore **5** (faro 3), infinite SÌ, timer 30 s, raggio di comparsa **3 m**, pattuglia 2,5 m, salute **300**, scudo **150**
  (faro 150 + 50), precisione **MOLTO ELEVATA** (faro ELEVATA), rimuovi alla disattivazione SÌ, abilitato all'avvio NO.
- **Arma:** `WID_Assault_Auto_Athena_SR_Ore_T03`, quantità 1, in `PickupItemList.itemListData` (riletto con `export_text`). Il WID esiste nel progetto
  (classe `FortWeaponRangedItemDefinition`, nome "Fucile d'assalto"); nei WID di Fortnite il suffisso **SR** è la rarità leggendaria (VR = epica, quella
  del faro). La rarità non è leggibile come proprietà dall'editor: va confermata in gioco (colore oro). Concessore copiato dal faro (TIENI TUTTO, ecc.).
- **Collegamenti** (riletti): `Boss_Garibaldi_Manager`: `Progression` → `Progressione_Manager`, `BossSpawner` → `Boss_Garibaldi_Generatore`,
  `EscortSpawner` → `Boss_Garibaldi_Scorta`, `RewardGranter` → `Boss_Garibaldi_Premio`. `NPC_Faro_Baciccia_Manager`: `Progression` →
  `Progressione_Manager`, `BossSpawner` → `Boss_Faro_Generatore`, `Keeper` → `NPC_Faro_Baciccia`, `NameBoard` → `_Nome`, `DialogUnlocked` → `_Dialogo`,
  `DialogLocked` → `_DialogoChiuso`. `Progressione_Manager.GuardSpawnerGaribaldiEscort` → `Boss_Garibaldi_Scorta` (gli altri 4 campi invariati).
  `Boss_Faro_Manager`: 8 collegamenti riletti, invariati.

### Verifiche di posizione
- **Faro (lezione del §57.H di `docs/uefn_arte.md`):** trace verticali (Visibility, da +30 a −30 m) su un riquadro di 75 × 70 m intorno al faro.
  La punta del ramo 2 oltre il boss è piccola (ringhiera sul bordo). Punto di Baciccia: suolo `Arte_B3_Suolo` a Z 0; cerchi di 1, 1,5 e 2 m tutti
  sul suolo (16/16 punti ciascuno; a 3 m 3 punti su 16 cadono oltre la ringhiera), nessun ostacolo in una sfera di 1,1 m. Distanze: faro 5,4 m,
  generatore del boss 13,5 m (fuori dal cerchio di 7 m verificato nella tappa 4), scorta 21,3 m. Popup a (68200, 32200) e (68000, 32300): suolo verificato.
- **Piazza Garibaldi:** mappa a passo 0,5 m (25 521 punti, X 215-305 m, Y −1540..−1470 m): punto libero = trace verticale su `Garibaldi_Suolo` a
  Z 30000 ± 5 uu e nessun attore in una sfera di 0,5 m a 1,1 m d'altezza; poi riempimento a partire dalla piazza (il suolo continua sotto le facciate,
  che sono gusci: senza il riempimento risultavano "liberi" gli interni dei palazzi). Scelto il punto più lontano dagli ostacoli nella parte sud:
  - boss: cerchio di **8 m** tutto libero (797/797; 7 m 613/613), nessuna pattuglia;
  - scorta (3 m di comparsa + 2,5 m di pattuglia + 1 m): cerchio di **7 m** tutto libero (613/613; 6,5 m 529/529);
  - distanze dal boss: arrivo del teletrasporto 49,6 m (oltre i 40 m di vista: chi arriva non viene visto subito), ritorno nel Prione 84 m, fontana
    19 m (bordo della piattaforma ~12 m), `Cassa_Garibaldi_01` 9,2 m, munizioni 16-40 m, passanti 10-40 m (neutrali: le Ombre non li attaccano).

### Verifiche
- Build Verse `BuildAll`: **0 errori, 0 avvisi** (dopo la correzione dei nomi ambigui descritta sopra). Ricompilato anche dopo i collegamenti.
- Salvataggio `save_dirty_packages(True, True)` riuscito, poi **0 pacchetti sporchi** (mappa e contenuti). Attori 626.
- **Non** fatte la validazione manuale `EditorValidatorSubsystem` né `ValidateAssets` (era la chiamata in corso al crash per memoria della tappa 4),
  né catture SceneCapture (personaggi, generatori e cartelloni non vi compaiono). Copie dei .verse in `verse/Progressione/` identiche (cmp).

### Da provare (utente)
1. All'inizio: al faro **nessun** Baciccia (né il nome sopra la testa). Parlando con Gino deve uscire solo il popup di Gino.
2. Sconfiggere il Capo delle Ombre: Baciccia compare accanto al faro, sulla punta del molo, girato verso chi arriva, con "Baciccia il guardiano".
3. Parlargli con chi ha partecipato: popup "Bravo, socio! ..."; con un giocatore che non ha mai sconfitto il Capo: popup "... ma non da te, socio ...".
4. Dopo 5 minuti il Capo ritorna e Baciccia sparisce; sconfiggendolo di nuovo ricompare.
5. Andare in Piazza Garibaldi (strisce dorate): davanti ai portici a sud della fontana il Signore delle Ombre (aspetto Ombra ammantata, barra della
   salute 11000) con 5 Ombre più resistenti (450) e precisissime. Chi arriva dal teletrasporto non deve essere attaccato appena atterra.
6. Eliminare una guardia della scorta: "GUARDIA ELIMINATA! +10 PILA +25 rep".
7. Sconfiggere il boss in due: entrambi "BOSS SCONFITTO! +1000 PILA +1000 rep", poi "ARMA LEGGENDARIA"; il fucile d'assalto **oro** nell'inventario
   senza perdere le altre armi; la scorta sparisce. Un giocatore che ha sbloccato la piazza ma non ha partecipato vede "IL SIGNORE DELLE OMBRE È STATO
   SCONFITTO"; uno che non l'ha sbloccata non vede nulla.
8. Dopo 5 minuti: "IL SIGNORE DELLE OMBRE È TORNATO" (solo a chi ha sbloccato la piazza), boss e scorta di nuovo in piazza.
9. Le guardie restano sulla pavimentazione e non bloccano il ritorno dal Prione. Registro: righe `[Guardiano]` e `[BossGaribaldi]`.

### Limiti noti
- Baciccia è visibile a tutti allo stesso modo: chi arriva al faro mentre il boss è vivo non lo trova (voluto). Se si preferisce che resti sempre
  dopo la prima sconfitta, basta togliere l'iscrizione a `SpawnedEvent` in `faro_keeper.verse`.
- `Hide()` del personaggio: il digest non dice se toglie anche la collisione. Se in gioco c'è un ostacolo invisibile accanto al faro con Baciccia
  nascosto, mettere "Abilita collisione personaggi" NO su `NPC_Faro_Baciccia`.
- Il cartellone del nome ha gli stessi limiti di quello di Gino (resa da controllare in gioco). La rarità leggendaria dell'arma va confermata in gioco.
- In combattimento le guardie inseguono i giocatori e possono uscire dai cerchi verificati (in piazza non c'è acqua: al massimo finiscono sotto i portici
  o all'imbocco delle vie). L'arma del boss dipende dal tipo Ombre (nessuna opzione).
- Con 10000 + 1000 di salute il boss è pensato per un gruppo; da solo servono molti colpi (si abbassa da `BossHealth` nel pannello del device).
- Il premio va solo a chi è in partita alla sconfitta e ha fatto danno con un'arma (non con veicoli), come al faro.

## Device Verse invisibili in gioco e distributori (2026-11-28, uefn-builder)
- I 5 device Verse (`Progressione_Manager`, `Noleggio_Manager`, `Boss_Faro_Manager`, `NPC_Faro_Baciccia_Manager`, `Boss_Garibaldi_Manager`) avevano
  "Visibile in gioco" ABILITATO: in gioco si vedeva il loro modello (le "scrivanie" vicino al parcheggio). Ora DISABILITATO; la logica non cambia.
  **Per i device Verse futuri:** impostare subito `VisibleInGame` = DISABILITATO.
- Distributori automatici al ristorante d'angolo (`docs/uefn_arte.md` §58.B): prezzi nativi in materiali. **Proposta per la PILA** (da fare con
  verse-dev se l'utente sceglie): `vending_machine_device` in Verse ha solo `SpawnItem()`, `CycleToNextItem()`, `Enable/Disable` e `ItemSpawnedEvent`;
  un pulsante "Compra - N PILA" accanto al distributore → `SpendAnchorsWithTitle` → `SpawnItem()` eroga l'oggetto mostrato. Il prezzo in PILA
  dovrebbe dipendere dall'oggetto mostrato (il device non lo comunica a Verse): più semplice un distributore per oggetto, o un solo oggetto per distributore.
