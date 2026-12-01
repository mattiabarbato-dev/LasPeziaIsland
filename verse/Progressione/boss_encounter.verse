# Tappa 5: device riusabile per un boss con scorta (primo uso: "IL SIGNORE DELLE OMBRE" in Piazza Garibaldi).
# Stesso schema del boss del faro (boss_faro.verse, che resta com'è):
# - comparsa: Verse imposta le statistiche di boss e scorta, poi abilita i due Generatori di guardie;
# - lista dei danneggiatori per ogni "vita" del boss;
# - alla sconfitta premio (PILA, reputazione, arma) a tutti quelli della lista ancora in partita, una volta sola;
# - boss e scorta spariscono e ricompaiono dopo RespawnSeconds, con avviso.
# Differenze rispetto al faro: tutto si configura dalle proprietà @editable (statistiche, premio, testi),
# le statistiche della scorta le imposta Verse, nessuno sblocco di zona, avvisi solo a chi può raggiungere il boss
# (opzione AnnounceOnlyIfGaribaldiUnlocked).
# Tappa 6 (2026-11-28): secondo uso "LA REGINA DEGLI SPECCHI" in Piazza Verdi. Aggiunti la seconda scorta facoltativa
# (EscortSpawner2 + UseEscortSpawner2) e la zona degli avvisi (AnnounceZone); con i valori predefiniti il boss di
# Garibaldi si comporta come prima.
#
# API verificate nel digest (Fortnite.digest.verse): guard_spawner_device (Enable, Disable, Reset, Spawn, SpawnedEvent,
# DamagedEvent, EliminatedEvent, var InitialHealth/MaxHealth/InitialShield/MaxShield/Accuracy/VisibilityRange/
# ShowHealthBar/Invincible), item_granter_device.GrantItem(Agent).

using { /Fortnite.com/Devices }
using { /Verse.org/Simulation }
using { /UnrealEngine.com/Temporary/Diagnostics }

boss_encounter_device<public> := class(creative_device):

    @editable
    Progression:progression_manager = progression_manager{}
    # Missioni: ricevono la sconfitta del boss (id in BossId). Collegato in editor.
    @editable
    Quests:quest_manager_device = quest_manager_device{}
    # Id del boss per le missioni ("boss_garibaldi", "boss_verdi"); vuoto = nessuna notifica.
    @editable
    BossId:string = ""

    # Generatore del boss: 1 guardia, NON collegato al progression_manager (niente premio da guardia in doppio).
    @editable
    BossSpawner:guard_spawner_device = guard_spawner_device{}
    # Scorta: collegata anche al progression_manager (premio normale da guardia).
    @editable
    EscortSpawner:guard_spawner_device = guard_spawner_device{}
    # Tappa 6 (2026-11-28): seconda scorta facoltativa (es. Piazza Verdi: un generatore per filare di portali).
    # Usata solo se UseEscortSpawner2 è vero; come la prima va collegata anche al progression_manager.
    @editable
    EscortSpawner2:guard_spawner_device = guard_spawner_device{}
    @editable
    UseEscortSpawner2:logic = false
    # Concessore dell'arma (Ricezione: giocatore attivatore, Comportamento: TIENI TUTTO).
    @editable
    RewardGranter:item_granter_device = item_granter_device{}

    # Statistiche, applicate da Verse prima di ogni comparsa. Limiti in Verse: salute 1-10000, scudo 1-10000.
    @editable
    BossHealth:float = 10000.0
    @editable
    BossShield:float = 1000.0
    @editable
    EscortMaxHealth:float = 300.0
    @editable
    EscortMaxShield:float = 150.0
    # Distanza di vista (cm) quando sono ignari; una volta allertati vedono ovunque.
    @editable
    VisibilityRange:float = 4000.0

    # Premio per ogni giocatore che ha danneggiato il boss.
    @editable
    AnchorReward:int = 1000
    @editable
    ReputationReward:int = 1000
    # Secondi fra la sconfitta e la ricomparsa di boss e scorta.
    @editable
    RespawnSeconds:float = 120.0

    # Se vero, gli avvisi "è tornato" e "è stato sconfitto" vanno solo a chi ha sbloccato Piazza Garibaldi
    # (gli altri non possono ancora arrivarci).
    @editable
    AnnounceOnlyIfGaribaldiUnlocked:logic = true
    # Tappa 6: la zona che bisogna aver sbloccato per ricevere gli avvisi (il nome dell'opzione sopra è rimasto
    # quello storico per non perdere le impostazioni già salvate; Garibaldi = comportamento di prima).
    @editable
    AnnounceZone:unlock_zone = unlock_zone.Garibaldi

    # Testi (regole Epic: "sconfiggere", mai "uccidere"). Titoli brevi: l'avviso centrale è su una riga.
    @editable
    LogTag:string = "BossGaribaldi"
    @editable
    PlaceName:string = "Piazza Garibaldi"
    @editable
    ReturnedTitle:string = "IL SIGNORE DELLE OMBRE È TORNATO"
    @editable
    ReturnedLine:string = "Sconfiggilo in Piazza Garibaldi: 1000 PILA, 1000 rep e un'arma leggendaria"
    @editable
    DefeatedTitle:string = "IL SIGNORE DELLE OMBRE È STATO SCONFITTO"
    @editable
    RewardTitle:string = "ARMA LEGGENDARIA"
    @editable
    RewardLine:string = "Il fucile d'assalto del Signore delle Ombre è tuo"
    # 2026-11-28: se vero, la sconfitta sblocca Piazza Verdi (per giocatore, campo persistente VerdiUnlocked) per chi è premiato.
    @editable
    UnlocksVerdi:logic = false
    @editable
    UnlockTitle:string = "PIAZZA VERDI SBLOCCATA"
    @editable
    UnlockLine:string = "Parla con Nando, qui in piazza: ti spiega come arrivarci"

    # Stato della "vita" corrente del boss.
    var BossLife:int = 0
    var BossAlive:logic = false
    # Giocatori che hanno danneggiato il boss, con il numero della vita in cui l'hanno fatto (2026-11-29: prima era
    # [player]logic e si azzerava solo alla comparsa; ora si premia solo chi ha la vita giusta e la lista si svuota
    # anche alla sconfitta, così un danno di una vita vecchia non fa mai prendere il premio della successiva).
    var Damagers:[player]int = map{}

    # Ritardo (s) dei messaggi che seguono l'avviso del premio (l'avviso centrale è uno solo e dura ~1,9 s).
    FollowUpDelay:float = 2.4

    OnBegin<override>()<suspends>:void =
        BossSpawner.SpawnedEvent.Subscribe(OnBossSpawned)
        BossSpawner.DamagedEvent.Subscribe(OnBossDamaged)
        BossSpawner.EliminatedEvent.Subscribe(OnBossEliminated)
        Print("[{LogTag}] avviato: boss {BossHealth} salute + {BossShield} scudo, scorta {EscortMaxHealth} + {EscortMaxShield}, premio {AnchorReward} PILA + {ReputationReward} rep, ricomparsa {RespawnSeconds} s")
        StartBoss()

    # -----------------------------------------------------------------------
    # Comparsa e ricomparsa
    # -----------------------------------------------------------------------

    ApplyStats():void =
        # Valgono per le guardie generate da qui in poi (digest: "Changing properties will only affect newly spawned guards").
        set BossSpawner.MaxHealth = BossHealth
        set BossSpawner.InitialHealth = BossHealth
        set BossSpawner.MaxShield = BossShield
        set BossSpawner.InitialShield = BossShield
        set BossSpawner.Accuracy = guard_spawner_accuracy.VeryHigh
        set BossSpawner.VisibilityRange = VisibilityRange
        set BossSpawner.ShowHealthBar = true
        set BossSpawner.Invincible = false
        for (Escort : EscortSpawners()):
            set Escort.MaxHealth = EscortMaxHealth
            set Escort.InitialHealth = EscortMaxHealth
            set Escort.MaxShield = EscortMaxShield
            set Escort.InitialShield = EscortMaxShield
            set Escort.Accuracy = guard_spawner_accuracy.VeryHigh
            set Escort.VisibilityRange = VisibilityRange
            set Escort.ShowHealthBar = true
            set Escort.Invincible = false

    # Generatori della scorta in uso (la seconda solo se attivata).
    # <transacts>: l'intestazione di un `for` è un contesto che può fallire e non ammette funzioni <no_rollback>
    # (l'effetto predefinito delle funzioni senza specificatori): errore 3512.
    EscortSpawners()<transacts>:[]guard_spawner_device =
        if (UseEscortSpawner2?) then array{EscortSpawner, EscortSpawner2} else array{EscortSpawner}

    # Generatori disabilitati all'avvio in editor: li abilita solo Verse, dopo aver impostato le statistiche.
    StartBoss():void =
        # Lista vuota prima di ogni comparsa (oltre che alla comparsa e alla sconfitta).
        set Damagers = map{}
        ApplyStats()
        for (Escort : EscortSpawners()):
            Escort.Enable()
        # Il limite totale del boss è 1: Reset riapre la generazione dopo una sconfitta.
        BossSpawner.Reset()
        BossSpawner.Enable()
        BossSpawner.Spawn()
        spawn{ CheckBossAppeared(BossLife) }

    # Se dopo qualche secondo il boss non è comparso (es. punto occupato), ritenta e lo scrive nel registro.
    CheckBossAppeared(LifeBefore:int)<suspends>:void =
        Sleep(5.0)
        if (BossLife = LifeBefore, not BossAlive?):
            Print("[{LogTag}] ATTENZIONE: il boss non è comparso entro 5 s, nuovo tentativo")
            BossSpawner.Reset()
            BossSpawner.Spawn()

    OnBossSpawned(Guard:agent):void =
        set BossLife += 1
        set BossAlive = true
        set Damagers = map{}
        Print("[{LogTag}] comparso (vita n. {BossLife})")
        # Alla prima comparsa (inizio partita) niente avviso: i giocatori stanno ancora entrando.
        if (BossLife > 1):
            for (Player : GetPlayspace().GetPlayers(), CanReach[Player]):
                Progression.ShowMessage(Player, ReturnedTitle, ReturnedLine)

    RespawnAfterDelay(Life:int)<suspends>:void =
        Print("[{LogTag}] ricomparsa fra {RespawnSeconds} s")
        Sleep(RespawnSeconds)
        if (BossLife = Life, not BossAlive?):
            StartBoss()

    # Riesce se il giocatore può raggiungere il boss (o se l'opzione è spenta). Legge soltanto: si può usare nei `for`.
    CanReach(Player:player)<transacts><decides>:void =
        (not AnnounceOnlyIfGaribaldiUnlocked?) or IsZoneUnlocked[Progression, Player, AnnounceZone]

    RespawnLine()<transacts>:string =
        if (Minutes := Floor[RespawnSeconds / 60.0], Minutes >= 1):
            "Tornerà in {PlaceName} tra {Minutes} minuti"
        else:
            "Tornerà in {PlaceName} tra poco"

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
                Print("[{LogTag}] danno da {Progression.PlayerTag(Player)} (vita n. {BossLife}, {Damagers.Length} giocatori in lista)")

    OnBossEliminated(Result:device_ai_interaction_result):void =
        # Una sola volta per vita: un secondo evento per la stessa vita viene ignorato.
        if (not BossAlive?):
            return
        set BossAlive = false
        Life := BossLife
        # Chi ha dato il colpo finale è sempre fra i premiati.
        # Se era in sfida la gara si annulla e non e premiato.
        var FinisherInChallenge:logic = false
        if (Agent := Result.Source?, Finisher := player[Agent]):
            set FinisherInChallenge = Progression.VoidChallengeIfIn(Finisher)
            if (not FinisherInChallenge?, not Fought[Finisher, Life]):
                if (set Damagers[Finisher] = Life) {}
        var Rewarded:int = 0
        for (Player -> DamageLife : Damagers, DamageLife = Life, Player.IsActive[]):
            RewardPlayer(Player)
            set Rewarded += 1
        Print("[{LogTag}] sconfitto (vita n. {Life}): {Rewarded} giocatori premiati")
        # Avviso per chi non ha partecipato (e può raggiungere il boss).
        for (Player : GetPlayspace().GetPlayers(), not Fought[Player, Life], CanReach[Player]):
            Progression.ShowMessage(Player, DefeatedTitle, RespawnLine())
        set Damagers = map{}
        # La scorta si ritira insieme al capo (Rimuovi le guardie alla disattivazione: SÌ).
        BossSpawner.Disable()
        for (Escort : EscortSpawners()):
            Escort.Disable()
        spawn{ RespawnAfterDelay(Life) }

    RewardPlayer(Player:player):void =
        Progression.AddRewardWithTitle(Player, AnchorReward, ReputationReward, TitleBossDefeated)
        RewardGranter.GrantItem(Player)
        if (BossId.Length > 0):
            Quests.NotifyBossDefeated(Player, BossId)
        FirstUnlock:logic = if (UnlocksVerdi?) then Progression.UnlockVerdi(Player) else false
        Print("[{LogTag}] premiato {Progression.PlayerTag(Player)}: +{AnchorReward} PILA, +{ReputationReward} rep, arma, sblocco Verdi {if (FirstUnlock?) then "NUOVO" else "no o già fatto"}")
        spawn{ FollowUpMessage(Player, FirstUnlock) }

    # Messaggio in coda all'avviso del premio (l'avviso centrale è uno solo).
    # Con la coda degli avvisi (progression_hud) i messaggi non si sovrappongono: il ritardo serve solo a farli arrivare dopo il premio.
    FollowUpMessage(Player:player, FirstUnlock:logic)<suspends>:void =
        Sleep(FollowUpDelay)
        if (Player.IsActive[]):
            Progression.ShowMessage(Player, RewardTitle, RewardLine)
            if (FirstUnlock?):
                Progression.ShowMessage(Player, UnlockTitle, UnlockLine)