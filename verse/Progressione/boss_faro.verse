# Tappa 4: il boss del faro ("IL CAPO DELLE OMBRE") e lo sblocco di Piazza Garibaldi per giocatore.
# - Il boss è una guardia speciale (Generatore di guardie dedicato, 1 guardia) sulla testata del ramo 2 del
#   Molo Italia, con una scorta di 3 Ombre (secondo generatore, premio normale da guardia tramite progression_manager).
# - Alla sconfitta: premio a TUTTI i giocatori che hanno danneggiato il boss in quella sua "vita" (una volta sola),
#   +1 al contatore persistente BossDefeats e sblocco di Piazza Garibaldi. Poi il boss e la scorta spariscono
#   e ricompaiono dopo BossRespawnSeconds.
# - Accesso alla piazza: i teletrasporti d'andata sono disabilitati (fase NESSUNA in editor + Disable qui);
#   un volume sulle fenditure decide: sbloccato -> Teleport verso l'arrivo in piazza, altrimenti messaggio.
#
# API verificate nel digest (Fortnite.digest.verse): guard_spawner_device (Enable, Disable, Reset, Spawn,
# SpawnedEvent, DamagedEvent, EliminatedEvent, var InitialHealth/MaxHealth/InitialShield/MaxShield/Accuracy/
# VisibilityRange/ShowHealthBar), item_granter_device.GrantItem(Agent), teleporter_device (Disable, Teleport(Agent)),
# volume_device.AgentEntersEvent; GetSimulationElapsedTime e Floor in Verse.digest.verse.

using { /Fortnite.com/Devices }
using { /Verse.org/Simulation }
using { /UnrealEngine.com/Temporary/Diagnostics }

# ---------------------------------------------------------------------------
# Costanti (si cambiano qui e si ricompila)
# ---------------------------------------------------------------------------

# Premio per ogni giocatore che ha danneggiato il boss.
BossAnchorReward<public>:int = 500
BossReputationReward<public>:int = 500

# Secondi fra la sconfitta del boss e la sua ricomparsa (boss e scorta).
BossRespawnSeconds<public>:float = 120.0

# Statistiche del boss, applicate da Verse prima di ogni comparsa. Limiti del device: salute 1-10000,
# scudo 0-1000 (opzioni) / 1-10000 (Verse). Valori scelti: "molto alti" ma battibili in 2-3 giocatori;
# per il massimo assoluto mettere 10000.0 e 1000.0.
BossMaxHealth<public>:float = 4000.0
BossMaxShield<public>:float = 1000.0
# Distanza di vista (cm) quando è ignaro; una volta allertato vede ovunque (SOLO SE IGNARA).
BossVisibilityRange<public>:float = 4000.0

# Pausa minima (s) fra due messaggi "STRADA CHIUSA" allo stesso giocatore.
GateMessageCooldown<public>:float = 5.0
# Ritardo (s) dei messaggi che seguono l'avviso del premio (l'avviso centrale è uno solo e dura ~1,9 s).
BossFollowUpDelay:float = 2.4

# Testi (regole Epic: "sconfiggere", mai "uccidere").
BossName<public>:string = "IL CAPO DELLE OMBRE"
BossReturnedTitle:string = "IL CAPO DELLE OMBRE È TORNATO AL FARO"
BossReturnedLine:string = "Sconfiggilo sul Molo Italia: PILA, reputazione e un'arma epica"
BossDefeatedTitle:string = "IL CAPO DELLE OMBRE È STATO SCONFITTO"
GaribaldiUnlockedTitle:string = "PIAZZA GARIBALDI SBLOCCATA"
GaribaldiUnlockedLine:string = "Attraversa le strisce dorate vicino allo spawn, sul lato città"
GateClosedTitle:string = "STRADA CHIUSA"
GateClosedLine:string = "Sconfiggi il Capo delle Ombre al faro del Molo Italia"
BossRewardTitle:string = "ARMA EPICA"
BossRewardLine:string = "Il fucile d'assalto del Capo delle Ombre è tuo"

BossRespawnLine()<transacts>:string =
    if (Minutes := Floor[BossRespawnSeconds / 60.0], Minutes >= 1):
        "Tornerà al faro tra {Minutes} minuti"
    else:
        "Tornerà al faro tra poco"

# ---------------------------------------------------------------------------
# Device del boss (un solo esemplare nel livello)
# ---------------------------------------------------------------------------
boss_faro_device<public> := class(creative_device):

    @editable
    Progression:progression_manager = progression_manager{}
    # Missioni: riceve "boss_faro" sconfitto (registra l'arma del boss e fa avanzare la missione). Collegato in editor.
    @editable
    Quests:quest_manager_device = quest_manager_device{}

    # Generatore del boss: 1 guardia, NON collegato al progression_manager (niente premio da guardia in doppio).
    @editable
    BossSpawner:guard_spawner_device = guard_spawner_device{}
    # Scorta: collegata anche al progression_manager (GuardSpawnerBossEscort) per il premio normale da guardia.
    @editable
    EscortSpawner:guard_spawner_device = guard_spawner_device{}
    # Concessore dell'arma rara/epica (Ricezione: giocatore attivatore, Comportamento: TIENI TUTTO).
    @editable
    RewardGranter:item_granter_device = item_granter_device{}

    # Sblocco di Piazza Garibaldi.
    @editable
    GateVolume:volume_device = volume_device{}
    @editable
    ArrivalTeleporter:teleporter_device = teleporter_device{}
    # I due teletrasporti d'andata originali: restano piazzati ma disabilitati.
    @editable
    OldGateTeleporter0:teleporter_device = teleporter_device{}
    @editable
    OldGateTeleporter1:teleporter_device = teleporter_device{}

    # Stato della "vita" corrente del boss.
    var BossLife:int = 0
    var BossAlive:logic = false
    # Giocatori che hanno danneggiato il boss, con il numero della vita in cui l'hanno fatto (2026-11-29: prima era
    # [player]logic e si azzerava solo alla comparsa; ora si premia solo chi ha la vita giusta e la lista si svuota
    # anche alla sconfitta, così un danno di una vita vecchia non fa mai prendere il premio della successiva).
    var Damagers:[player]int = map{}
    # Ultimo messaggio "STRADA CHIUSA" per giocatore (tempo di simulazione).
    var LastGateMessage:[player]float = map{}

    OnBegin<override>()<suspends>:void =
        # Cintura e bretelle: in editor la fase dei teletrasporti d'andata è già NESSUNA.
        OldGateTeleporter0.Disable()
        OldGateTeleporter1.Disable()
        BossSpawner.SpawnedEvent.Subscribe(OnBossSpawned)
        BossSpawner.DamagedEvent.Subscribe(OnBossDamaged)
        BossSpawner.EliminatedEvent.Subscribe(OnBossEliminated)
        GateVolume.AgentEntersEvent.Subscribe(OnGateEntered)
        Print("[Boss] avviato: boss {BossMaxHealth} salute + {BossMaxShield} scudo, ricomparsa {BossRespawnSeconds} s, varco di Garibaldi controllato da Verse")
        StartBoss()

    # -----------------------------------------------------------------------
    # Comparsa e ricomparsa
    # -----------------------------------------------------------------------

    ApplyBossStats():void =
        # Valgono per le guardie generate da qui in poi (digest: "Changing properties will only affect newly spawned guards").
        set BossSpawner.MaxHealth = BossMaxHealth
        set BossSpawner.InitialHealth = BossMaxHealth
        set BossSpawner.MaxShield = BossMaxShield
        set BossSpawner.InitialShield = BossMaxShield
        set BossSpawner.Accuracy = guard_spawner_accuracy.VeryHigh
        set BossSpawner.VisibilityRange = BossVisibilityRange
        set BossSpawner.ShowHealthBar = true
        set BossSpawner.Invincible = false

    # Generatori disabilitati all'avvio in editor: li abilita solo Verse, dopo aver impostato le statistiche.
    StartBoss():void =
        # Lista vuota prima di ogni comparsa (oltre che alla comparsa e alla sconfitta).
        set Damagers = map{}
        ApplyBossStats()
        EscortSpawner.Enable()
        # Il limite totale del boss è 1: Reset riapre la generazione dopo una sconfitta.
        BossSpawner.Reset()
        BossSpawner.Enable()
        BossSpawner.Spawn()
        spawn{ CheckBossAppeared(BossLife) }

    # Se dopo qualche secondo il boss non è comparso (es. punto occupato), ritenta e lo scrive nel registro.
    CheckBossAppeared(LifeBefore:int)<suspends>:void =
        Sleep(5.0)
        if (BossLife = LifeBefore, not BossAlive?):
            Print("[Boss] ATTENZIONE: il boss non è comparso entro 5 s, nuovo tentativo")
            BossSpawner.Reset()
            BossSpawner.Spawn()

    OnBossSpawned(Guard:agent):void =
        set BossLife += 1
        set BossAlive = true
        set Damagers = map{}
        Print("[Boss] comparso (vita n. {BossLife})")
        # Alla prima comparsa (inizio partita) niente avviso: i giocatori stanno ancora entrando.
        if (BossLife > 1):
            for (Player : GetPlayspace().GetPlayers()):
                Progression.ShowMessage(Player, BossReturnedTitle, BossReturnedLine)

    RespawnAfterDelay(Life:int)<suspends>:void =
        Print("[Boss] ricomparsa fra {BossRespawnSeconds} s")
        Sleep(BossRespawnSeconds)
        if (BossLife = Life, not BossAlive?):
            StartBoss()

    # -----------------------------------------------------------------------
    # Danni e sconfitta
    # -----------------------------------------------------------------------

    # Riesce se il giocatore ha danneggiato il boss nella vita Life.
    Fought(Player:player, Life:int)<transacts><decides>:void =
        Damagers[Player] = Life

    OnBossDamaged(Result:device_ai_interaction_result):void =
        if (BossAlive?, Agent := Result.Source?, Player := player[Agent]):
            # In sfida niente armi: gara annullata e nessun premio del boss (il danno non si registra).
            Voided := Progression.VoidChallengeIfIn(Player)
            if (Voided?):
                return
            if (Fought[Player, BossLife]):
                return
            if (set Damagers[Player] = BossLife):
                Print("[Boss] danno da {Progression.PlayerTag(Player)} (vita n. {BossLife}, {Damagers.Length} giocatori in lista)")

    OnBossEliminated(Result:device_ai_interaction_result):void =
        # Una sola volta per vita: un secondo evento per la stessa vita viene ignorato.
        if (not BossAlive?):
            return
        set BossAlive = false
        Life := BossLife
        # Chi ha dato il colpo finale è sempre fra i premiati (anche se il suo danno non fosse arrivato prima).
        # Se era in sfida la gara si annulla e non e premiato.
        var KillerInChallenge:logic = false
        if (Agent := Result.Source?, Killer := player[Agent]):
            set KillerInChallenge = Progression.VoidChallengeIfIn(Killer)
            if (not KillerInChallenge?, not Fought[Killer, Life]):
                if (set Damagers[Killer] = Life) {}
        var Rewarded:int = 0
        for (Player -> DamageLife : Damagers, DamageLife = Life, Player.IsActive[]):
            RewardPlayer(Player)
            set Rewarded += 1
        Print("[Boss] sconfitto (vita n. {Life}): {Rewarded} giocatori premiati")
        # Avviso per chi non ha partecipato.
        for (Player : GetPlayspace().GetPlayers(), not Fought[Player, Life]):
            Progression.ShowMessage(Player, BossDefeatedTitle, BossRespawnLine())
        set Damagers = map{}
        # La scorta si ritira insieme al capo (Rimuovi le guardie alla disattivazione: SÌ).
        BossSpawner.Disable()
        EscortSpawner.Disable()
        spawn{ RespawnAfterDelay(Life) }

    RewardPlayer(Player:player):void =
        Total := Progression.RecordBossDefeat(Player)
        Progression.AddRewardWithTitle(Player, BossAnchorReward, BossReputationReward, TitleBossDefeated)
        RewardGranter.GrantItem(Player)
        Quests.NotifyBossDefeated(Player, "boss_faro")
        FirstUnlock := Progression.UnlockGaribaldi(Player)
        Print("[Boss] premiato {Progression.PlayerTag(Player)}: +{BossAnchorReward} PILA, +{BossReputationReward} rep, arma, boss sconfitti {Total}, sblocco Garibaldi {if (FirstUnlock?) then "NUOVO" else "già fatto"}")
        spawn{ FollowUpMessages(Player, FirstUnlock) }

    # Messaggi in coda all'avviso del premio (l'avviso centrale è uno solo: si aspettano ~2,4 s per ciascuno).
    FollowUpMessages(Player:player, FirstUnlock:logic)<suspends>:void =
        Sleep(BossFollowUpDelay)
        if (not Player.IsActive[]):
            return
        Progression.ShowMessage(Player, BossRewardTitle, BossRewardLine)
        if (FirstUnlock?):
            Sleep(BossFollowUpDelay)
            if (Player.IsActive[]):
                Progression.ShowMessage(Player, GaribaldiUnlockedTitle, GaribaldiUnlockedLine)

    # -----------------------------------------------------------------------
    # Varco di Piazza Garibaldi
    # -----------------------------------------------------------------------

    OnGateEntered(Agent:agent):void =
        if (Player := player[Agent]):
            if (Progression.IsGaribaldiUnlocked[Player]):
                Print("[Boss] teletrasporto a Garibaldi CONCESSO a {Progression.PlayerTag(Player)}")
                ArrivalTeleporter.Teleport(Player)
            else:
                Now := GetSimulationElapsedTime()
                LastShown := if (L := LastGateMessage[Player]) then L else -1000.0
                if (Now - LastShown >= GateMessageCooldown):
                    if (set LastGateMessage[Player] = Now) {}
                    Print("[Boss] teletrasporto a Garibaldi NEGATO a {Progression.PlayerTag(Player)} (piazza non sbloccata)")
                    Progression.ShowMessage(Player, GateClosedTitle, GateClosedLine)