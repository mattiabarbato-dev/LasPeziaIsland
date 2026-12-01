# Sfide a percorso (2026-12-01, piano "sfide" Task 2): Morin Rush (a piedi) e Regata (motoscafo).
# Un dispositivo per sfida. Ciclo:
# - Fila: entrare nel volume di partenza iscrive alla sfida (hub.TryJoin: invulnerabile) e apre/allunga la fila;
#   conto alla rovescia di ChallengeCountdownSeconds. Uscire dal volume prima dello zero toglie dalla fila; fila vuota =
#   conto annullato, nessuna gara.
# - Requisiti: RequireBoat = a bordo del proprio motoscafo noleggiato (Rental.IsDriving[Player, RentKindBoat]);
#   altrimenti a piedi (nessun mezzo noleggiato guidato: not Rental.IsAboardAny (anche da passeggero)). Ricontrollati al VIA e durante la gara.
# - Gara: ogni partenza crea una course_race indipendente (lista, orologio, tappa successiva per giocatore): mentre una
#   gara e in corso la fila si riapre per un'altra. Le tappe vanno prese in ordine; a ogni concorrente si mostra solo il
#   beacon della tappa successiva (AddToShowList/RemoveFromShowList, beacon con visibilita squadra NESSUNO).
# - Ritiro: tempo massimo, nella Regata scendere dal motoscafo, nella Rush salire su un mezzo; morte/uscita/annullamento
#   arrivano dall'hub (ChallengeVoidedEvent).
# - Arrivo: premi subito (hub.Finish: record, 10 PILA, +5 rep, limite orario); il +20 del primo quando arriva il secondo
#   (hub.PayFirstPlaceBonus). Fine gara (tutti arrivati o ritirati): classifica a chi e ancora nell'isola.
# API verificate nel digest: volume_device.AgentEntersEvent/AgentExitsEvent/IsInVolume, beacon_device.AddToShowList/
# RemoveFromShowList.

using { /Fortnite.com/Devices }
using { /Verse.org/Simulation }
using { /UnrealEngine.com/Temporary/Diagnostics }

# Ogni quanto si aggiornano orologio, tempo massimo e requisiti (s).
ChallengeTick:float = 0.1

# Un arrivato: l'ordine nell'elenco e la posizione.
course_arrival := struct:
    Racer:player
    Centis:int
    # Premi pieni pagati all'arrivo (entro il limite orario): solo allora il primo prende anche il bonus.
    Rewarded:logic

# Una gara in corso: gare parallele della stessa sfida non condividono nulla.
course_race := class<unique>:
    StartTime:float
    Starters:[]player
    # Concorrenti ancora in gara -> indice della prossima tappa.
    var Next:[player]int = map{}
    var Arrivals:[]course_arrival = array{}

    # Toglie Player dai concorrenti in gara.
    Drop(Player:player):void =
        var Kept:[player]int = map{}
        for (Key -> Value : Next, Key <> Player):
            if (set Kept[Key] = Value) {}
        set Next = Kept

course_checkpoint_handler := class:
    Owner:challenge_course_device
    Index:int

    OnEnter(Agent:agent):void =
        Owner.OnCheckpoint(Agent, Index)

challenge_course_device<public> := class(creative_device):
    @editable
    Hub:challenge_hub_device = challenge_hub_device{}
    @editable
    Kind:challenge_kind = challenge_kind.Rush
    # Titolo degli avvisi ("MORIN RUSH", "REGATA").
    @editable
    Title:string = "MORIN RUSH"
    @editable
    StartVolume:volume_device = volume_device{}
    # Tappe in ordine; l'ultima e l'arrivo.
    @editable
    Checkpoints:[]volume_device = array{}
    # Un beacon per tappa, stesso ordine e stessa lunghezza di Checkpoints.
    @editable
    CheckpointBeacons:[]beacon_device = array{}
    # Tempo massimo (Rush 180, Regata 240).
    @editable
    MaxSeconds:float = 180.0
    # true = si corre sul proprio motoscafo noleggiato (Regata); false = a piedi (Rush).
    @editable
    RequireBoat:logic = false

    # Fila di partenza e conto alla rovescia (Generation cambia a ogni avvio/annullamento: il ciclo vecchio si ferma).
    var Queue:[]player = array{}
    var CountdownActive:logic = false
    var CountdownGeneration:int = 0
    var CountdownEnd:float = 0.0
    # Gara di ogni concorrente in gara.
    var RaceOf:[player]course_race = map{}

    OnBegin<override>()<suspends>:void =
        StartVolume.AgentEntersEvent.Subscribe(OnStartEnter)
        StartVolume.AgentExitsEvent.Subscribe(OnStartExit)
        for (Index -> Volume : Checkpoints):
            Volume.AgentEntersEvent.Subscribe(course_checkpoint_handler{Owner := Self, Index := Index}.OnEnter)
        Hub.ChallengeVoidedEvent.Subscribe(OnVoided)
        if (Checkpoints.Length <> CheckpointBeacons.Length):
            Print("[Sfide] {Title}: ATTENZIONE {Checkpoints.Length} tappe ma {CheckpointBeacons.Length} beacon")
        Print("[Sfide] {Title}: {Checkpoints.Length} tappe, tempo massimo {MaxSeconds} s")

    # -----------------------------------------------------------------------
    # Fila di partenza
    # -----------------------------------------------------------------------

    OnStartEnter(Agent:agent):void =
        if (Player := player[Agent]):
            # Chi e in gara in questa sfida ci ripassa (es. arrivo della Regata vicino alla partenza): niente avvisi.
            if (RaceOf[Player] or ChallengeHasPlayer[Queue, Player]):
                return
            if (Hub.IsInChallenge[Player]):
                Hub.Progression.ShowMessage(Player, Title, "Sei gia in una sfida: finiscila prima")
                return
            if (not MeetsRequirement(Player)?):
                Hub.Progression.ShowMessage(Player, Title, RequirementLine())
                return
            # Mai `not Hub.TryJoin[...]`: `not` annulla gli effetti (iscrizione, invulnerabilita) anche se riesce.
            Joined := if (Hub.TryJoin[Player, Self]) then true else false
            if (not Joined?):
                Hub.Progression.ShowMessage(Player, Title, "Sei gia in una sfida: finiscila prima")
                return
            set Queue += array{Player}
            if (not CountdownActive?):
                StartCountdown()
            Left := SecondsToStart()
            Hub.SetClock(Player, "{Title}  -  PARTENZA TRA {Left}")
            Hub.Progression.ShowMessage(Player, Title, "Resta nel cerchio: si parte tra {Left} s")

    OnStartExit(Agent:agent):void =
        if (Player := player[Agent], ChallengeHasPlayer[Queue, Player]):
            set Queue = ChallengeWithoutPlayer(Queue, Player)
            Hub.Leave(Player)
            Hub.Progression.ShowMessage(Player, Title, "Sei uscito dalla fila")
            CancelIfEmpty()

    StartCountdown():void =
        set CountdownGeneration += 1
        set CountdownActive = true
        set CountdownEnd = GetSimulationElapsedTime() + IntToFloat(ChallengeCountdownSeconds)
        MyGeneration := CountdownGeneration
        spawn{ RunCountdown(MyGeneration) }

    # Fila vuota prima dello zero: conto annullato (il ciclo del conto si ferma da solo).
    CancelIfEmpty():void =
        if (Queue.Length = 0 and CountdownActive?):
            set CountdownActive = false
            set CountdownGeneration += 1
            Print("[Sfide] {Title}: fila vuota, conto annullato")

    SecondsToStart():int =
        if (Left := Ceil[CountdownEnd - GetSimulationElapsedTime()]) then Max(Left, 1) else ChallengeCountdownSeconds

    RunCountdown(MyGeneration:int)<suspends>:void =
        loop:
            Sleep(0.25)
            if (CountdownGeneration <> MyGeneration):
                return
            if (GetSimulationElapsedTime() >= CountdownEnd):
                break
            Left := SecondsToStart()
            for (Player : Queue):
                Hub.SetClock(Player, "{Title}  -  PARTENZA TRA {Left}")
        set CountdownActive = false
        set CountdownGeneration += 1
        Starters := Queue
        set Queue = array{}
        StartRace(Starters)

    # -----------------------------------------------------------------------
    # Gara
    # -----------------------------------------------------------------------

    StartRace(Starters:[]player):void =
        var Racers:[]player = array{}
        for (Player : Starters):
            if (Hub.IsInChallenge[Player], MeetsRequirement(Player)?):
                set Racers += array{Player}
            else if (Hub.IsInChallenge[Player]):
                Hub.Leave(Player)
                Hub.Progression.ShowMessage(Player, Title, RequirementLine())
        if (Racers.Length = 0):
            Print("[Sfide] {Title}: nessuno al via")
            return
        if (Checkpoints.Length = 0):
            Print("[Sfide] {Title}: ERRORE nessuna tappa collegata")
            for (Player : Racers):
                Hub.Leave(Player)
            return
        Race := course_race{StartTime := GetSimulationElapsedTime(), Starters := Racers}
        for (Player : Racers):
            if (set Race.Next[Player] = 0) {}
            if (set RaceOf[Player] = Race) {}
            ShowBeacon(Player, 0)
            Line := if (Racers.Length > 1) then "VIA! In gara in {Racers.Length}" else "VIA! Da solo contro il tuo record"
            Hub.Progression.ShowMessage(Player, Title, Line)
        Print("[Sfide] {Title}: gara partita con {Racers.Length} concorrenti")
        # Chi e gia dentro la prima tappa la prende subito.
        for (Player : Racers, Volume := Checkpoints[0], Volume.IsInVolume[Player]):
            Advance(Race, Player)
        spawn{ WatchRace(Race) }

    OnCheckpoint(Agent:agent, Index:int):void =
        if (Player := player[Agent], Race := RaceOf[Player], Expected := Race.Next[Player], Index = Expected):
            Advance(Race, Player)

    # Player ha preso la sua tappa successiva: avanza o arriva.
    Advance(Race:course_race, Player:player):void =
        if (Reached := Race.Next[Player]):
            HideBeacon(Player, Reached)
            if (Reached >= Checkpoints.Length - 1):
                Arrive(Race, Player)
                return
            Following := Reached + 1
            if (set Race.Next[Player] = Following) {}
            ShowBeacon(Player, Following)
            # Volumi sovrapposti: se e gia dentro la tappa successiva la prende subito.
            if (Volume := Checkpoints[Following], Volume.IsInVolume[Player]):
                Advance(Race, Player)

    Arrive(Race:course_race, Player:player):void =
        Centis := ChallengeCentis(GetSimulationElapsedTime() - Race.StartTime)
        Race.Drop(Player)
        RemoveRaceOf(Player)
        Place := Race.Arrivals.Length + 1
        Hub.Leave(Player)
        Hub.Progression.ShowMessage(Player, "ARRIVATO!", "{Place}° in {ChallengeFormatTime(Centis)}")
        # Premi subito all'arrivo (record, 10 PILA, +5 rep, limite orario): Finishers = arrivati finora, quindi qui il
        # bonus del 1° posto non si paga mai; lo paga PayFirstPlaceBonus all'arrivo del secondo.
        Rewarded := Hub.Finish(Player, Kind, Centis, Place, Place)
        set Race.Arrivals += array{course_arrival{Racer := Player, Centis := Centis, Rewarded := Rewarded}}
        if (Place = 2, First := Race.Arrivals[0], First.Rewarded?):
            Hub.PayFirstPlaceBonus(First.Racer, Kind)

    Retire(Race:course_race, Player:player, Line:string):void =
        Race.Drop(Player)
        RemoveRaceOf(Player)
        HideAllBeacons(Player)
        Hub.Leave(Player)
        Hub.Progression.ShowMessage(Player, "RITIRATO", Line)

    # Orologio, tempo massimo e requisiti; a gara vuota la classifica.
    WatchRace(Race:course_race)<suspends>:void =
        loop:
            if (Race.Next.Length = 0):
                break
            Elapsed := GetSimulationElapsedTime() - Race.StartTime
            for (Player -> Expected : Race.Next):
                if (Elapsed > MaxSeconds):
                    Retire(Race, Player, "Tempo massimo superato")
                else if (not MeetsRequirement(Player)?):
                    Retire(Race, Player, if (RequireBoat?) then "Sei sceso dal motoscafo" else "Gara a piedi: sei salito su un mezzo")
                else:
                    Hub.SetClock(Player, "{Title}  {ChallengeFormatTime(ChallengeCentis(Elapsed))}  -  TAPPA {Expected + 1}/{Checkpoints.Length}")
            Sleep(ChallengeTick)
        FinishRace(Race)

    # Fine gara: i premi sono gia stati dati all'arrivo; resta la classifica.
    FinishRace(Race:course_race):void =
        Count := Race.Arrivals.Length
        Print("[Sfide] {Title}: gara finita, {Count} arrivati su {Race.Starters.Length}")
        if (Race.Starters.Length < 2):
            return
        var Lines:string = ""
        for (Index -> Arrival : Race.Arrivals):
            Name := if (Hub.IsPresent[Arrival.Racer]) then Hub.Progression.PlayerTag(Arrival.Racer) else "(uscito)"
            Row := "{Index + 1}° {Name}  {ChallengeFormatTime(Arrival.Centis)}"
            set Lines = if (Index = 0) then Row else "{Lines}\n{Row}"
        if (Count = 0):
            set Lines = "Nessun arrivato"
        for (Player : Race.Starters, Hub.IsPresent[Player]):
            Hub.Progression.ShowMessage(Player, "CLASSIFICA {Title}", Lines)

    # Uscito per forza (hub): via da fila e gara, senza avvisi (li ha gia dati l'hub).
    OnVoided(Player:player):void =
        if (ChallengeHasPlayer[Queue, Player]):
            set Queue = ChallengeWithoutPlayer(Queue, Player)
            CancelIfEmpty()
        if (Race := RaceOf[Player]):
            Race.Drop(Player)
            RemoveRaceOf(Player)
            HideAllBeacons(Player)

    # -----------------------------------------------------------------------
    # Aiuti
    # -----------------------------------------------------------------------

    MeetsRequirement(Player:player)<transacts>:logic =
        if (RequireBoat?):
            if (Hub.Rental.IsDriving[Player, RentKindBoat]) then true else false
        else:
            if (Hub.Rental.IsAboardAny[Player]) then false else true

    RequirementLine():string =
        if (RequireBoat?) then "Serve un motoscafo: noleggialo da Gino" else "Questa sfida si fa a piedi: scendi dal mezzo"

    RemoveRaceOf(Player:player):void =
        var Kept:[player]course_race = map{}
        for (Key -> Value : RaceOf, Key <> Player):
            if (set Kept[Key] = Value) {}
        set RaceOf = Kept

    ShowBeacon(Player:player, Index:int):void =
        if (Beacon := CheckpointBeacons[Index]):
            Beacon.AddToShowList(Player)

    HideBeacon(Player:player, Index:int):void =
        if (Beacon := CheckpointBeacons[Index]):
            Beacon.RemoveFromShowList(Player)

    HideAllBeacons(Player:player):void =
        for (Beacon : CheckpointBeacons):
            Beacon.RemoveFromShowList(Player)
