# Modalita prova (2026-11-29): invulnerabilita, munizioni di riserva ricaricate di continuo,
# attivabile in partita normale solo con un codice segreto di 6 cifre.
# - Un pulsante anonimo (button_device) apre il tastierino, dal 2026-11-30 un popup nativo (popup_menu.verse): i widget
#   Verse non funzionano col controller su console. Il codice giusto attiva la modalita per quel giocatore, per la sola
#   partita in corso. Riaprendo il pulsante da attivi: pagina con DISATTIVA.
# - Tastierino = UNA pagina di 12 pulsanti: 1..9, 0, CANCELLA, CHIUDI (CHIUDI ultimo: il tasto Indietro del controller
#   lo preme). Ogni cifra ri-mostra la pagina; alla sesta si verifica subito il codice.
# - Volo tolto il 2026-11-29: SetLinearVelocity sul personaggio non lo muoveva in partita e UEFN non ha un dispositivo
#   che dia il volo della modalita Creativa in partita normale (jetpack rifiutati dalla politica degli asset).
# - Munizioni: concessori dedicati (ModalitaProva_Munizioni_*) con "Rilascia oggetti alla posizione del giocatore" = Mai,
#   cosi a inventario pieno non cade niente a terra (i concessori del negozio le lasciavano a terra).
# - Il codice si imposta SOLO in editor (campo SecretCode del dispositivo): non sta nel codice sorgente ne nel repository.
#   Codice vuoto = modalita spenta (il pulsante non apre niente).
# - 3 codici sbagliati bloccano il tastierino di quel giocatore per LockSeconds.
# - Dal 2026-11-30 i progressi (PILA, reputazione, sblocchi, boss, missioni) contano anche a modalita attiva:
#   la pausa del 2026-11-29 e stata annullata dall'utente (SetProgressFrozen resta in progression_manager, non usata).
# API verificate nel digest: fort_character.SetVulnerability(logic); button_device.InteractedWithEvent(agent);
# item_granter_device.GrantItem(agent); popup_menu_device.ShowPage/ClosePage (popup_menu.verse).

using { /Fortnite.com/Devices }
using { /Fortnite.com/Characters }
using { /UnrealEngine.com/Temporary/Diagnostics }
using { /Verse.org/Simulation }

TestModeCodeLength:int = 6
# Tipi di pagina aperta per giocatore: decidono il significato dei pulsanti cliccati.
TestModePageCode:int = 0
TestModePageActive:int = 1
TestModePageLocked:int = 2
TestModeTitle:string = "MODALITA PROVA"
TestModeCodeTitle:string = "CODICE"

# Gestore del popup: uno solo per il device, lo stato per giocatore sta nel device.
test_mode_popup_handler := class(popup_menu_handler):
    Owner:test_mode_device

    OnPopupButton<override>(Player:player, Index:int):void =
        Owner.HandleButton(Player, Index)

    # Chiusura senza clic (Indietro, timeout, altro menu, uscita): si azzerano cifre e stato del giocatore.
    OnPopupClosed<override>(Player:player):void =
        Owner.Forget(Player)

test_mode_device<public> := class(creative_device):

    @editable
    Progression:progression_manager = progression_manager{}
    # Gestore dei popup (attore Menu_Popup_Manager).
    @editable
    Menu:popup_menu_device = popup_menu_device{}
    # Pulsante anonimo che apre il tastierino.
    @editable
    AccessButton:button_device = button_device{}
    # Codice di 6 cifre, impostato solo in editor. Vuoto = modalita spenta.
    @editable
    SecretCode:string = ""
    # Concessori di munizioni dedicati (ModalitaProva_Munizioni_*), con rilascio a terra = Mai.
    @editable
    AmmoLight:?item_granter_device = false
    @editable
    AmmoMedium:?item_granter_device = false
    @editable
    AmmoHeavy:?item_granter_device = false
    @editable
    AmmoShells:?item_granter_device = false
    @editable
    AmmoRockets:?item_granter_device = false
    # Ogni quanti secondi si ricaricano munizioni e invulnerabilita (anche dopo una rinascita).
    @editable
    RefillSeconds:float = 3.0
    @editable
    LockSeconds:float = 300.0

    # Stato del tastierino per giocatore: cifre digitate, riga di stato, tipo di pagina aperta.
    var Keyed:[player]string = map{}
    var Notes:[player]string = map{}
    var PageKinds:[player]int = map{}
    var Handler:?test_mode_popup_handler = false
    var ActivePlayers:[player]int = map{}
    var Failures:[player]int = map{}
    var LockedUntil:[player]float = map{}
    # Cambia a ogni attivazione: il ciclo di ricarica di un'attivazione vecchia si ferma da solo.
    var Generation:int = 0

    OnBegin<override>()<suspends>:void =
        set Handler = option{test_mode_popup_handler{Owner := Self}}
        AccessButton.InteractedWithEvent.Subscribe(OnPressed)
        GetPlayspace().PlayerRemovedEvent().Subscribe(OnPlayerRemoved)
        if (SecretCode.Length <> TestModeCodeLength):
            Print("[ModalitaProva] spenta: codice non impostato o non di {TestModeCodeLength} cifre")

    OnPressed(Agent:agent):void =
        if (Player := player[Agent], SecretCode.Length = TestModeCodeLength):
            Forget(Player)
            ShowCurrent(Player)

    OnPlayerRemoved(Player:player):void =
        Deactivate(Player)
        Forget(Player)

    # Azzera cifre, riga di stato e tipo di pagina del giocatore.
    Forget(Player:player):void =
        var KeptKeyed:[player]string = map{}
        for (Key -> Value : Keyed, Key <> Player):
            if (set KeptKeyed[Key] = Value) {}
        set Keyed = KeptKeyed
        var KeptNotes:[player]string = map{}
        for (Key -> Value : Notes, Key <> Player):
            if (set KeptNotes[Key] = Value) {}
        set Notes = KeptNotes
        var KeptKinds:[player]int = map{}
        for (Key -> Value : PageKinds, Key <> Player):
            if (set KeptKinds[Key] = Value) {}
        set PageKinds = KeptKinds

    # Mostra la pagina giusta: modalita attiva, tastierino bloccato o tastierino.
    ShowCurrent(Player:player):void =
        if (H := Handler?):
            var Page:popup_page = popup_page{Title := TestModeCodeTitle, Description := "", Buttons := array{"CHIUDI"}}
            if (IsActive[Player]):
                if (set PageKinds[Player] = TestModePageActive) {}
                set Page = popup_page{Title := TestModeTitle, Description := "Modalita prova attiva", Buttons := array{"DISATTIVA", "CHIUDI"}}
            else if (IsLocked[Player]):
                if (set PageKinds[Player] = TestModePageLocked) {}
                set Page = popup_page{Title := TestModeCodeTitle, Description := LockedLine(Player), Buttons := array{"CHIUDI"}}
            else:
                if (set PageKinds[Player] = TestModePageCode) {}
                Digits := if (Typed := Keyed[Player]) then Typed else ""
                var Masked:string = ""
                for (Index := 0..TestModeCodeLength - 1):
                    Mark := if (Index < Digits.Length) then "*" else "_"
                    set Masked += if (Index = 0) then Mark else " {Mark}"
                Note := if (Line := Notes[Player]) then Line else ""
                set Page = popup_page{Title := TestModeCodeTitle, Description := "{Masked}\n{Note}", Buttons := array{"1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "CANCELLA", "CHIUDI"}}
            Shown := Menu.ShowPage(Player, Page, H)
            if (not Shown?):
                Print("[ModalitaProva] menu non mostrato")

    # "Bloccato per N s" con i secondi che restano.
    LockedLine(Player:player):string =
        if (Until := LockedUntil[Player], Left := Ceil[Until - GetSimulationElapsedTime()]):
            "Bloccato per {Max(Left, 1)} s"
        else:
            "Bloccato"

    # Clic su un pulsante (il popup si e gia chiuso da solo).
    HandleButton(Player:player, Index:int):void =
        Kind := if (K := PageKinds[Player]) then K else TestModePageCode
        if (Kind = TestModePageActive):
            if (Index = 0):
                Deactivate(Player)
            Forget(Player)
        else if (Kind = TestModePageLocked):
            Forget(Player)
        else:
            Digits := if (Typed := Keyed[Player]) then Typed else ""
            DigitLabels:[]string = array{"1", "2", "3", "4", "5", "6", "7", "8", "9", "0"}
            if (Digit := DigitLabels[Index]):
                SubmitDigit(Player, Digits, Digit)
            else if (Index = 10):
                # CANCELLA: azzera e ri-mostra.
                if (set Keyed[Player] = "") {}
                if (set Notes[Player] = "") {}
                ShowCurrent(Player)
            else:
                # CHIUDI: il popup e gia chiuso.
                Forget(Player)

    # Aggiunge una cifra; alla sesta verifica subito il codice.
    SubmitDigit(Player:player, Digits:string, Digit:string):void =
        if (Digits.Length >= TestModeCodeLength):
            return
        Total := "{Digits}{Digit}"
        if (Total.Length < TestModeCodeLength):
            if (set Keyed[Player] = Total) {}
            if (set Notes[Player] = "") {}
            ShowCurrent(Player)
            return
        # Sesta cifra: si verifica il codice e le cifre non restano in memoria.
        if (set Keyed[Player] = "") {}
        Accepted := TryCode(Player, Total)
        if (Accepted?):
            Forget(Player)
        else:
            if (IsLocked[Player]):
                if (set Notes[Player] = "") {}
            else:
                if (set Notes[Player] = "Codice non valido") {}
            ShowCurrent(Player)

    IsActive<public>(Player:player)<transacts><decides>:void =
        ActivePlayers[Player]

    IsLocked(Player:player)<transacts><decides>:void =
        Until := LockedUntil[Player]
        GetSimulationElapsedTime() < Until

    # Controlla il codice inserito. true = attivata.
    TryCode(Player:player, Entered:string):logic =
        if (IsLocked[Player]):
            return false
        if (Entered = SecretCode):
            if (set Failures[Player] = 0) {}
            Activate(Player)
            return true
        Count := (if (Old := Failures[Player]) then Old else 0) + 1
        if (Count >= 3):
            if (set Failures[Player] = 0) {}
            if (set LockedUntil[Player] = GetSimulationElapsedTime() + LockSeconds) {}
        else:
            if (set Failures[Player] = Count) {}
        false

    Activate(Player:player):void =
        if (IsActive[Player]):
            return
        set Generation += 1
        MyGeneration := Generation
        if (set ActivePlayers[Player] = MyGeneration) {}
        Progression.ShowMessage(Player, "MODALITA PROVA", "Attiva: invulnerabile e munizioni infinite")
        Print("[ModalitaProva] attivata per {Progression.PlayerTag(Player)}")
        spawn{ RefillLoop(Player, MyGeneration) }

    Deactivate<public>(Player:player):void =
        if (not IsActive[Player]):
            return
        var Kept:[player]int = map{}
        for (Key -> Gen : ActivePlayers, Key <> Player):
            if (set Kept[Key] = Gen) {}
        set ActivePlayers = Kept
        if (Character := Player.GetFortCharacter[]):
            Character.SetVulnerability(true)
        Progression.ShowMessage(Player, "MODALITA PROVA", "Disattivata")
        Print("[ModalitaProva] disattivata per {Progression.PlayerTag(Player)}")

    RefillLoop(Player:player, MyGeneration:int)<suspends>:void =
        loop:
            if (Gen := ActivePlayers[Player], Gen = MyGeneration):
                if (Character := Player.GetFortCharacter[]):
                    Character.SetVulnerability(false)
                Granters:[]?item_granter_device = array{AmmoLight, AmmoMedium, AmmoHeavy, AmmoShells, AmmoRockets}
                for (Maybe : Granters, Granter := Maybe?):
                    Granter.GrantItem(Player)
            else:
                break
            Sleep(RefillSeconds)
