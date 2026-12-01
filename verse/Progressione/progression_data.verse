# Dati persistenti della progressione (tappa 1): Pila (i soldi, in spezzino), reputazione, sblocchi, quest.
# Il campo si chiama ancora Anchors: i campi persistable non si rinominano (i salvataggi diventerebbero illeggibili).
# Un solo record per giocatore, salvato tra una partita e l'altra.

using { /Fortnite.com/Devices }
using { /Verse.org/Simulation }

# ---------------------------------------------------------------------------
# Costanti di bilanciamento: cambiarle qui e ricompilare.
# ---------------------------------------------------------------------------

# Ricompensa per ogni guardia eliminata da un giocatore.
GuardAnchorReward<public>:int = 10
GuardReputationReward<public>:int = 25

# Soglie di reputazione dei livelli (indice 0 = Turista ... 3 = Spezzino Vero).
ReputationThresholds<public>:[]int = array{0, 500, 1500, 4000}
ReputationLevelNames<public>:[]string = array{"Turista", "Foresto", "Spezzino", "Spezzino Vero"}

# Tetti di sicurezza: tengono il record piccolo e lontano dai limiti dei dati persistenti.
MaxAnchors<public>:int = 999999
MaxReputation<public>:int = 9999999
MaxCompletedQuests<public>:int = 96
MaxQuestIdLength<public>:int = 32
MaxBossDefeats<public>:int = 999999
# Tetto dei record delle sfide (centesimi di secondo / ancore).
MaxChallengeBest<public>:int = 99999999

# Versione corrente della struttura dei dati. Va aumentata quando cambia il significato
# di un campo (i campi nuovi si aggiungono sempre con un valore predefinito).
ProgressionDataVersion<public>:int = 1

# Titoli dell'avviso centrale (testo mostrato sopra "+N PILA").
TitleGuardEliminated<public>:string = "GUARDIA ELIMINATA!"
TitleQuestCompleted<public>:string = "QUEST COMPLETATA!"
TitleBossDefeated<public>:string = "BOSS SCONFITTO!"

# Identificatori delle quest (tappa 3). Stringhe brevi, salvate in CompletedQuests.
QuestId_BenvenutoInCitta<public>:string = "benvenuto"

# ---------------------------------------------------------------------------
# Record persistente
# ---------------------------------------------------------------------------

# Regole dei dati persistenti: classe final, nessun campo var, ogni campo con un valore
# predefinito (così le versioni successive possono aggiungere campi senza perdere i salvataggi).
progression_data<public> := class<final><persistable>:
    # Letterale e non ProgressionDataVersion: un valore predefinito che legge una costante
    # di modulo crea un ciclo nel linker. Tenerlo uguale a ProgressionDataVersion.
    Version<public>:int = 1
    Anchors<public>:int = 0
    Reputation<public>:int = 0
    GaribaldiUnlocked<public>:logic = false
    CompletedQuests<public>:[]string = array{}
    GuardsEliminated<public>:int = 0
    # Tappa 4: quante volte il giocatore ha contribuito a sconfiggere il Capo delle Ombre.
    # Campo aggiunto con valore predefinito: i salvataggi precedenti restano leggibili (valgono 0).
    BossDefeats<public>:int = 0
    # 2026-11-28: Piazza Verdi sbloccata (sconfiggendo il Signore delle Ombre in Piazza Garibaldi).
    # Campo aggiunto in fondo con valore predefinito: i salvataggi precedenti restano leggibili (valgono false).
    VerdiUnlocked<public>:logic = false
    # 2026-11-29 (missioni): identificatore della missione attiva ("" = nessuna) e suo progresso.
    # Campi aggiunti in fondo con valore predefinito: i salvataggi precedenti restano leggibili.
    ActiveQuest<public>:string = ""
    ActiveQuestProgress<public>:int = 0
    # 2026-11-30 (sfide): record per sfida. Tempi in centesimi di secondo (Morin Rush, Regata), ancore (Caccia).
    # 0 = nessun record. Campi aggiunti in fondo con valore predefinito: i salvataggi precedenti restano leggibili.
    RushBestCs<public>:int = 0
    RegataBestCs<public>:int = 0
    HuntBest<public>:int = 0

# Le sfide dell'isola (usato da progression_manager e challenge.verse).
challenge_kind<public> := enum{Rush, Regata, Hunt}

# Costruisce un record con TUTTI i campi espliciti.
# NON usare un costruttore di copia <constructor> con campi "sovrascritti" nell'archetipo:
# alla prima prova le assegnazioni del costruttore (Anchors := Src.Anchors) prevalevano sui
# campi impostati prima, e il record veniva riscritto con i valori vecchi (bug 2026-11-27).
# Quando si aggiunge un campo alla classe, aggiungerlo anche qui e in tutte le chiamate.
BuildProgressionData<public>(
    InAnchors:int,
    InReputation:int,
    InGaribaldiUnlocked:logic,
    InCompletedQuests:[]string,
    InGuardsEliminated:int,
    InBossDefeats:int,
    InVerdiUnlocked:logic,
    InActiveQuest:string,
    InActiveQuestProgress:int,
    InRushBestCs:int,
    InRegataBestCs:int,
    InHuntBest:int
)<transacts>:progression_data =
    progression_data:
        Version := ProgressionDataVersion
        Anchors := InAnchors
        Reputation := InReputation
        GaribaldiUnlocked := InGaribaldiUnlocked
        CompletedQuests := InCompletedQuests
        GuardsEliminated := InGuardsEliminated
        BossDefeats := InBossDefeats
        VerdiUnlocked := InVerdiUnlocked
        ActiveQuest := InActiveQuest
        ActiveQuestProgress := InActiveQuestProgress
        RushBestCs := InRushBestCs
        RegataBestCs := InRegataBestCs
        HuntBest := InHuntBest

# La mappa persistente: una voce per giocatore, salvata automaticamente da Fortnite.
var SavedProgression:weak_map(player, progression_data) = map{}

# ---------------------------------------------------------------------------
# Accesso ai dati (usato solo dal progression_manager)
# ---------------------------------------------------------------------------

# Restituisce il record del giocatore, o un record nuovo se non ha mai giocato.
GetProgressionData<public>(Player:player)<transacts>:progression_data =
    if (Data := SavedProgression[Player]):
        Data
    else:
        progression_data{}

# Scrive il record. Fallisce se il giocatore non è più nella sessione.
SetProgressionData<public>(Player:player, Data:progression_data)<transacts><decides>:void =
    Player.IsActive[]
    set SavedProgression[Player] = Data

# Indice del livello (0-3) per un valore di reputazione.
GetReputationLevel<public>(Reputation:int)<transacts>:int =
    var Level:int = 0
    for (Index -> Threshold : ReputationThresholds, Reputation >= Threshold):
        set Level = Index
    Level

GetReputationLevelName<public>(Level:int)<transacts>:string =
    if (Name := ReputationLevelNames[Level]):
        Name
    else:
        "?"

# Soglia del livello successivo; fallisce se il giocatore è già al livello massimo.
GetNextThreshold<public>(Level:int)<transacts><decides>:int =
    ReputationThresholds[Level + 1]

ClampInt<public>(Value:int, Low:int, High:int)<computes>:int =
    if (Value < Low):
        Low
    else if (Value > High):
        High
    else:
        Value
