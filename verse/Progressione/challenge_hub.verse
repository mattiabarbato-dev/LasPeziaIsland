# Sfide fra giocatori (2026-12-01, piano "sfide" Task 2): logica comune a tutte le sfide.
# Spec: docs/superpowers/specs/2026-11-30-sfide-design.md.
# - challenge_hub_device (uno solo sull'isola) tiene chi e in sfida, l'invulnerabilita, i premi con limite orario,
#   i record salvati e l'orologio a schermo di ogni partecipante.
# - I dispositivi di sfida (challenge_course.verse: Morin Rush e Regata; challenge_hunt.verse: Caccia alle ancore)
#   chiamano TryJoin all'ingresso nella fila, Leave all'uscita/arrivo/ritiro e Finish a fine gara.
# - Protezione fra giocatori: in sfida si e invulnerabili; chi elimina un'Ombra o un giocatore ha la gara annullata,
#   chi viene eliminato (tempesta, caduta) e ritirato. In entrambi i casi l'hub segnala ChallengeVoidedEvent e i
#   dispositivi di sfida tolgono il giocatore dalla loro fila/gara senza altri avvisi.
# - A fine sfida la vulnerabilita torna solo se il giocatore NON e in modalita prova (test_mode_device.IsActive).
# - Avvisi: eventi puntuali con Progression.ShowMessage (coda di avvisi del pannello); conto alla rovescia, tempo e
#   tappe in una riga fissa in alto (orologio della sfida, InputMode None: non ruba i comandi, va col controller).
# API verificate nel digest: fort_character.EliminatedEvent()/elimination_result (EliminatedCharacter,
# EliminatingCharacter), fort_character.SetVulnerability, event(t).Subscribe, GetPlayerUI/AddWidget/RemoveWidget.

using { /Fortnite.com/Devices }
using { /Fortnite.com/Characters }
using { /Fortnite.com/Game }
using { /Fortnite.com/UI }
using { /UnrealEngine.com/Temporary/UI }
using { /UnrealEngine.com/Temporary/SpatialMath }
using { /UnrealEngine.com/Temporary/Diagnostics }
using { /Verse.org/Simulation }

# ---------------------------------------------------------------------------
# Valori di gioco (Global Constraints del piano sfide)
# ---------------------------------------------------------------------------
ChallengeCountdownSeconds<public>:int = 10
ChallengeRewardArrival:int = 10
ChallengeRewardPerAnchor:int = 1
ChallengeRewardFirstPlace:int = 20
ChallengeRewardRecord:int = 15
ChallengeRewardReputation:int = 5
# Premi pieni per le prime 5 sfide concluse in un'ora (per giocatore, non salvato fra le partite).
ChallengeRewardsPerHour:int = 5
ChallengeRewardWindow:float = 3600.0

ChallengeClockText<localizes>(Line:string):message = "{Line}"

# Nome della sfida negli avvisi.
ChallengeKindTitle<public>(Kind:challenge_kind):string =
    case (Kind):
        challenge_kind.Rush => "MORIN RUSH"
        challenge_kind.Regata => "REGATA"
        challenge_kind.Hunt => "CACCIA ALLE ANCORE"

# Due cifre: 7 -> "07".
ChallengePad2(Value:int):string =
    if (Value < 10) then "0{Value}" else "{Value}"

# Centesimi di secondo -> "mm:ss,cc" (es. 8345 -> "01:23,45").
ChallengeFormatTime<public>(Centis:int):string =
    C := Max(Centis, 0)
    Minutes := if (Q := Quotient[C, 6000]) then Q else 0
    Seconds := if (Q := Quotient[C, 100], S := Mod[Q, 60]) then S else 0
    Hundredths := if (H := Mod[C, 100]) then H else 0
    "{ChallengePad2(Minutes)}:{ChallengePad2(Seconds)},{ChallengePad2(Hundredths)}"

# Secondi trascorsi -> centesimi interi.
ChallengeCentis<public>(Seconds:float):int =
    if (C := Floor[Seconds * 100.0]) then Max(C, 0) else 0

# Punteggio leggibile: tempo per Rush/Regata, ancore per la Caccia.
ChallengeScoreText<public>(Kind:challenge_kind, Score:int):string =
    if (Kind = challenge_kind.Hunt):
        if (Score = 1) then "1 ancora" else "{Score} ancore"
    else:
        ChallengeFormatTime(Score)

# Nuovo record? Rush/Regata: tempo minore; Caccia: piu ancore. 0 = nessun record salvato (ogni punteggio valido lo batte);
# un punteggio <= 0 non e mai un record.
ChallengeIsBetter<public>(Kind:challenge_kind, Score:int, OldBest:int)<transacts>:logic =
    if (Score <= 0):
        false
    else if (OldBest <= 0):
        true
    else if (Kind = challenge_kind.Hunt):
        if (Score > OldBest) then true else false
    else:
        if (Score < OldBest) then true else false

# Elenchi di giocatori.
ChallengeHasPlayer(Players:[]player, Player:player)<transacts><decides>:void =
    Found := for (Other : Players, Other = Player):
        Other
    Found.Length > 0

ChallengeWithoutPlayer(Players:[]player, Player:player):[]player =
    for (Other : Players, Other <> Player):
        Other

# ---------------------------------------------------------------------------
# Orologio della sfida: una riga fissa in alto al centro, per giocatore
# ---------------------------------------------------------------------------
challenge_clock := class:
    Player:player
    Line:text_block
    var MaybeRoot:?canvas = false

    SetLine(Text:string):void =
        Line.SetText(ChallengeClockText(Text))
        if (not MaybeRoot?):
            Root := canvas:
                Slots := array:
                    canvas_slot:
                        Anchors := anchors{Minimum := vector2{X := 0.5, Y := 0.09}, Maximum := vector2{X := 0.5, Y := 0.09}}
                        Alignment := vector2{X := 0.5, Y := 0.5}
                        SizeToContent := true
                        Widget := Line
            if (PlayerUI := GetPlayerUI[Player]):
                PlayerUI.AddWidget(Root, player_ui_slot{ZOrder := 2, InputMode := ui_input_mode.None})
                set MaybeRoot = option{Root}

    Remove():void =
        if (Root := MaybeRoot?):
            if (PlayerUI := GetPlayerUI[Player]):
                PlayerUI.RemoveWidget(Root)
            set MaybeRoot = false

# ---------------------------------------------------------------------------
# Hub delle sfide
# ---------------------------------------------------------------------------
challenge_hub_device<public> := class(creative_device):
    @editable
    Progression:progression_manager = progression_manager{}
    # Missioni_Manager: riceve NotifyChallengeFinished.
    @editable
    Quests:quest_manager_device = quest_manager_device{}
    # Noleggio_Manager: requisiti a bordo/a piedi (IsDriving, IsDrivingAny).
    @editable
    Rental:vehicle_rental_device = vehicle_rental_device{}
    # ModalitaProva_Manager: a fine sfida la vulnerabilita torna solo fuori dalla modalita prova.
    @editable
    TestMode:test_mode_device = test_mode_device{}

    # Un giocatore e uscito dalla sfida per forza (gara annullata, eliminato, uscito dall'isola).
    # L'hub ha gia fatto Leave e mostrato l'avviso: i dispositivi di sfida lo tolgono solo da fila e gara.
    ChallengeVoidedEvent<public>:event(player) = event(player){}

    # Chi e in sfida (in fila o in gara) -> dispositivo della sfida.
    var Members:[player]creative_device = map{}
    # Personaggio a cui e iscritto l'ascolto delle eliminazioni (si rifa se il personaggio cambia).
    var Watched:[player]fort_character = map{}
    # Istanti delle sfide premiate nell'ultima ora.
    var RewardTimes:[player][]float = map{}
    var Clocks:[player]challenge_clock = map{}

    OnBegin<override>()<suspends>:void =
        # Fix round 1: le Ombre eliminate da chi e in sfida non pagano e non contano per le missioni.
        # progression_manager chiede all'hub (registrato qui, niente riferimento @editable circolare) se il giocatore
        # e in sfida e, se si, chiama VoidForElimination invece di premiare e segnalare GuardEliminatedEvent.
        Progression.RegisterChallengeHub(Self)
        GetPlayspace().PlayerRemovedEvent().Subscribe(OnPlayerRemoved)
        Print("[Sfide] hub avviato")
        # Ascolto delle eliminazioni di TUTTI i personaggi (anche di chi non e in sfida: serve a sapere se un
        # partecipante elimina qualcuno). Si ricontrolla di continuo perche il personaggio puo non esistere ancora
        # all'ingresso o cambiare dopo una rinascita; Watch si iscrive una sola volta per personaggio.
        # (Iscriversi a EliminatedEvent e <no_rollback>: non si puo fare dentro TryJoin, che e <decides>; per chi e in
        # sfida lo rifa anche SetClock, chiamato subito dopo TryJoin e a ogni aggiornamento dell'orologio.)
        # Ogni secondo si riapplica anche l'invulnerabilita a chi e in sfida e vivo (se all'ingresso il personaggio non
        # c'era, TryJoin non ha potuto applicarla).
        loop:
            for (Player : GetPlayspace().GetPlayers()):
                Watch(Player)
            for (Player -> Course : Members, Character := Player.GetFortCharacter[], Character.IsActive[]):
                Character.SetVulnerability(false)
            Sleep(1.0)

    # -----------------------------------------------------------------------
    # API per i dispositivi di sfida
    # -----------------------------------------------------------------------

    # Iscrive Player alla sfida Course (ingresso nella fila). Fallisce se e gia in una sfida.
    # Rende invulnerabile. (L'ascolto delle eliminazioni lo fanno il ciclo di OnBegin e SetClock.)
    TryJoin<public>(Player:player, Course:creative_device)<transacts><decides>:void =
        not Members[Player]
        set Members[Player] = Course
        if (Character := Player.GetFortCharacter[]):
            Character.SetVulnerability(false)

    # Toglie Player dalla sfida (uscita dalla fila, arrivo, ritiro). Senza effetto se non e in sfida.
    Leave<public>(Player:player):void =
        if (not IsInChallenge[Player]):
            return
        var Kept:[player]creative_device = map{}
        for (Key -> Value : Members, Key <> Player):
            if (set Kept[Key] = Value) {}
        set Members = Kept
        if (not TestMode.IsActive[Player], Character := Player.GetFortCharacter[]):
            Character.SetVulnerability(true)
        ClearClock(Player)

    IsInChallenge<public>(Player:player)<transacts><decides>:void =
        Members[Player]

    # Riesce se Player e ancora nell'isola.
    IsPresent<public>(Player:player)<transacts><decides>:void =
        Found := for (Other : GetPlayspace().GetPlayers(), Other = Player):
            Other
        Found.Length > 0

    # Riga dell'orologio della sfida (conto alla rovescia, tempo, tappe). Leave la toglie.
    # Rifa anche l'iscrizione alle eliminazioni se il personaggio e cambiato (vedi OnBegin).
    SetClock<public>(Player:player, Line:string):void =
        Watch(Player)
        if (Clock := Clocks[Player]):
            Clock.SetLine(Line)
        else:
            Clock := challenge_clock{Player := Player, Line := MakeHudText(30.0, HudGoldColor)}
            if (set Clocks[Player] = Clock) {}
            Clock.SetLine(Line)

    ClearClock<public>(Player:player):void =
        if (Clock := Clocks[Player]):
            Clock.Remove()
            var Kept:[player]challenge_clock = map{}
            for (Key -> Value : Clocks, Key <> Player):
                if (set Kept[Key] = Value) {}
            set Clocks = Kept

    # Sfida conclusa da Player: record, premi (con limite orario), missioni, avvisi.
    # Score: centesimi di secondo (Rush/Regata) o ancore (Caccia). Place: posizione (1 = primo).
    # Finishers: arrivati finora (percorsi, chiamata all'arrivo) o partecipanti con almeno un'ancora (Caccia, a fine
    # gara); il bonus del 1° posto qui si paga solo con Finishers >= 2. Nei percorsi il primo arriva con Finishers = 1:
    # il suo bonus lo paga PayFirstPlaceBonus quando arriva il secondo.
    # Restituisce true se i premi pieni sono stati pagati (entro il limite orario).
    Finish<public>(Player:player, Kind:challenge_kind, Score:int, Place:int, Finishers:int):logic =
        if (not IsPresent[Player]):
            return false
        Title := ChallengeKindTitle(Kind)
        if (Score <= 0):
            Progression.ShowMessage(Player, Title, "Nessuna ancora raccolta: nessun premio")
            return false
        ScoreText := ChallengeScoreText(Kind, Score)
        OldBest := Progression.GetChallengeBest(Player, Kind)
        var IsRecord:logic = false
        if (ChallengeIsBetter(Kind, Score, OldBest)?):
            Saved := Progression.SetChallengeBest(Player, Kind, Score)
            if (Saved?):
                set IsRecord = true
            else:
                Print("[Sfide] {Progression.PlayerTag(Player)}: record {Title} non salvato")
        Quests.NotifyChallengeFinished(Player, Kind, Score)
        Rewarded := TakeRewardSlot(Player)
        if (Rewarded?):
            Base := if (Kind = challenge_kind.Hunt) then Score * ChallengeRewardPerAnchor else ChallengeRewardArrival
            IsWinner := if (Place = 1 and Finishers >= 2) then true else false
            FirstBonus := if (IsWinner?) then ChallengeRewardFirstPlace else 0
            RecordBonus := if (IsRecord?) then ChallengeRewardRecord else 0
            if (IsRecord?):
                Progression.ShowMessage(Player, "NUOVO RECORD!", "{Title}: {ScoreText}")
            RewardTitle := if (IsWinner?) then "1° POSTO!" else Title
            Progression.AddRewardWithTitle(Player, Base + FirstBonus + RecordBonus, ChallengeRewardReputation, RewardTitle)
        else:
            if (IsRecord?):
                Progression.ShowMessage(Player, "NUOVO RECORD!", "{Title}: {ScoreText}. Premi finiti per quest'ora")
            else:
                Progression.ShowMessage(Player, Title, "{ScoreText}. Premi finiti per quest'ora: riprova piu tardi")
        Print("[Sfide] {Progression.PlayerTag(Player)}: {Title} finita, {ScoreText}, posto {Place}/{Finishers}, record {if (IsRecord?) then "si" else "no"}, premi {if (Rewarded?) then "si" else "no"}")
        Rewarded

    # Bonus del 1° posto di un percorso, pagato quando arriva il secondo. Non conta come sfida in piu nel limite
    # orario: chi lo chiama lo fa solo se l'arrivo del primo era stato premiato (Finish = true).
    PayFirstPlaceBonus<public>(Player:player, Kind:challenge_kind):void =
        if (IsPresent[Player]):
            Progression.AddRewardWithTitle(Player, ChallengeRewardFirstPlace, 0, "1° POSTO!")
            Print("[Sfide] {Progression.PlayerTag(Player)}: bonus 1° posto {ChallengeKindTitle(Kind)}")

    # Chi e in sfida ha eliminato qualcuno (giocatore o Ombra): gara annullata. Chiamato anche da progression_manager.
    VoidForElimination<public>(Player:player):void =
        ForceOut(Player, "GARA ANNULLATA", "In sfida niente armi")

    # -----------------------------------------------------------------------
    # Interno
    # -----------------------------------------------------------------------

    # true (e si conta) se Player ha ancora premi pieni in quest'ora.
    TakeRewardSlot(Player:player):logic =
        Now := GetSimulationElapsedTime()
        Old:[]float = if (Times := RewardTimes[Player]) then Times else array{}
        Recent := for (Time : Old, Now - Time < ChallengeRewardWindow):
            Time
        if (Recent.Length >= ChallengeRewardsPerHour):
            if (set RewardTimes[Player] = Recent) {}
            return false
        if (set RewardTimes[Player] = Recent + array{Now}) {}
        true

    # Fuori dalla sfida per forza: Leave, avviso (Title vuoto = nessuno), segnale ai dispositivi di sfida.
    ForceOut(Player:player, Title:string, Line:string):void =
        if (not IsInChallenge[Player]):
            return
        Leave(Player)
        if (Title.Length > 0):
            Progression.ShowMessage(Player, Title, Line)
        Print("[Sfide] {Progression.PlayerTag(Player)}: fuori dalla sfida ({Title} {Line})")
        ChallengeVoidedEvent.Signal(Player)

    OnPlayerRemoved(Player:player):void =
        ForceOut(Player, "", "uscito dall'isola")
        ClearClock(Player)
        var KeptWatched:[player]fort_character = map{}
        for (Key -> Value : Watched, Key <> Player):
            if (set KeptWatched[Key] = Value) {}
        set Watched = KeptWatched
        var KeptTimes:[player][]float = map{}
        for (Key -> Value : RewardTimes, Key <> Player):
            if (set KeptTimes[Key] = Value) {}
        set RewardTimes = KeptTimes

    # Ascolta le eliminazioni del personaggio attuale di Player (una sola iscrizione per personaggio).
    # Senza effetto se il personaggio non c'e ancora (ci riprova il ciclo di OnBegin).
    Watch(Player:player):void =
        if (Character := Player.GetFortCharacter[]):
            AlreadyWatched := if (Old := Watched[Player], Old = Character) then true else false
            if (not AlreadyWatched?):
                Character.EliminatedEvent().Subscribe(OnCharacterEliminated)
                if (set Watched[Player] = Character) {}

    # Prima la vittima (ritirata), poi chi ha eliminato (gara annullata).
    OnCharacterEliminated(Result:elimination_result):void =
        if (Victim := Result.EliminatedCharacter.GetAgent[], VictimPlayer := player[Victim], IsInChallenge[VictimPlayer]):
            ForceOut(VictimPlayer, "RITIRATO", "Sei stato eliminato")
        if (Killer := Result.EliminatingCharacter?, KillerAgent := Killer.GetAgent[], KillerPlayer := player[KillerAgent], IsInChallenge[KillerPlayer]):
            VoidForElimination(KillerPlayer)
