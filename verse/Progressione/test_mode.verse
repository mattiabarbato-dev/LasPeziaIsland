# Modalita prova (2026-11-29): invulnerabilita, munizioni di riserva ricaricate di continuo,
# attivabile in partita normale solo con un codice segreto di 6 cifre.
# - Un pulsante anonimo (button_device) apre un tastierino a schermo; il codice giusto attiva la modalita
#   per quel giocatore, per la sola partita in corso. Riaprendo il pulsante da attivi: disattiva.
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
# item_granter_device.GrantItem(agent); player_ui AddWidget/RemoveWidget.

using { /Fortnite.com/Devices }
using { /Fortnite.com/UI }
using { /Fortnite.com/Characters }
using { /UnrealEngine.com/Temporary/UI }
using { /UnrealEngine.com/Temporary/SpatialMath }
using { /UnrealEngine.com/Temporary/Diagnostics }
using { /Verse.org/Colors }
using { /Verse.org/Simulation }

TestModeCodeLength:int = 6

test_mode_device<public> := class(creative_device):

    @editable
    Progression:progression_manager = progression_manager{}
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

    var Pads:[player]test_mode_pad = map{}
    var ActivePlayers:[player]int = map{}
    var Failures:[player]int = map{}
    var LockedUntil:[player]float = map{}
    # Cambia a ogni attivazione: il ciclo di ricarica di un'attivazione vecchia si ferma da solo.
    var Generation:int = 0

    OnBegin<override>()<suspends>:void =
        AccessButton.InteractedWithEvent.Subscribe(OnPressed)
        GetPlayspace().PlayerRemovedEvent().Subscribe(OnPlayerRemoved)
        if (SecretCode.Length <> TestModeCodeLength):
            Print("[ModalitaProva] spenta: codice non impostato o non di {TestModeCodeLength} cifre")

    OnPressed(Agent:agent):void =
        if (Player := player[Agent], SecretCode.Length = TestModeCodeLength):
            Pad := GetPad(Player)
            Pad.Open()

    GetPad(Player:player):test_mode_pad =
        if (Existing := Pads[Player]):
            Existing
        else:
            Pad := MakeTestModePad(Self, Player)
            if (set Pads[Player] = Pad) {}
            Pad

    OnPlayerRemoved(Player:player):void =
        Deactivate(Player)
        var KeptPads:[player]test_mode_pad = map{}
        for (Key -> Pad : Pads, Key <> Player):
            if (set KeptPads[Key] = Pad) {}
        set Pads = KeptPads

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

# ---------------------------------------------------------------------------
# Tastierino (uno per giocatore)
# ---------------------------------------------------------------------------

test_mode_pad := class:
    Owner:test_mode_device
    Player:player
    Root:canvas
    Display:text_block
    Status:text_block
    KeysBox:widget
    ActiveBox:widget
    var Entered:string = ""
    var IsOpen:logic = false

    Open():void =
        if (IsOpen?):
            return
        if (PlayerUI := GetPlayerUI[Player]):
            PlayerUI.AddWidget(Root, player_ui_slot{ZOrder := 6, InputMode := ui_input_mode.All})
            set IsOpen = true
            set Entered = ""
            Refresh("")

    Close():void =
        if (not IsOpen?):
            return
        if (PlayerUI := GetPlayerUI[Player]):
            PlayerUI.RemoveWidget(Root)
        set IsOpen = false
        set Entered = ""

    Refresh(Line:string):void =
        Active:logic = if (Owner.IsActive[Player]) then true else false
        KeysBox.SetVisibility(if (Active?) then widget_visibility.Collapsed else widget_visibility.Visible)
        ActiveBox.SetVisibility(if (Active?) then widget_visibility.Visible else widget_visibility.Collapsed)
        var Masked:string = ""
        for (Index := 0..TestModeCodeLength - 1):
            set Masked += if (Index < Entered.Length) then "* " else "_ "
        Display.SetText(ShopLabelText(if (Active?) then "ATTIVA" else Masked))
        Status.SetText(ShopLabelText(Line))

    PressDigit(Digit:string):void =
        if (Entered.Length < TestModeCodeLength):
            set Entered += Digit
        Refresh("")

    Clear():void =
        set Entered = ""
        Refresh("")

    Confirm():void =
        if (Entered.Length <> TestModeCodeLength):
            Refresh("Servono {TestModeCodeLength} cifre")
            return
        Code := Entered
        set Entered = ""
        Accepted := Owner.TryCode(Player, Code)
        if (Accepted?):
            Close()
        else:
            Refresh("Codice non valido")

    TurnOff():void =
        Owner.Deactivate(Player)
        Close()

test_mode_digit_handler := class:
    Pad:test_mode_pad
    Digit:string
    OnClick(Message:widget_message):void = Pad.PressDigit(Digit)

test_mode_action_handler := class:
    Pad:test_mode_pad
    Action:int
    OnClick(Message:widget_message):void =
        if (Action = 0) then Pad.Clear()
        else if (Action = 1) then Pad.Confirm()
        else if (Action = 3) then Pad.TurnOff()
        else Pad.Close()

TestModeKeyWidth:float = 64.0

MakeTestModePad(Owner:test_mode_device, Player:player):test_mode_pad =
    Display := ShopText(28.0, ShopGold)
    Display.SetJustification(text_justification.Center)
    Status := ShopText(16.0, ShopCream)
    Status.SetJustification(text_justification.Center)
    Digits:[]string = array{"1", "2", "3", "4", "5", "6", "7", "8", "9", "C", "0", "OK"}
    Keys := for (Label : Digits):
        MakeShopButton(TestModeKeyWidth, Label)
    Rows := for (Row := 0..3):
        RowSlots := for (Col := 0..2, Key := Keys[Row * 3 + Col]):
            stack_box_slot{Widget := Key.Button, Padding := margin{Left := 4.0, Right := 4.0, Top := 4.0, Bottom := 4.0}}
        stack_box_slot{Widget := stack_box{Orientation := orientation.Horizontal, Slots := RowSlots}, HorizontalAlignment := horizontal_alignment.Center}
    KeysBox := stack_box{Orientation := orientation.Vertical, Slots := Rows}
    OffBtn := MakeShopButton(220.0, "DISATTIVA")
    ActiveBox := stack_box:
        Orientation := orientation.Vertical
        Slots := array:
            stack_box_slot{Widget := OffBtn.Button, HorizontalAlignment := horizontal_alignment.Center, Padding := margin{Top := 8.0}}
    CloseBtn := MakeShopButton(140.0, "CHIUDI")
    CloseBtn.Set("CHIUDI", false)
    Title := ShopText(22.0, ShopGold)
    Title.SetText(ShopLabelText("CODICE"))
    Content := stack_box:
        Orientation := orientation.Vertical
        Slots := array:
            stack_box_slot{Widget := Title, HorizontalAlignment := horizontal_alignment.Center}
            stack_box_slot{Widget := Display, HorizontalAlignment := horizontal_alignment.Center, Padding := margin{Top := 6.0, Bottom := 6.0}}
            stack_box_slot{Widget := KeysBox, HorizontalAlignment := horizontal_alignment.Center}
            stack_box_slot{Widget := ActiveBox, HorizontalAlignment := horizontal_alignment.Center}
            stack_box_slot{Widget := Status, HorizontalAlignment := horizontal_alignment.Center, Padding := margin{Top := 6.0}}
            stack_box_slot{Widget := CloseBtn.Button, HorizontalAlignment := horizontal_alignment.Center, Padding := margin{Top := 10.0}}
    Panel := overlay:
        Slots := array:
            overlay_slot:
                Widget := color_block{DefaultColor := ShopPanelColor, DefaultOpacity := 0.94, DefaultDesiredSize := vector2{X := 10.0, Y := 10.0}}
                HorizontalAlignment := horizontal_alignment.Fill
                VerticalAlignment := vertical_alignment.Fill
            overlay_slot:
                Widget := Content
                HorizontalAlignment := horizontal_alignment.Fill
                VerticalAlignment := vertical_alignment.Fill
                Padding := margin{Left := 22.0, Right := 22.0, Top := 16.0, Bottom := 16.0}
    Root := canvas:
        Slots := array:
            canvas_slot:
                Anchors := anchors{Minimum := vector2{X := 0.5, Y := 0.5}, Maximum := vector2{X := 0.5, Y := 0.5}}
                Alignment := vector2{X := 0.5, Y := 0.5}
                SizeToContent := true
                Widget := Panel
    Pad := test_mode_pad{Owner := Owner, Player := Player, Root := Root, Display := Display, Status := Status, KeysBox := KeysBox, ActiveBox := ActiveBox}
    for (Index -> Key : Keys, Label := Digits[Index]):
        if (Label = "C"):
            Key.Button.OnClick().Subscribe(test_mode_action_handler{Pad := Pad, Action := 0}.OnClick)
        else if (Label = "OK"):
            Key.Button.OnClick().Subscribe(test_mode_action_handler{Pad := Pad, Action := 1}.OnClick)
        else:
            Key.Button.OnClick().Subscribe(test_mode_digit_handler{Pad := Pad, Digit := Label}.OnClick)
    OffBtn.Button.OnClick().Subscribe(test_mode_action_handler{Pad := Pad, Action := 3}.OnClick)
    CloseBtn.Button.OnClick().Subscribe(test_mode_action_handler{Pad := Pad, Action := 4}.OnClick)
    Pad
