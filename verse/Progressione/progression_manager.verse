# Device centrale della progressione (tappa 1).
# - carica i dati persistenti di ogni giocatore e mostra il pannello a schermo;
# - premia chi elimina una guardia dei Generatori collegati;
# - espone le funzioni che useranno le tappe 2-4 (noleggio, quest, boss).

using { /Fortnite.com/Devices }
using { /Verse.org/Simulation }
using { /UnrealEngine.com/Temporary/Diagnostics }

# Obiettivo nel pannello (2026-11-29): guardie da eliminare prima del boss del faro, reputazione di "Spezzino Vero".
ObjectiveGuardsNeeded<public>:int = 5
ObjectiveFinalReputation<public>:int = 4000

# Zona del generatore che ha prodotto la guardia eliminata (per le missioni).
guard_zone<public> := enum:
    Passeggiata
    Mirabello
    Faro
    Garibaldi
    Verdi
    Notte

# Gestore per generatore: porta con se la zona (Verse non ha chiusure con parametri nelle iscrizioni).
guard_zone_handler := class:
    Owner:progression_manager
    Zone:guard_zone
    OnEliminated(Result:device_ai_interaction_result):void = Owner.HandleGuardEliminated(Result, Zone)

progression_manager<public> := class(creative_device):

    # Generatori di guardie che danno la ricompensa. Tre campi singoli invece di un array:
    # lo strumento MCP di UEFN non riesce a scrivere array di riferimenti a device.
    @editable
    GuardSpawnerPasseggiataA:guard_spawner_device = guard_spawner_device{}
    @editable
    GuardSpawnerPasseggiataB:guard_spawner_device = guard_spawner_device{}
    @editable
    GuardSpawnerMirabello:guard_spawner_device = guard_spawner_device{}
    # Tappa 4: la scorta del Capo delle Ombre (premio normale da guardia). Il generatore del boss
    # NON va collegato qui: il suo premio lo dà boss_faro_device (niente premio doppio).
    @editable
    GuardSpawnerBossEscort:guard_spawner_device = guard_spawner_device{}
    # Tappa 5: la scorta del Signore delle Ombre in Piazza Garibaldi (premio normale da guardia).
    # Anche qui il generatore del boss NON va collegato: il suo premio lo dà boss_encounter_device.
    @editable
    GuardSpawnerGaribaldiEscort:guard_spawner_device = guard_spawner_device{}
    # Tappa 6: le due scorte della Regina degli Specchi in Piazza Verdi (filari O ed E dei portali).
    @editable
    GuardSpawnerVerdiEscortO:guard_spawner_device = guard_spawner_device{}
    @editable
    GuardSpawnerVerdiEscortE:guard_spawner_device = guard_spawner_device{}
    # Altri generatori futuri: si aggiungono qui dal pannello Dettagli.
    @editable
    ExtraGuardSpawners:[]guard_spawner_device = array{}

    # Posizione del pannello sullo schermo (0-1). Predefinito: lato sinistro, sotto la lista del gruppo,
    # lontano dalla barra della vita (in basso a sinistra) e dalla minimappa (in alto a destra).
    @editable
    HudAnchorX:float = 0.012
    @editable
    HudAnchorY:float = 0.30

    # Segnalato quando un giocatore sale di livello: (giocatore, nuovo indice di livello 1-3).
    # Servirà per i premi di livello (tappa 2: sconto noleggio, ecc.).
    LevelUpEvent<public>:event(tuple(player, int)) = event(tuple(player, int)){}
    # Segnalato quando l'obiettivo di un giocatore va ricalcolato (ingresso o dati salvati cambiati): objective_beacons.verse.
    ObjectiveChangedEvent<public>:event(player) = event(player){}
    # Segnalato dopo la ricompensa di una guardia eliminata da un giocatore: (giocatore, zona del generatore).
    GuardEliminatedEvent<public>:event(tuple(player, guard_zone)) = event(tuple(player, guard_zone)){}

    var Huds:[player]progression_hud = map{}
    # Riga obiettivo della missione attiva per giocatore (solo in memoria, non salvata).
    var QuestObjectives:[player]string = map{}
    # Contatore di sessione delle eliminazioni ricevute (solo per il registro).
    var EliminationCount:int = 0
    # Modalita prova (test_mode.verse): giocatori con i progressi in pausa. Solo in memoria, si azzera uscendo.
    var FrozenPlayers:[player]logic = map{}
    # Hub delle sfide (challenge_hub.verse), registrato dall'hub stesso in OnBegin: cosi non serve un riferimento
    # @editable circolare fra i due dispositivi. Vuoto = nessuna sfida sull'isola.
    var ChallengeHub:?challenge_hub_device = false

    RegisterChallengeHub<public>(Hub:challenge_hub_device):void =
        set ChallengeHub = option{Hub}

    # Riesce se Player sta partecipando a una sfida.
    IsInChallenge<public>(Player:player)<transacts><decides>:void =
        Hub := ChallengeHub?
        Hub.IsInChallenge[Player]

    # Se Player e in sfida annulla la gara (niente armi in sfida) e restituisce true; altrimenti false.
    # Va chiamata fuori da condizioni `if`: ha effetti. Dopo l'annullo Player non e piu membro della sfida.
    VoidChallengeIfIn<public>(Player:player):logic =
        if (Hub := ChallengeHub?, Hub.IsInChallenge[Player]):
            Hub.VoidForElimination(Player)
            return true
        false

    OnBegin<override>()<suspends>:void =
        Singles:[]tuple(guard_spawner_device, guard_zone) = array{
            (GuardSpawnerPasseggiataA, guard_zone.Passeggiata),
            (GuardSpawnerPasseggiataB, guard_zone.Passeggiata),
            (GuardSpawnerMirabello, guard_zone.Mirabello),
            (GuardSpawnerBossEscort, guard_zone.Faro),
            (GuardSpawnerGaribaldiEscort, guard_zone.Garibaldi),
            (GuardSpawnerVerdiEscortO, guard_zone.Verdi),
            (GuardSpawnerVerdiEscortE, guard_zone.Verdi)}
        for (Entry : Singles):
            Handler := guard_zone_handler{Owner := Self, Zone := Entry(1)}
            Entry(0).EliminatedEvent.Subscribe(Handler.OnEliminated)
        for (Spawner : ExtraGuardSpawners):
            Handler := guard_zone_handler{Owner := Self, Zone := guard_zone.Notte}
            Spawner.EliminatedEvent.Subscribe(Handler.OnEliminated)
        Playspace := GetPlayspace()
        Playspace.PlayerAddedEvent().Subscribe(OnPlayerAdded)
        Playspace.PlayerRemovedEvent().Subscribe(OnPlayerRemoved)
        # Giocatori già presenti all'avvio del device.
        for (Player : Playspace.GetPlayers()):
            OnPlayerAdded(Player)
        Print("[Progressione] avviata: {Singles.Length + ExtraGuardSpawners.Length} generatori di guardie in ascolto")

    # -----------------------------------------------------------------------
    # Ingresso e uscita dei giocatori
    # -----------------------------------------------------------------------

    OnPlayerAdded(Player:player):void =
        if (Huds[Player]):
            return
        Hud := MakeProgressionHud(Player)
        if (set Huds[Player] = Hud) {}
        Data := GetProgressionData(Player)
        Hud.Show(HudAnchorX, HudAnchorY, Data.Reputation)
        Hud.Refresh(Data.Anchors, Data.Reputation)
        UpdateObjective(Player)

    OnPlayerRemoved(Player:player):void =
        var Kept:[player]progression_hud = map{}
        for (Key -> Hud : Huds, Key <> Player):
            if (set Kept[Key] = Hud) {}
        set Huds = Kept
        var KeptObjectives:[player]string = map{}
        for (Key -> Line : QuestObjectives, Key <> Player):
            if (set KeptObjectives[Key] = Line) {}
        set QuestObjectives = KeptObjectives
        var KeptFrozen:[player]logic = map{}
        for (Key -> Flag : FrozenPlayers, Key <> Player):
            if (set KeptFrozen[Key] = Flag) {}
        set FrozenPlayers = KeptFrozen

    # -----------------------------------------------------------------------
    # Guardie
    # -----------------------------------------------------------------------

    HandleGuardEliminated(Result:device_ai_interaction_result, Zone:guard_zone):void =
        # Source è chi ha eliminato la guardia; manca se è morta per l'ambiente.
        # Subscribe è permanente: questo gestore viene chiamato a ogni eliminazione, finché il device esiste.
        set EliminationCount += 1
        if (Agent := Result.Source?, Player := player[Agent]):
            Print("[Progressione] guardia eliminata n. {EliminationCount} da {PlayerTag(Player)}")
            # Sfide: chi e in sfida non prende premi ne avanza le missioni (GuardEliminatedEvent non parte);
            # la sua gara viene annullata dall'hub.
            if (Hub := ChallengeHub?, Hub.IsInChallenge[Player]):
                Hub.VoidForElimination(Player)
                return
            if (IsProgressFrozen[Player]):
                return
            ApplyChange(Player, GuardAnchorReward, GuardReputationReward, true, TitleGuardEliminated)
            GuardEliminatedEvent.Signal((Player, Zone))
        else:
            Print("[Progressione] guardia eliminata n. {EliminationCount} senza giocatore (nessuna ricompensa)")

    # -----------------------------------------------------------------------
    # API pubblica per le altre tappe
    # -----------------------------------------------------------------------

    GetAnchors<public>(Player:player)<transacts>:int = GetProgressionData(Player).Anchors

    GetReputation<public>(Player:player)<transacts>:int = GetProgressionData(Player).Reputation

    # Indice del livello: 0 Turista, 1 Foresto, 2 Spezzino, 3 Spezzino Vero.
    GetLevel<public>(Player:player)<transacts>:int = GetReputationLevel(GetProgressionData(Player).Reputation)

    # Modalita prova: con i progressi in pausa non si guadagnano PILA, reputazione, sblocchi, boss e missioni
    # (spendere resta possibile). Lo stato vive solo in memoria per la partita in corso.
    SetProgressFrozen<public>(Player:player, Frozen:logic):void =
        if (set FrozenPlayers[Player] = Frozen) {}

    IsProgressFrozen<public>(Player:player)<transacts><decides>:void =
        FrozenPlayers[Player]?

    # Riesce se il giocatore ha almeno Amount di Pila (non la toglie).
    HasAnchors<public>(Player:player, Amount:int)<transacts><decides>:void =
        GetProgressionData(Player).Anchors >= Amount

    AddAnchors<public>(Player:player, Amount:int):void =
        if (Amount > 0):
            ApplyChange(Player, Amount, 0, false, "")

    AddReputation<public>(Player:player, Amount:int):void =
        if (Amount > 0):
            ApplyChange(Player, 0, Amount, false, "")

    # Pila e reputazione insieme (quest, boss): un solo avviso a schermo.
    AddReward<public>(Player:player, Anchors:int, Reputation:int):void =
        AddRewardWithTitle(Player, Anchors, Reputation, "")

    # Come AddReward, con il titolo grande sopra l'avviso (es. TitleQuestCompleted, TitleBossDefeated).
    AddRewardWithTitle<public>(Player:player, Anchors:int, Reputation:int, Title:string):void =
        if (Anchors > 0 or Reputation > 0):
            ApplyChange(Player, Max(Anchors, 0), Max(Reputation, 0), false, Title)

    # Toglie Amount di Pila se basta. Restituisce true se il pagamento è riuscito,
    # false (senza togliere nulla) se il giocatore non ne ha abbastanza.
    SpendAnchors<public>(Player:player, Amount:int):logic =
        if (Amount <= 0):
            return true
        if (not HasAnchors[Player, Amount]):
            return false
        ApplyChange(Player, -Amount, 0, false, "")

    # Come SpendAnchors, con il titolo dell'avviso centrale (es. "NOLEGGIO MOTOSCAFO").
    SpendAnchorsWithTitle<public>(Player:player, Amount:int, Title:string):logic =
        if (Amount <= 0):
            return true
        if (not HasAnchors[Player, Amount]):
            return false
        ApplyChange(Player, -Amount, 0, false, Title)

    # Messaggio centrale senza importi, per le altre tappe (noleggio pieno, PILA insufficiente...).
    ShowMessage<public>(Player:player, Title:string, Line:string):void =
        if (Hud := Huds[Player]):
            Hud.ShowInfo(Title, Line)

    # Sblocco di Piazza Garibaldi (tappa 4: sconfiggendo il Capo delle Ombre).
    # Restituisce true solo se lo sblocco è avvenuto adesso (prima volta); false se la piazza era già
    # sbloccata o se la scrittura non è riuscita.
    UnlockGaribaldi<public>(Player:player):logic =
        if (IsProgressFrozen[Player]):
            return false
        Old := GetProgressionData(Player)
        if (Old.GaribaldiUnlocked?):
            return false
        NewData := BuildProgressionData(Old.Anchors, Old.Reputation, true, Old.CompletedQuests, Old.GuardsEliminated, Old.BossDefeats, Old.VerdiUnlocked, Old.ActiveQuest, Old.ActiveQuestProgress, Old.RushBestCs, Old.RegataBestCs, Old.HuntBest)
        Ok := WriteAndVerify(Player, NewData)
        if (Ok?):
            Print("[Progressione] {PlayerTag(Player)}: Piazza Garibaldi sbloccata")
        Ok

    # Tappa 4: +1 al contatore persistente delle sconfitte del boss. Restituisce il totale salvato.
    RecordBossDefeat<public>(Player:player):int =
        if (IsProgressFrozen[Player]):
            return GetProgressionData(Player).BossDefeats
        Old := GetProgressionData(Player)
        NewDefeats := ClampInt(Old.BossDefeats + 1, 0, MaxBossDefeats)
        NewData := BuildProgressionData(Old.Anchors, Old.Reputation, Old.GaribaldiUnlocked, Old.CompletedQuests, Old.GuardsEliminated, NewDefeats, Old.VerdiUnlocked, Old.ActiveQuest, Old.ActiveQuestProgress, Old.RushBestCs, Old.RegataBestCs, Old.HuntBest)
        Ok := WriteAndVerify(Player, NewData)
        Saved := GetProgressionData(Player)
        Print("[Progressione] {PlayerTag(Player)}: boss sconfitti {Old.BossDefeats} -> {Saved.BossDefeats}, scrittura {if (Ok?) then "OK" else "FALLITA"}")
        Saved.BossDefeats

    GetBossDefeats<public>(Player:player)<transacts>:int = GetProgressionData(Player).BossDefeats

    IsGaribaldiUnlocked<public>(Player:player)<transacts><decides>:void =
        GetProgressionData(Player).GaribaldiUnlocked?

    # Sblocco di Piazza Verdi (sconfiggendo il Signore delle Ombre in Piazza Garibaldi). Stesso schema di UnlockGaribaldi:
    # true solo se lo sblocco è avvenuto adesso (prima volta).
    UnlockVerdi<public>(Player:player):logic =
        if (IsProgressFrozen[Player]):
            return false
        Old := GetProgressionData(Player)
        if (Old.VerdiUnlocked?):
            return false
        NewData := BuildProgressionData(Old.Anchors, Old.Reputation, Old.GaribaldiUnlocked, Old.CompletedQuests, Old.GuardsEliminated, Old.BossDefeats, true, Old.ActiveQuest, Old.ActiveQuestProgress, Old.RushBestCs, Old.RegataBestCs, Old.HuntBest)
        Ok := WriteAndVerify(Player, NewData)
        if (Ok?):
            Print("[Progressione] {PlayerTag(Player)}: Piazza Verdi sbloccata")
        Ok

    IsVerdiUnlocked<public>(Player:player)<transacts><decides>:void =
        GetProgressionData(Player).VerdiUnlocked?

    IsQuestCompleted<public>(Player:player, QuestId:string)<transacts><decides>:void =
        Matches := for (Done : GetProgressionData(Player).CompletedQuests, Done = QuestId):
            Done
        Matches.Length > 0

    # Segna una quest come completata. Restituisce false se era già completata,
    # se l'identificatore è troppo lungo o se l'elenco è pieno.
    CompleteQuest<public>(Player:player, QuestId:string):logic =
        if (IsProgressFrozen[Player]):
            return false
        if (IsQuestCompleted[Player, QuestId]):
            return false
        Old := GetProgressionData(Player)
        if (QuestId.Length = 0 or QuestId.Length > MaxQuestIdLength or Old.CompletedQuests.Length >= MaxCompletedQuests):
            return false
        NewData := BuildProgressionData(Old.Anchors, Old.Reputation, Old.GaribaldiUnlocked, Old.CompletedQuests + array{QuestId}, Old.GuardsEliminated, Old.BossDefeats, Old.VerdiUnlocked, Old.ActiveQuest, Old.ActiveQuestProgress, Old.RushBestCs, Old.RegataBestCs, Old.HuntBest)
        WriteAndVerify(Player, NewData)

    # -----------------------------------------------------------------------
    # Missione attiva (persistente) e riga obiettivo (solo in memoria)
    # -----------------------------------------------------------------------

    GetActiveQuest<public>(Player:player)<transacts>:string = GetProgressionData(Player).ActiveQuest

    GetActiveQuestProgress<public>(Player:player)<transacts>:int = GetProgressionData(Player).ActiveQuestProgress

    # Imposta la missione attiva e azzera il progresso. false se l'identificatore non e valido o la scrittura fallisce.
    SetActiveQuest<public>(Player:player, QuestId:string):logic =
        if (QuestId.Length = 0 or QuestId.Length > MaxQuestIdLength):
            return false
        Old := GetProgressionData(Player)
        NewData := BuildProgressionData(Old.Anchors, Old.Reputation, Old.GaribaldiUnlocked, Old.CompletedQuests, Old.GuardsEliminated, Old.BossDefeats, Old.VerdiUnlocked, QuestId, 0, Old.RushBestCs, Old.RegataBestCs, Old.HuntBest)
        WriteAndVerify(Player, NewData)

    SetActiveQuestProgress<public>(Player:player, Progress:int):logic =
        if (IsProgressFrozen[Player]):
            return false
        Old := GetProgressionData(Player)
        NewData := BuildProgressionData(Old.Anchors, Old.Reputation, Old.GaribaldiUnlocked, Old.CompletedQuests, Old.GuardsEliminated, Old.BossDefeats, Old.VerdiUnlocked, Old.ActiveQuest, ClampInt(Progress, 0, MaxAnchors), Old.RushBestCs, Old.RegataBestCs, Old.HuntBest)
        WriteAndVerify(Player, NewData)

    ClearActiveQuest<public>(Player:player):logic =
        Old := GetProgressionData(Player)
        NewData := BuildProgressionData(Old.Anchors, Old.Reputation, Old.GaribaldiUnlocked, Old.CompletedQuests, Old.GuardsEliminated, Old.BossDefeats, Old.VerdiUnlocked, "", 0, Old.RushBestCs, Old.RegataBestCs, Old.HuntBest)
        WriteAndVerify(Player, NewData)

    # -----------------------------------------------------------------------
    # Record delle sfide (0 = nessun record; tempi in centesimi di secondo, Caccia in ancore)
    # -----------------------------------------------------------------------

    GetChallengeBest<public>(Player:player, Kind:challenge_kind)<transacts>:int =
        Data := GetProgressionData(Player)
        case (Kind):
            challenge_kind.Rush => Data.RushBestCs
            challenge_kind.Regata => Data.RegataBestCs
            challenge_kind.Hunt => Data.HuntBest

    # Scrive il record della sfida (chi chiama decide se e migliore). true se la scrittura e riuscita.
    SetChallengeBest<public>(Player:player, Kind:challenge_kind, Value:int):logic =
        if (IsProgressFrozen[Player]):
            return false
        Old := GetProgressionData(Player)
        V := ClampInt(Value, 0, MaxChallengeBest)
        NewRush := if (Kind = challenge_kind.Rush) then V else Old.RushBestCs
        NewRegata := if (Kind = challenge_kind.Regata) then V else Old.RegataBestCs
        NewHunt := if (Kind = challenge_kind.Hunt) then V else Old.HuntBest
        NewData := BuildProgressionData(Old.Anchors, Old.Reputation, Old.GaribaldiUnlocked, Old.CompletedQuests, Old.GuardsEliminated, Old.BossDefeats, Old.VerdiUnlocked, Old.ActiveQuest, Old.ActiveQuestProgress, NewRush, NewRegata, NewHunt)
        WriteAndVerify(Player, NewData)

    # Con una riga impostata il pannello mostra quella al posto del passo della storia.
    SetQuestObjective<public>(Player:player, Line:string):void =
        if (set QuestObjectives[Player] = Line) {}
        UpdateObjective(Player)

    ClearQuestObjective<public>(Player:player):void =
        var Kept:[player]string = map{}
        for (Key -> Line : QuestObjectives, Key <> Player):
            if (set Kept[Key] = Line) {}
        set QuestObjectives = Kept
        UpdateObjective(Player)

    # -----------------------------------------------------------------------
    # Nucleo: un'unica funzione scrive Pila e reputazione
    # -----------------------------------------------------------------------

    ApplyChange(Player:player, DeltaAnchors:int, DeltaReputation:int, IsGuardKill:logic, Title:string):logic =
        if (IsProgressFrozen[Player], DeltaAnchors > 0 or DeltaReputation > 0 or IsGuardKill?):
            return false
        Old := GetProgressionData(Player)
        OldLevel := GetReputationLevel(Old.Reputation)
        NewAnchors := ClampInt(Old.Anchors + DeltaAnchors, 0, MaxAnchors)
        NewReputation := ClampInt(Old.Reputation + DeltaReputation, 0, MaxReputation)
        NewGuards := if (IsGuardKill?) then Old.GuardsEliminated + 1 else Old.GuardsEliminated
        NewData := BuildProgressionData(NewAnchors, NewReputation, Old.GaribaldiUnlocked, Old.CompletedQuests, NewGuards, Old.BossDefeats, Old.VerdiUnlocked, Old.ActiveQuest, Old.ActiveQuestProgress, Old.RushBestCs, Old.RegataBestCs, Old.HuntBest)
        Ok := WriteAndVerify(Player, NewData)
        # Il pannello mostra SEMPRE il valore riletto dalla weak_map, non quello calcolato:
        # se la scrittura non ha effetto lo si vede subito a schermo e nel registro.
        Saved := GetProgressionData(Player)
        Print("[Progressione] {PlayerTag(Player)}: pila {Old.Anchors} -> {Saved.Anchors} (atteso {NewAnchors}), rep {Old.Reputation} -> {Saved.Reputation} (atteso {NewReputation}), guardie {Saved.GuardsEliminated}, scrittura {if (Ok?) then "OK" else "FALLITA"}")
        if (not Ok?):
            return false
        NewLevel := GetReputationLevel(Saved.Reputation)
        if (Hud := Huds[Player]):
            Hud.Refresh(Saved.Anchors, Saved.Reputation)
            # Avviso centrale animato con le quantità effettivamente salvate.
            GainedAnchors := Saved.Anchors - Old.Anchors
            GainedReputation := Saved.Reputation - Old.Reputation
            if (GainedAnchors < 0):
                Hud.ShowSpend(-GainedAnchors, Title)
            else if (GainedAnchors > 0 or GainedReputation > 0):
                Hud.ShowGain(GainedAnchors, GainedReputation, Title)
            if (NewLevel > OldLevel):
                spawn{ Hud.FlashLevelUp(NewLevel) }
        if (NewLevel > OldLevel):
            LevelUpEvent.Signal((Player, NewLevel))
        true

    # Scrive il record e lo rilegge: restituisce true solo se la weak_map contiene davvero
    # i valori appena scritti. Ogni esito negativo finisce nel registro.
    # ATTENZIONE: mai scrivere `if (not SetProgressionData[...])`. L'operatore `not` annulla sempre gli
    # effetti del suo operando, anche quando riesce: la scrittura veniva eseguita e poi annullata
    # (bug "tutto resta a 0", correzione 2). La scrittura va in un `if` che, riuscendo, la conserva.
    WriteAndVerify(Player:player, NewData:progression_data):logic =
        Written:logic = if (SetProgressionData[Player, NewData]) then true else false
        if (not Written?):
            Print("[Progressione] {PlayerTag(Player)}: ERRORE scrittura weak_map (giocatore non attivo?)")
            return false
        if (Saved := SavedProgression[Player]):
            SameNumbers:logic = if (Saved.Anchors = NewData.Anchors, Saved.Reputation = NewData.Reputation, Saved.GuardsEliminated = NewData.GuardsEliminated, Saved.BossDefeats = NewData.BossDefeats) then true else false
            SameUnlock:logic = if (Saved.GaribaldiUnlocked = NewData.GaribaldiUnlocked, Saved.VerdiUnlocked = NewData.VerdiUnlocked, Saved.ActiveQuest = NewData.ActiveQuest, Saved.ActiveQuestProgress = NewData.ActiveQuestProgress) then true else false
            if (SameNumbers?, SameUnlock?):
                UpdateObjective(Player)
                return true
            Print("[Progressione] {PlayerTag(Player)}: ERRORE rilettura: salvato {Saved.Anchors}/{Saved.Reputation}, atteso {NewData.Anchors}/{NewData.Reputation}")
            return false
        Print("[Progressione] {PlayerTag(Player)}: ERRORE rilettura: nessun record dopo la scrittura")
        false

    # -----------------------------------------------------------------------
    # Obiettivo corrente (2026-11-29), ricavato solo dai dati salvati: nessun campo persistente nuovo.
    # 0 = elimina le prime Ombre, 1 = boss del faro, 2 = Garibaldi, 3 = Verdi / Spezzino Vero, 4 = finito.
    # -----------------------------------------------------------------------

    GetObjectiveStep<public>(Player:player)<transacts>:int =
        Data := GetProgressionData(Player)
        if (Data.GuardsEliminated < ObjectiveGuardsNeeded):
            0
        else if (not Data.GaribaldiUnlocked?):
            1
        else if (not Data.VerdiUnlocked?):
            2
        else if (Data.Reputation < ObjectiveFinalReputation):
            3
        else:
            4

    ObjectiveLine(Player:player)<transacts>:string =
        Data := GetProgressionData(Player)
        Step := GetObjectiveStep(Player)
        if (Step = 0):
            "Elimina le Ombre sulla passeggiata ({Data.GuardsEliminated}/{ObjectiveGuardsNeeded})"
        else if (Step = 1):
            "Sconfiggi il Capo delle Ombre al faro del Molo Italia"
        else if (Step = 2):
            "Entra nelle strisce dietro lo spawn e sconfiggi il Signore delle Ombre in Piazza Garibaldi"
        else if (Step = 3):
            "Sconfiggi la Regina degli Specchi in Piazza Verdi e diventa Spezzino Vero ({Data.Reputation}/{ObjectiveFinalReputation} rep)"
        else:
            "Sei Spezzino Vero! I boss tornano ogni 2 minuti: sfidali con gli amici"

    UpdateObjective<public>(Player:player):void =
        if (Hud := Huds[Player]):
            if (Line := QuestObjectives[Player]):
                Hud.SetObjective(Line)
            else:
                Hud.SetObjective(ObjectiveLine(Player))
        ObjectiveChangedEvent.Signal(Player)

    # Etichetta breve per il registro: posizione del giocatore nell'elenco della sessione.
    PlayerTag<public>(Player:player):string =
        var Tag:string = "giocatore ?"
        for (Index -> Other : GetPlayspace().GetPlayers(), Other = Player):
            set Tag = "giocatore #{Index + 1}"
        Tag