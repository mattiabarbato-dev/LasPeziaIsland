# Caccia alle ancore (2026-12-01, piano "sfide" Task 2): sfida a punti di DurationSeconds (90 s).
# - Fila come nei percorsi (challenge_course.verse): volume di partenza, conto alla rovescia, a piedi.
#   Una caccia alla volta: durante la gara la fila e chiusa ("Caccia in corso: N s").
# - Al VIA si scelgono a caso ActiveCount (12) dei punti ancora (30: AnchorVolumes + AnchorProps, stessa lunghezza e
#   stesso ordine); i loro prop si mostrano, tutti gli altri restano nascosti. I prop sono visibili a tutti ma solo
#   durante la gara (Hide/Show valgono per tutti); prenderli conta solo per i partecipanti.
# - La prima entrata di un partecipante nel volume di un'ancora attiva la vince: controllo e presa in TryClaim, una sola
#   funzione <transacts> senza sospensioni (i gestori degli eventi girano uno alla volta: due ingressi "contemporanei"
#   vengono serviti in sequenza e il secondo trova l'ancora gia presa). L'ancora sparisce per tutti.
# - Fine allo scadere (o se non resta nessun partecipante): prop nascosti, classifica per ancore, a parita vince chi ha
#   preso l'ultima prima; premi con hub.Finish (Finishers = partecipanti con almeno un'ancora).
# API verificate nel digest: creative_prop.Show/Hide (<transacts>), Shuffle (/Verse.org/Random).

using { /Fortnite.com/Devices }
using { /Verse.org/Simulation }
using { /Verse.org/Random }
using { /UnrealEngine.com/Temporary/Diagnostics }

# Un partecipante a fine caccia.
hunt_entry := struct:
    Hunter:player
    Score:int
    # Istante dell'ultima ancora presa (a parita vince il piu piccolo).
    LastPick:float

# Riesce se A va prima di B in classifica.
HuntRanksBefore(A:hunt_entry, B:hunt_entry)<transacts><decides>:void =
    A.Score > B.Score or (A.Score = B.Score and A.LastPick < B.LastPick)

# Ordinamento per inserimento (pochi partecipanti), stabile.
HuntSort(Input:[]hunt_entry):[]hunt_entry =
    var Sorted:[]hunt_entry = array{}
    for (Entry : Input):
        var Inserted:logic = false
        var Out:[]hunt_entry = array{}
        for (Other : Sorted):
            if (not Inserted?, HuntRanksBefore[Entry, Other]):
                set Out += array{Entry}
                set Inserted = true
            set Out += array{Other}
        if (not Inserted?):
            set Out += array{Entry}
        set Sorted = Out
    Sorted

hunt_anchor_handler := class:
    Owner:challenge_hunt_device
    Index:int

    OnEnter(Agent:agent):void =
        Owner.OnAnchorEnter(Agent, Index)

challenge_hunt_device<public> := class(creative_device):
    @editable
    Hub:challenge_hub_device = challenge_hub_device{}
    @editable
    StartVolume:volume_device = volume_device{}
    # Punti ancora: volume e prop con lo stesso indice (30).
    @editable
    AnchorVolumes:[]volume_device = array{}
    @editable
    AnchorProps:[]creative_prop = array{}
    # Ancore attive per gara, scelte a caso.
    @editable
    ActiveCount:int = 12
    @editable
    DurationSeconds:float = 90.0

    Title:string = "CACCIA ALLE ANCORE"

    var Queue:[]player = array{}
    var CountdownActive:logic = false
    var CountdownGeneration:int = 0
    var CountdownEnd:float = 0.0

    # Gara in corso.
    var HuntRunning:logic = false
    var HuntEnd:float = 0.0
    # Partecipanti al via (per la classifica).
    var Hunters:[]player = array{}
    # Partecipanti ancora in gara -> ancore prese.
    var Scores:[player]int = map{}
    var LastPicks:[player]float = map{}
    # Ancora attiva per indice.
    var ActiveAnchors:[]logic = array{}

    OnBegin<override>()<suspends>:void =
        HideAllAnchors()
        StartVolume.AgentEntersEvent.Subscribe(OnStartEnter)
        StartVolume.AgentExitsEvent.Subscribe(OnStartExit)
        for (Index -> Volume : AnchorVolumes):
            Volume.AgentEntersEvent.Subscribe(hunt_anchor_handler{Owner := Self, Index := Index}.OnEnter)
        Hub.ChallengeVoidedEvent.Subscribe(OnVoided)
        if (AnchorVolumes.Length <> AnchorProps.Length):
            Print("[Sfide] {Title}: ATTENZIONE {AnchorVolumes.Length} volumi ma {AnchorProps.Length} prop")
        Print("[Sfide] {Title}: {UsableAnchors()} punti ancora, {ActiveCount} attivi per gara")

    # -----------------------------------------------------------------------
    # Fila di partenza
    # -----------------------------------------------------------------------

    OnStartEnter(Agent:agent):void =
        if (Player := player[Agent]):
            if (Scores[Player] or ChallengeHasPlayer[Queue, Player]):
                return
            if (HuntRunning?):
                Remaining := if (L := Ceil[HuntEnd - GetSimulationElapsedTime()]) then Max(L, 1) else 1
                Hub.Progression.ShowMessage(Player, Title, "Caccia in corso: {Remaining} s")
                return
            if (Hub.IsInChallenge[Player]):
                Hub.Progression.ShowMessage(Player, Title, "Sei gia in una sfida: finiscila prima")
                return
            if (Hub.Rental.IsDrivingAny[Player]):
                Hub.Progression.ShowMessage(Player, Title, "Questa sfida si fa a piedi: scendi dal mezzo")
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
            Hub.SetClock(Player, "CACCIA  -  PARTENZA TRA {Left}")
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
                Hub.SetClock(Player, "CACCIA  -  PARTENZA TRA {Left}")
        set CountdownActive = false
        set CountdownGeneration += 1
        Starters := Queue
        set Queue = array{}
        StartHunt(Starters)

    # -----------------------------------------------------------------------
    # Gara
    # -----------------------------------------------------------------------

    UsableAnchors():int = Min(AnchorVolumes.Length, AnchorProps.Length)

    StartHunt(Starters:[]player):void =
        var Racers:[]player = array{}
        for (Player : Starters):
            if (Hub.IsInChallenge[Player], not Hub.Rental.IsDrivingAny[Player]):
                set Racers += array{Player}
            else if (Hub.IsInChallenge[Player]):
                Hub.Leave(Player)
                Hub.Progression.ShowMessage(Player, Title, "Questa sfida si fa a piedi: scendi dal mezzo")
        if (Racers.Length = 0):
            Print("[Sfide] {Title}: nessuno al via")
            return
        Usable := UsableAnchors()
        if (Usable = 0):
            Print("[Sfide] {Title}: ERRORE nessun punto ancora collegato")
            for (Player : Racers):
                Hub.Leave(Player)
            return
        # Ancore attive: le prime ActiveCount di un ordine casuale.
        Chosen := Shuffle(for (Index := 0..Usable - 1) { Index })
        var Active:[]logic = for (Index := 0..Usable - 1) { false }
        for (Position -> Index : Chosen, Position < ActiveCount):
            if (set Active[Index] = true) {}
            if (Prop := AnchorProps[Index]):
                Prop.Show()
        set ActiveAnchors = Active
        set Hunters = Racers
        var NewScores:[player]int = map{}
        for (Player : Racers):
            if (set NewScores[Player] = 0) {}
        set Scores = NewScores
        set LastPicks = map{}
        set HuntRunning = true
        set HuntEnd = GetSimulationElapsedTime() + DurationSeconds
        Seconds := if (S := Round[DurationSeconds]) then S else 90
        for (Player : Racers):
            Line := if (Racers.Length > 1) then "VIA! In gara in {Racers.Length}: {Seconds} s" else "VIA! Da solo contro il tuo record: {Seconds} s"
            Hub.Progression.ShowMessage(Player, Title, Line)
        Print("[Sfide] {Title}: caccia partita con {Racers.Length} partecipanti, {Min(ActiveCount, Usable)} ancore")
        # Chi e gia dentro il volume di un'ancora appena attivata non riceve AgentEntersEvent: la prende subito.
        for (Player : Racers, Index -> Volume : AnchorVolumes, Volume.IsInVolume[Player]):
            Claim(Player, Index)
        spawn{ RunHunt() }

    OnAnchorEnter(Agent:agent, Index:int):void =
        if (Player := player[Agent]):
            Claim(Player, Index)

    # Niente avviso "ANCORA!" (la coda degli avvisi ritarderebbe la classifica): il conteggio sta nell'orologio.
    Claim(Player:player, Index:int):void =
        if (TryClaim[Player, Index], Prop := AnchorProps[Index]):
            Prop.Hide()

    # Controllo e presa in un'unica sezione non sospendibile: riesce solo per un partecipante in gara e un'ancora
    # ancora attiva, che smette subito di esserlo. Restituisce le ancore del giocatore dopo la presa.
    TryClaim(Player:player, Index:int)<transacts><decides>:int =
        HuntRunning?
        Old := Scores[Player]
        ActiveAnchors[Index]?
        set ActiveAnchors[Index] = false
        set Scores[Player] = Old + 1
        set LastPicks[Player] = GetSimulationElapsedTime()
        Old + 1

    RunHunt()<suspends>:void =
        loop:
            if (Scores.Length = 0):
                break
            Left := HuntEnd - GetSimulationElapsedTime()
            if (Left <= 0.0):
                break
            LeftText := ChallengeFormatTime(ChallengeCentis(Left))
            for (Player -> Score : Scores):
                # Caccia a piedi: chi sale su un mezzo noleggiato e ritirato (come nella Rush).
                if (Hub.Rental.IsDrivingAny[Player]):
                    DropHunter(Player)
                    Hub.Leave(Player)
                    Hub.Progression.ShowMessage(Player, "RITIRATO", "Gara a piedi: sei salito su un mezzo")
                else:
                    Hub.SetClock(Player, "CACCIA  {LeftText}  -  ANCORE {Score}")
            Sleep(ChallengeTick)
        EndHunt()

    EndHunt():void =
        HideAllAnchors()
        set ActiveAnchors = for (Flag : ActiveAnchors) { false }
        set HuntRunning = false
        Entries := for (Player -> Score : Scores):
            hunt_entry{Hunter := Player, Score := Score, LastPick := if (T := LastPicks[Player]) then T else 0.0}
        Ranked := HuntSort(Entries)
        Finishers := (for (Entry : Ranked, Entry.Score > 0) { Entry }).Length
        Starters := Hunters
        set Scores = map{}
        set LastPicks = map{}
        set Hunters = array{}
        for (Index -> Entry : Ranked):
            Hub.Leave(Entry.Hunter)
            Hub.Finish(Entry.Hunter, challenge_kind.Hunt, Entry.Score, Index + 1, Finishers)
        Print("[Sfide] {Title}: caccia finita, {Finishers} con ancore su {Starters.Length}")
        if (Starters.Length < 2):
            return
        var Lines:string = ""
        for (Index -> Entry : Ranked):
            Row := "{Index + 1}° {Hub.Progression.PlayerTag(Entry.Hunter)}  {ChallengeScoreText(challenge_kind.Hunt, Entry.Score)}"
            set Lines = if (Index = 0) then Row else "{Lines}\n{Row}"
        if (Ranked.Length = 0):
            set Lines = "Nessun partecipante rimasto"
        for (Player : Starters, Hub.IsPresent[Player]):
            Hub.Progression.ShowMessage(Player, "CLASSIFICA CACCIA", Lines)

    # Uscito per forza (hub): via da fila e gara; le ancore gia prese restano sparite.
    OnVoided(Player:player):void =
        if (ChallengeHasPlayer[Queue, Player]):
            set Queue = ChallengeWithoutPlayer(Queue, Player)
            CancelIfEmpty()
        DropHunter(Player)

    # Toglie Player dai partecipanti in gara (punteggio e ultima presa).
    DropHunter(Player:player):void =
        if (Scores[Player]):
            var KeptScores:[player]int = map{}
            for (Key -> Value : Scores, Key <> Player):
                if (set KeptScores[Key] = Value) {}
            set Scores = KeptScores
            var KeptPicks:[player]float = map{}
            for (Key -> Value : LastPicks, Key <> Player):
                if (set KeptPicks[Key] = Value) {}
            set LastPicks = KeptPicks

    HideAllAnchors():void =
        for (Prop : AnchorProps):
            Prop.Hide()
