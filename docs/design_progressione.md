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
  - noleggiatore fuori dal mezzo per **4 minuti** (240 s dal 2026-11-29, prima 45 s) di fila (`RentAbandonSeconds`; risalendo il conteggio riparte);
  - noleggiatore uscito dalla partita.
  Alla fine: `DestroyVehicle()` + `Disable()`. Il posto si libera **prima** di distruggere il mezzo, così il `DestroyedEvent` che ne segue non chiude
  due volte. Nessun rimborso (il noleggio è "a ogni uso", come deciso).
- Il pagamento è fuori da qualsiasi `not` o condizione scartata (lezione della correzione 2).
- Log: `[Noleggio] avviato: 8 mezzi, tutti al noleggio`, `[Noleggio] Motoscafo_01: noleggio iniziato`, `... noleggio finito (mezzo lasciato)`.

### Costanti (in cima a `vehicle_rental.verse`)
`RentPriceSurf` 20 · `RentPriceCross` 40 · `RentPriceBoat` 80 · `RentAbandonSeconds` 240,0.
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
5. Scendere e allontanarsi per 4 minuti: il motoscafo sparisce, "NOLEGGIO TERMINATO". Poi si può noleggiare di nuovo (pagando).
6. Stesso giro per surf (20) e moto (40); con due giocatori, noleggiare tutti e 3 i motoscafi e controllare "NOLEGGIO PIENO" per il quarto.
7. Distruggere un mezzo noleggiato: torna disponibile, niente ricomparsa automatica.
8. Controllare dove compaiono i cartelloni e se si leggono (in caso, regolare quota e "Distanza visuale").

### Limiti noti
- Un altro giocatore può salire sul mezzo noleggiato (nessuna API per impedirlo): riceve solo l'avviso.
- `AssignDriver` su surf e moto non è documentato in dettaglio: se il giocatore non finisce alla guida, il mezzo compare comunque al suo posto e
  il noleggio dura finché ci si sale (i 4 minuti partono subito: se non ci si sale in tempo il mezzo torna al noleggio).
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

## Er Noleggio de Gino: menu del noleggio (2026-11-28 sera, verse-dev)
Il noleggio si fa ora **solo parlando con Gino** nel casotto "Er Noleggio de Gino" (`NPC_Info_Gino`, (2485, −9300, 15) yaw 90; punto
d'interazione davanti al banco (2485, −9080, 15)). Nessuna sessione avviata, nessun attore o asset cancellato, nessuna pubblicazione, nessun commit.
Attori **864 → 865** (+1: `Noleggio_Gino_Manager`).

### Verse
- **Nuovo `gino_rental.verse`**, device `gino_rental_device` = **`Noleggio_Gino_Manager`** (`Gioco/Noleggio`, (2800, −11300, 15), Visibile in gioco
  DISABILITATO). Collegamenti: `Progression` → `Progressione_Manager`, `Rental` → `Noleggio_Manager`, `Renter` → `NPC_Info_Gino`. Editabili:
  `MenuTitle` "ER NOLEGGIO DE GINO", `Greeting` "Vuoi fare un giro? Si paga in PILA, a ogni noleggio.", `CloseDistance` 600 cm, `AutoCloseSeconds` 60.
- Menu per giocatore, stile e struttura del menu di Gianni (prende i comandi, compare il cursore): titolo oro, saluto, "La tua PILA: N", 3 righe 700 × 70 px
  (nome del mezzo + stato in verde, prezzo, pulsante), riga "Il mezzo resta tuo finche lo usi: torna da Gino se lo lasci per 4 minuti" (da `RentAbandonSeconds`), CHIUDI.
  Pulsante: **NOLEGGIA**; "Ti mancano N" se la PILA non basta; **TUTTI IN USO** se i mezzi di quel tipo sono tutti fuori; **RIPRENDI** se il giocatore
  ha già quel mezzo (torna alla guida gratis, come prima col pulsante). Si chiude da solo quando il noleggio parte (si guida senza cursore), con CHIUDI,
  oltre 6 m da Gino o dopo 60 s senza clic. Se non parte (PILA insufficiente, tutto in uso) resta aperto e si aggiorna, con l'avviso del noleggio.
- **Nessuna logica duplicata.** Prezzi, pagamento (`SpendAnchorsWithTitle`, avviso "-N PILA"), spawn, "niente mezzi gratis", rimborso se il mezzo non
  compare e fine noleggio restano in `vehicle_rental.verse`. Modifiche lì: `HandleRent` → **`RentFor<public>(Player, Kind):logic`** (stesso corpo, ora dice
  se il giocatore ha o sta per avere il mezzo), `GetPrice<public>`, nuove `HasRental<public>[Player, Kind]` e `HasFreeSlot<public>[Kind]` per il menu,
  nuovo `@editable UseOldButtons:logic = false` (se falso i 3 pulsanti vecchi vengono spenti con `Disable()` all'avvio e non si iscrive ai loro eventi),
  testo per chi sale su un mezzo non suo: "Noleggialo da Gino, al Noleggio de Gino: N PILA".
- **Prezzi invariati: motoscafo 80, surf 20, moto da cross 40 PILA** (costanti `RentPriceBoat/Surf/Cross`): coincidono con la lavagna del casotto.
- Compilazione: errore 3502 al primo tentativo (una costante di modulo, l'elenco dei tipi, inizializzata con costanti di un altro file: Verse non lo
  supporta ancora); risolto con una funzione `GinoRowKinds()`. Build finale **0 errori**, 8 avvisi di deprecazione già noti (`passante_behavior.verse`).

### Punti noleggio vecchi (nascosti, NON cancellati)
I 9 attori `Noleggio_Pannello_Motoscafo/Surf/Moto`, `Noleggio_Cartello_*`, `Noleggio_Pulsante_*`: spostati **5000 uu più in basso** con la regola §60.A
(stessa X/Y; per ripristinare Z + 5000), nascosti in gioco, collisione dell'attore spenta; pannelli anche con mesh `hidden_in_game` e collisione del
componente spenta; pulsanti **Abilitato all'avvio DISATTIVATO** (e `Disable()` da Verse); cartelloni **fase NESSUNA**. Componenti: 0 disallineati,
nessuno sopra Z −4750. Gli spawner (`Gioco/Veicoli`) e `Noleggio_Manager` non sono stati spostati; i pulsanti restano collegati al manager.

### Gino
- Tolto il collegamento `NPC_Info_Gino.OnInteractedWith → NPC_Info_Gino_Dialogo.Show`: con il menu il popup si sarebbe aperto insieme. Il popup resta
  nel livello (per ripristinarlo basta ricollegarlo). Il saluto del menu ne riprende il senso.
- Personaggio invariato: INVIA SOLO EVENTO, "Parla con Gino", tempo 0 s.

### Verifiche
Pacchetti sporchi prima del salvataggio: tutti True (11). Dopo `save_dirty_packages`: **0 mappa, 0 contenuti**. Rilettura OFPA dal disco: posizione
nuova trovata in 11/11 (9 vecchi, manager, popup), `bHidden` + `bActorEnableCollision` nei 9 vecchi, `bHiddenInGame` su pannelli e pulsanti; nel file del
manager i riferimenti a Progressione, Noleggio e Gino; nel file del popup nessun riferimento al personaggio di Gino. `EditorValidatorSubsystem` (MANUAL):
13/13 VALID. Sorgenti copiati in `verse/Progressione/`.

### Da provare (utente)
Prima: terminare la sessione aperta (o "Aggiorna sessione") e avviarne una nuova.
1. Nei tre posti vecchi (bordo banchina X 29 e 47 m, fascia palme X 87,5 m) niente pannelli, cartelli o prompt "Noleggia ...".
2. Davanti al banco di Gino: "Parla con Gino" apre solo il menu (nessun popup). Testi leggibili, cursore funzionante, tre righe con prezzi 80/20/40.
3. Con abbastanza PILA: NOLEGGIA → avviso "-N PILA", il menu si chiude, il mezzo compare e si è alla guida. Senza PILA: "Ti mancano N", nessun addebito.
4. Ritornando da Gino con il mezzo ancora attivo la riga dice RIPRENDI e rimette alla guida senza pagare; con tutti i mezzi di un tipo fuori, TUTTI IN USO.
5. Due giocatori insieme: menu e saldo separati. Nel registro: `[Noleggio] avviato: 8 mezzi, ... (pulsanti vecchi spenti, menu di Gino)` e
   `[Gino] avviato: menu del noleggio con 3 mezzi`.

### Limiti noti
- Menu compilato ma mai visto (niente sessioni): impaginazione da confermare in gioco (larghezze fisse come Gianni).
- I motoscafi e i surf compaiono ancora nelle loro zone in acqua (X 20-60 m): il giocatore viene messo alla guida dove compare il mezzo, non al banco.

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
  → Realizzato in variante (senza distributore): vedi "Negozio a PILA (2026-11-28)".

## Negozio a PILA (2026-11-28, verse-dev)
Il distributore automatico nativo accetta solo legno/pietra/metallo/oro (§58.B di `docs/uefn_arte.md`) e nell'isola i materiali quasi non esistono.
Il negozio fa pagare in PILA. Nessuna sessione avviata, nessun attore cancellato, nessuna pubblicazione. Attori 631 → **650**.

### API verificate nel digest (`Fortnite.digest.verse`)
- `button_device`: `InteractedWithEvent(agent)`, `SetInteractionText(message)` (max 64 caratteri), `SetInteractionTime`.
- `item_granter_device`: `GrantItem(Agent)`, `GrantItemWithCountEvent(tuple(agent, int))` (usato solo per il registro), `DefaultItemCount`.
- `progression_manager` (nostro): `SpendAnchorsWithTitle(Player, Amount, Title):logic`, `GetAnchors`, `ShowMessage(Player, Title, Line)`.
- Opzione del Pulsante "Raggio d'interazione" (0-2,5 m): sfera centrata sul pulsante; il giocatore interagisce guardando un punto qualsiasi
  dentro la sfera (componente `RangeSphere` con raggio = valore × 100 cm, verificato sul pulsante del noleggio).

### Meccanica (`Content/Progressione/pila_shop.verse`, device `pila_shop_device`)
- Fino a 6 articoli, campi singoli `Button1..6`, `Granter1..6`, `Price1..6`, `Name1..6` (minuscolo, per il testo d'interazione), `Title1..6`
  (maiuscolo, per l'avviso) e `ShopTitle` ("NEGOZIO"). Un articolo con prezzo <= 0 o nome vuoto viene ignorato: il device è riusabile per altri
  negozi. I predefiniti nel codice sono già i prezzi approvati.
- Avvio: testo d'interazione "Compra <nome> - N PILA" su ogni pulsante; log `[Negozio] avviato: 6 articoli`.
- Pressione: `SpendAnchorsWithTitle(Player, Prezzo, "NEGOZIO - <TITOLO>")` (avviso centrale "-N PILA" come il noleggio). Se riesce
  → `GrantItem(Agent)`; se no → "PILA INSUFFICIENTE / Ti servono N PILA (ne hai M)" (stesso testo del noleggio). Il pagamento è fuori da ogni
  condizione (lezione della correzione 2). Log `[Negozio] <nome>: venduto per N PILA` e `[Negozio] <nome>: consegnati K` (quantità reale).

| Articolo (campo n.) | Prezzo | Oggetto | Quantità |
|---|---|---|---|
| pistola (1) | 50 | `WID_Pistol_SemiAuto_Athena_UC_Ore_T03` (non comune) | 1 |
| fucile a pompa (2) | 100 | `WID_Shotgun_Standard_Athena_UC_Ore_T03` | 1 |
| fucile d'assalto (3) | 150 | `WID_Assault_Auto_Athena_UC_Ore_T03` | 1 |
| munizioni leggere (4) | 15 | `AthenaAmmoDataBulletsLight` | 60 |
| cartucce (5) | 15 | `AthenaAmmoDataShells` | 15 |
| munizioni medie (6) | 20 | `AthenaAmmoDataBulletsMedium` | 60 |

### File e attori (Outliner `Gioco/Negozio`)
- Muro nord del ristorante d'angolo (`Arte_Molo_Edificio_A1A2`), misurato con trace: facciata dritta X −790..−420 (Y −10670 → −10690, yaw −3,1°),
  poi una seconda facciata X −415..−295 (yaw +6,8°) che piega verso le porte a vetri curve (X −270..−180). **In mezzo c'è una porta di servizio**
  (X −505..−605, alta 2,45 m, vista in cattura ortogonale): i cartelli stanno ai suoi lati. Armi a sinistra (guardando il muro), munizioni a destra.
- Cartelli = `Device_Billboard_V2_C` duplicati da `Noleggio_Cartello_Surf`: scala 0,43 (pannello 129 × 54 cm), testo 16, oro, contorno SPESSORE,
  **sfondo trasparente** (A = 0: sul muro scuro resta solo la scritta, niente rettangoli blu vuoti), 2 lati, distanza 6, bordo NO (nessuna collisione).
  Testo centrato sul pulsante (centro scritta stimato 53 cm sopra il perno).
- Pulsanti = duplicati di `Noleggio_Pulsante_Surf`: invisibili in gioco, tempo 0,5 s, raggio d'interazione **0,24 m** (righe a 50 cm: le sfere non si
  toccano), testo d'interazione impostato anche nell'opzione. Concessori = duplicati di `Boss_Faro_Premio` (attivatore, TIENI TUTTO, oggetto attuale,
  sempre, a terra solo se inventario pieno e raccoglibile dal destinatario); armi con munizioni di riserva PREDEFINITE (come i distributori), munizioni
  con "Conteggio oggetto predefinito" 60/15/60 **e** quantità 60/15/60 nella lista. Sotto il suolo (Z −1000): la posizione non conta e il loro
  `LightRays` a Z −150 spuntava come alone blu sul muro.

| Attore | Posizione UE (X, Y, Z) | Yaw |
|---|---|---|
| `Negozio_Cartello_Pistola` / `_Pompa` / `_Assalto` | (−700, −10676, 157 / 107 / 57) | −3,12 |
| `Negozio_Pulsante_Pistola` / `_Pompa` / `_Assalto` | (−701, −10691, 210 / 160 / 110) | −3,12 |
| `Negozio_Cartello_MunizioniLeggere` / `_Cartucce` / `_MunizioniMedie` | (−355, −10684, 157 / 107 / 57) | 6,84 |
| `Negozio_Pulsante_MunizioniLeggere` / `_Cartucce` / `_MunizioniMedie` | (−353, −10700, 210 / 160 / 110) | 6,84 |
| `Negozio_Concessore_*` (6) | (−703, −10735, −1000) e (−348, −10743, −1000) | |
| `Negozio_Manager` (`VerseDevice_C`, `pila_shop_device`) | (3400, −11000, 15), accanto agli altri manager | 0 |

- `Negozio_Manager`: **"Visibile in gioco" DISABILITATO**; `Progression` → `Progressione_Manager`; `Button1..6`/`Granter1..6` → articoli nell'ordine
  della tabella (13 collegamenti riletti con `GetDeviceProperties`). Nota: appena piazzato, `Progression` puntava al device stesso.
- **Distributori nativi** (`Distributore_Armi`, `Distributore_Munizioni`): NON cancellati. "Abilitato all'avvio" **NO** e spostati da Z 1 a **Z −1000**
  (stessa X/Y: (−500, −10780) e (−300, −10780), yaw 180). Il device non ha un'opzione di visibilità; spostarli libera il muro e li toglie dalla vista.
  **Per tornare indietro:** riportarli a Z 1 e "Abilitato all'avvio" SÌ; i cartelli delle munizioni (X −419..−291) andrebbero spostati, perché
  occupano il posto del distributore munizioni.

### Verifiche
- Build `BuildAll`: **0 errori, 0 avvisi**. `EditorValidatorSubsystem` (MANUAL) sui 21 attori toccati: **21/21 VALID**. Salvato, 0 pacchetti sporchi.
- Trace orizzontali X −780..−290 a 0,5 e 1,5 m da Y −10720 verso il vicolo: primo ostacolo il dehors vetrato a Y −11136 → **4,16 m liberi** (prima 3,0 m).
  Linea di vista libera dal vicolo (Y −10900/−10950, 1,65 m) a tutti e 6 i pulsanti. Suolo `Arte_Molo_Pav_Masselli_01` a Z 1.
- Cattura `docs/qa/uefn_negozio_pila.png` (Lit, dal vicolo): si vedono muro, porta di servizio e porte a vetri, **non le scritte**. Il widget del
  cartellone viene disegnato nella sua texture solo dalla viewport dell'editor (letta la texture: vuota per i 6 nuovi, piena per i cartelli del noleggio
  già visti in viewport); qui la viewport non ha ridisegnato. Le misure del testo sono stimate dal cartello del noleggio (dimensione 19 ≈ 1 px per
  carattere e per punto su 600 px = 300 cm): la riga più lunga ("Compra munizioni leggere - 15 PILA", 34 caratteri) è ~118 cm, lettere alte ~7 cm.

### Da provare (utente)
1. Nel vicolo a nord del ristorante d'angolo: niente distributori; a sinistra della porta di servizio 3 righe oro (pistola, pompa, assalto), a destra 3
   (leggere, cartucce, medie). Le righe si leggono, non si sovrappongono e non vanno a capo? (Se vanno a capo: "Dimensioni testo" 14-15.)
2. Guardando una riga da 1-2 m compare "Compra ... - N PILA" di **quella** riga (righe a 50 cm, sfere di 24 cm: se è difficile mirare, alzare il raggio
   a 0,25 o distanziare le righe).
3. Con PILA sufficiente: avviso "NEGOZIO - PISTOLA" "-50 PILA" e pistola non comune nell'inventario senza perdere nulla. Senza PILA: "PILA INSUFFICIENTE".
4. Munizioni: quante ne arrivano (registro `[Negozio] ...: consegnati K`); attese 60/15/60.
5. Inventario pieno: l'oggetto cade ai piedi e lo raccoglie solo chi ha pagato.

### Limiti noti
- Le scritte non sono state viste in un'immagine (vedi Verifiche). Sono su sfondo trasparente: se in gioco si leggono male sul muro scuro, rimettere
  "Colore sfondo" con A = 1 (blu notte del noleggio): il pannello resta 129 × 54 cm e le righe distano 50 cm (i pannelli si sovrapporrebbero di 4 cm).
- Nessun rimborso se il concessore non consegna (es. articolo non collegato): `GrantItem` non dice se è riuscito; il registro "consegnati" lo mostra.
- Prezzo uguale per tutti, nessun limite di acquisti.

## Negozio a PILA - spostato allo spawn (2026-11-28, uefn-builder)
Richiesta dell'utente: sul muro nord del ristorante d'angolo il negozio era troppo nascosto. Ora è un cartellone doppio accanto alle pedane di partenza,
nello stile dei punti noleggio. Verse non toccato (il device referenzia gli attori). Nessuna sessione avviata, nessun attore cancellato. Attori 653 → **659**.

### Posizione
- **A destra delle pedane guardando il mare**, sul bordo del piazzale in cubetti (suolo `Arte_Pav_FasciaPalme_Testa`, Z 15, verificato con trace su tutta
  l'impronta e 3 m davanti) fra le pedane e la strada del molo (`Arte_Molo_Pav_Strada_v2`, X 650-960, resta libera). Centro (1070, −9175), yaw **65**:
  la faccia guarda verso le pedane (normale yaw −25). Estremi della fila (971, −9388) e (1169, −8962): fuori dalla corsia (cordolo a Y −8910).
- Dalle pedane (sguardo di partenza yaw 106/106/96, FOV 90) il negozio sta **15-40° a destra** del centro, a 4-6 m; le antenne del ponte sono a yaw 94-98
  dalle pedane, il bordo più vicino del negozio a yaw 103 (pedana 3) / 110 (pedana 2): non le copre (trace dalle 3 pedane verso il ponte: nessun ostacolo
  `Negozio_*`). Nonna Pina (yaw ~6) e Gino (yaw ~25) sono dal lato opposto. La Sirena resta libera a sinistra.
- Passaggi: davanti il piazzale aperto verso le pedane; dietro la strada del molo; trace orizzontali lungo la fila (a ±30 cm e 1,5 m davanti, 5 quote fino
  a 3,35 m): nessun ostacolo. **Davanti al pannello ARMI la Sirena è a ~2,2 m** (dal pannello si interagisce a 1-2 m: trace dalla posizione del giocatore
  a 1,5 m arrivano sui pulsanti; a 2,5 m davanti al pannello ARMI si è già dentro la statua).

### Costruzione
- Pannello = duplicato di `Noleggio_Pannello_Surf` (`SM_Viale_PannelloParco`) con **scala Z 1,5** e affondato (Z −170): la tavola, alta 1,30 m nel modello,
  diventa 1,95 m (Z 85-280, cioè 0,70-2,65 m dal suolo) per farci stare titolo e 3 righe distanziate; i pali restano visibili per 0,7 m.
- Sfondo = billboard (dup. del cartello noleggio) scala (1; 0,733; 1,56) = 220 × 195 cm, blu notte opaco, testo "NEGOZIO" nello stesso blu (invisibile),
  profilo NESSUNO, 1,5 cm davanti alla tavola. Nota: la larghezza del widget segue la **scala Y** dell'attore, non la X.
- Titolo e righe = billboard scala 0,7 (widget 210 × 87,5 cm), sfondo trasparente (A = 0), Burbank, oro, profilo LEGGERO, due lati, distanza visuale 7
  (valori ammessi 1-7 o INFINITO), 2,6 cm davanti allo sfondo (materiale del widget *Masked*: vince la profondità, niente problemi di ordinamento).
  Titolo dimensione 24, righe dimensione 19 (la più lunga, 27 caratteri, ~180 cm su 210: nessun a capo). Il testo sta in alto nel widget: centro scritta
  = Z attore + 121 × scala.
- Pulsanti: invisibili, al centro di ogni scritta, 11 cm davanti; **raggio d'interazione 0,26 m** (righe a 55 cm: le sfere non si toccano).

| Attore | Posizione UE (X, Y, Z) | Note |
|---|---|---|
| `Negozio_Pannello_Armi` (nuovo) | (1123, −9062, −170) yaw 65, scala (1, 1, 1,5) | sinistra guardando il negozio (lato mare) |
| `Negozio_Pannello_Munizioni` (nuovo) | (1017, −9288, −170) yaw 65, scala (1, 1, 1,5) | destra (lato strada) |
| `Negozio_Sfondo_Armi` / `_Munizioni` (nuovi) | (1123, −9062, 56,1) / (1017, −9288, 56,1) | widget a Z 182,5 |
| `Negozio_Titolo_Armi` / `_Munizioni` (nuovi) | (1126, −9063, 183,3) / (1020, −9290, 183,3) | "NEGOZIO - ARMI" / "NEGOZIO - MUNIZIONI", scritta a Z 268 |
| `Negozio_Cartello_Pistola` / `_Pompa` / `_Assalto` (spostati) | (1126, −9063, 130,3 / 75,3 / 20,3) | "PISTOLA - 50 PILA", "FUCILE A POMPA - 100 PILA", "FUCILE D'ASSALTO - 150 PILA"; scritte a Z 215 / 160 / 105 (2,00 / 1,45 / 0,90 m dal suolo) |
| `Negozio_Cartello_MunizioniLeggere` / `_Cartucce` / `_MunizioniMedie` (spostati) | (1020, −9290, 130,3 / 75,3 / 20,3) | "MUNIZIONI LEGGERE - 15 PILA", "CARTUCCE - 15 PILA", "MUNIZIONI MEDIE - 20 PILA" |
| `Negozio_Pulsante_Pistola` / `_Pompa` / `_Assalto` (spostati) | (1141, −9070, 215 / 160 / 105) | raggio 0,24 → 0,26 m; testo d'interazione invariato |
| `Negozio_Pulsante_MunizioniLeggere` / `_Cartucce` / `_MunizioniMedie` (spostati) | (1035, −9297, 215 / 160 / 105) | idem |
| `Negozio_Concessore_*`, `Negozio_Manager` | invariati | |

- Tutti yaw 65. Il muro nord del ristorante resta vuoto; `Distributore_Armi` / `Distributore_Munizioni` invariati (Z −1000, "Abilitato all'avvio" NO).
- `Negozio_Manager`: 13 collegamenti riletti con `GetDeviceProperties` (Progression → `Progressione_Manager`, Button1-6 e Granter1-6 negli articoli
  giusti, prezzi 50/100/150/15/15/20): invariati.

### Verifiche
- `EditorValidatorSubsystem` (MANUAL) sui 25 attori di `Gioco/Negozio`: **25/25 VALID**. Salvato, 0 pacchetti sporchi.
- Catture Lit: `docs/qa/uefn_negozio_spawn.png` (dalla pedana 2, 3 m dietro, sguardo di partenza: i due cartelloni blu a destra della Sirena, antenne
  libere al centro) e `docs/qa/uefn_negozio_spawn_vicino.png` (da vicino). **Nelle catture i titoli non sono disegnati e alcune righe escono nere o
  mancanti a ogni cattura**: il widget del billboard si aggiorna in editor solo quando la viewport lo ridisegna (stesso limite del negozio precedente). Le
  righe viste disegnate sono dritte, su una riga, leggibili.
- Nota tecnica: in Python `unreal.Rotator(a, b, c)` è (roll, **pitch**, yaw): usare sempre `unreal.Rotator(roll=0, pitch=0, yaw=...)` (al primo tentativo
  i pannelli erano usciti inclinati di 65° di beccheggio, corretto subito).

### Da provare (utente)
1. Appena si compare: i due cartelloni blu si vedono a destra, senza coprire ponte e Sirena.
2. Si leggono i titoli "NEGOZIO - ARMI" / "NEGOZIO - MUNIZIONI" e le 6 righe, ognuna su una riga.
3. Guardando una riga da 1-2 m compare "Compra ... - N PILA" di quella riga.
4. Acquisto come prima (avviso, PILA scalata, oggetto nell'inventario).

### Limiti noti
- Titoli mai visti in un'immagine (vedi Verifiche). Se in gioco non comparissero, controllare che siano davanti allo sfondo (sono a 2,6 cm).
- (Superato dallo spostamento qui sotto) Davanti al pannello ARMI lo spazio fino alla Sirena era ~2,2 m.

### Spostamento dietro lo spawn, parallelo al primo albero (2026-11-28, uefn-builder, richiesta dell'utente)
Richiesta: "sposta i due cartelloni dietro lo spawn paralleli al primo albero", con una cattura dalle pedane verso la città (lampione a globo a sinistra,
prima palma con aiuola a bordo bianco a destra). **Lettura scelta:** la fila dei due pannelli corre lungo X, cioè parallela al filare della prima palma
(filare lato città, Y −9960; tronco a ~(2050, −9975), aiuola `Arte_Pav_Aiuole` circa X 1900-2200, Y −9900/−10100), sul piazzale in cubetti **dietro le pedane
lato città**, fra il lampione e il bordo verso il parcheggio, con il pannello MUNIZIONI che arriva all'altezza della palma (X 1885). Fra pedane e palma, sulla linea
del filare, non c'è spazio (4 m fra la pedana 3 e l'aiuola). Tutti i 18 attori ruotati insieme di +115° attorno al centro e traslati: posizioni relative invariate.
- Centro della fila **(1650, −10550)**, yaw **180**: faccia verso +Y, cioè verso le pedane (si legge da yaw 90 = da chi sta sulle pedane e si gira verso la città).
  ARMI a sinistra (X 1525), MUNIZIONI a destra (X 1775) guardando il negozio dalle pedane. Fila X 1415-1885.
- Suolo `Arte_Pav_AngoloMolo` Z 15 su tutta l'impronta e fino a 3,5 m davanti (trace verticali); il bordo verso il parcheggio (asfalto `Arte_Parcheggio_Asfalto_v4`)
  è oltre X 1950 a quella Y; dietro i pannelli il piazzale continua fino al cordolo a Y −10920 (3,7 m). Trace orizzontali a ±30 cm, 1,5 m e 3 m davanti, 5 quote:
  unico oggetto il lampione `Arte_Molo_Lampione2Globi_00` (1530, −10190), 3,5 m davanti al pannello ARMI → **≥ 3 m di passaggio davanti** (3,1 m dal palo,
  3,6 m dal bordo della pedana 3). Lontano da palma, aiuola, cordoli bianchi e strada. Nonna Pina (2200, −9610) e la sua linea verso le pedane (Y −9600/−9700)
  restano libere. Teletrasporto d'arrivo da Piazza Garibaldi (1525, −11200) 6,5 m dietro: vede il retro grigio dei pannelli.
- Dalle pedane il palo del lampione cade proprio nello spazio di 30 cm fra i due pannelli (cattura): non copre le scritte.

| Attore | Posizione UE (X, Y, Z) | Yaw |
|---|---|---|
| `Negozio_Pannello_Armi` / `_Munizioni` | (1525 / 1775, −10550, −170), scala (1, 1, 1,5) | 180 |
| `Negozio_Sfondo_Armi` / `_Munizioni` | (1525 / 1775, −10549,9, 56,1) | 180 |
| `Negozio_Titolo_Armi` / `_Munizioni` | (1525 / 1775, −10547, 183,3) | 180 |
| `Negozio_Cartello_Pistola` / `_Pompa` / `_Assalto` | (1525, −10547, 130,3 / 75,3 / 20,3) | 180 |
| `Negozio_Cartello_MunizioniLeggere` / `_Cartucce` / `_MunizioniMedie` | (1775, −10547, 130,3 / 75,3 / 20,3) | 180 |
| `Negozio_Pulsante_Pistola` / `_Pompa` / `_Assalto` | (1525, −10530, 215 / 160 / 105) | 180 |
| `Negozio_Pulsante_MunizioniLeggere` / `_Cartucce` / `_MunizioniMedie` | (1775, −10530, 215 / 160 / 105) | 180 |

- 13 collegamenti di `Negozio_Manager` riletti: invariati. 27/27 VALID (negozio + distributori). Salvato, 0 sporchi. Attori 659 (nessuno nuovo).
- Cattura `docs/qa/uefn_negozio_dietro_spawn.png` (inquadratura della foto dell'utente: dalle pedane verso la città, lampione, pedana, palma a destra):
  i due cartelloni blu dietro il lampione, le righe dritte e leggibili; i titoli ancora non disegnati in editor (vedi Verifiche).
- Nota: dopo gli spostamenti via Python il `BoundingBoxComponent` dei device (profilo OverlapAllDynamic, **estensione 0**) riporta ancora la posizione
  precedente (succede anche ai distributori spostati prima); non blocca nulla. Probabilmente si riallinea alla riapertura del livello.

## Segnalini degli informatori (2026-11-28, verse-dev)
Richiesta dell'utente: i nomi sopra gli informatori erano cartelloni piatti orientati male. Attori 650 → **653**, nessuno cancellato.

### API e opzioni verificate
- Digest: `map_indicator_device` ha solo `Enable()`, `Disable()`, `ActivateObjectivePulse(Agent)`, `DeactivateObjectivePulse(Agent)`.
- Opzioni del device (`PID_Device_MapIndicator` → `Device_MapIndicator_V2_C`): abilitato all'avvio, icona (367), colore icona, mappa (ENTRAMBI /
  MINIMAPPA / PANORAMICA), testo, colore testo, squadra/classe, impulso obiettivo, materiale icona, scala icona 1-2. **Non esiste un'opzione di resa
  nel mondo né di distanza massima**: l'Indicatore mappa compare sulla minimappa e sulla mappa panoramica, non sopra la testa nel mondo
  (nel mondo c'è solo l'impulso obiettivo, una freccia per un singolo giocatore, qui non usato).

### Attori (Outliner `NPC/Informatori`)
| Attore | Posizione UE | Testo | Abilitato all'avvio |
|---|---|---|---|
| `NPC_Info_Gino_Segnalino` | (3240, −9030, 255) | Gino il noleggiatore | SÌ |
| `NPC_Info_NonnaPina_Segnalino` | (2200, −9610, 255) | Nonna Pina | SÌ |
| `NPC_Faro_Baciccia_Segnalino` | (68300, 32400, 240) | Baciccia il guardiano | **NO** |

- Tutti: icona **CHAT** (fumetto), colore icona e testo turchese (R 0, G 0,8, B 0,85; nessun altro Indicatore mappa nel livello), mappa ENTRAMBI,
  scala 1. Quota = suolo del personaggio + 2,4 m (Gino e Pina Z 15, Baciccia Z 0).
- Cartelloni `NPC_Info_Gino_Nome`, `NPC_Info_NonnaPina_Nome`, `NPC_Faro_Baciccia_Nome`: **"Abilitato durante la fase" SEMPRE → NESSUNA** (non
  cancellati; per riaccenderli: SEMPRE).

### Verse (`faro_keeper.verse`)
- Nuovi campi `Marker:map_indicator_device` (facoltativo: non collegato, Enable/Disable non fanno nulla) e `ShowNameBoard:logic = false`.
  `HideKeeper` (avvio e ricomparsa del boss) → `Marker.Disable()`; `ShowKeeper` (sconfitta del boss) → `Marker.Enable()`; il cartellone si accende
  solo con `ShowNameBoard` = true (`HideText` resta sempre).
- `NPC_Faro_Baciccia_Manager.Marker` → `NPC_Faro_Baciccia_Segnalino`; gli altri 6 collegamenti riletti, invariati. Build **0 errori, 0 avvisi**.
  Validazione MANUAL dei 7 attori toccati: 7/7 VALID. Salvato, 0 sporchi. Copia in `verse/Progressione/faro_keeper.verse` identica.
- Cattura `docs/qa/uefn_segnalino_gino.png`: Gino al suo posto; il segnalino non si vede (è solo un'icona di mappa, il modello del device è nascosto).

### Da provare (utente)
1. Minimappa e mappa: due fumetti turchesi "Gino il noleggiatore" e "Nonna Pina" sulla passeggiata; nessuno al faro all'inizio.
2. Sconfitto il Capo delle Ombre: compare il fumetto "Baciccia il guardiano" al faro; al ritorno del boss sparisce.
3. Sopra la testa degli informatori non c'è più il nome (cartelloni spenti).

### Cartelloni riaccesi e riorientati (2026-11-28, uefn-builder, approvato dall'utente)
L'utente ha notato la scritta di Nonna Pina girata male (yaw 180: vista di taglio dalle pedane). Segnalini invariati.
- Convenzione verificata (cartelli del noleggio e del negozio, catture): il billboard a yaw θ si legge dritto da chi sta nella direzione θ − 90
  (cioè yaw = direzione verso lo spettatore + 90).
- Scritta abbassata: prima Z attore 250 → scritta a ~3,6 m dal suolo; ora scritta a **~2,4 m** (Z attore = suolo + 240 − 121).

| Cartellone | Prima | Ora | Calcolo |
|---|---|---|---|
| `NPC_Info_NonnaPina_Nome` | (2200, −9610, 250) yaw 180, fase NESSUNA | (2200, −9610, **134**) yaw **−85**, fase **SEMPRE** | verso il centro delle 3 pedane (1366, −9686): direzione −174,8 |
| `NPC_Info_Gino_Nome` | (3240, −9030, 250) yaw 90, NESSUNA | (3240, −9030, **134**) yaw **−90**, **SEMPRE** | media fra direzione verso le pedane (−160,7) e verso il camminamento lato ponte (1500, −8450) (161,6) |
| `NPC_Faro_Baciccia_Nome` | (68300, 32400, 235) yaw −134, NESSUNA | (68300, 32400, **119**) yaw **−44**, **SEMPRE** | il ramo 2 parte dal faro verso yaw −135 (trace sul molo a 15/40/80 m) |

- `NPC_Faro_Baciccia_Manager.ShowNameBoard` = **true** (scrittura dell'impostazione Verse, codice invariato): il nome si mostra e si nasconde con
  Baciccia. Gli altri 7 collegamenti riletti invariati (Progression, BossSpawner, Keeper, NameBoard, DialogUnlocked, DialogLocked, Marker).
- 4/4 VALID (MANUAL), salvato, 0 pacchetti sporchi. Catture `docs/qa/uefn_nomi_informatori_spawn.png` (dalla pedana 2: "Nonna Pina" dritto sopra
  la testa, "Gino il noleggiatore" dritto, in parte dietro un tronco di palma) e `docs/qa/uefn_nome_baciccia.png` (dal ramo 2, 7 m: dritto).
- Da provare: arrivando dallo spawn i nomi di Pina e Gino si leggono dritti; Baciccia ha il nome solo quando compare (dopo il Capo delle Ombre).

### Limiti noti
- Nessun segno sopra la testa nel mondo: l'Indicatore mappa non lo fa. Se serve un nome visibile nel mondo, la scelta resta un cartellone (orientato
  meglio) o un altro device, da decidere con l'utente.

## Passanti che camminano e non bersagliati (2026-11-28, verse-dev)
Segnalazione dell'utente (cattura `npc_fermo.png`, Piazza Garibaldi): i passanti stavano sempre fermi e le Ombre sparavano loro.

### Cause
- **Fermi:** il tipo Personalizzato con comportamento predefinito non fa passeggiare il PNG (come già sospettato in `docs/uefn_arte.md` §57).
- **Bersagliati:** le definizioni avevano squadra **Neutra**; le guardie (tutte "Animali selvatici e creature") trattano i Neutri come bersagli.
  `isVulnerable` era già NO: non morivano, ma venivano attaccati.

### Soluzione
- `Content/Progressione/passante_behavior.verse`: classe `passante_behavior` (`npc_behavior`) + varianti `passante_behavior_piazza` (raggio 12 m) e
  `passante_behavior_stretto` (6 m). All'avvio `SetVulnerability(false)`; poi ciclo: punto a caso nella corona 2,5..R m **attorno al punto di comparsa**
  (non alla posizione attuale: non si allontanano), `NavigateTo` camminando (velocità x0,75, niente percorsi parziali: un punto in acqua o fuori navmesh
  fallisce e se ne sceglie un altro), sosta 2,5-7 s (20 % di soste da 15 s); dopo 3 fallimenti di fila torna al punto di comparsa.
  API nuova `npc_actions_component` (da `GetEntity[].GetComponent[]`); se in gioco mancasse, ripiego sull'interfaccia `navigatable` (deprecata:
  **8 avvisi di deprecazione** nella build, voluti; 0 errori).
- I 10 `NPC_Passante_*`: override del comportamento nel componente `NPCBehaviorScriptComponent` del Generatore di PNG (Garibaldi_1..7 -> piazza;
  GiardiniA/B, Mirabello -> stretto). Definizioni invariate salvo la squadra.
- Le 10 `NPCDef_Passante_*`: modificatore Squadra **Neutra -> Animali selvatici e creature** (stessa squadra delle Ombre = alleati: non si attaccano).
  Effetto collaterale: per i giocatori risultano ostili (mirino rosso), ma restano invulnerabili (`isVulnerable` NO + `SetVulnerability(false)`).
- Navmesh: in UEFN si genera in gioco; i suoli dove camminano (`Garibaldi_Suolo`, `Arte_Pav_FasciaPalme_8m`, `Arte_B2_Pav_FasciaPalme_8m`,
  `Arte_Mirabello_Suolo`) hanno `CanEverAffectNavigation` SÌ (trace su 48 punti per passante). Panchine e auto no: al massimo un tratto fallisce.

### Da provare (utente)
1. In Piazza Garibaldi e sulla fascia delle palme i passanti camminano, si fermano, ripartono, restano nella loro zona e non vanno in acqua.
2. Con le Ombre vicine (guardie sulla passeggiata a X 265/310 m, scorta del boss in piazza) nessuno spara ai passanti.
3. Sparando a un passante non succede nulla. Registro: nessuna riga `[Passante] ATTENZIONE` ("npc_actions_component assente: uso navigatable" va bene).

### Limiti noti
- Se l'IA delle Ombre ignorasse la squadra e li attaccasse comunque, l'alternativa è allontanare i passanti dalle zone di boss e guardie.

## Avvisi a schermo leggibili (2026-11-28, verse-dev)
Segnalazione: "alcune scritte sono troppo veloci". Tutti gli avvisi (guadagni, spese, noleggio, negozio, boss, varchi, `ShowMessage`) passano da
`progression_hud.verse`, riscritto nella parte "avviso centrale".

| | Prima | Dopo |
|---|---|---|
| Sosta a schermo | 1,2 s fissi | 2 s + 0,06 s/carattere, min 4 s, max 10 s (es. "PILA INSUFFICIENTE / Ti servono 80 PILA (ne hai 10)" circa 4,9 s) |
| Entrata / uscita | 0,2 s / 0,5 s | 0,35 s / 0,6 s, rimbalzo più contenuto (0,7 -> 1,08 -> 1) |
| Sovrapposizioni | un avviso nuovo cancellava quello a schermo | **coda**: uno alla volta (pausa 0,3 s); stesso titolo di guadagno/spesa -> si somma e allunga la sosta; messaggio identico -> non si ripete; coda max 6 |
| Contrasto | testo con ombra sul gioco | riquadro scuro (opacità 0,6) dietro l'avviso, ombre più dense |
| Righe lunghe | corpo 46 come il numero PILA, una sola riga (fino a ~1600 px) | riga informativa corpo 28, titolo 38, a capo oltre 860 px |
| Banner di livello | sosta 2,5 s, al 24 % dell'altezza | sosta = tempo di lettura (min 4 s), al 16 % (l'avviso ora è al 40 %: non si toccano) |
| Pannello PILA | 22 / 17 px | 24 / 19 px |
| Popup | Benvenuto 20 s (337 car.), Baciccia sbloccato 20 s (306 car.) | **25 s** entrambi (regola 2 s + 0,06 s/car.); Gino 15, Pina 15, Baciccia chiuso 20 già sufficienti |

I ritardi dei messaggi di `boss_faro.verse` / `boss_encounter.verse` (2,4 s) restano: ora mettono solo in coda.

### Da provare (utente)
1. Eliminare due guardie di fila: un solo avviso "GUARDIA ELIMINATA! x2" che resta almeno 4 s.
2. Sconfiggere un boss: "BOSS SCONFITTO!", poi "ARMA ...", poi (la prima volta) lo sblocco, uno dopo l'altro, ognuno leggibile.
3. Entrare più volte nel varco chiuso: il messaggio non si accumula.

## Piazza Verdi sbloccabile e Nando del Prione (2026-11-28, verse-dev; deciso dall'utente)

### Dati persistenti
Aggiunto **solo** `VerdiUnlocked:logic = false` in fondo a `progression_data` (stesso schema di `BossDefeats`: nessun campo tolto o rinominato, i
salvataggi vecchi valgono false). `BuildProgressionData` ha il parametro `InVerdiUnlocked`; tutte le chiamate passano `Old.VerdiUnlocked`; `WriteAndVerify`
lo controlla. Nuovi `UnlockVerdi(Player):logic` (true solo la prima volta) e `IsVerdiUnlocked[Player]`.

### Sblocco
`boss_encounter.verse`: nuovi campi `UnlocksVerdi` (su `Boss_Garibaldi_Manager` = **true**), `UnlockTitle` "PIAZZA VERDI SBLOCCATA", `UnlockLine`
"Parla con Nando, qui in piazza: ti spiega come arrivarci". Ogni premiato riceve `UnlockVerdi`; il messaggio arriva in coda dopo "ARMA LEGGENDARIA".

### Nando del Prione (`zone_informant.verse`, device riusabile `zone_informant_device`)
Generalizza Baciccia (`faro_keeper.verse` resta com'è): nascosto all'avvio; compare alla sconfitta del boss collegato, si nasconde quando il boss
ricompare; popup per giocatore secondo la zona (`Zone` = Verdi). Attori (`NPC/Informatori`, duplicati da Baciccia, nessun collegamento copiato):

| Attore | Posizione UE | Note |
|---|---|---|
| `NPC_Garibaldi_Nando` | (28000, −147400, 30000) yaw 144,5 | 7 m davanti all'arrivo del teletrasporto, guarda chi arriva; costume JONESY ACCOGLIENTE, "Parla con Nando", SOLO EVENTO; suolo e sfera di 0,9 m liberi |
| `NPC_Garibaldi_Nando_Nome` | (28000, −147400, 30119) yaw −125,5 | "Nando del Prione" (lo accende/spegne Verse) |
| `NPC_Garibaldi_Nando_Dialogo` / `_DialogoChiuso` | (27850 / 28150, −147650, 30000) | titolo "Nando del Prione"; 299 car. / 25 s e 202 car. / 20 s |
| `NPC_Garibaldi_Nando_Segnalino` | (28000, −147400, 30240) | CHAT turchese "Nando del Prione", avvio NO |
| `NPC_Garibaldi_Nando_Manager` | (3700, −11000, 15) | `zone_informant_device`, Visibile in gioco NO; Progression, BossSpawner = `Boss_Garibaldi_Generatore`, Keeper, NameBoard, DialogUnlocked, DialogLocked, Marker, Zone Verdi |

Testi. Chi ha sbloccato Verdi: "Grazie, socio! Hai cacciato il Signore delle Ombre e Piazza Garibaldi torna a respirare. Ma le Ombre si sono rifugiate in
Piazza Verdi. Per arrivarci torna sulla passeggiata Morin e vai fino in fondo, oltre il chiosco: le strisce pedonali dorate dove finisce il lungomare ti
portano in Piazza Verdi." Gli altri: "Il Signore delle Ombre è stato sconfitto, ma non da te, socio. Le strisce dorate in fondo alla passeggiata Morin
portano in Piazza Verdi solo chi lo ha battuto. Quando torna qui in piazza, fatti valere!"

### Varco (`zone_gate.verse`, device riusabile `zone_gate_device` = `Verdi_Varco_Manager`, Visibile in gioco NO)
- **Dove (scelta motivata):** nel livello Viale Italia non ha strisce disegnate a X 506/520 m (cattura dall'alto); le uniche strisce reali a fine
  passeggiata sono su Largo Fiorillo (X 567-575 m) e vanno **verso il Molo Italia**: un varco lì teletrasporterebbe chi va al faro. Quindi, come
  l'opzione (a) di Garibaldi, varco sul **piazzale di fine passeggiata** (X 559-567 m) davanti alla barriera lato città, con **strisce magiche dorate
  disegnate sul Viale Italia** oltre la barriera, verso i Giardini e la città. Barriere esistenti non toccate.
- `Verdi_Varco_Volume` (56300, −11670, 100), 1,6 x 0,5 unità (X 559-567, Y 115,4-118,0 m); `Verdi_Andata_StrisceMagiche` (HISM, 16 barre
  `SM_Garibaldi_StrisciaMagica`, X 563 m, Y 121,5-136,5 m, `MI_Garibaldi_StrisceMagiche_Andata`, onda verso la città); `Verdi_Andata_Scritta`
  (56300, −11480, 1,5) "VAI VERSO / PIAZZA VERDI" (`T_Verdi_Scritta_Andata` disegnata con System.Drawing, PNG in `blender/textures/piazza_verdi/`,
  `MI_Verdi_Scritta_Andata`). Chi ha sbloccato -> `Verdi_Teletrasporto_Arrivo.Teleport`; gli altri "STRADA CHIUSA / Piazza Verdi si apre a chi
  sconfigge il Signore delle Ombre in Piazza Garibaldi" (al massimo ogni 6 s).
- **Arrivo** `Verdi_Teletrasporto_Arrivo` UE (−50000, 131900, 30000) yaw −90 (davanti al fronte D, guarda le Poste; suolo Z 0 su 6 x 6 m), gruppo V -> Z (inerte).
- **Ritorno** (libero per tutti): `Verdi_Ritorno_Volume` sulle strisce reali di Via Chiodo (locale X −108,5; Y −14,8..+10,8, tutta la via), 21 barre azzurre
  `Verdi_Ritorno_StrisceMagiche` (`MI_Verdi_StrisceMagiche_Ritorno`), `Verdi_Ritorno_Scritta` "TORNA ALLA / PASSEGGIATA MORIN" (locale −101; −2, yaw −90)
  -> `Verdi_Teletrasporto_Destinazione` (56300, −10600, 1) yaw 90 sul piazzale di fine passeggiata, guardando il mare, 10 m prima del varco (gruppo W -> Y).
- Catture: `docs/qa/uefn_verdi_andata_strisce.png`, `uefn_verdi_ritorno_chiodo.png`, `uefn_verdi_arrivo_poste.png`.

### Barriere di Piazza Verdi (`PiazzaVerdi/Barriere`, duplicati delle barriere di Garibaldi: invisibili, sempre attive, bloccano i colpi)
Muri alti 10 unità (Z 293..331 m), faccia interna 0,3 m dentro il bordo del suolo (bordo misurato con trace): `Verdi_Barriera_Ovest_Chiodo` (X −135,
tutto il lato ovest, 20 u.), `_TommaseoS/N` (8 u.), `_Azeglio` (3), `_Torretto` (4), `_Micca` (3), `_Colli` (3), `_XXSettembreS/N` (10, fino all'angolo
SE), `_Est_Veneto` (X +140, 20 u.); `_Soffitto` 60 x 40 u. a +32 m; lastre-pavimento a Z 0 sulle fessure suolo/facciata: `_Pavimento_FacciataD/E/I/F`
e `_Pavimento_XXSettembreN`. **Prova di riempimento** (passo 0,5 m, gradino max 0,55 m, trace orizzontali a +1 m, barriere come impronte): 52 626 celle
raggiungibili, X −134..+139,5, Y −47..+43 m; fughe 215 -> 39 -> 0 attese (l'ultima lastra, X 94,5 Y 22-41, non ricontrollata). Ritorno raggiungibile.

### Da provare (utente)
1. Prima di sconfiggere il Signore delle Ombre: in Piazza Garibaldi nessun Nando; sul piazzale in fondo alla passeggiata, entrando nella scritta dorata
   vicino alla barriera: "STRADA CHIUSA" (non più di una volta ogni 6 s), nessun teletrasporto.
2. Sconfiggere il Signore delle Ombre: "BOSS SCONFITTO!", "ARMA LEGGENDARIA", "PIAZZA VERDI SBLOCCATA"; Nando compare vicino all'arrivo, nome sopra
   la testa leggibile, fumetto turchese sulla minimappa.
3. Parlare con Nando con chi ha partecipato (popup "Grazie, socio! ...") e con chi no ("... ma non da te, socio ...").
4. Varco: si arriva in Piazza Verdi davanti alle Poste; giro della piazza: in fondo a ogni via ci si ferma contro un muro invisibile, nessuna caduta,
   le fessure lungo le facciate non fanno inciampare; tetti irraggiungibili.
5. Ritorno: le strisce azzurre di Via Chiodo riportano al piazzale di fine passeggiata guardando il mare.
6. Uscire e rientrare: Piazza Verdi resta sbloccata. Registro: `[VarcoVerdi]`, `[Nando]`, `[BossGaribaldi] ... sblocco Verdi NUOVO`.

### Limiti noti
- Nando è visibile a tutti allo stesso modo e sparisce quando il boss ricompare (come Baciccia).
- Le strisce sul viale sono oltre la barriera (effetto visivo): il varco vero è il riquadro di 8 x 2,6 m davanti alla barriera.
- Il volume di ritorno copre tutta Via Chiodo: oltre le strisce non si esplora (restano 26 m di via).
- Nessun boss a Verdi (proposta "Regina degli Specchi" in sospeso). → Realizzato: vedi "Tappa 6". Validazione manuale degli attori nuovi non fatta (memoria libera circa 3,2 GB).

## Negozio: cartelloni nascosti, nuovo "Er Baracchin de Gianni" (2026-11-28, verse-dev)

### Causa del bug dei cartelloni (cattura dell'utente)
Le tavole `Negozio_Pannello_*` (FortStaticMeshActor) sono davvero dove dice l'editor. I device Cartellone (`Negozio_Sfondo/Titolo/Cartello_*`) e i
Pulsanti spostati via Python hanno l'attore nella posizione nuova ma il sotto-componente `BoundingBoxComponent` (e, a giudicare dalla cattura, anche
il widget del cartellone) **ancora alla posizione precedente** (X 1121..1141, Y −9061..−9297: il primo posto accanto alle pedane). Lo spostamento Python
non ha aggiornato i componenti figli dei device; l'Outliner mostra l'attore. In gioco: tavole "PARCO SALVADOR ALLENDE" scoperte dietro lo spawn e
cartelli blu "galleggianti" al posto vecchio. Lezione: dopo uno spostamento Python di un device controllare la posizione dei suoi componenti (o
spostarlo dal pannello Dettagli).

### Attori nascosti e spenti (NON cancellati)
`Negozio_Pannello_Armi/Munizioni`: nascosti in gioco, collisione OFF. `Negozio_Sfondo_*`, `Negozio_Titolo_*`, `Negozio_Cartello_*` (8 cartelloni):
fase NESSUNA + nascosti in gioco. `Negozio_Pulsante_*` (6): abilitati all'avvio NO + nascosti. Concessori e `Negozio_Manager` invariati.

### Er Baracchin de Gianni (`gianni_shop.verse`, device `gianni_shop_device` = `Negozio_Gianni_Manager`)
- `NPC_Gianni_Bottegaio` (Personaggio, JONESY MAGLIONE CALDO, "Parla con Gianni", SOLO EVENTO) **provvisorio** a (1650, −10350, 15) yaw 90, dove
  stava il negozio, rivolto alle pedane. `Negozio_Gianni_Manager` a (4300, −11000, 15), Visibile in gioco NO. Collegamenti: Progression, Shopkeeper,
  Granter1..6 = `Negozio_Concessore_Pistola/Pompa/Assalto/MunizioniLeggere/Cartucce/MunizioniMedie` (stessi oggetti e quantità di prima).
- Menu per giocatore (prende i comandi, compare il cursore): titolo oro "ER BARACCHIN DE GIANNI", "Ciao socio! Cosa ti serve?", "La tua PILA: N",
  6 righe 700 x 54 px (nome, prezzo, pulsante), pulsante CHIUDI. Pulsante "COMPRA", oppure "Ti mancano N" se la PILA non basta (in quel caso non compra
  e mostra "PILA INSUFFICIENTE"). Acquisto = `SpendAnchorsWithTitle(..., "ER BARACCHIN DE GIANNI - PISTOLA")` + `GrantItem`. Si chiude con CHIUDI,
  allontanandosi oltre 6 m dal bottegaio o dopo 60 s senza acquisti. Prezzi invariati 50/100/150/15/15/20 (`@editable`).
- **Per uefn-builder:** col baracchino si sposta **solo** `NPC_Gianni_Bottegaio` (poi verificare la posizione dei componenti); il manager no.

### Da provare (utente)
1. Dietro lo spawn niente più tavole "PARCO SALVADOR ALLENDE" né cartelli blu (nemmeno al posto vecchio accanto alle pedane).
2. "Parla con Gianni": si apre il menu, si legge bene, il cursore funziona; con abbastanza PILA "COMPRA" consegna l'oggetto e aggiorna il saldo;
   senza PILA il pulsante dice quanto manca. CHIUDI chiude; allontanandosi si chiude da solo.
3. Due giocatori insieme: ognuno vede il proprio menu e il proprio saldo.

### Limiti noti
- Menu compilato ma mai visto (niente sessioni): impaginazione da confermare in gioco (larghezze fisse 760 px).
- Gli stili `button_regular` / `button_loud` sono quelli di Fortnite (non personalizzabili da Verse).

## Tappa 6 - Regina degli Specchi a Piazza Verdi (2026-11-28, verse-dev; approvato dall'utente)
Boss **"LA REGINA DEGLI SPECCHI"** nella cavea davanti alle Poste, con lo schema di Garibaldi (`boss_encounter_device`). Nessuna sessione avviata,
nessun attore o asset cancellato, nessuna pubblicazione. Attori **781 -> 804** (+23). Memoria libera (impegno) 6,6-7,0 GB durante tutto il lavoro.

### Passo 0: dove sta il varco d'andata
Cattura `docs/qa/uefn_verdi_varco_alto.png` (Lit 1600 x 900, camera UE (59000, -6200, 3300) sopra il mare, verso SO-città): in primo piano Largo
Fiorillo con le sue strisce reali (bianche, vanno al Molo Italia) e i pini, al centro il piazzale di fine passeggiata accanto al chiosco con la scritta
**"VAI VERSO / PIAZZA VERDI"** (leggibile), dietro Viale Italia e gli alberi dei Giardini pubblici. **Le strisce magiche** (HISM `Verdi_Andata_StrisceMagiche`,
16 barre X 563 m, Y 121,5-136,5 m, materiale `MI_Garibaldi_StrisceMagiche_Andata`) **nella cattura sono bianco-crema, non oro**: con la vista dall'alto
(`scratchpad`) sembrano strisce pedonali normali sul viale. Probabile effetto della cattura fuori schermo (materiale animato/emissivo); da guardare in gioco.

### API verificate nel digest (`Fortnite.digest.verse`, `guard_spawner_device`)
`InitialHealth`/`MaxHealth`/`InitialShield`/`MaxShield` 1-10000 (lo scudo nelle opzioni del device arriva solo a 1000: oltre lo imposta Verse),
`VisibilityRange` 0-25000 cm, `Accuracy` (massimo `VeryHigh`, già usato a Garibaldi), `Enable`/`Disable`/`Reset`/`Spawn`, `SpawnedEvent`, `DamagedEvent`,
`EliminatedEvent`. `item_granter_device.GrantItem`, `character_device` (`Show`/`Hide`/`Enable`/`Disable`/`InteractedWithEvent`), `popup_dialog_device.Show(Agent)`,
`billboard_device` (`ShowText`/`HideText`), `map_indicator_device` (`Enable`/`Disable`) come nelle tappe 4-5.

### Verse (3 file modificati, nessun file nuovo)
- `boss_encounter.verse`: **`EscortSpawner2` + `UseEscortSpawner2`** (seconda scorta facoltativa: statistiche, Enable e Disable insieme alla prima) e
  **`AnnounceZone:unlock_zone`** (gli avvisi "è tornata / è stata sconfitta" vanno a chi ha sbloccato quella zona; il vecchio interruttore
  `AnnounceOnlyIfGaribaldiUnlocked` resta col suo nome per non perdere le impostazioni salvate). Predefiniti = comportamento di prima: `Boss_Garibaldi_Manager`
  riletto (`UseEscortSpawner2` false, `AnnounceZone` Garibaldi, `UnlocksVerdi` true, scudo 1000).
  Errore di compilazione incontrato e capito: `for (Escort : EscortSpawners())` dava **3512** perché l'intestazione di un `for` è un contesto che può
  fallire e una funzione senza specificatori ha l'effetto `<no_rollback>`; `EscortSpawners` ora è `<transacts>` (legge soltanto campi).
- `progression_manager.verse`: campi `GuardSpawnerVerdiEscortO/E` aggiunti alla lista ascoltata (premio normale da guardia +10 PILA +25 rep; il generatore
  del boss non è collegato: niente premio doppio). Campi singoli perché lo strumento MCP non scrive array di device.
- `zone_informant.verse`: modalità **`VisibleWhileBossAlive`** (predefinito false = Nando invariato): visibile all'avvio, si nasconde alla sconfitta del
  boss e ricompare quando il boss ritorna.

### Costanti (proprietà di `Boss_Verdi_Manager`)
| | Faro | Garibaldi | **Verdi** |
|---|---|---|---|
| Boss salute + scudo | 4000 + 1000 | 10000 + 1000 | **10000 + 3000** |
| Precisione | molto elevata | molto elevata | molto elevata (è il massimo) |
| Scorta | 3 x (150 + 50) | 5 x (300 + 150) | **2 generatori x 3 = 6 x (350 + 200)**, timer 30 s, raggio 3 m, pattuglia 2,5 m |
| Vista (ignari) | 40 m | 40 m | **25 m** (l'arrivo è a 29 m dal boss) |
| Premio | 500 PILA + 500 rep, arma epica | 1000 + 1000, fucile d'assalto leggendario | **1500 PILA + 1500 rep + fucile d'assalto pesante leggendario** |
| Ricomparsa | 5 min | 5 min | 5 min |
Altri valori: `AnnounceOnlyIfGaribaldiUnlocked` SÌ + `AnnounceZone` **Verdi**, `UnlocksVerdi` NO, `LogTag` "BossVerdi", `PlaceName` "Piazza Verdi".
Testi: "LA REGINA DEGLI SPECCHI È TORNATA / Sconfiggila in Piazza Verdi: 1500 PILA, 1500 rep e un'arma leggendaria"; "LA REGINA DEGLI SPECCHI È STATA
SCONFITTA / Tornerà in Piazza Verdi tra 5 minuti" (a chi ha sbloccato Verdi e non ha partecipato); premiati: "BOSS SCONFITTO! +1500 PILA +1500 rep", poi
"ARMA LEGGENDARIA / Il fucile d'assalto pesante della Regina degli Specchi è tuo". Tutti in coda nell'HUD.
Arma: `/Game/Athena/Items/Weapons/WID_Assault_Heavy_Athena_SR_Ore_T03` (esiste nel progetto, `FortWeaponRangedItemDefinition`, nome "Fucile d'assalto
pesante"; SR = leggendaria, come quella di Garibaldi; usa munizioni medie, vendute da Gianni).

### Attori (Outliner)
| Attore | Classe | UE | Locale Verdi (X; Y; Z) | Note |
|---|---|---|---|---|
| `Boss_Verdi_Generatore` | Generatore di guardie | (-52200, 130000, 29910) yaw 40,8 | (-22; 0; -0,90) | `Gioco/Boss`; duplicato di Garibaldi; Ombre, cosmetico **CROMO** (`CID_123_..._F_Metal`, corpo a specchio), 1 guardia, limite 1, vista 25 m, abilitato all'avvio NO; guarda verso l'arrivo |
| `Boss_Verdi_Scorta_O` | Generatore di guardie | (-55850, 130300, 30000) yaw -4,7 | (-58,5; -3; 0) | fra i portali O03 e O04, corridoio fra le vasche; contatore 3, infinite SÌ, 350/200, vista 25 m |
| `Boss_Verdi_Scorta_E` | Generatore di guardie | (-43870, 130300, 30000) yaw -177,9 | (61,3; -3; 0) | fra i portali E04 ed E05; come la O |
| `Boss_Verdi_Premio` | Concessore | (3700, -11300, 15) | | copia di `Boss_Garibaldi_Premio` (TIENI TUTTO, ecc.) con il WID sopra |
| `Boss_Verdi_Manager` | `boss_encounter_device` | (4000, -11300, 15) | | `Gioco/Boss`, Visibile in gioco NO |
| `NPC_Verdi_Gegia` (+ `_Nome`, `_Dialogo`, `_Segnalino`, `_Manager`) | Personaggio / Cartellone / Popup / Indicatore / `zone_informant_device` | (-49600, 131600, 30000) yaw 143,1; nome Z 30119 yaw -126,9; popup (-49450, 131850); manager (4300, -11300, 15) | (4; -16; 0) | `NPC/Informatori`; PENNY, "Parla con Gegia", cartellone e segnalino "Gegia la fioraia"; `VisibleWhileBossAlive` SÌ |
| `NPC_Verdi_Carlin` (+ `_Nome`, `_Dialogo`, `_Segnalino`, `_Manager`) | idem | (-50400, 131600, 30000) yaw 36,9; nome yaw 126,9; popup (-50550, 131850); manager (4600, -11300, 15) | (-4; -16; 0) | JONESY IL PRIMO, "Parla con Carlin", "Carlin dele Poste"; `VisibleWhileBossAlive` NO |
| `Verdi_Riparo_Fioriera_01..08` | prop Fortnite `BP_SunGold_Planters_A_C/A_B/B_C` | vedi sotto | | `Arte/PiazzaVerdi/Ripari` |
Collegamenti riletti: `Boss_Verdi_Manager` -> Progression `Progressione_Manager`, BossSpawner `Boss_Verdi_Generatore`, EscortSpawner `_Scorta_O`, EscortSpawner2
`_Scorta_E`, RewardGranter `Boss_Verdi_Premio`. `Progressione_Manager.GuardSpawnerVerdiEscortO/E` -> le due scorte (gli altri 5 campi invariati). Manager di
Gegia e Carlin: BossSpawner `Boss_Verdi_Generatore`, Keeper, NameBoard, Marker, Zone Verdi, DialogUnlocked = DialogLocked = il loro unico popup (in piazza ci
sono solo giocatori che hanno sbloccato Verdi). Nessun collegamento di eventi copiato dai duplicati (controllato su tutti i device nuovi e sul popup di Nando).
Tutti i device spostati via Python con la regola §60.A di `docs/uefn_arte.md`: 0 componenti disallineati. Device Verse nuovi: `VisibleInGame` = False (riletto).

### Informatori e testi
- **Gegia la fioraia** (prima della sconfitta, visibile all'inizio e a ogni ricomparsa della Regina), 3,6 m davanti-destra all'arrivo, girata verso chi arriva,
  30,5 m dal boss (fuori dai 25 m di vista). Popup 255 caratteri / 20 s: "Attento, socio! La Regina degli Specchi si nasconde qui in piazza, giù nella cavea
  davanti alle Poste, e le sue Ombre escono dai portali colorati. Riparati dietro i gradoni e le fioriere, sconfiggila e Piazza Verdi sarà di nuovo libera.
  Portati gli amici!" Scelta un informatore invece di un cartello: si vede appena si arriva, ha il nome sopra la testa e il fumetto turchese sulla minimappa,
  e il cartellone fermo avrebbe gli stessi limiti di resa di quelli del negozio.
- **Carlin dele Poste** (dopo la sconfitta; sparisce quando la Regina torna), 3,6 m davanti-sinistra all'arrivo. Popup 292 caratteri / 25 s: "Grazie, socio! Hai
  sconfitto la Regina degli Specchi e i portali di Piazza Verdi tornano a splendere. Le Ombre sono scappate in un'altra parte della Spezia: la prossima zona
  arriverà presto. Intanto, per tornare sulla passeggiata Morin, prendi le strisce azzurre di Via Chiodo. Alla prossima!" (nessuna data promessa).
- Cartelloni dei nomi a Z suolo + 119 (scritta ~2,4 m), yaw = direzione verso l'arrivo + 90 (convenzione verificata nella sezione "Cartelloni riaccesi").

### Ripari (verifica con trace, poi aggiunta)
- Prima: dal punto del boss (occhi a +1,5 m) verso 2178 punti a 6-30 m, coperti solo **73 (3 %)**, tutti da montanti dei portali e colonne sottili.
  Gradoni della cavea (alzate 0,45 m) e bordo della vasca non coprono (il boss è in basso, chi sta sopra resta scoperto); i portali sono aperti.
- Aggiunte **8 fioriere in pietra chiara** (prop Fortnite Sungold, aspetto da travertino, alte 1,25 m sul suolo), `is_invulnerable` impostato ma **non resta
  dopo il salvataggio** (vedi limiti), `can_be_damaged` = False:
| Riparo | Tipo | Locale (X; Y) | Ingombro | Dal boss |
|---|---|---|---|---|
| `_01` | A_C | (-12; -8) cavea | 4,3 x 2,3 m | 12,8 m, copre a 0,6 e 1,0 m |
| `_02` | A_B | (-29,5; -8) cavea | 2,3 x 2,3 | 10,9 m, idem |
| `_03` | A_C | (-10; 2,5) cavea, lato Poste | 4,3 x 2,3 | 12,3 m, idem |
| `_04` | B_C (bassa 0,82) | (-28,5; 2,5) cavea | 4,3 x 2,3 | 7,0 m, mezza copertura (0,6 m) |
| `_05` | A_C | (16; -8) cavea E | 4,3 x 2,3 | per chi arriva da E |
| `_06` | A_B | (20; 2,5) cavea E | 2,3 x 2,3 | idem |
| `_07`, `_08` | A_B | (56; 1), (67,5; -6,5) prati E | 2,3 x 2,3 | a 6,6-7,1 m dalla scorta E |
- Dopo: 129 punti coperti a 1,0 m (6 %): coperture da accucciati (1,0 m), non da in piedi (1,5 m), come barriere e new jersey del faro. Nessuna sovrapposizione con
  altri attori (box trace +30 cm; `_04` spostata da X -30 a -28,5 per non toccare il gradone); corridoio dell'asse (Y -6..0) libero; fra fioriere e vasca
  centrale 2,4-3 m; nessun riparo su generatori o arrivo. Settore O: già muri delle vasche (+0,5 m) e fioriere tonde; nessuna aggiunta.
- Cattura `docs/qa/uefn_verdi_boss_arena.png` (da sopra l'arrivo verso la cavea e il filare O: fioriere 01-04, vasca, colonne, Poste a destra).

### Verifiche
- Suolo con trace: boss a -0,90 (cavea), scorte a 0 (`Verdi_Suolo_Ovest/Est`), informatori e popup a 0 (`Verdi_Suolo_Centro`); nessun ostacolo in una sfera di
  0,5 m a 0,6/1,1/1,6 m d'altezza in nessuno dei 7 punti.
- Distanze: arrivo-boss 29,1 m, arrivo-scorta O 60,6 m, arrivo-scorta E 63,4 m, boss-scorta O 36,6 m, boss-scorta E 83,4 m.
- Build `BuildAll` **0 errori** (8 avvisi di deprecazione noti in `passante_behavior.verse`). `EditorValidatorSubsystem` MANUAL su 26 attori (23 nuovi + 3 manager
  toccati/riletti): **26/26 VALID**. Salvato: 0 pacchetti sporchi. Copie in `verse/Progressione/` identiche (hash) per tutti i 12 file.

### Da provare (utente)
1. Arrivo in Piazza Verdi: davanti a destra **Gegia la fioraia** (nome sopra la testa, fumetto turchese); "Parla con Gegia" -> popup dell'avviso. Nessuno sparo
   appena arrivati.
2. Nella cavea la Regina (aspetto CROMO, barra della salute 13000), 3 Ombre fra i portali del filare O e 3 fra quelli del filare E (350 + 200, molto precise).
3. Eliminare una guardia della scorta: "GUARDIA ELIMINATA! +10 PILA +25 rep".
4. Sconfiggere la Regina in due: "BOSS SCONFITTO! +1500 PILA +1500 rep", poi "ARMA LEGGENDARIA": fucile d'assalto pesante **oro** nell'inventario senza perdere
   le altre armi; scorte sparite; **Gegia sparisce e compare Carlin dele Poste** (popup di ringraziamento). Chi ha sbloccato Verdi ma non ha partecipato vede "LA REGINA
   DEGLI SPECCHI È STATA SCONFITTA"; chi non l'ha sbloccata non vede nulla.
5. Dopo 5 minuti "LA REGINA DEGLI SPECCHI È TORNATA" (solo a chi ha sbloccato Verdi): Carlin sparisce, torna Gegia, boss e scorte di nuovo in piazza.
6. Le fioriere coprono da accucciati e **non si distruggono** sparando (se si rompono: vedi limiti). Nessun incastro fra fioriere, gradoni e vasca.
7. Garibaldi invariato: Signore delle Ombre con 5 Ombre, avvisi solo a chi ha sbloccato Garibaldi, sblocco di Verdi. Registro: `[BossVerdi]`, `[Gegia]`, `[Carlin]`.

### Limiti noti
- `is_invulnerable` impostato via Python sulle fioriere torna False dopo il salvataggio (lo stesso risulta oggi sui ripari del faro, che §60.D dà come invulnerabili);
  resta `can_be_damaged` = False, che dovrebbe bastare ma non è verificato in gioco. Se si distruggono, impostare l'invulnerabilità dal pannello Dettagli.
- Le fioriere Sungold sono un prop di Fortnite (terra senza piante): credibili come fioriere in pietra, ma non sono quelle reali della piazza.
- Il personaggio boss usa le armi del tipo Ombre (nessuna opzione); il cosmetico CROMO non è verificato in gioco su una guardia Ombre (a Garibaldi l'override
  di cosmetico funziona). Con 13000 punti il boss è pensato per un gruppo.
- La scorta E è a 83 m dal boss: chi attacca dal lato E combatte prima le sue Ombre; quelle O raggiungono il boss in pochi secondi. Se si preferisce un'arena
  più raccolta, avvicinare i generatori (es. portali O01-O02 ed E01-E02).
- Gegia e Carlin sono visibili a tutti allo stesso modo (nessuna API per giocatore); il popup è uno solo per entrambi i casi di sblocco.
- Le strisce magiche del varco d'andata nella cattura fuori schermo sono bianche (vedi passo 0): da guardare in gioco.

## Correzioni dopo la prova del 28/11 sera (2026-11-28, verse-dev)
Segnalazioni dell'utente dopo la prova (sessione delle 14:14-14:32 ora locale): (1) davanti allo spawn ci sono ancora i cartelli del negozio;
(2) le Ombre sparano ancora ad altri PNG. Nessuna sessione avviata, nessun attore o asset cancellato, nessuna pubblicazione, nessun commit.
Memoria libera (FreeVirtualMemory): 0,57 GB all'inizio con il client di Fortnite ancora aperto (lavoro fermato); 8,0 GB dopo la chiusura del client
da parte dell'orchestratore; 7,05 GB alla fine.

### 1. Cartelli davanti allo spawn
**Causa vera:** le modifiche alle tavole `Negozio_Pannello_Armi/Munizioni` (spostamento a (1525/1775, −10550, −170), nascoste in gioco,
collisione spenta) esistevano **solo nella memoria dell'editor e non erano mai state salvate**. Il pacchetto dell'attore non era stato segnato
come modificato (proprietà scritte via Python senza `modify()`), quindi i salvataggi successivi lo hanno saltato; l'editor mostrava
"0 pacchetti sporchi". I file OFPA su disco (`__ExternalActors__/LasPezia_Island/0/6Q/30J77JC2BWJ3NZQ0S7I7D6.uasset` e `.../6/EH/3XNIJVGQTJZKFNIRQN0FVO.uasset`)
erano fermi alle **03:27**, con le tavole a **(1123, −9062, −170) e (1017, −9288, −170)**, cioè a 2-3 m dalle pedane di spawn (pedana 1 a
(1288, −9362)), visibili e con collisione: esattamente le due tavole "PARCO SALVADOR ALLENDE" della cattura dell'utente. La sessione usa i file
salvati, quindi le "correzioni" non arrivavano mai in gioco. Non era un problema di sessione da aggiornare: la sessione aveva le modifiche Verse
(nel registro compare "[Gianni] avviato" alle 14:32), ma su disco le tavole non erano mai cambiate.
I cartelloni blu e i pulsanti (`Negozio_Sfondo/Titolo/Cartello/Pulsante_*`) invece erano già salvati (12:56) alla posizione nuova e nascosti.

**Controllo del resto della zona:** posizione salvata confrontata con quella dell'editor per i 107 attori OFPA entro 40 m dallo spawn:
nessun'altra differenza (solo i 3 `FortPlayerStartCreative`, figli delle pedane, senza file proprio). Altre mesh `SM_Viale_PannelloParco`:
`Arte_Viale_PannelloParco` (viale, (2060, −14660), non toccato) e i tre `Noleggio_Pannello_*` del noleggio (voluti, non toccati).

**Correzione (regola §60.A di `docs/uefn_arte.md`, in una transazione, con `modify()` su attore e componenti):** i 18 attori
`Negozio_Pannello_*` (2), `Negozio_Sfondo_*` (2), `Negozio_Titolo_*` (2), `Negozio_Cartello_*` (6) e `Negozio_Pulsante_*` (6) sono stati spostati
**5000 uu più in basso** (stessa X/Y, Z originale − 5000: tavole a Z −5170, il resto fra −4980 e −4785) e nascosti in gioco; sulle tavole anche
`hidden_in_game` sui componenti mesh e collisione spenta. Componenti riallineati: **122 componenti, nessuno sopra Z −4000** (massimo −4760).
Concessori (`Negozio_Concessore_*`, usati da Gianni) e `Negozio_Manager` non toccati. Per ripristinare: Z + 5000.

**Verifica su disco dopo il salvataggio (14:36):** i 18 file OFPA contengono la posizione nuova (es. tavole (1525, −10550, −5170)) e il flag
nascosto; 0 pacchetti sporchi. **Lezione:** dopo ogni modifica via Python controllare che il pacchetto risulti sporco (`modify()` prima di
scrivere), oppure dopo il salvataggio rileggere la posizione nel file OFPA.

### 2. Le Ombre sparano ad altri PNG
**Cosa ho verificato (stato in editor e su disco):**
- I 10 Generatori di guardie (Passeggiata A/B, Mirabello, scorta e boss del faro, scorta e boss di Garibaldi, boss e 2 scorte di Verdi) sono tutti di tipo OMBRE,
  **squadra "Animali selvatici e creature"**, vista 40 m (Verdi 25 m), propagazione della consapevolezza SÌ. Il generatore **non ha** un'opzione
  "attacca solo i giocatori": le sole scelte di squadra sono INDICE SQUADRA (1-100), ANIMALI SELVATICI E CREATURE e NEUTRALE.
- Le 10 `NPCDef_Passante_*` hanno il modificatore Squadra `teamOption` = `WildlifeAndCreature`, **salvato su disco alle 12:38** (prima della prova): la modifica
  di verse-dev era arrivata in gioco. Nessun override di squadra sui Generatori di PNG (tra le loro opzioni la squadra non c'è).
  `NPC_Prova_Generatore_00` non ha definizione (non genera nessuno).
- I 16 Personaggi (`Device_Character_V2_C`: Gino, Nonna Pina, Baciccia, Nando, Gegia, Carlin, Gianni, 8 `NPC_Pop_*`, `NPC_Prova_00`) sono manichini
  animati, senza squadra né IA.
- Digest (`Fortnite.digest.verse`): nessuna API per far ignorare o dimenticare un bersaglio a una guardia (`guard_spawner_device` ha solo
  `ForceAttackTarget`; `guard_awareness_component` è in sola lettura). Il digest dice che due agenti nella **stessa squadra della collezione**
  (`fort_team_collection`) sono `Friendly`, e che "l'IA che non appartiene a una squadra amica od ostile è neutrale". La squadra della fauna può
  quindi **non far parte** della collezione, e "stessa opzione nel menu" non garantisce che guardie e passanti siano davvero alleati.
- **Conclusione:** con la sola opzione di menu non si può garantire niente, e senza una sessione non posso vedere chi viene attaccato. Il registro
  Verse della prova non contiene messaggi utili: non c'è nessuna riga `[Passante]`, perché il comportamento non stampa nulla quando funziona.

**Correzione (Verse, 0 errori, 8 avvisi di deprecazione già noti):**
- Nuovo `guard_watch.verse`, device `guard_watch_device` = **`Ombre_Sorveglianza_Manager`** (`Gioco/Nemici`, (5200, −11000, 15), Visibile in gioco NO),
  collegato ai 10 generatori (`Guards1..10`; i nomi per il registro sono in `Names`).
  - Alla comparsa di ogni guardia legge la sua **squadra reale** (`GetTeamCollection().GetTeam[Guardia]`) e la pubblica per la sessione
    (`ShadowTeamBySession`, mappa per sessione a livello di modulo). Se la squadra non è nella collezione scrive una volta
    `[Ombre] ATTENZIONE: la squadra delle guardie (...) non fa parte della collezione delle squadre`.
  - Quando una guardia si allerta per un agente che **non è un giocatore** (`AlertedEvent`), scrive
    `[Ombre] ATTENZIONE: guardia (<generatore>) allertata da un PNG non giocatore (n. N), atteggiamento AMICHEVOLE/NEUTRALE/OSTILE; ...` e prova subito
    ad aggiungere quel PNG alla squadra delle guardie. Scrive le prime 20 segnalazioni, poi una ogni 20.
- `passante_behavior.verse`: all'avvio ogni passante, in parallelo alla passeggiata, riprova ogni 5 s (fino a 10 minuti) a **entrare nella stessa squadra
  reale delle guardie** (`AddToTeam`); quando ci riesce scrive `[Passante] nella squadra delle Ombre`.
- Nessuna modifica a guardie, definizioni o geometria. Validazione: 19/19 attori toccati VALID. File copiati in `verse/Progressione/`.

### Da provare (utente)
Prima: in UEFN **termina la sessione** (o premi "Aggiorna sessione" se è aperta) e avviane una nuova, così il server riceve i file salvati.
1. Davanti allo spawn e accanto alle pedane non ci sono più tavole "PARCO SALVADOR ALLENDE" né cartelli blu del negozio, nemmeno a terra.
   (Restano, voluti, i pannelli del noleggio vicino all'acqua e quello del viale.)
2. In Piazza Garibaldi (scorta del boss) e sulla passeggiata (guardie a X 265/310 m) le Ombre non sparano ai passanti.
3. Nel registro Verse della sessione cercare:
   - `[Ombre] sorveglianza avviata: 10 generatori`;
   - `[Ombre] squadra delle guardie trovata (...)` e alcune righe `[Passante] nella squadra delle Ombre`: allineamento riuscito;
   - se invece compare `[Ombre] ATTENZIONE: la squadra delle guardie ... non fa parte della collezione`, oppure righe
     `[Ombre] ATTENZIONE: guardia ... allertata da un PNG`, **riportare quelle righe**: dicono chi viene preso di mira e con quale atteggiamento.

### Limiti noti
- L'allineamento a runtime funziona solo se la squadra delle Ombre fa parte della collezione delle squadre; non è verificabile senza sessione.
- Se non ne fa parte, le alternative sono due:
  - (a) guardie e passanti sullo stesso **INDICE SQUADRA** alto (es. 100), oltre i 32 giocatori del tutti contro tutti. Non so se in quella
    modalità gli indici dei giocatori vanno solo da 1 a 32, né se la squadra 100 esiste: da provare prima con una sola guardia.
  - (b) tenere i passanti fuori dal raggio delle guardie (oltre 40-50 m). Oggi i 7 passanti di Garibaldi sono nell'arena della scorta,
    GiardiniB è a ~10 m da Passeggiata B e Mirabello a ~17 m dalle guardie di Mirabello.
- I Personaggi (informatori) non sono stati toccati: non hanno IA né squadra.

## Missioni e armeria (2026-11-29)

Totale: 30 missioni, 44 articoli in armeria.

### File Verse (`verse/Progressione/`)
- `quest_catalog.verse`: catalogo delle missioni (`QuestCatalog()`), una riga per missione con NPC, obiettivo, premio in PILA, arma sbloccata e missione richiesta.
- `quest_manager.verse` (`quest_manager_device`): pannello di ogni NPC, accettazione/abbandono/sostituzione, avanzamento e completamento.
- `quest_points.verse` (`quest_point_device`): un punto = un volume; all'ingresso chiama `NotifyPointReached(Player, PointId)`.
- `armory_catalog.verse`: i 44 articoli del negozio di Gianni (armi per categoria, munizioni, esplosivi); `UnlockQuest` lega l'arma alla missione che la sblocca.
- `gianni_shop.verse`: popup nativo a tre livelli (7 schede, elenco degli articoli con "X " se bloccati, pagina articolo con COMPRA solo se sbloccata e con PILA sufficiente); un concessore (Item Granter) per articolo, cartelli in `Gioco/Negozio`.

### Dispositivi in editor (cartella `Gioco/Missioni`)
- `Missioni_Manager` (4600, -11000, 15): `Progression`, `GiverNonnaPina`, `GiverBachecaVerdi`; `GiverNando` (opzionale, `?character_device`) collegato a `Missioni_BachecaGaribaldi`.
- `Missioni_BachecaVerdi` + `Missioni_BachecaVerdi_Nome` (-50000, 131400, 30000): Personaggio "Solo invio evento", cartello "BACHECA DELLE MISSIONI".
- `Missioni_BachecaGaribaldi` + `Missioni_BachecaGaribaldi_Nome` (26900, -146900, 30000): copia della Bacheca di Verdi, sempre presente, a 4 m dall'arrivo del teletrasporto (non sopra); apre il pannello "BACHECA DI PIAZZA GARIBALDI" (giver `quest_giver.Nando`, nome mostrato aggiornato).
- 10 coppie `Missioni_Volume_<id>` + `Missioni_Punto_<id>` (volumi ~5,9 x 5,9 x 4 m, fontana 20,5 x 20,5 m, totem 10,2 x 10,2 m; dispositivi Verse nascosti in gioco e senza collisione):
  ponte (0, 8900), gazebo (4040, -9320), faro (67400, 32600), piccioni (59100, 5450), mirabello_pontile (400, 19050),
  garibaldi_totem (29360, -151340), garibaldi_fontana (27500, -150000), verdi_varco (56300, -11670), verdi_archi (-45300, 130300), verdi_cavea (-52200, 130000).
- `Quests` collegato in: `Boss_Faro_Manager`, `Boss_Garibaldi_Manager` (`BossId = boss_garibaldi`), `Boss_Verdi_Manager` (`BossId = boss_verdi`), `Noleggio_Gino_Manager` e in tutti i `Missioni_Punto_*`.
- Il popup di Nonna Pina (`NPC_Info_NonnaPina_Dialogo`) resta nel livello ma non e piu collegato (tolto `OnInteractedWith -> Show`): il suo dialogo e il pannello missioni. Nando torna al popup originale (`NPC_Garibaldi_Nando_Manager` con `UseQuestPanel` falso): le missioni di Garibaldi si prendono alla Bacheca di Piazza Garibaldi.

### Come aggiungere una missione
1. In `quest_catalog.verse` aggiungere una riga (`MakeGuardQuest` o simile) con id nuovo, NPC, premio, arma sbloccata (id di `armory_catalog`) e missione richiesta.
2. Missione "raggiungi un punto": usare un `PointId` esistente, oppure copiare una coppia `Missioni_Volume_*` / `Missioni_Punto_*`, cambiare `PointId`, posizione e collegare `Quests`.
3. BuildAll, nessun altro collegamento: il pannello legge il catalogo.

### Come aggiungere un'arma
1. In `armory_catalog.verse` aggiungere l'articolo (`MakeWeapon` o `armory_item{...}`) con `UnlockQuest` ("" = sempre disponibile).
2. In `gianni_shop.verse` aggiungere il campo `Granter_<Id>` e la riga `Register("<Id>", Granter_<Id>)`.
3. In editor piazzare un Item Granter con l'arma, in `Gioco/Negozio`, e collegarlo al campo. Le quantita di munizioni sono impostate sul concessore, il catalogo ha solo il prezzo (leggere 15, medie 20, cartucce 15, pesanti 25, razzi 40 PILA).

### Limiti e scelte
- "Apri casse" non e una missione: Verse non ha un evento di apertura delle casse Tiered_Chest, quindi non c'e modo di contarle.
- `Pistol_AutoHeavy` non esiste come arma: sostituita da `Pistol_Auto` (WID `WID_Pistol_Auto_Athena_UC`, percorso esplicito), sbloccata da `np3`.
- I punti dei volumi sono stati posati con trace del terreno. In piazza Garibaldi non c'e un monumento: `na1` porta alla fontana (volume allargato attorno alla vasca, prima era tutto dentro l'acqua) e `na3` al totem informativo (`garibaldi_totem`, ex `garibaldi_monumento`). Correzione del 2026-11-29 dopo la prova dell'utente.
- Nando e nascosto finche non si batte il Signore delle Ombre (e la sua zona e Verdi), quindi il suo pannello era quasi irraggiungibile. Ora `NPC_Garibaldi_Nando_Manager` ha `UseQuestPanel` falso (popup originale; `Quests` resta collegato) e le missioni di Garibaldi stanno nella Bacheca di Piazza Garibaldi, sempre presente.
- Blocco in armeria: il testo e "Sblocca: <titolo missione> (<chi la da>)", con chi = Nonna Pina, Gino, Bacheca di Piazza Garibaldi, Bacheca di Piazza Verdi (`QuestGiverShortName`).
- L'undicesimo punto di riserva e stato omesso di proposito: i punti sono 10.

### Da provare (utente)
1. Nonna Pina apre il pannello; ACCETTA np1; la riga OBIETTIVO mostra "Primi passi: ... (0/5)".
2. 5 Ombre sulla passeggiata: MISSIONE COMPLETATA, +30 PILA; da Gianni la pistola silenziata passa da BLOCCATA a COMPRA.
3. Con 2 giocatori l'eliminazione conta solo per chi elimina.
4. Da Gianni le 7 schede si scorrono; un'arma bloccata (pulsante con "X ") non si compra; con poca PILA la pagina dell'articolo dice "Ti mancano N PILA" e non mostra COMPRA.
5. Gino: MISSIONI DI GINO, gi1, noleggio del motoscafo: completata.
6. I pannelli delle missioni sono popup nativi: col controller si chiudono con CHIUDI o il tasto Indietro (vedi "Menu col popup").
7. Un giocatore con salvataggio vecchio entra senza errori; nel log compare `[Missioni]`.
8. A Piazza Garibaldi la Bacheca apre il pannello delle missioni di Garibaldi.

Nota: dal 2026-11-30 i pannelli delle missioni non usano piu widget (`ui_input_mode.All`): sono popup nativi (vedi "Menu col popup").

## Modalita prova (2026-11-29)

Invulnerabilita e munizioni di riserva ricaricate di continuo, attivabili in partita normale solo con un codice di 6 cifre.

- **Codice:** si imposta SOLO in editor, campo `SecretCode` di `ModalitaProva_Manager` (cartella `Gioco/ModalitaProva`). Non e nel codice sorgente ne nel repository. Vuoto o diverso da 6 cifre = modalita spenta.
- **Accesso:** `ModalitaProva_Pulsante`, invisibile, dentro la statua della sirena vicino allo spawn ("Osserva la sirena", tenere premuto 5 s). Apre il tastierino come popup nativo (una pagina: cifre 1-9 e 0, CANCELLA, CHIUDI; vedi "Menu col popup"); 3 codici sbagliati bloccano il tastierino di quel giocatore per 5 minuti.
- **Effetti (solo per chi ha inserito il codice, solo per la partita in corso):** `SetVulnerability(false)` e ricarica delle munizioni ogni 3 s con 5 concessori dedicati `ModalitaProva_Munizioni_*` (copie di quelli di Gianni, con "Rilascia oggetti alla posizione del giocatore" = Mai e audio spento: a inventario pieno non cade niente a terra).
- **I progressi contano** (decisione dell'utente 2026-11-30, annulla la pausa del 2026-11-29): a modalita attiva PILA, reputazione, guardie, sblocchi di zone, boss e missioni funzionano normalmente. `progression_manager.SetProgressFrozen` resta nel codice ma non e piu chiamata. Riaprendo il tastierino da attivi: DISATTIVA.
- **Jetpack scartato:** `AGID_JetPack_VR` e rifiutato dalla politica degli asset di UEFN e `STID_JetPack` non e un oggetto concedibile. `ModalitaProva_Concessore_Jetpack` cancellato il 2026-11-29 con l'OK dell'utente.
- **Volo tolto** (prova dell'utente 2026-11-29: `SetLinearVelocity` non muoveva il personaggio; UEFN non ha un dispositivo per il volo in partita normale). `ModalitaProva_Volo_Salto` cancellato il 2026-11-29 con l'OK dell'utente.
- **Da provare (utente):** munizioni senza oggetti a terra a inventario pieno, PILA e reputazione si guadagnano normalmente mentre e attiva, DISATTIVA.

## Fasci obiettivo: fascio e segnalino separati (2026-11-29)

- In partita il fascio di luce del segnalatore parte ~2 m sopra il dispositivo (in editor non si vede): i 4 `Obiettivo_Faro_*` sono interrati di 3 m e mostrano solo la particella ("Segnalatore da visualizzare" = PARTICELLA).
- Il distintivo con la distanza si disegna nel punto del dispositivo: 4 copie `Obiettivo_Distintivo_*` a 1,5 m da terra mostrano solo il DISTINTIVO, collegate ai campi facoltativi `Badge*` di `Obiettivo_Manager` (objective_beacons.verse le accende e spegne insieme ai fasci).
- Il fascio di Garibaldi sta a (1525, -11400), 5 m prima della scritta "PIAZZA GARIBALDI" (prima era a -11900, a ridosso delle strisce).

## Menu col popup (2026-11-30)
**Perche.** I menu fatti con i widget (Gino, missioni, Gianni, tastierino della modalita prova) non si usavano col controller su console: niente
cursore, quindi niente clic. Sono stati rifatti con il **popup nativo** di UEFN (`Device_PopUpDialog_V2`), che il controller sa navigare. Un solo
modulo comune (`popup_menu.verse`) gestisce una riserva di 32 popup (uno per giocatore, come il massimo dell'isola): ogni gestore descrive solo le
pagine (titolo, descrizione, pulsanti) e reagisce ai clic. Nello stesso giro: scrivania sopra la fontana di Garibaldi nascosta, pausa dei progressi
in modalita prova tolta, 10 ripari posati in Piazza Garibaldi (`docs/uefn_arte.md`).


### Ricognizione (Task 0, editor UEFN, nessuna sessione di gioco)

| Valore | Risultato |
|---|---|
| **PopupMaxButtons** | **12** (non 6). Opzione `TemplateResponseType`: valori `1 Button` ... `12 Buttons`; testi `Button1Text`..`Button12Text` (max 64 caratteri ciascuno). Il massimo e quello dell'editor: il limite lato Verse va confermato alla compilazione. |
| **IslandMaxPlayers** | **32** (`IslandSettings_0`, classe `Device_ExperienceSettings_V2_UEFN_C`, opzione `MaxPlayers` = 32; 28 valori ammessi). |
| Dismiss col tasto Indietro | Si: `BackActionBoundButton` (default `Button2`; valori `None`, `LastButton`, `Button1`..`Button12`). Esiste anche `DoNotCloseOnButtonPress` (default False: il dialogo si chiude a ogni pulsante, eccetto quello legato a Indietro). |
| Timeout | `UseDialogTimeout` (default False), `TimeoutDuration` (default 2.0, min 2, max 60, attiva solo con `UseDialogTimeout`=True), `TimerOptions` (`None` / `Countdown`). |
| Altre opzioni utili | `Title` (max 32 caratteri), `Description` (max 350 caratteri, `<cr>` = a capo, `{playername}`), `ContentAlignment` (16 valori), `AutoDisplay` (default None), `MaskBackground`, `TextBoxOpacity` 50..100, `EnabledDuringPhase`. |

Attore di prova: `TMP_Popup_Prova` (classe `Device_PopUpDialog_V2_C`, asset `/CRD_ModalDialog/SetupAssets/PID_Device_PopupDialog`), cartella Outliner `_Temp`, posizione (2000, -11600, 15). Lasciato nel livello (non cancellato). Attori nel livello: 1011 -> **1012**.

### Fontana di Garibaldi: attori nel box X 26800..28200, Y -150700..-149300, Z 30000..31500

| Attore | Classe | Visibile in gioco |
|---|---|---|
| `Missioni_Punto_garibaldi_fontana` | `VerseDevice_C` | **SI** (`VisibleInGame` = True, "Abilitato all'avvio" = True) |
| `Missioni_Volume_garibaldi_fontana` | `Device_Volume_C` | NO (`VisibleInGame` = False) |
| `Garibaldi_Fontana` | `FortStaticMeshActor` | si (mesh della fontana, voluta) |
| `Garibaldi_Fontana_Acqua` | `FortStaticMeshActor` | si (acqua della fontana, voluta) |
| `NPC_Percorso_Garibaldi_00..07` (8) | `AIPatrolPath_Device_C` | non hanno l'opzione; i percorsi si vedono solo in debug ("Mostra percorso in modalita Gioco" = NO) |
| `Garibaldi_Arredi_*`, `Garibaldi_Ritorno_StrisceMagiche` | `Actor` (gruppi di istanze, bounds ampi che si sovrappongono al box) | arredi voluti |
| `Garibaldi_Suolo`, facciate e fondali | `FortStaticMeshActor` (bounds ampi che si sovrappongono al box) | scenografia voluta |

**Attore "scrivania": `Missioni_Punto_garibaldi_fontana`** (`VerseDevice_C`, bounds ~254 x 117 x 158 uu a (27500, -150000, 30260..30418), cioe sopra la fontana; stessa classe di cui al §58 di `docs/uefn_arte.md`, il modello grigio simile a una scrivania). Per il Task 1: `VisibleInGame` -> DISABILITATO con `SetClassicDeviceOption` (non modificato qui). Cattura dall'alto (ortografica, Lit, 2400 uu): `docs/qa/uefn_fontana_garibaldi_scrivania.png`.

### Modulo comune (Task 2, `popup_menu.verse`)

**Attori** (Outliner `Gioco/Menu`, Z 15, nessuno spostato dopo la posa, salvati: 0 pacchetti sporchi; attori nel livello 1012 -> **1045**):

| Attore | Classe | Posizione | Note |
|---|---|---|---|
| `Menu_Popup_01..16` | `Device_PopUpDialog_V2_C` | X 2500..3400 (passo 60), Y -11090 | riserva, un popup per giocatore |
| `Menu_Popup_17..32` | `Device_PopUpDialog_V2_C` | X 2500..3400 (passo 60), Y -11210 | |
| `Menu_Popup_Manager` | `VerseDevice_C` (`popup_menu_device`) | (2950, -11150) | Visibile in gioco **DISABILITATO**; `Popups` = i 32 popup in ordine, `Progression` = `Progressione_Manager` |

Le icone dei popup (cubi di 76 uu) si sovrappongono un po' fra loro e al manager: e solo grafica di editor, in gioco non si vedono.
Il popup di prova `TMP_Popup_Prova` (`_Temp`) non e usato.

**Opzioni di ogni popup** (impostate con `DeviceToolset.SetClassicDeviceOption` e rilette su tutti i 32): `BackActionBoundButton` = LastButton
(il tasto Indietro del controller preme l'ultimo pulsante), `UseDialogTimeout` = True, `TimeoutDuration` = 60, `DoNotCloseOnButtonPress` = False.
Default lasciati: `AutoDisplay` None, `EnabledDuringPhase` Always, `ActivatingTeam` qualsiasi, `AllowedClass` qualsiasi (non esiste un'opzione
"visibile in gioco"; chi lo vede lo decide `Show(Player)`). Titolo, descrizione, numero e testo dei pulsanti li scrive Verse.

**Collegamento dell'array `Popups`:** `SetDeviceProperty` e `ObjectToolset.SetProperties` rifiutano un array di device classici (come gia
annotato per i generatori). Funziona da Python: per ogni popup un oggetto `popup_dialog_device` (`/CRD_ModalDialog/_Verse.popup_dialog_device`)
creato con `unreal.new_object(classe, oggetto_verse, '__verse_0x8B14B81F_Popups_<i>')`, `SavedActor` = l'attore, poi
`set_editor_property('__verse_0x8B14B81F_Popups', lista)` sull'oggetto Verse `...Progressione-popup_menu_device_0`, dentro una transazione con
`modify()`. E lo stesso formato che l'editor usa per un campo singolo (`__verse_..._GuardSpawnerPasseggiataA` con `savedActor`). Riletto con
`GetDeviceProperties` (32 elementi) e sul file OFPA salvato (32 percorsi `Device_PopUpDialog_V2_C_UAID_...`).

**Come si usa (Task 3-6):**
- Il gestore implementa `popup_menu_handler` (`OnPopupButton(Player, Index)`, `OnPopupClosed(Player)`) e ha un campo
  `@editable Menu:popup_menu_device` collegato a `Menu_Popup_Manager`.
- `Menu.ShowPage(Player, popup_page{Title := ..., Description := ..., Buttons := array{..., "CHIUDI"}}, Self)`: false se la riserva e
  esaurita (al giocatore arriva "Riprova tra poco"). Titolo tagliato a 32 byte, descrizione a 350, pulsanti a 24 e al massimo 12, senza
  spezzare le lettere accentate. **L'ultimo pulsante deve essere CHIUDI.** Se il giocatore aveva un menu di un altro gestore, quello riceve
  prima `OnPopupClosed`.
- Dopo un clic il popup si chiude da solo e arriva **solo** `OnPopupButton`: il gestore mostra la pagina successiva (`ShowPage`) o chiama
  `ClosePage(Player)` (nasconde, chiama `OnPopupClosed`, libera il gestore; il popup resta del giocatore).
- `OnPopupClosed` arriva anche per timeout (60 s), chiusura del popup senza clic e uscita del giocatore.
- `IsShowing[Player]` riesce se il giocatore ha una pagina visibile (non nell'istante fra un clic e la pagina successiva).
- Elenchi lunghi: `L := PopupListPage(Titolo, Descrizione, Etichette, NumeroPagina, HasBack)`, poi `ShowPage(Player, L.Page, Self)`.
  Pulsante `I < L.ItemCount` -> elemento `Etichette[L.FirstItem + I]`; `L.MoreIndex` -> stessa chiamata con `NumeroPagina + 1` (dall'ultima
  pagina si torna alla prima); `L.BackIndex` -> pagina precedente del gestore; `L.CloseIndex` -> `ClosePage`. Indici assenti = -1.
  Coda fissa: [ALTRI se servono altre pagine] [INDIETRO se HasBack] [CHIUDI]; per pagina 11 elementi (10 con INDIETRO), 10/9 se c'e ALTRI.
- **Clic e DismissedEvent:** il digest non dice se un clic (o un `Hide` del codice) genera anche `DismissedEvent`. Il modulo valuta un
  `DismissedEvent` dopo 0,25 s e lo conta come chiusura solo se la pagina e ancora la stessa, non ha ricevuto un clic e il codice non ha
  nascosto il popup negli ultimi 0,5 s. `TimeOutEvent` chiude subito. Da confermare in gioco (verifica dell'utente).

### Gino (Task 3, `gino_rental.verse`)
Il menu del noleggio di Gino non usa piu widget (`gino_menu`, `WatchClose`, `IsTooFar`, testi `<localizes>` e colori tolti, restano in
`shop_widgets.verse` solo per gli altri menu): e **una pagina del popup**. Parlando con Gino (`Renter.InteractedWithEvent`) si mostra,
solo a quel giocatore, la pagina costruita da `BuildPage` con il gestore unico `gino_popup_handler` (implementa `popup_menu_handler`).
Nuovo campo `@editable Menu:popup_menu_device` di `Noleggio_Gino_Manager`, collegato a `Menu_Popup_Manager` e riletto. Tolti i campi
`Greeting`, `CloseDistance`, `AutoCloseSeconds` (il popup si chiude da solo dopo 60 s); resta `MenuTitle`.
- **Titolo:** "ER NOLEGGIO DE GINO".
- **Descrizione:** "La tua PILA: N", poi una riga per mezzo "<Nome> <prezzo> PILA: <stato>" (a capo con `\n`). Nomi: Motoscafo, Tavola da
  surf, Moto da cross. Stato: "Disponibile" · "È già tuo" (ha già il mezzo) · "Tutti fuori" (nessun mezzo libero) · "Ti mancano N" (PILA insufficiente).
- **Pulsanti (5):** "<Nome> <prezzo> PILA" (es. "Motoscafo 50 PILA") oppure "RIPRENDI <Nome>" se il mezzo è già suo; poi "MISSIONI DI GINO" e "CHIUDI" (ultimo: tasto Indietro).
- **Clic su un mezzo:** `Rental.RentFor` (pagamento, avvisi, spawn, "già tuo": logica invariata). Se riesce: `Quests.NotifyRental` e il popup resta
  chiuso (si guida senza cursore). Se non riesce (PILA insufficiente o mezzi tutti in uso): RentFor avvisa e la pagina si riapre aggiornata.
- **MISSIONI DI GINO:** `ClosePage` poi `Quests.OpenFor(Player, quest_giver.Gino)` (pagina elenco delle missioni di Gino, popup).
- **CHIUDI / Indietro / timeout:** nessuna azione (`OnPopupClosed` vuoto: lo stato non è per giocatore).

### Missioni (Task 4, `quest_manager.verse`)
Tolti `quest_menu`, i widget, `WatchClose`, i testi `<localizes>`/colori e i campi `CloseDistance`/`AutoCloseSeconds`. Un solo gestore
`quest_popup_handler` per il device; lo stato per giocatore e `quest_view` (NPC, elenco o missione, pagina dell'elenco, flag `Open`
azzerato in `OnPopupClosed`, disposizione dell'ultima pagina per interpretare i clic). Nuovo `@editable Menu:popup_menu_device`
di `Missioni_Manager`, collegato a `Menu_Popup_Manager` e riletto. `OpenFor(Player, Giver)` invariato nella firma (Gino e `zone_informant`).
Logica (Accept/Abandon/Advance/Complete, `BlockReason`, `IsStale`, premi, notifiche) invariata. Nando: `NPC_Garibaldi_Nando_Manager` usa
ancora il popup di `zone_informant`; `GiverNando` (Bacheca di Garibaldi) resta opzionale.
- **Pagina elenco:** titolo = NONNA PINA / GINO / BACHECA DI PIAZZA GARIBALDI / BACHECA DI PIAZZA VERDI; descrizione = saluto
  + a capo + "Missione attiva: <titolo>" | "Missione attiva non piu disponibile" | "Nessuna missione attiva". Pulsanti: [ABBANDONA VECCHIA se la
  missione attiva non e piu nel catalogo], una per missione con segno ASCII ("OK " fatta, "> " in corso, "X " bloccata, nessuno se disponibile;
  titolo troncato in modo che il totale stia in 24), [ALTRI se non stanno in una pagina], CHIUDI (ultimo).
- **Pagina missione:** titolo = titolo della missione; descrizione = riga della missione + "Premio: +N PILA, +N rep" + stato: "Gia completata" |
  "In corso: x/y" | "Bloccata: <motivo>" | "Sostituisce: <attiva>". Pulsanti: ACCETTA (disponibile, nessuna attiva) | SOSTITUISCI (disponibile,
  un'altra attiva; un solo clic) | ABBANDONA (in corso) | nessuno (fatta, bloccata). **Ordine (correzione 2026-11-30):** INDIETRO (indice 0),
  poi l'azione (indice 1, se c'e), CHIUDI ultimo (tasto Indietro del controller). Cosi, se la selezione torna sul primo pulsante, A non abbandona.
- Dopo ACCETTA/SOSTITUISCI/ABBANDONA si ripresenta la pagina della missione aggiornata. `RefreshOpenMenu` ridisegna solo l'elenco (non la pagina
  di una missione, `View.InQuest` vero), e solo se `View.Open` e `Menu.IsShowing[Player]`.
- Gino: `NotifyRental` parte solo se il mezzo non era gia del giocatore (RIPRENDI non completa "noleggia X").
- Build Verse: 0 errori (8 avvisi preesistenti di `passante_behavior.verse`). Da verificare in gioco dall'utente (anche col controller).

### Gianni (Task 5, `gianni_shop.verse`)
Il negozio di Gianni non usa piu widget (`gianni_menu`, righe/schede/pulsanti, `WatchClose`, `IsTooFar`, testi `<localizes>`, colori e campi
`Greeting`/`CloseDistance`/`AutoCloseSeconds` tolti). Parlando con Gianni (`Shopkeeper.InteractedWithEvent`) si parte sempre dalla pagina delle schede.
Un solo gestore `gianni_popup_handler`; lo stato per giocatore e `gianni_view` (livello schede/scheda/articolo, scheda, pagina dell'elenco, articolo,
disposizione dell'ultima pagina, flag `CanBuy`). Nuovo `@editable Menu:popup_menu_device` di `Negozio_Gianni_Manager`, collegato a
`Menu_Popup_Manager` e riletto (Progression, Shopkeeper e i 44 `Granter_*` intatti). Logica di vendita e registrazione dei concessori invariate.
- **Pagina schede:** titolo "ER BARACCHIN DE GIANNI" (`ShopTitle`), descrizione "La tua PILA: N"; pulsanti: le 7 schede (PISTOLE, MITRAGLIETTE, A POMPA,
  D'ASSALTO, PRECISIONE, ESPLOSIVI, MUNIZIONI), CHIUDI.
- **Pagina scheda:** descrizione "<scheda>\nLa tua PILA: N"; un pulsante per articolo "<nome corto> <prezzo>" (prefisso "X " se bloccato; sempre <= 24
  caratteri), poi [ALTRI] INDIETRO CHIUDI (10 articoli per pagina senza ALTRI, 9 con ALTRI: D'ASSALTO ne ha 9 e sta in una pagina). Nuovo campo `ShortName` di `armory_item`
  (nome per i pulsanti, max 18 caratteri) e `ArmoryShortName(Item)`.
- **Pagina articolo:** descrizione = nome completo, "<rarita>, <prezzo> PILA", "La tua PILA: N", stato ("Sbloccata" | come sbloccarla | "Ti mancano N PILA");
  pulsanti: COMPRA (solo se sbloccata e PILA sufficiente), INDIETRO, CHIUDI. COMPRA ricontrolla sblocco e saldo al clic, paga con
  `SpendAnchorsWithTitle`, consegna con `GrantItem`, poi ripresenta la pagina dell'articolo col saldo nuovo (COMPRA sparisce se la PILA non basta piu).
- Build Verse: 0 errori (8 avvisi preesistenti di `passante_behavior.verse`). Da verificare in gioco dall'utente (anche col controller).

### Modalita prova (Task 6, `test_mode.verse`)
- **Tastierino = UNA pagina di popup nativo** (i widget non funzionano col controller su console). Titolo `CODICE`; descrizione = cifre mascherate
  (`* * _ _ _ _`) + a capo + riga di stato (vuota, `Codice non valido`); 12 pulsanti: `1`..`9`, `0`, `CANCELLA`, `CHIUDI` (CHIUDI ultimo: il tasto
  Indietro del controller lo preme).
- Ogni cifra si aggiunge e ri-mostra la pagina; alla **sesta cifra** il codice si verifica subito con `TryCode`: giusto -> il popup resta chiuso e
  parte l'attivazione (messaggio "MODALITA PROVA"); sbagliato -> cifre azzerate e pagina con `Codice non valido`; al terzo errore il tastierino si
  blocca per `LockSeconds` e la pagina diventa `Bloccato per N s` con il solo `CHIUDI` (stessa pagina se si riapre il pulsante da bloccati).
  `CANCELLA` azzera e ri-mostra.
- **Da attivi** il pulsante della sirena apre: titolo `MODALITA PROVA`, descrizione `Modalita prova attiva`, pulsanti `DISATTIVA`, `CHIUDI`.
- Stato per giocatore nel device (cifre, riga di stato, tipo di pagina: codice / attiva / bloccato); `OnPopupClosed` e l'uscita del giocatore lo
  azzerano. Le cifre digitate non restano in memoria dopo la sesta.
- Tolti `test_mode_pad`, `test_mode_digit_handler`, `test_mode_action_handler`, `MakeTestModePad` e gli `using` di UI. `Activate`, `Deactivate`,
  `RefillLoop`, `IsActive`, blocco dopo 3 errori e `SecretCode` (solo in editor) invariati; nessuna chiamata a `SetProgressFrozen`.
- Editor: `Menu` di `ModalitaProva_Manager` -> `Menu_Popup_Manager`; `AccessButton` e i 5 concessori munizioni restano collegati; `SecretCode` ancora
  di 6 cifre (verificato senza mostrarlo). Build Verse 0 errori. `shop_widgets.verse` e ancora usato (`ShopLabelText` in `popup_menu.verse`).
- Da provare (utente): codice giusto/sbagliato, 3 errori e blocco, CANCELLA, DISATTIVA, tasto Indietro del controller.

### Come aggiungere una pagina o un menu
1. Nel file Verse del gestore: `@editable Menu:popup_menu_device` e una classe che implementa `popup_menu_handler`
   (`OnPopupButton(Player, Index)`, `OnPopupClosed(Player)`); lo stato per giocatore va in una mappa azzerata da `OnPopupClosed` e dall'uscita del giocatore.
2. Una pagina e `popup_page{Title, Description, Buttons}` mostrata con `Menu.ShowPage(Player, Pagina, Self)`; **l'ultimo pulsante e sempre CHIUDI**
   (il tasto Indietro del controller preme l'ultimo). Limiti: titolo 32 byte, descrizione 350, pulsante 24 caratteri, 12 pulsanti. Per gli elenchi
   lunghi `PopupListPage` (ALTRI / INDIETRO / CHIUDI in coda).
3. Dopo un clic arriva solo `OnPopupButton`: mostrare la pagina successiva o chiamare `ClosePage(Player)`. Chi cambia pagina ricalcola lo stato al clic.
4. In editor collegare `Menu` del device del gestore a `Menu_Popup_Manager` (Outliner `Gioco/Menu`) e salvare. Non servono altri popup: la riserva e condivisa.
5. Compilare (BuildAll, 0 errori) e copiare il `.verse` in `verse/Progressione/`.

### Lista prove (per l'utente, 2026-11-30)
Il codice e compilato (0 errori) ma nessun menu e stato provato in gioco. Da fare col controller dove possibile.
1. **Menu di base.** Apri e chiudi Gino, Nonna Pina, le due Bacheche (Garibaldi e Verdi), Gianni e la sirena (tastierino). Scorri le pagine.
   Deve succedere: ogni menu si apre, si legge, si chiude, nessun blocco. Fra una pagina e l'altra puo esserci un breve lampo: e atteso (dimmi se ti disturba).
2. **Tasto Indietro del controller, su ogni menu.** Premilo in ciascuno dei menu sopra. Deve succedere: il menu si chiude e riaprendolo e pulito.
3. **Chiusura da solo.** Apri un menu e lascialo fermo 60 secondi. Deve succedere: si chiude da solo e si riapre normalmente.
4. **Due giocatori insieme.** Due giocatori aprono lo stesso menu nello stesso momento. Deve succedere: ognuno vede i propri testi (PILA, missione attiva) e i clic di uno non toccano l'altro.
5. **Uscita con menu aperto.** Un giocatore esce lasciando un menu aperto; ne entra un altro. Deve succedere: il nuovo usa tutti i menu normalmente.
6. **Negozio e noleggio.** Compra da Gianni fino a finire la PILA (10 articoli per pagina, 9 se c'e ALTRI); noleggia da Gino un mezzo e poi usa RIPRENDI. Deve succedere: la PILA scala giusta, armi e mezzi arrivano, COMPRA sparisce quando la PILA non basta piu, da Gino compare "Ti mancano N".
7. **Missioni.** Accetta una missione; con quella attiva aprine un'altra e premi SOSTITUISCI; poi ABBANDONA. Se compare ABBANDONA VECCHIA (missione attiva non piu in elenco) premilo. Deve succedere: la missione attiva cambia come scritto nella descrizione, SOSTITUISCI vale un solo clic, la pagina si aggiorna.
8. **Codice della modalita prova.** Tieni premuto 5 s sulla sirena e digita il codice col controller; poi sbagliane 3 volte; poi prova col codice giusto e infine DISATTIVA. Deve succedere: alla sesta cifra il codice si verifica da solo; dopo 3 errori compare "Bloccato per N s"; col codice giusto invulnerabilita e munizioni infinite e PILA e reputazione salgono normalmente; riaprendo da attivi c'e DISATTIVA.
9. **Fontana di Garibaldi.** Guardala da vicino. Deve succedere: niente "scrivania" grigia sopra la fontana.
10. **Ripari di Piazza Garibaldi.** Contro il Signore delle Ombre mettiti dietro gazebo e fioriere. Deve succedere: i ripari fermano i colpi e non si rompono.
12. **Menu e rinascita.** Apri un menu (es. Nonna Pina), fatti eliminare, rinasci, poi completa un obiettivo: il menu non deve riaprirsi da solo e gli altri menu devono aprirsi normalmente.
13. **RIPRENDI e missione di noleggio.** Con una missione di noleggio attiva e il mezzo gia tuo, RIPRENDI non deve completare la missione.
11. **In editor (senza avviare il gioco).** Seleziona `Menu_Popup_Manager` (Outliner `Gioco/Menu`) e guarda `Popups`. Deve succedere: 32 voci tutte valide (scritte via Python).


## Sfide (2026-11-30)
Tre sfide in cui i giocatori si confrontano **a chi fa meglio, senza colpirsi**: Morin Rush (a piedi, dal ponte al faro), Regata (motoscafo, anelli nel golfo),
Caccia alle ancore (90 s, a punti). Spec `docs/superpowers/specs/2026-11-30-sfide-design.md`. Codice in `verse/Progressione/` (`challenge_hub.verse`,
`challenge_course.verse`, `challenge_hunt.verse`). Build 0 errori; **niente provato in gioco** (lista prove in fondo).

### Dispositivi (Outliner `Gioco/Sfide`)
- **`Sfide_Hub`** (`challenge_hub_device`): il cuore comune. Tiene chi e in sfida (una sola per volta), l'orologio fisso a schermo (conto alla rovescia e tempo), premi,
  record, limite orario, protezione. Collegato a `Progressione_Manager`, `Missioni_Manager`, `Noleggio_Manager`, `ModalitaProva_Manager`. Si registra da solo in `progression_manager`.
- **`Sfide_Rush`** e **`Sfide_Regata`** (`challenge_course_device`): un percorso a tappe. Dati: `Kind`, `Title`, `StartVolume`, `Checkpoints` (volumi in ordine, l'ultimo e l'arrivo),
  `CheckpointBeacons` (stessa lunghezza e ordine), `MaxSeconds` (Rush 180, Regata 240), `RequireBoat` (Regata si). Rush: 9 tappe dal ponte al faro. Regata: 10 anelli in piedi (scala 2) nell'acqua.
- **`Sfide_Caccia`** (`challenge_hunt_device`): 30 volumi e 30 ancore `BP_Sfide_Ancora` (stesso ordine), 12 attive a caso per gara, 90 s. **Una gara alla volta** (i punti ancora sono condivisi).
- Partenze con cartello e segnalino (Rush e Regata): entrare nel volume apre la fila.

### Come funziona
- **Fila:** entrando nel volume di partenza si e iscritti; conto alla rovescia di 10 s; chi entra durante il conto corre con gli altri; chi esce prima dello zero si toglie; se escono tutti il conto si annulla.
  Da solo si corre contro il proprio record. Il conto e il tempo stanno nella riga fissa dell'orologio a schermo.
- **Requisiti:** Regata solo a bordo del motoscafo noleggiato ("Serve un motoscafo: noleggialo da Gino"); Rush e Caccia a piedi ("Questa sfida si fa a piedi: scendi dal mezzo"). Chi e gia in una sfida non entra in un'altra ("Sei gia in una sfida: finiscila prima").
- **Gara:** a ogni giocatore si mostra solo la sua prossima tappa (fascio per giocatore); tappe in ordine obbligato. Due gare di Rush o Regata possono andare in parallelo senza mescolarsi.
- **Ritiro:** tempo massimo, morte, uscita dall'isola, Regata scendere dal motoscafo, Rush e Caccia salire su un mezzo noleggiato. Nessun premio, ma la classifica degli altri resta intatta (chi esce compare "(uscito)").
- **Classifica:** mostrata solo se al via erano almeno 2. Caccia: piu ancore vince; a parita chi ha preso l'ultima prima.

### Premi e limiti
| | Rush | Regata | Caccia |
|---|---|---|---|
| Arrivo | 10 PILA | 10 PILA | 1 PILA per ancora (almeno 1) |
| 1° posto con almeno 2 arrivati | +20 PILA | +20 PILA | +20 PILA |
| Nuovo record personale | +15 PILA | +15 PILA | +15 PILA |
| Reputazione | +5 | +5 | +5 |
- Premi all'arrivo; il +20 del 1° arriva quando taglia il traguardo il 2°. Per la Caccia "arrivati" = partecipanti con almeno un'ancora.
- **Limite:** premi pieni per le prime 5 sfide concluse ogni ora (per giocatore, non salvato). Oltre: niente PILA ne reputazione (nemmeno il bonus record); il record si salva e si annuncia comunque.
- **Record:** `RushBestCs`, `RegataBestCs` (centesimi di secondo, minore e meglio) e `HuntBest` (ancore, maggiore e meglio) in fondo a `progression_data`; 0 = nessun record. `quest_manager` riceve `NotifyChallengeFinished` (per missioni future, oggi solo un Print).

### Protezione fra giocatori
- Chi e in sfida e **invulnerabile**; l'hub riapplica la protezione ogni secondo e la toglie a fine o ritiro, **solo se non e in modalita prova**.
- Se in sfida si elimina un'Ombra o un giocatore, la **gara e annullata** ("In sfida niente armi") e l'eliminazione non da premi ne avanza le missioni.

### Come aggiungere una sfida nuova (solo volumi e beacon)
Per un percorso a tappe (es. slalom in surf, cross in moto) non serve nuovo Verse:
1. Posare un `challenge_course_device` (Outliner `Gioco/Sfide/<Nome>`), `Hub` = `Sfide_Hub`.
2. Scegliere `Kind` (oggi `Rush` o `Regata`; un `Kind` nuovo richiede un campo record in fondo a `progression_data` e un ramo in `challenge_hub.verse`), `Title`, `MaxSeconds`, `RequireBoat`.
3. Posare il volume di partenza (`StartVolume`) con cartello e segnalino, un volume per tappa e un `beacon_device` per tappa (Particella, Fascio di luce, **Visibilita squadra NESSUNO**).
4. Riempire `Checkpoints` e `CheckpointBeacons` **della stessa lunghezza e nello stesso ordine**; l'ultima tappa e l'arrivo.
5. Gli array e i volumi non si scrivono con `SetDeviceProperty`: scriverli da Python come sottooggetti con `SavedActor` (come per Popups e per Rush/Regata). Poi build Verse, salvare, rileggere i collegamenti.
Per una Caccia: `AnchorVolumes` e `AnchorProps` devono avere la **stessa lunghezza** (altrimenti un'ancora non si prende mai).

### Lista prove (per l'utente, 2026-12-01)
Quando finisce una Memory Calculation compare il dialogo "versione privata": **blocca l'editor finche non lo chiudi**.
**Da fare per prime: se falliscono bloccano il resto.**
1. **Regata dal motoscafo.** Noleggia il motoscafo da Gino ed entra nel volume di partenza a bordo. Deve succedere: parte la fila e il conto. Se non succede, possibile causa: i volumi non vedono i giocatori in barca (ipotesi da verificare; in tal caso rifare la partenza).
2. **Caccia: ancore viste come oggetti.** Entra nella partenza della Caccia e guarda il log di gioco. Deve succedere: dice "30 punti ancora" (conferma che `BP_Sfide_Ancora` e visto come prop). Fuori da una caccia le ancore non devono vedersi (puo esserci un lampo al caricamento). Se dice 0: ripiego con prop nativo Fortnite.
3. **Controllo pubblicazione.** `/controllo-pubblicazione`, poi push e Memory Calculation. Deve succedere: `BP_Sfide_Ancora` (unico Blueprint utente) e accettato.

Poi le prove della spec:
4. **Da solo, Rush e Regata dall'inizio alla fine:** tempo, "NUOVO RECORD!", PILA; esci e rientra in un'altra partita: il record c'e ancora.
5. **In due:** si parte insieme, classifica 1°/2°, il primo prende il +20 quando arriva il secondo.
6. **Non si viene colpiti** in gara; **eliminare** un'Ombra o un giocatore annulla la gara e non paga.
7. **Regata senza motoscafo:** non si entra. **Scendere dal motoscafo** in gara: ritirato.
8. **Caccia:** un'ancora presa da uno sparisce anche per l'altro; a 90 s classifica; la fila resta chiusa durante la gara.
9. **Chi non partecipa** non vede tappe, fasci o anelli attivi e gioca normalmente.

Poi i casi limite:
10. **Uscita o morte a meta gara** (con due giocatori): il ritirato esce, torna vulnerabile, la classifica degli altri resta giusta.
11. **Due Rush in parallelo** (il secondo parte mentre il primo corre): ognuno ha le sue tappe e il suo tempo.
12. **Gia in sfida:** a meta Rush entra nella partenza della Caccia o della Regata: avviso "Sei gia in una sfida" e non entra.
13. **Tutti escono prima dello zero:** il conto si ferma e non parte nessuna gara.
14. **Caccia, due giocatori sulla stessa ancora insieme:** la prende uno solo.
15. **Oltre 5 sfide in un'ora:** niente PILA ne reputazione, ma record e classifica restano.
16. **Rush o Caccia salendo su un mezzo noleggiato:** ritirato.
16b. **Durante una sfida colpire un boss:** la gara si annulla, nessun premio del boss.
16c. **Da passeggero sul mezzo di un amico non si entra in Rush/Caccia** (e se si sale a gara iniziata si è ritirati).

Controlli visivi:
17. **Anelli in piedi** (scala 2): si attraversano in motoscafo? Aspetto accettabile? **Anello 03** vicino al ponte: libero? La Regata passa due volte sotto la stessa campata: nessun incrocio fastidioso con altri?
18. **Arrivo della Rush** al faro (centrato sul faro: i bordi devono essere raggiungibili) e **180 s bastano**; la Regata in 240 s.
19. **Ancore:** oro leggibile (in Workbench sembra ottone scuro) e visibili da lontano; `Volume_27` e a 22 cm dalla Tappa_03 della Rush: niente effetti strani.

### Aperti (da confermare con l'utente)
- Cancellare i 4 `LaSpezia/_Temp/TMP_Sfide_*` e la cartella `exports/sfide/SM_Sfide_Anello.fbm/` (non cancellati: serve conferma).
- Disattivare la modalita prova durante una sfida rende il giocatore vulnerabile (solo tester).
- Barche ormeggiate vicino al ponte senza collisione (il motoscafo le attraversa); boe con collisione QUERY_ONLY (non bloccano); nessun segnalino mappa per la Caccia.
