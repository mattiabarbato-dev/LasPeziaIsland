# "Er Baracchin de Gianni" (2026-11-28, armeria 2026-11-29): negozio a PILA con un NPC bottegaio e un menu a schede.
# Sostituisce i cartelloni con i pulsanti di pila_shop.verse (che resta nel progetto, con gli attori nascosti e spenti).
# - Il bottegaio e un Personaggio (character_device, Tipo di interazione SOLO INVIO EVENTO, testo "Parla con Gianni").
# - Parlandogli si apre, solo per quel giocatore, il MENU DEL NEGOZIO: titolo, saldo PILA, barra di 7 schede (le categorie
#   di armory_catalog.verse), righe su due colonne (articolo, rarita o testo di sblocco, prezzo, pulsante), pulsante "CHIUDI".
# - Gli articoli vengono da ArmoryCatalog(): 44 articoli, ognuno con il suo concessore (campo Granter_<Id>, collegato per id).
# - Stato di una riga: sbloccata e PILA sufficiente = COMPRA (oro); sbloccata e PILA scarsa = "MANCANO N" (grigio);
#   bloccata = "BLOCCATA" (grigio) con sotto "Sblocca: <missione>" / "Batti ..." / "Notte delle Ombre". Una riga bloccata
#   non paga e non da niente.
# - Lo sblocco: UnlockQuest = "" (iniziale), oppure IsQuestCompleted[Player, UnlockQuest]; "notte" resta bloccata
#   (segnaposto del capitolo notturno).
# - Acquisto: SpendAnchorsWithTitle (avviso "-N PILA") e, se riesce, GrantItem del concessore dell'articolo.
# - Il menu prende i comandi (ui_input_mode.All, il cursore compare) e si chiude con CHIUDI o allontanandosi
#   (CloseDistance) o dopo AutoCloseSeconds senza acquisti.
#
# API verificate nel digest: character_device.InteractedWithEvent(agent); player_ui (GetPlayerUI, AddWidget con
# player_ui_slot{InputMode := ui_input_mode.All}, RemoveWidget); widget.SetVisibility(widget_visibility); button OnClick;
# text_block; stack_box; item_granter_device.GrantItem(Agent); fort_character.GetTransform.

using { /Fortnite.com/Devices }
using { /Fortnite.com/UI }
using { /Fortnite.com/Characters }
using { /UnrealEngine.com/Temporary/UI }
using { /UnrealEngine.com/Temporary/SpatialMath }
using { /UnrealEngine.com/Temporary/Diagnostics }
using { /Verse.org/Colors }
using { /Verse.org/Simulation }

# Testi del menu (localizzabili).
GianniBalanceText<localizes>(Amount:int):message = "La tua PILA: {Amount}"
GianniItemText<localizes>(Name:string):message = "{Name}"
GianniPriceText<localizes>(Price:int):message = "{Price} PILA"

GianniRowHeight:float = 72.0
GianniNameWidth:float = 140.0
GianniTabWidth:float = 118.0

# Testo che dice come sbloccare un articolo.
GianniLockText(UnlockQuest:string)<transacts>:string =
    if (UnlockQuest = "boss_faro"):
        return "Batti il Capo delle Ombre"
    if (UnlockQuest = "boss_garibaldi"):
        return "Batti il Signore delle Ombre"
    if (UnlockQuest = "boss_verdi"):
        return "Batti la Regina degli Specchi"
    if (UnlockQuest = "notte"):
        return "Sblocca: Notte delle Ombre"
    if (Quest := FindQuest[UnlockQuest]):
        return "Sblocca: {Quest.Title}"
    "Sblocca: {UnlockQuest}"

# Vero se l'articolo e disponibile per il giocatore.
GianniUnlocked(Progression:progression_manager, Player:player, Def:armory_item)<transacts>:logic =
    if (Def.UnlockQuest = ""):
        return true
    if (Def.UnlockQuest = "notte"):
        return false
    if (Progression.IsQuestCompleted[Player, Def.UnlockQuest]):
        return true
    false

# ---------------------------------------------------------------------------
# Un articolo e una riga del menu
# ---------------------------------------------------------------------------
gianni_item := class:
    Def:armory_item
    Granter:item_granter_device

gianni_row := class:
    Button:shop_button
    # Seconda riga di testo: rarita se sbloccato, come sbloccare se bloccato.
    Sub:text_block

# ---------------------------------------------------------------------------
# Menu di un giocatore (widget suoi, nessun conflitto fra giocatori)
# ---------------------------------------------------------------------------
gianni_menu := class:
    Owner:gianni_shop_device
    Player:player
    Balance:text_block
    Rows:[]gianni_row
    Tabs:[]shop_button
    Contents:[]widget
    CloseButton:shop_button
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

    # Mostra solo la scheda scelta e colora la sua linguetta.
    SelectTab(Selected:int):void =
        for (Index -> Content : Contents):
            Content.SetVisibility(if (Index = Selected) then widget_visibility.Visible else widget_visibility.Collapsed)
        for (Index -> Tab : Tabs):
            Name := if (N := ArmoryCategoryNames[Index]) then N else ""
            Active:logic = if (Index = Selected) then true else false
            Tab.Set(Name, Active)
        set LastActivity = GetSimulationElapsedTime()

    # Saldo e stato di ogni riga secondo la PILA e gli sblocchi attuali.
    Refresh():void =
        Have := Owner.Progression.GetAnchors(Player)
        Balance.SetText(GianniBalanceText(Have))
        for (Index -> Row : Rows, Item := Owner.Items[Index]):
            Def := Item.Def
            Unlocked := GianniUnlocked(Owner.Progression, Player, Def)
            if (Unlocked?):
                Rarity := if (R := RarityNames[Def.Rarity]) then R else ""
                Row.Sub.SetText(GianniItemText(Rarity))
                if (Have >= Def.Price):
                    Row.Button.Set("COMPRA", true)
                else:
                    Row.Button.Set("MANCANO {Def.Price - Have}", false)
            else:
                Row.Sub.SetText(GianniItemText(GianniLockText(Def.UnlockQuest)))
                Row.Button.Set("BLOCCATA", false)

    Buy(Index:int):void =
        if (not IsOpen?):
            return
        set LastActivity = GetSimulationElapsedTime()
        if (Item := Owner.Items[Index]):
            Def := Item.Def
            Unlocked := GianniUnlocked(Owner.Progression, Player, Def)
            if (not Unlocked?):
                # Bloccata: niente pagamento e niente oggetto.
                Owner.Progression.ShowMessage(Player, "BLOCCATA", "{Def.Name}: {GianniLockText(Def.UnlockQuest)}")
            else:
                # Pagamento fuori da qualsiasi condizione: la spesa deve restare (lezione della correzione 2 del noleggio).
                Paid := Owner.Progression.SpendAnchorsWithTitle(Player, Def.Price, "{Owner.ShopTitle} - {Def.Name}")
                if (Paid?):
                    Item.Granter.GrantItem(Player)
                    Print("[Gianni] {Def.Name}: venduto per {Def.Price} PILA a {Owner.Progression.PlayerTag(Player)}")
                else:
                    Have := Owner.Progression.GetAnchors(Player)
                    Owner.Progression.ShowMessage(Player, "PILA INSUFFICIENTE", "Per {Def.Name} ti mancano {Def.Price - Have} PILA")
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

gianni_tab_handler := class:
    Menu:gianni_menu
    Index:int
    OnClick(Message:widget_message):void = Menu.SelectTab(Index)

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
    # Il menu si chiude se il giocatore si allontana piu di CloseDistance cm dal bottegaio o resta fermo AutoCloseSeconds s.
    @editable
    CloseDistance:float = 600.0
    @editable
    AutoCloseSeconds:float = 60.0

    # Concessori dell'armeria: un campo per articolo del catalogo (lo strumento MCP non scrive array di device).
    # Il nome e Granter_<Id>; GranterFor(Id) li cerca per id.
    @editable
    Granter_Pistol_SemiAuto:item_granter_device = item_granter_device{}
    @editable
    Granter_Pistol_SemiAuto_Suppressed:item_granter_device = item_granter_device{}
    @editable
    Granter_Pistol_SixShooter:item_granter_device = item_granter_device{}
    @editable
    Granter_DualPistol_SemiAuto:item_granter_device = item_granter_device{}
    @editable
    Granter_Pistol_HandCannon:item_granter_device = item_granter_device{}
    @editable
    Granter_Pistol_Scoped:item_granter_device = item_granter_device{}
    @editable
    Granter_Pistol_AutoHeavy:item_granter_device = item_granter_device{}
    @editable
    Granter_Pistol_RapidFireSMG:item_granter_device = item_granter_device{}
    @editable
    Granter_Pistol_BurstFireSMG:item_granter_device = item_granter_device{}
    @editable
    Granter_Pistol_Scavenger:item_granter_device = item_granter_device{}
    @editable
    Granter_Pistol_AutoHeavyPDW:item_granter_device = item_granter_device{}
    @editable
    Granter_Pistol_AutoHeavySuppressed:item_granter_device = item_granter_device{}
    @editable
    Granter_Shotgun_Standard:item_granter_device = item_granter_device{}
    @editable
    Granter_Shotgun_Combat:item_granter_device = item_granter_device{}
    @editable
    Granter_Shotgun_Charge:item_granter_device = item_granter_device{}
    @editable
    Granter_Shotgun_BreakBarrel:item_granter_device = item_granter_device{}
    @editable
    Granter_Shotgun_AutoDrum:item_granter_device = item_granter_device{}
    @editable
    Granter_Shotgun_HighSemiAuto:item_granter_device = item_granter_device{}
    @editable
    Granter_Assault_Auto:item_granter_device = item_granter_device{}
    @editable
    Granter_Assault_PistolCaliber_AR:item_granter_device = item_granter_device{}
    @editable
    Granter_Assault_Heavy:item_granter_device = item_granter_device{}
    @editable
    Granter_Assault_Suppressed:item_granter_device = item_granter_device{}
    @editable
    Granter_Assault_Surgical:item_granter_device = item_granter_device{}
    @editable
    Granter_Assault_LMG:item_granter_device = item_granter_device{}
    @editable
    Granter_Sniper_BoltAction_Scope:item_granter_device = item_granter_device{}
    @editable
    Granter_Sniper_NoScope:item_granter_device = item_granter_device{}
    @editable
    Granter_Sniper_Crossbow:item_granter_device = item_granter_device{}
    @editable
    Granter_Sniper_Suppressed_Scope:item_granter_device = item_granter_device{}
    @editable
    Granter_Assault_Surgical_Thermal:item_granter_device = item_granter_device{}
    @editable
    Granter_Sniper_Heavy:item_granter_device = item_granter_device{}
    @editable
    Granter_Launcher_Snowball:item_granter_device = item_granter_device{}
    @editable
    Granter_Launcher_Egg:item_granter_device = item_granter_device{}
    @editable
    Granter_Launcher_Pumpkin:item_granter_device = item_granter_device{}
    @editable
    Granter_Launcher_Grenade:item_granter_device = item_granter_device{}
    @editable
    Granter_Launcher_Rocket:item_granter_device = item_granter_device{}
    @editable
    Granter_Launcher_Military:item_granter_device = item_granter_device{}
    @editable
    Granter_Assault_Auto_VR:item_granter_device = item_granter_device{}
    @editable
    Granter_Assault_Auto_SR:item_granter_device = item_granter_device{}
    @editable
    Granter_Assault_Heavy_SR:item_granter_device = item_granter_device{}
    @editable
    Granter_ammo_leggere:item_granter_device = item_granter_device{}
    @editable
    Granter_ammo_medie:item_granter_device = item_granter_device{}
    @editable
    Granter_ammo_cartucce:item_granter_device = item_granter_device{}
    @editable
    Granter_ammo_pesanti:item_granter_device = item_granter_device{}
    @editable
    Granter_ammo_razzi:item_granter_device = item_granter_device{}

    # Campi VECCHI (negozio a 6 articoli): non piu usati dal codice, restano per compatibilita con le impostazioni salvate.
    @editable
    Granter1:item_granter_device = item_granter_device{}
    @editable
    Granter2:item_granter_device = item_granter_device{}
    @editable
    Granter3:item_granter_device = item_granter_device{}
    @editable
    Granter4:item_granter_device = item_granter_device{}
    @editable
    Granter5:item_granter_device = item_granter_device{}
    @editable
    Granter6:item_granter_device = item_granter_device{}

    var Items<public>:[]gianni_item = array{}
    var Granters:[string]item_granter_device = map{}
    var Menus:[player]gianni_menu = map{}

    GranterFor<public>(Id:string)<transacts><decides>:item_granter_device = Granters[Id]

    OnBegin<override>()<suspends>:void =
        set Granters = map{
            "Pistol_SemiAuto" => Granter_Pistol_SemiAuto,
            "Pistol_SemiAuto_Suppressed" => Granter_Pistol_SemiAuto_Suppressed,
            "Pistol_SixShooter" => Granter_Pistol_SixShooter,
            "DualPistol_SemiAuto" => Granter_DualPistol_SemiAuto,
            "Pistol_HandCannon" => Granter_Pistol_HandCannon,
            "Pistol_Scoped" => Granter_Pistol_Scoped,
            "Pistol_AutoHeavy" => Granter_Pistol_AutoHeavy,
            "Pistol_RapidFireSMG" => Granter_Pistol_RapidFireSMG,
            "Pistol_BurstFireSMG" => Granter_Pistol_BurstFireSMG,
            "Pistol_Scavenger" => Granter_Pistol_Scavenger,
            "Pistol_AutoHeavyPDW" => Granter_Pistol_AutoHeavyPDW,
            "Pistol_AutoHeavySuppressed" => Granter_Pistol_AutoHeavySuppressed,
            "Shotgun_Standard" => Granter_Shotgun_Standard,
            "Shotgun_Combat" => Granter_Shotgun_Combat,
            "Shotgun_Charge" => Granter_Shotgun_Charge,
            "Shotgun_BreakBarrel" => Granter_Shotgun_BreakBarrel,
            "Shotgun_AutoDrum" => Granter_Shotgun_AutoDrum,
            "Shotgun_HighSemiAuto" => Granter_Shotgun_HighSemiAuto,
            "Assault_Auto" => Granter_Assault_Auto,
            "Assault_PistolCaliber_AR" => Granter_Assault_PistolCaliber_AR,
            "Assault_Heavy" => Granter_Assault_Heavy,
            "Assault_Suppressed" => Granter_Assault_Suppressed,
            "Assault_Surgical" => Granter_Assault_Surgical,
            "Assault_LMG" => Granter_Assault_LMG,
            "Sniper_BoltAction_Scope" => Granter_Sniper_BoltAction_Scope,
            "Sniper_NoScope" => Granter_Sniper_NoScope,
            "Sniper_Crossbow" => Granter_Sniper_Crossbow,
            "Sniper_Suppressed_Scope" => Granter_Sniper_Suppressed_Scope,
            "Assault_Surgical_Thermal" => Granter_Assault_Surgical_Thermal,
            "Sniper_Heavy" => Granter_Sniper_Heavy,
            "Launcher_Snowball" => Granter_Launcher_Snowball,
            "Launcher_Egg" => Granter_Launcher_Egg,
            "Launcher_Pumpkin" => Granter_Launcher_Pumpkin,
            "Launcher_Grenade" => Granter_Launcher_Grenade,
            "Launcher_Rocket" => Granter_Launcher_Rocket,
            "Launcher_Military" => Granter_Launcher_Military,
            "Assault_Auto_VR" => Granter_Assault_Auto_VR,
            "Assault_Auto_SR" => Granter_Assault_Auto_SR,
            "Assault_Heavy_SR" => Granter_Assault_Heavy_SR,
            "ammo_leggere" => Granter_ammo_leggere,
            "ammo_medie" => Granter_ammo_medie,
            "ammo_cartucce" => Granter_ammo_cartucce,
            "ammo_pesanti" => Granter_ammo_pesanti,
            "ammo_razzi" => Granter_ammo_razzi}
        set Items = for (Def : ArmoryCatalog(), Granter := GranterFor[Def.Id]):
            gianni_item{Def := Def, Granter := Granter}
        Shopkeeper.InteractedWithEvent.Subscribe(OnTalk)
        GetPlayspace().PlayerRemovedEvent().Subscribe(OnPlayerRemoved)
        Print("[Gianni] avviato: {Items.Length} articoli su {ArmoryCatalog().Length}")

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

    # Costruisce il menu di un giocatore: barra di 7 schede (una per categoria) e, per ogni scheda, due colonne di righe.
    # Le righe sono create una volta, nell'ordine di Items; cambiando scheda si mostra/nasconde il contenuto.
    BuildMenu(Player:player):gianni_menu =
        Balance := ShopText(20.0, ShopGold)
        var Rows:[]gianni_row = array{}
        var RowWidgets:[]widget = array{}
        for (Item : Items):
            Def := Item.Def
            NameText := ShopWrapText(15.0, ShopCream, GianniNameWidth)
            NameText.SetText(GianniItemText(Def.Name))
            SubText := ShopWrapText(12.0, ShopGrey, GianniNameWidth)
            SubText.SetText(GianniItemText(""))
            NameBox := stack_box:
                Orientation := orientation.Vertical
                Slots := array:
                    stack_box_slot{Widget := NameText, HorizontalAlignment := horizontal_alignment.Left}
                    stack_box_slot{Widget := SubText, HorizontalAlignment := horizontal_alignment.Left}
            PriceText := ShopText(16.0, ShopGold)
            PriceText.SetText(GianniPriceText(Def.Price))
            Btn := MakeShopButton(120.0, "COMPRA")
            set Rows += array{gianni_row{Button := Btn, Sub := SubText}}
            set RowWidgets += array{MakeShopRow(NameBox, PriceText, Btn, GianniRowHeight)}
        # Contenuto di ogni scheda: colonna sinistra (metà arrotondata per eccesso) e colonna destra.
        var Contents:[]widget = array{}
        var Tabs:[]shop_button = array{}
        for (Category -> CategoryName : ArmoryCategoryNames):
            CategoryRows := for (Index -> Item : Items, Item.Def.Category = Category, W := RowWidgets[Index]):
                W
            Half := if (H := Quotient[CategoryRows.Length + 1, 2]) then H else 3
            Left := for (K -> W : CategoryRows, K < Half):
                W
            Right := for (K -> W : CategoryRows, K >= Half):
                W
            var Cols:[]widget = array{MakeShopColumn(CategoryName, Left)}
            if (Right.Length > 0):
                set Cols += array{MakeShopColumn(CategoryName, Right)}
            ColSlots := for (K -> Col : Cols):
                stack_box_slot{Widget := Col, VerticalAlignment := vertical_alignment.Top, Padding := margin{Left := if (K > 0) then 14.0 else 0.0}}
            set Contents += array{stack_box{Orientation := orientation.Horizontal, Slots := ColSlots}}
            set Tabs += array{MakeShopButton(GianniTabWidth, CategoryName)}
        TabSlots := for (K -> Tab : Tabs):
            stack_box_slot{Widget := Tab.Button, VerticalAlignment := vertical_alignment.Center, Padding := margin{Left := if (K > 0) then 4.0 else 0.0}}
        TabBar := stack_box{Orientation := orientation.Horizontal, Slots := TabSlots}
        ContentSlots := for (Content : Contents):
            stack_box_slot{Widget := Content, HorizontalAlignment := horizontal_alignment.Center, Padding := margin{Top := 8.0}}
        Body := stack_box:
            Orientation := orientation.Vertical
            Slots := array{stack_box_slot{Widget := TabBar, HorizontalAlignment := horizontal_alignment.Center}} + ContentSlots
        CloseBtn := MakeShopButton(140.0, "CHIUDI")
        CloseBtn.Set("CHIUDI", false)
        Root := MakeShopPanel(ShopTitle, Greeting, Balance, array{Body}, false, CloseBtn)
        Menu := gianni_menu{Owner := Self, Player := Player, Balance := Balance, Rows := Rows, Tabs := Tabs, Contents := Contents, CloseButton := CloseBtn, Root := Root}
        for (Index -> Row : Rows):
            Handler := gianni_buy_handler{Menu := Menu, Index := Index}
            Row.Button.Button.OnClick().Subscribe(Handler.OnClick)
        for (Index -> Tab : Tabs):
            TabHandler := gianni_tab_handler{Menu := Menu, Index := Index}
            Tab.Button.OnClick().Subscribe(TabHandler.OnClick)
        CloseHandler := gianni_close_handler{Menu := Menu}
        CloseBtn.Button.OnClick().Subscribe(CloseHandler.OnClick)
        Menu.SelectTab(0)
        Menu
