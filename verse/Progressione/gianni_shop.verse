# "Er Baracchin de Gianni" (2026-11-28): negozio a PILA con un NPC bottegaio e un menu a schermo.
# Sostituisce i cartelloni con i pulsanti di pila_shop.verse (che resta nel progetto, con gli attori nascosti e spenti).
# - Il bottegaio è un Personaggio (character_device, Tipo di interazione SOLO INVIO EVENTO, testo "Parla con Gianni").
# - Parlandogli si apre, solo per quel giocatore, il MENU DEL NEGOZIO: titolo, saldo PILA, 6 righe (articolo, prezzo,
#   pulsante "COMPRA"), pulsante "CHIUDI". Se la PILA non basta il pulsante dice quanto manca e non compra.
# - Acquisto: stessa logica di pila_shop.verse: SpendAnchorsWithTitle (avviso "-N PILA") e, se riesce, GrantItem del
#   concessore dell'articolo (i concessori Negozio_Concessore_* già configurati).
# - Il menu prende i comandi (ui_input_mode.All, il cursore compare) e si chiude con CHIUDI o allontanandosi
#   (CloseDistance) o dopo AutoCloseSeconds senza acquisti.
#
# API verificate nel digest: character_device.InteractedWithEvent(agent); player_ui (GetPlayerUI, AddWidget con
# player_ui_slot{InputMode := ui_input_mode.All}, RemoveWidget); button_regular / button_loud (OnClick(): listenable(widget_message),
# SetText); widget_message.Player; text_block; color_block; canvas; stack_box; item_granter_device.GrantItem(Agent);
# fort_character.GetTransform (distanza dal bottegaio).

using { /Fortnite.com/Devices }
using { /Fortnite.com/UI }
using { /Fortnite.com/Characters }
using { /UnrealEngine.com/Temporary/UI }
using { /UnrealEngine.com/Temporary/SpatialMath }
using { /UnrealEngine.com/Temporary/Diagnostics }
using { /Verse.org/Colors }
using { /Verse.org/Simulation }

# Testi del menu (localizzabili).
GianniTitleText<localizes>(Title:string):message = "{Title}"
GianniSubtitleText<localizes>(Line:string):message = "{Line}"
GianniBalanceText<localizes>(Amount:int):message = "La tua PILA: {Amount}"
GianniItemText<localizes>(Name:string):message = "{Name}"
GianniPriceText<localizes>(Price:int):message = "{Price} PILA"
GianniBuyText<localizes>:message = "COMPRA"
GianniMissingText<localizes>(Missing:int):message = "Ti mancano {Missing}"
GianniCloseText<localizes>:message = "CHIUDI"

GianniPanelColor:color = MakeColorFromSRGBValues(14, 20, 32)
GianniRowColor:color = MakeColorFromSRGBValues(30, 40, 58)
GianniGold:color = MakeColorFromSRGBValues(255, 204, 51)
GianniCream:color = MakeColorFromSRGBValues(250, 246, 236)
GianniGrey:color = MakeColorFromSRGBValues(190, 196, 206)

GianniText(Size:float, TextColor:color)<transacts>:text_block =
    text_block:
        DefaultTextColor := TextColor
        DefaultTextSize := Size
        DefaultShadowOffset := option{vector2{X := 2.0, Y := 2.0}}
        DefaultShadowColor := MakeColorFromSRGBValues(0, 0, 0)
        DefaultShadowOpacity := 0.8

# ---------------------------------------------------------------------------
# Un articolo
# ---------------------------------------------------------------------------
gianni_item := class:
    Granter:item_granter_device
    Price:int
    # Nome mostrato nel menu ("Pistola") e titolo dell'avviso ("PISTOLA").
    ItemName:string
    ItemTitle:string

# ---------------------------------------------------------------------------
# Menu di un giocatore (widget suoi, nessun conflitto fra giocatori)
# ---------------------------------------------------------------------------
gianni_menu := class:
    Owner:gianni_shop_device
    Player:player
    Balance:text_block
    BuyButtons:[]button_regular
    CloseButton:button_loud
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

    # Saldo e testo dei pulsanti secondo la PILA attuale.
    Refresh():void =
        Have := Owner.Progression.GetAnchors(Player)
        Balance.SetText(GianniBalanceText(Have))
        for (Index -> Button : BuyButtons, Item := Owner.Items[Index]):
            if (Have >= Item.Price):
                Button.SetText(GianniBuyText)
            else:
                Button.SetText(GianniMissingText(Item.Price - Have))

    Buy(Index:int):void =
        if (not IsOpen?):
            return
        set LastActivity = GetSimulationElapsedTime()
        if (Item := Owner.Items[Index]):
            # Pagamento fuori da qualsiasi condizione: la spesa deve restare (lezione della correzione 2 del noleggio).
            Paid := Owner.Progression.SpendAnchorsWithTitle(Player, Item.Price, "{Owner.ShopTitle} - {Item.ItemTitle}")
            if (Paid?):
                Item.Granter.GrantItem(Player)
                Print("[Gianni] {Item.ItemName}: venduto per {Item.Price} PILA a {Owner.Progression.PlayerTag(Player)}")
            else:
                Have := Owner.Progression.GetAnchors(Player)
                Owner.Progression.ShowMessage(Player, "PILA INSUFFICIENTE", "Per {Item.ItemName} ti mancano {Item.Price - Have} PILA")
        Refresh()

    # Chiude il menu se il giocatore si allontana dal bottegaio, muore/esce, o resta inattivo troppo a lungo.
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
gianni_buy_handler := class:
    Menu:gianni_menu
    Index:int
    OnClick(Message:widget_message):void = Menu.Buy(Index)

gianni_close_handler := class:
    Menu:gianni_menu
    OnClick(Message:widget_message):void = Menu.Close()

# ---------------------------------------------------------------------------
# Device del negozio
# ---------------------------------------------------------------------------
gianni_shop_device<public> := class(creative_device):
    @editable
    Progression:progression_manager = progression_manager{}
    # Il bottegaio (Personaggio, Tipo di interazione SOLO INVIO EVENTO, testo "Parla con Gianni").
    @editable
    Shopkeeper:character_device = character_device{}

    @editable
    ShopTitle:string = "ER BARACCHIN DE GIANNI"
    @editable
    Greeting:string = "Ciao socio! Cosa ti serve?"
    # Il menu si chiude se il giocatore si allontana più di CloseDistance cm dal bottegaio o resta fermo AutoCloseSeconds s.
    @editable
    CloseDistance:float = 600.0
    @editable
    AutoCloseSeconds:float = 60.0

    # Articoli (prezzi approvati dall'utente). Campi singoli: lo strumento MCP non scrive array di device.
    @editable
    Granter1:item_granter_device = item_granter_device{}
    @editable
    Price1:int = 50
    @editable
    Name1:string = "Pistola"
    @editable
    Title1:string = "PISTOLA"
    @editable
    Granter2:item_granter_device = item_granter_device{}
    @editable
    Price2:int = 100
    @editable
    Name2:string = "Fucile a pompa"
    @editable
    Title2:string = "FUCILE A POMPA"
    @editable
    Granter3:item_granter_device = item_granter_device{}
    @editable
    Price3:int = 150
    @editable
    Name3:string = "Fucile d'assalto"
    @editable
    Title3:string = "FUCILE D'ASSALTO"
    @editable
    Granter4:item_granter_device = item_granter_device{}
    @editable
    Price4:int = 15
    @editable
    Name4:string = "Munizioni leggere"
    @editable
    Title4:string = "MUNIZIONI LEGGERE"
    @editable
    Granter5:item_granter_device = item_granter_device{}
    @editable
    Price5:int = 15
    @editable
    Name5:string = "Cartucce"
    @editable
    Title5:string = "CARTUCCE"
    @editable
    Granter6:item_granter_device = item_granter_device{}
    @editable
    Price6:int = 20
    @editable
    Name6:string = "Munizioni medie"
    @editable
    Title6:string = "MUNIZIONI MEDIE"

    var Items<public>:[]gianni_item = array{}
    var Menus:[player]gianni_menu = map{}

    OnBegin<override>()<suspends>:void =
        Candidates := array:
            gianni_item{Granter := Granter1, Price := Price1, ItemName := Name1, ItemTitle := Title1}
            gianni_item{Granter := Granter2, Price := Price2, ItemName := Name2, ItemTitle := Title2}
            gianni_item{Granter := Granter3, Price := Price3, ItemName := Name3, ItemTitle := Title3}
            gianni_item{Granter := Granter4, Price := Price4, ItemName := Name4, ItemTitle := Title4}
            gianni_item{Granter := Granter5, Price := Price5, ItemName := Name5, ItemTitle := Title5}
            gianni_item{Granter := Granter6, Price := Price6, ItemName := Name6, ItemTitle := Title6}
        set Items = for (Item : Candidates, Item.Price > 0, Item.ItemName.Length > 0):
            Item
        Shopkeeper.InteractedWithEvent.Subscribe(OnTalk)
        GetPlayspace().PlayerRemovedEvent().Subscribe(OnPlayerRemoved)
        Print("[Gianni] avviato: {Items.Length} articoli")

    OnTalk(Agent:agent):void =
        if (Player := player[Agent]):
            Menu := GetOrMakeMenu(Player)
            Menu.Open()

    OnPlayerRemoved(Player:player):void =
        var Kept:[player]gianni_menu = map{}
        for (Key -> Menu : Menus, Key <> Player):
            if (set Kept[Key] = Menu) {}
        set Menus = Kept

    IsTooFar<public>(Player:player)<transacts>:logic =
        if (Character := Player.GetFortCharacter[]):
            Here := Character.GetTransform().Translation
            There := Shopkeeper.GetTransform().Translation
            if (Distance(Here, There) > CloseDistance) then true else false
        else:
            true

    GetOrMakeMenu(Player:player):gianni_menu =
        if (Existing := Menus[Player]):
            return Existing
        Menu := BuildMenu(Player)
        if (set Menus[Player] = Menu) {}
        Menu

    # Costruisce i widget del menu di un giocatore: riquadro centrale 760 px, righe alte 54 px.
    BuildMenu(Player:player):gianni_menu =
        Title := GianniText(40.0, GianniGold)
        Title.SetText(GianniTitleText(ShopTitle))
        Subtitle := GianniText(24.0, GianniCream)
        Subtitle.SetText(GianniSubtitleText(Greeting))
        Balance := GianniText(28.0, GianniGold)
        var Buttons:[]button_regular = array{}
        var RowSlots:[]stack_box_slot = array{}
        for (Item : Items):
            NameText := GianniText(26.0, GianniCream)
            NameText.SetText(GianniItemText(Item.ItemName))
            PriceText := GianniText(26.0, GianniGold)
            PriceText.SetText(GianniPriceText(Item.Price))
            Button := button_regular{DefaultText := GianniBuyText}
            set Buttons += array{Button}
            Row := overlay:
                Slots := array:
                    overlay_slot:
                        Widget := color_block{DefaultColor := GianniRowColor, DefaultOpacity := 0.9, DefaultDesiredSize := vector2{X := 700.0, Y := 54.0}}
                        HorizontalAlignment := horizontal_alignment.Fill
                        VerticalAlignment := vertical_alignment.Fill
                    overlay_slot:
                        Widget := NameText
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
        CloseButton := button_loud{DefaultText := GianniCloseText}
        Content := stack_box:
            Orientation := orientation.Vertical
            Slots := array{
                stack_box_slot{Widget := Title, HorizontalAlignment := horizontal_alignment.Center},
                stack_box_slot{Widget := Subtitle, HorizontalAlignment := horizontal_alignment.Center, Padding := margin{Top := 4.0}},
                stack_box_slot{Widget := Balance, HorizontalAlignment := horizontal_alignment.Center, Padding := margin{Top := 10.0, Bottom := 8.0}}} +
                RowSlots + array{
                stack_box_slot{Widget := CloseButton, HorizontalAlignment := horizontal_alignment.Center, Padding := margin{Top := 16.0}}}
        Panel := overlay:
            Slots := array:
                overlay_slot:
                    Widget := color_block{DefaultColor := GianniPanelColor, DefaultOpacity := 0.92, DefaultDesiredSize := vector2{X := 760.0, Y := 200.0}}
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
        Menu := gianni_menu{Owner := Self, Player := Player, Balance := Balance, BuyButtons := Buttons, CloseButton := CloseButton, Root := Root}
        for (Index -> Button : Buttons):
            Handler := gianni_buy_handler{Menu := Menu, Index := Index}
            Button.OnClick().Subscribe(Handler.OnClick)
        CloseHandler := gianni_close_handler{Menu := Menu}
        CloseButton.OnClick().Subscribe(CloseHandler.OnClick)
        Menu

