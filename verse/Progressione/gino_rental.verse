# "Er Noleggio de Gino" (2026-11-28 sera): menu a schermo del noleggio veicoli, aperto parlando con Gino.
# Sostituisce i tre punti noleggio vecchi (pannelli, cartelloni e pulsanti `Noleggio_*`, nascosti e spenti; non cancellati).
# - Gino è un Personaggio (character_device, Tipo di interazione INVIA SOLO EVENTO, testo "Parla con Gino").
# - Parlandogli si apre, solo per quel giocatore, il MENU DEL NOLEGGIO: titolo, saluto, saldo PILA, 3 righe (mezzo, prezzo,
#   stato, pulsante), pulsante CHIUDI. Stesso stile e stessa struttura del menu di Gianni (gianni_shop.verse).
# - Nessuna logica di noleggio duplicata: prezzi (GetPrice), pagamento in PILA, spawn, regole "niente mezzi gratis" e fine
#   noleggio restano in vehicle_rental.verse. Il pulsante chiama vehicle_rental_device.RentFor(Player, Tipo).
# - Se il noleggio parte (o il giocatore ha già il suo mezzo e viene rimesso alla guida) il menu si chiude, così si guida
#   senza il cursore; se la PILA non basta o i mezzi sono tutti in uso il menu resta aperto e si aggiorna.
# - Il menu si chiude con CHIUDI, allontanandosi oltre CloseDistance da Gino o dopo AutoCloseSeconds senza clic.
#
# API (le stesse di gianni_shop.verse, già compilate): character_device.InteractedWithEvent; player_ui (AddWidget con
# InputMode All, RemoveWidget); button_regular / button_loud (OnClick, SetText); text_block; color_block; overlay; stack_box; canvas.

using { /Fortnite.com/Devices }
using { /Fortnite.com/UI }
using { /Fortnite.com/Characters }
using { /UnrealEngine.com/Temporary/UI }
using { /UnrealEngine.com/Temporary/SpatialMath }
using { /UnrealEngine.com/Temporary/Diagnostics }
using { /Verse.org/Colors }
using { /Verse.org/Simulation }

# Testi del menu (localizzabili).
GinoLineText<localizes>(Line:string):message = "{Line}"
GinoBalanceText<localizes>(Amount:int):message = "La tua PILA: {Amount}"
GinoPriceText<localizes>(Price:int):message = "{Price} PILA"
GinoRentText<localizes>:message = "NOLEGGIA"
GinoResumeText<localizes>:message = "RIPRENDI"
GinoBusyText<localizes>:message = "TUTTI IN USO"
GinoMissingText<localizes>(Missing:int):message = "Ti mancano {Missing}"
GinoCloseText<localizes>:message = "CHIUDI"
GinoFooterText<localizes>(Seconds:int):message = "Il mezzo torna da Gino se lo lasci per {Seconds} secondi"

# Colori: gli stessi del menu di Gianni, accento verde come il tendone del casotto.
GinoPanelColor:color = MakeColorFromSRGBValues(14, 20, 32)
GinoRowColor:color = MakeColorFromSRGBValues(30, 40, 58)
GinoGold:color = MakeColorFromSRGBValues(255, 204, 51)
GinoCream:color = MakeColorFromSRGBValues(250, 246, 236)
GinoGrey:color = MakeColorFromSRGBValues(190, 196, 206)
GinoGreen:color = MakeColorFromSRGBValues(120, 220, 140)

# Righe del menu: tipo di mezzo (costanti di vehicle_rental.verse) e nome mostrato (come sulla lavagna del casotto).
# Funzione e non costante: un inizializzatore di modulo non può leggere costanti di un altro file (errore 3502).
GinoRowKinds()<transacts>:[]int = array{RentKindBoat, RentKindSurf, RentKindCross}
GinoRowNames:[]string = array{"Motoscafo", "Tavola da surf", "Moto da cross"}

GinoText(Size:float, TextColor:color)<transacts>:text_block =
    text_block:
        DefaultTextColor := TextColor
        DefaultTextSize := Size
        DefaultShadowOffset := option{vector2{X := 2.0, Y := 2.0}}
        DefaultShadowColor := MakeColorFromSRGBValues(0, 0, 0)
        DefaultShadowOpacity := 0.8

# ---------------------------------------------------------------------------
# Menu di un giocatore (widget suoi, nessun conflitto fra giocatori)
# ---------------------------------------------------------------------------
gino_menu := class:
    Owner:gino_rental_device
    Player:player
    Balance:text_block
    RentButtons:[]button_regular
    StatusTexts:[]text_block
    Root:canvas
    var IsOpen:logic = false
    # Cambia a ogni apertura: il controllo di distanza/timeout di un'apertura vecchia si ferma da solo.
    var OpenToken:int = 0
    var LastActivity:float = 0.0

    Open():void =
        if (IsOpen?):
            return
        if (PlayerUI := GetPlayerUI[Player]):
            PlayerUI.AddWidget(Root, player_ui_slot{ZOrder := 5, InputMode := ui_input_mode.All})
            set IsOpen = true
            set OpenToken += 1
            set LastActivity = GetSimulationElapsedTime()
            Refresh()
            MyToken := OpenToken
            spawn{ WatchClose(MyToken) }

    Close():void =
        if (not IsOpen?):
            return
        if (PlayerUI := GetPlayerUI[Player]):
            PlayerUI.RemoveWidget(Root)
        set IsOpen = false
        set OpenToken += 1

    # Saldo, stato e testo dei pulsanti secondo la PILA e i mezzi liberi in questo momento.
    Refresh():void =
        Have := Owner.Progression.GetAnchors(Player)
        Balance.SetText(GinoBalanceText(Have))
        for (Index -> Button : RentButtons, Kind := GinoRowKinds()[Index], Status := StatusTexts[Index]):
            Price := Owner.Rental.GetPrice(Kind)
            if (Owner.Rental.HasRental[Player, Kind]):
                Button.SetText(GinoResumeText)
                Status.SetText(GinoLineText("È già tuo: torni alla guida gratis"))
            else if (not Owner.Rental.HasFreeSlot[Kind]):
                Button.SetText(GinoBusyText)
                Status.SetText(GinoLineText("Tutti fuori: riprova tra poco"))
            else if (Have < Price):
                Button.SetText(GinoMissingText(Price - Have))
                Status.SetText(GinoLineText("Disponibile"))
            else:
                Button.SetText(GinoRentText)
                Status.SetText(GinoLineText("Disponibile"))

    Rent(Index:int):void =
        if (not IsOpen?):
            return
        set LastActivity = GetSimulationElapsedTime()
        if (Kind := GinoRowKinds()[Index]):
            # Tutta la logica (pagamento PILA, avvisi, spawn, "già tuo") è in vehicle_rental_device.RentFor.
            Got := Owner.Rental.RentFor(Player, Kind)
            if (Got?):
                Print("[Gino] {RentKindName(Kind)}: noleggio a {Owner.Progression.PlayerTag(Player)}")
                Close()
                return
        Refresh()

    # Chiude il menu se il giocatore si allontana da Gino, esce, o resta inattivo troppo a lungo.
    WatchClose(MyToken:int)<suspends>:void =
        loop:
            Sleep(0.5)
            if (OpenToken <> MyToken or not IsOpen?):
                break
            if (not Player.IsActive[]):
                set IsOpen = false
                break
            TooFar := Owner.IsTooFar(Player)
            Idle:logic = if (GetSimulationElapsedTime() - LastActivity > Owner.AutoCloseSeconds) then true else false
            if (TooFar? or Idle?):
                Close()
                break

# Gestore del clic di una riga (un oggetto per pulsante: Verse non ha chiusure con parametri nelle iscrizioni).
gino_rent_handler := class:
    Menu:gino_menu
    Index:int
    OnClick(Message:widget_message):void = Menu.Rent(Index)

gino_close_handler := class:
    Menu:gino_menu
    OnClick(Message:widget_message):void = Menu.Close()

# ---------------------------------------------------------------------------
# Device del menu di Gino
# ---------------------------------------------------------------------------
gino_rental_device<public> := class(creative_device):
    @editable
    Progression:progression_manager = progression_manager{}
    # Il noleggio esistente (Noleggio_Manager): spawner, prezzi e pagamento sono lì.
    @editable
    Rental:vehicle_rental_device = vehicle_rental_device{}
    # Gino (Personaggio, Tipo di interazione INVIA SOLO EVENTO, testo "Parla con Gino").
    @editable
    Renter:character_device = character_device{}

    @editable
    MenuTitle:string = "ER NOLEGGIO DE GINO"
    @editable
    Greeting:string = "Vuoi fare un giro? Si paga in PILA, a ogni noleggio."
    # Il menu si chiude se il giocatore si allontana più di CloseDistance cm da Gino o non clicca per AutoCloseSeconds s.
    @editable
    CloseDistance:float = 600.0
    @editable
    AutoCloseSeconds:float = 60.0

    var Menus:[player]gino_menu = map{}

    OnBegin<override>()<suspends>:void =
        Renter.InteractedWithEvent.Subscribe(OnTalk)
        GetPlayspace().PlayerRemovedEvent().Subscribe(OnPlayerRemoved)
        Print("[Gino] avviato: menu del noleggio con {GinoRowKinds().Length} mezzi")

    OnTalk(Agent:agent):void =
        if (Player := player[Agent]):
            Menu := GetOrMakeMenu(Player)
            Menu.Open()

    OnPlayerRemoved(Player:player):void =
        var Kept:[player]gino_menu = map{}
        for (Key -> Menu : Menus, Key <> Player):
            if (set Kept[Key] = Menu) {}
        set Menus = Kept

    IsTooFar<public>(Player:player)<transacts>:logic =
        if (Character := Player.GetFortCharacter[]):
            Here := Character.GetTransform().Translation
            There := Renter.GetTransform().Translation
            if (Distance(Here, There) > CloseDistance) then true else false
        else:
            true

    GetOrMakeMenu(Player:player):gino_menu =
        if (Existing := Menus[Player]):
            return Existing
        Menu := BuildMenu(Player)
        if (set Menus[Player] = Menu) {}
        Menu

    # Costruisce i widget del menu di un giocatore: riquadro centrale 760 px, righe alte 70 px.
    BuildMenu(Player:player):gino_menu =
        Title := GinoText(40.0, GinoGold)
        Title.SetText(GinoLineText(MenuTitle))
        Subtitle := GinoText(24.0, GinoCream)
        Subtitle.SetText(GinoLineText(Greeting))
        Balance := GinoText(28.0, GinoGold)
        var Buttons:[]button_regular = array{}
        var Statuses:[]text_block = array{}
        var RowSlots:[]stack_box_slot = array{}
        for (Index -> Kind : GinoRowKinds(), RowName := GinoRowNames[Index]):
            NameText := GinoText(26.0, GinoCream)
            NameText.SetText(GinoLineText(RowName))
            StatusText := GinoText(18.0, GinoGreen)
            set Statuses += array{StatusText}
            PriceText := GinoText(26.0, GinoGold)
            PriceText.SetText(GinoPriceText(Rental.GetPrice(Kind)))
            Button := button_regular{DefaultText := GinoRentText}
            set Buttons += array{Button}
            NameBox := stack_box:
                Orientation := orientation.Vertical
                Slots := array:
                    stack_box_slot{Widget := NameText, HorizontalAlignment := horizontal_alignment.Left}
                    stack_box_slot{Widget := StatusText, HorizontalAlignment := horizontal_alignment.Left}
            Row := overlay:
                Slots := array:
                    overlay_slot:
                        Widget := color_block{DefaultColor := GinoRowColor, DefaultOpacity := 0.9, DefaultDesiredSize := vector2{X := 700.0, Y := 70.0}}
                        HorizontalAlignment := horizontal_alignment.Fill
                        VerticalAlignment := vertical_alignment.Fill
                    overlay_slot:
                        Widget := NameBox
                        HorizontalAlignment := horizontal_alignment.Left
                        VerticalAlignment := vertical_alignment.Center
                        Padding := margin{Left := 18.0}
                    overlay_slot:
                        Widget := PriceText
                        HorizontalAlignment := horizontal_alignment.Center
                        VerticalAlignment := vertical_alignment.Center
                        Padding := margin{Left := 120.0}
                    overlay_slot:
                        Widget := Button
                        HorizontalAlignment := horizontal_alignment.Right
                        VerticalAlignment := vertical_alignment.Center
                        Padding := margin{Right := 10.0}
            set RowSlots += array{stack_box_slot{Widget := Row, HorizontalAlignment := horizontal_alignment.Fill, Padding := margin{Top := 6.0}}}
        CloseButton := button_loud{DefaultText := GinoCloseText}
        Footer := GinoText(18.0, GinoGrey)
        AbandonSeconds:int = if (S := Floor[RentAbandonSeconds]) then S else 45
        Footer.SetText(GinoFooterText(AbandonSeconds))
        Content := stack_box:
            Orientation := orientation.Vertical
            Slots := array{
                stack_box_slot{Widget := Title, HorizontalAlignment := horizontal_alignment.Center},
                stack_box_slot{Widget := Subtitle, HorizontalAlignment := horizontal_alignment.Center, Padding := margin{Top := 4.0}},
                stack_box_slot{Widget := Balance, HorizontalAlignment := horizontal_alignment.Center, Padding := margin{Top := 10.0, Bottom := 8.0}}} +
                RowSlots + array{
                stack_box_slot{Widget := Footer, HorizontalAlignment := horizontal_alignment.Center, Padding := margin{Top := 10.0}},
                stack_box_slot{Widget := CloseButton, HorizontalAlignment := horizontal_alignment.Center, Padding := margin{Top := 12.0}}}
        Panel := overlay:
            Slots := array:
                overlay_slot:
                    Widget := color_block{DefaultColor := GinoPanelColor, DefaultOpacity := 0.92, DefaultDesiredSize := vector2{X := 760.0, Y := 200.0}}
                    HorizontalAlignment := horizontal_alignment.Fill
                    VerticalAlignment := vertical_alignment.Fill
                overlay_slot:
                    Widget := Content
                    HorizontalAlignment := horizontal_alignment.Fill
                    VerticalAlignment := vertical_alignment.Center
                    Padding := margin{Left := 30.0, Right := 30.0, Top := 22.0, Bottom := 22.0}
        Root := canvas:
            Slots := array:
                canvas_slot:
                    Anchors := anchors{Minimum := vector2{X := 0.5, Y := 0.5}, Maximum := vector2{X := 0.5, Y := 0.5}}
                    Alignment := vector2{X := 0.5, Y := 0.5}
                    SizeToContent := true
                    Widget := Panel
        Menu := gino_menu{Owner := Self, Player := Player, Balance := Balance, RentButtons := Buttons, StatusTexts := Statuses, Root := Root}
        for (Index -> Button : Buttons):
            Handler := gino_rent_handler{Menu := Menu, Index := Index}
            Button.OnClick().Subscribe(Handler.OnClick)
        CloseHandler := gino_close_handler{Menu := Menu}
        CloseButton.OnClick().Subscribe(CloseHandler.OnClick)
        Menu
