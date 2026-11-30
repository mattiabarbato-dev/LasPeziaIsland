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
GinoFooterText<localizes>(Duration:string):message = "Il mezzo resta tuo finche lo usi: torna da Gino se lo lasci per {Duration}"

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
# Colonna del menu (2026-11-29): 0 = IN MARE, 1 = SU STRADA.
GinoRowColumns:[]int = array{0, 0, 1}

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
    RentButtons:[]shop_button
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
                Button.Set("RIPRENDI", true)
                Status.SetText(GinoLineText("È già tuo: torni alla guida gratis"))
            else if (not Owner.Rental.HasFreeSlot[Kind]):
                Button.Set("TUTTI IN USO", false)
                Status.SetText(GinoLineText("Tutti fuori: riprova tra poco"))
            else if (Have < Price):
                Button.Set("MANCANO {Price - Have}", false)
                Status.SetText(GinoLineText("Disponibile"))
            else:
                Button.Set("NOLEGGIA", true)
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
                Owner.Quests.NotifyRental(Player, Kind)
                Close()
                return
        Refresh()

    # Pulsante "MISSIONI DI GINO": chiude il menu e apre quello delle missioni.
    OpenQuests():void =
        if (not IsOpen?):
            return
        Close()
        Owner.Quests.OpenFor(Player, quest_giver.Gino)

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

gino_quests_handler := class:
    Menu:gino_menu
    OnClick(Message:widget_message):void = Menu.OpenQuests()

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
    # Missioni: Gino le offre (OpenFor) e riceve i noleggi (NotifyRental). Collegato in editor.
    @editable
    Quests:quest_manager_device = quest_manager_device{}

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

    # Costruisce il menu di un giocatore (2026-11-29): due colonne IN MARE | SU STRADA, righe da 56 px con nome e stato,
    # pulsanti 130x32 (shop_widgets.verse). Prima: una colonna con i pulsanti Fortnite grandi.
    BuildMenu(Player:player):gino_menu =
        Balance := ShopText(20.0, ShopGold)
        var Buttons:[]shop_button = array{}
        var Statuses:[]text_block = array{}
        var SeaRows:[]widget = array{}
        var RoadRows:[]widget = array{}
        for (Index -> Kind : GinoRowKinds(), RowName := GinoRowNames[Index]):
            NameText := ShopText(19.0, ShopCream)
            NameText.SetText(GinoLineText(RowName))
            StatusText := ShopText(14.0, ShopGreen)
            set Statuses += array{StatusText}
            NameBox := stack_box:
                Orientation := orientation.Vertical
                Slots := array:
                    stack_box_slot{Widget := NameText, HorizontalAlignment := horizontal_alignment.Left}
                    stack_box_slot{Widget := StatusText, HorizontalAlignment := horizontal_alignment.Left}
            PriceText := ShopText(18.0, ShopGold)
            PriceText.SetText(GinoPriceText(Rental.GetPrice(Kind)))
            Btn := MakeShopButton(130.0, "NOLEGGIA")
            set Buttons += array{Btn}
            Row := MakeShopRow(NameBox, PriceText, Btn, 56.0)
            Column:int = if (C := GinoRowColumns[Index]) then C else 0
            if (Column = 0):
                set SeaRows += array{Row}
            else:
                set RoadRows += array{Row}
        # Riga delle missioni in fondo alla colonna SU STRADA: nome a sinistra e pulsante a destra.
        QuestsName := ShopText(19.0, ShopCream)
        QuestsName.SetText(GinoLineText("Lavoretti per Gino"))
        QuestsBtn := MakeShopButton(180.0, "MISSIONI DI GINO")
        set RoadRows += array{MakeShopRow(QuestsName, ShopText(1.0, ShopGold), QuestsBtn, 56.0)}
        var Columns:[]widget = array{}
        if (SeaRows.Length > 0):
            set Columns += array{MakeShopColumn("IN MARE", SeaRows)}
        if (RoadRows.Length > 0):
            set Columns += array{MakeShopColumn("SU STRADA", RoadRows)}
        Footer := ShopText(14.0, ShopGrey)
        AbandonSeconds:int = if (S := Floor[RentAbandonSeconds]) then S else 240
        Minutes := Quotient[AbandonSeconds, 60] or 0
        Duration:string = if (Mod[AbandonSeconds, 60] = 0, Minutes > 0) then (if (Minutes = 1) then "1 minuto" else "{Minutes} minuti") else "{AbandonSeconds} secondi"
        Footer.SetText(GinoFooterText(Duration))
        CloseBtn := MakeShopButton(140.0, "CHIUDI")
        CloseBtn.Set("CHIUDI", false)
        Root := MakeShopPanel(MenuTitle, Greeting, Balance, Columns, option{Footer}, CloseBtn)
        Menu := gino_menu{Owner := Self, Player := Player, Balance := Balance, RentButtons := Buttons, StatusTexts := Statuses, Root := Root}
        for (Index -> Btn : Buttons):
            Handler := gino_rent_handler{Menu := Menu, Index := Index}
            Btn.Button.OnClick().Subscribe(Handler.OnClick)
        QuestsHandler := gino_quests_handler{Menu := Menu}
        QuestsBtn.Button.OnClick().Subscribe(QuestsHandler.OnClick)
        CloseHandler := gino_close_handler{Menu := Menu}
        CloseBtn.Button.OnClick().Subscribe(CloseHandler.OnClick)
        Menu
