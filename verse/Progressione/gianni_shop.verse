# "Er Baracchin de Gianni" (2026-11-28, armeria 2026-11-29; convertito al popup nativo il 2026-11-30): negozio a PILA con
# un NPC bottegaio e un menu a schede.
# Sostituisce i cartelloni con i pulsanti di pila_shop.verse (che resta nel progetto, con gli attori nascosti e spenti).
# - Il bottegaio e un Personaggio (character_device, Tipo di interazione SOLO INVIO EVENTO, testo "Parla con Gianni").
# - Parlandogli si apre, solo per quel giocatore, il MENU DEL NEGOZIO: pagine del popup nativo (popup_menu.verse, funziona
#   col controller su console), tre livelli:
#   * SCHEDE: titolo = ShopTitle, descrizione "La tua PILA: N", un pulsante per scheda (le 7 categorie di armory_catalog.verse),
#     poi "CHIUDI" (ultimo = tasto Indietro del controller).
#   * SCHEDA: un pulsante per articolo, "<nome corto> <prezzo>" (prefisso "X " se bloccato), poi [ALTRI] INDIETRO CHIUDI.
#   * ARTICOLO: descrizione = nome, rarita e prezzo, saldo e stato (sbloccata / come sbloccarla / "Ti mancano N PILA");
#     pulsanti: COMPRA (solo se sbloccata e PILA sufficiente), INDIETRO, CHIUDI.
# - Gli articoli vengono da ArmoryCatalog(): 44 articoli, ognuno con il suo concessore (campo Granter_<Id>, collegato per id).
# - Lo sblocco: UnlockQuest = "" (iniziale), oppure IsQuestCompleted[Player, UnlockQuest]; "notte" resta bloccata
#   (segnaposto del capitolo notturno).
# - Acquisto: al clic su COMPRA si ricontrollano sblocco e saldo (la pagina puo essere vecchia), poi SpendAnchorsWithTitle
#   (avviso "-N PILA") e, se riesce, GrantItem del concessore dell'articolo; quindi si ripresenta la pagina dell'articolo
#   col saldo nuovo. Una riga bloccata non paga e non da niente.
# - Il popup si chiude con CHIUDI / Indietro del controller o da solo dopo 60 s (opzione del popup).
#
# Da collegare in editor: Progression, Shopkeeper, Menu (Menu_Popup_Manager) e i Granter_<Id>.

using { /Fortnite.com/Devices }
using { /UnrealEngine.com/Temporary/Diagnostics }
using { /Verse.org/Simulation }

# Livelli del menu.
GianniLevelTabs:int = 0
GianniLevelCategory:int = 1
GianniLevelItem:int = 2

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
        return "Sblocca: {Quest.Title} ({QuestGiverShortName(Quest.Giver)})"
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


# Un articolo in vendita con il suo concessore.
gianni_item := class:
    Def:armory_item
    Granter:item_granter_device

# Cio che il giocatore sta guardando: stato per giocatore del menu.
gianni_view := class:
    var Level:int = 0
    # Scheda aperta (indice in ArmoryCategoryNames) e pagina dell'elenco (cresce con ALTRI).
    var Category:int = 0
    var ListPageIndex:int = 0
    # Articolo aperto (indice in Items).
    var ItemIndex:int = 0
    # Disposizione dell'ultima pagina mostrata, per capire cosa fa ogni pulsante.
    var ItemIndices:[]int = array{}
    var FirstItem:int = 0
    var ItemCount:int = 0
    var MoreIndex:int = -1
    var BackIndex:int = -1
    # Vero se la pagina dell'articolo mostra COMPRA come primo pulsante.
    var CanBuy:logic = false

# Gestore dei popup del negozio: uno solo per il device (lo stato sta in gianni_view).
gianni_popup_handler := class(popup_menu_handler):
    Owner:gianni_shop_device

    OnPopupButton<override>(Player:player, Index:int):void =
        Owner.HandleButton(Player, Index)

    # Chiusura senza clic (Indietro, timeout, altro menu, uscita): niente da ripulire, la vista si rifa a ogni apertura.
    OnPopupClosed<override>(Player:player):void =
        return

# ---------------------------------------------------------------------------
# Device del negozio
# ---------------------------------------------------------------------------
gianni_shop_device<public> := class(creative_device):
    @editable
    Progression:progression_manager = progression_manager{}
    # Il bottegaio (Personaggio, Tipo di interazione SOLO INVIO EVENTO, testo "Parla con Gianni").
    @editable
    Shopkeeper:character_device = character_device{}
    # Gestore dei popup (attore Menu_Popup_Manager).
    @editable
    Menu:popup_menu_device = popup_menu_device{}

    @editable
    ShopTitle:string = "ER BARACCHIN DE GIANNI"

    # Concessori dell'armeria: un campo per articolo del catalogo (lo strumento MCP non scrive array di device).
    # Il nome e Granter_<Id>; GranterFor(Id) li cerca per id.
    @editable
    Granter_Pistol_SemiAuto:?item_granter_device = false
    @editable
    Granter_Pistol_SemiAuto_Suppressed:?item_granter_device = false
    @editable
    Granter_Pistol_SixShooter:?item_granter_device = false
    @editable
    Granter_DualPistol_SemiAuto:?item_granter_device = false
    @editable
    Granter_Pistol_HandCannon:?item_granter_device = false
    @editable
    Granter_Pistol_Scoped:?item_granter_device = false
    @editable
    Granter_Pistol_Auto:?item_granter_device = false
    @editable
    Granter_Pistol_RapidFireSMG:?item_granter_device = false
    @editable
    Granter_Pistol_BurstFireSMG:?item_granter_device = false
    @editable
    Granter_Pistol_Scavenger:?item_granter_device = false
    @editable
    Granter_Pistol_AutoHeavyPDW:?item_granter_device = false
    @editable
    Granter_Pistol_AutoHeavySuppressed:?item_granter_device = false
    @editable
    Granter_Shotgun_Standard:?item_granter_device = false
    @editable
    Granter_Shotgun_Combat:?item_granter_device = false
    @editable
    Granter_Shotgun_Charge:?item_granter_device = false
    @editable
    Granter_Shotgun_BreakBarrel:?item_granter_device = false
    @editable
    Granter_Shotgun_AutoDrum:?item_granter_device = false
    @editable
    Granter_Shotgun_HighSemiAuto:?item_granter_device = false
    @editable
    Granter_Assault_Auto:?item_granter_device = false
    @editable
    Granter_Assault_PistolCaliber_AR:?item_granter_device = false
    @editable
    Granter_Assault_Heavy:?item_granter_device = false
    @editable
    Granter_Assault_Suppressed:?item_granter_device = false
    @editable
    Granter_Assault_Surgical:?item_granter_device = false
    @editable
    Granter_Assault_LMG:?item_granter_device = false
    @editable
    Granter_Sniper_BoltAction_Scope:?item_granter_device = false
    @editable
    Granter_Sniper_NoScope:?item_granter_device = false
    @editable
    Granter_Sniper_Crossbow:?item_granter_device = false
    @editable
    Granter_Sniper_Suppressed_Scope:?item_granter_device = false
    @editable
    Granter_Assault_Surgical_Thermal:?item_granter_device = false
    @editable
    Granter_Sniper_Heavy:?item_granter_device = false
    @editable
    Granter_Launcher_Snowball:?item_granter_device = false
    @editable
    Granter_Launcher_Egg:?item_granter_device = false
    @editable
    Granter_Launcher_Pumpkin:?item_granter_device = false
    @editable
    Granter_Launcher_Grenade:?item_granter_device = false
    @editable
    Granter_Launcher_Rocket:?item_granter_device = false
    @editable
    Granter_Launcher_Military:?item_granter_device = false
    @editable
    Granter_Assault_Auto_VR:?item_granter_device = false
    @editable
    Granter_Assault_Auto_SR:?item_granter_device = false
    @editable
    Granter_Assault_Heavy_SR:?item_granter_device = false
    @editable
    Granter_ammo_leggere:?item_granter_device = false
    @editable
    Granter_ammo_medie:?item_granter_device = false
    @editable
    Granter_ammo_cartucce:?item_granter_device = false
    @editable
    Granter_ammo_pesanti:?item_granter_device = false
    @editable
    Granter_ammo_razzi:?item_granter_device = false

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
    var Views:[player]gianni_view = map{}
    var Handler:?gianni_popup_handler = false

    GranterFor<public>(Id:string)<transacts><decides>:item_granter_device = Granters[Id]

    # Registra il concessore di un articolo solo se il campo e collegato in editor: gli articoli senza concessore
    # non entrano in Items e quindi non compaiono nel menu (mai PILA spesa senza oggetto).
    Register(Id:string, Candidate:?item_granter_device):void =
        if (Granter := Candidate?):
            if (set Granters[Id] = Granter) {}

    OnBegin<override>()<suspends>:void =
        Register("Pistol_SemiAuto", Granter_Pistol_SemiAuto)
        Register("Pistol_SemiAuto_Suppressed", Granter_Pistol_SemiAuto_Suppressed)
        Register("Pistol_SixShooter", Granter_Pistol_SixShooter)
        Register("DualPistol_SemiAuto", Granter_DualPistol_SemiAuto)
        Register("Pistol_HandCannon", Granter_Pistol_HandCannon)
        Register("Pistol_Scoped", Granter_Pistol_Scoped)
        Register("Pistol_Auto", Granter_Pistol_Auto)
        Register("Pistol_RapidFireSMG", Granter_Pistol_RapidFireSMG)
        Register("Pistol_BurstFireSMG", Granter_Pistol_BurstFireSMG)
        Register("Pistol_Scavenger", Granter_Pistol_Scavenger)
        Register("Pistol_AutoHeavyPDW", Granter_Pistol_AutoHeavyPDW)
        Register("Pistol_AutoHeavySuppressed", Granter_Pistol_AutoHeavySuppressed)
        Register("Shotgun_Standard", Granter_Shotgun_Standard)
        Register("Shotgun_Combat", Granter_Shotgun_Combat)
        Register("Shotgun_Charge", Granter_Shotgun_Charge)
        Register("Shotgun_BreakBarrel", Granter_Shotgun_BreakBarrel)
        Register("Shotgun_AutoDrum", Granter_Shotgun_AutoDrum)
        Register("Shotgun_HighSemiAuto", Granter_Shotgun_HighSemiAuto)
        Register("Assault_Auto", Granter_Assault_Auto)
        Register("Assault_PistolCaliber_AR", Granter_Assault_PistolCaliber_AR)
        Register("Assault_Heavy", Granter_Assault_Heavy)
        Register("Assault_Suppressed", Granter_Assault_Suppressed)
        Register("Assault_Surgical", Granter_Assault_Surgical)
        Register("Assault_LMG", Granter_Assault_LMG)
        Register("Sniper_BoltAction_Scope", Granter_Sniper_BoltAction_Scope)
        Register("Sniper_NoScope", Granter_Sniper_NoScope)
        Register("Sniper_Crossbow", Granter_Sniper_Crossbow)
        Register("Sniper_Suppressed_Scope", Granter_Sniper_Suppressed_Scope)
        Register("Assault_Surgical_Thermal", Granter_Assault_Surgical_Thermal)
        Register("Sniper_Heavy", Granter_Sniper_Heavy)
        Register("Launcher_Snowball", Granter_Launcher_Snowball)
        Register("Launcher_Egg", Granter_Launcher_Egg)
        Register("Launcher_Pumpkin", Granter_Launcher_Pumpkin)
        Register("Launcher_Grenade", Granter_Launcher_Grenade)
        Register("Launcher_Rocket", Granter_Launcher_Rocket)
        Register("Launcher_Military", Granter_Launcher_Military)
        Register("Assault_Auto_VR", Granter_Assault_Auto_VR)
        Register("Assault_Auto_SR", Granter_Assault_Auto_SR)
        Register("Assault_Heavy_SR", Granter_Assault_Heavy_SR)
        Register("ammo_leggere", Granter_ammo_leggere)
        Register("ammo_medie", Granter_ammo_medie)
        Register("ammo_cartucce", Granter_ammo_cartucce)
        Register("ammo_pesanti", Granter_ammo_pesanti)
        Register("ammo_razzi", Granter_ammo_razzi)
        set Items = for (Def : ArmoryCatalog(), Granter := GranterFor[Def.Id]):
            gianni_item{Def := Def, Granter := Granter}
        set Handler = option{gianni_popup_handler{Owner := Self}}
        Shopkeeper.InteractedWithEvent.Subscribe(OnTalk)
        GetPlayspace().PlayerRemovedEvent().Subscribe(OnPlayerRemoved)
        Print("[Gianni] avviato: {Items.Length} articoli su {ArmoryCatalog().Length} (i mancanti non hanno il concessore collegato), menu col popup")

    # Parlando col bottegaio si parte sempre dalla pagina delle schede.
    OnTalk(Agent:agent):void =
        if (Player := player[Agent]):
            View := gianni_view{}
            if (set Views[Player] = View) {}
            ShowView(Player, View)

    OnPlayerRemoved(Player:player):void =
        var Kept:[player]gianni_view = map{}
        for (Key -> View : Views, Key <> Player):
            if (set Kept[Key] = View) {}
        set Views = Kept

    # Mostra la pagina corrente della vista (schede, scheda o articolo).
    ShowView(Player:player, View:gianni_view):void =
        if (H := Handler?):
            Page :=
                if (View.Level = GianniLevelItem, Item := Items[View.ItemIndex]):
                    BuildItemPage(Player, View, Item)
                else if (View.Level = GianniLevelCategory):
                    BuildCategoryPage(Player, View)
                else:
                    BuildTabsPage(Player, View)
            Shown := Menu.ShowPage(Player, Page, H)
            if (not Shown?):
                Print("[Gianni] menu non mostrato")

    # Pagina delle schede: una per categoria.
    BuildTabsPage(Player:player, View:gianni_view):popup_page =
        Have := Progression.GetAnchors(Player)
        List := PopupListPage(ShopTitle, "La tua PILA: {Have}", ArmoryCategoryNames, 0, false)
        set View.FirstItem = List.FirstItem
        set View.ItemCount = List.ItemCount
        set View.MoreIndex = List.MoreIndex
        set View.BackIndex = List.BackIndex
        List.Page

    # Etichetta di un articolo: "<nome corto> <prezzo>", con "X " in testa se e bloccato (max 24 caratteri).
    ItemLabel(Player:player, Def:armory_item):string =
        Unlocked := GianniUnlocked(Progression, Player, Def)
        Mark := if (Unlocked?) then "" else "X "
        Tail := " {Def.Price}"
        "{Mark}{PopupTruncate(ArmoryShortName(Def), PopupMaxButtonChars - Mark.Length - Tail.Length)}{Tail}"

    # Pagina di una scheda: un pulsante per articolo (ALTRI se non stanno tutti).
    BuildCategoryPage(Player:player, View:gianni_view):popup_page =
        Have := Progression.GetAnchors(Player)
        CategoryName := if (N := ArmoryCategoryNames[View.Category]) then N else ""
        Indices := for (Index -> Item : Items, Item.Def.Category = View.Category):
            Index
        Labels := for (Index : Indices, Item := Items[Index]):
            ItemLabel(Player, Item.Def)
        List := PopupListPage(ShopTitle, "{CategoryName}\nLa tua PILA: {Have}", Labels, View.ListPageIndex, true)
        set View.ItemIndices = Indices
        set View.FirstItem = List.FirstItem
        set View.ItemCount = List.ItemCount
        set View.MoreIndex = List.MoreIndex
        set View.BackIndex = List.BackIndex
        List.Page

    # Pagina di un articolo: dettagli, saldo, stato; COMPRA solo se sbloccato e con PILA sufficiente.
    BuildItemPage(Player:player, View:gianni_view, Item:gianni_item):popup_page =
        Def := Item.Def
        Have := Progression.GetAnchors(Player)
        Unlocked := GianniUnlocked(Progression, Player, Def)
        Rarity := if (R := RarityNames[Def.Rarity]) then R else ""
        var Status:string = "Sbloccata"
        var Buyable:logic = false
        if (not Unlocked?):
            set Status = GianniLockText(Def.UnlockQuest)
        else if (Have < Def.Price):
            set Status = "Ti mancano {Def.Price - Have} PILA"
        else:
            set Buyable = true
        var Buttons:[]string = array{}
        if (Buyable?):
            set Buttons += array{"COMPRA"}
        set Buttons += array{PopupBackLabel, PopupCloseLabel}
        set View.CanBuy = Buyable
        popup_page:
            Title := ShopTitle
            Description := "{Def.Name}\n{Rarity}, {Def.Price} PILA\nLa tua PILA: {Have}\n{Status}"
            Buttons := Buttons

    # Clic su un pulsante (il popup si e gia chiuso da solo): si decide la pagina successiva.
    HandleButton(Player:player, Index:int):void =
        if (View := Views[Player]):
            if (View.Level = GianniLevelItem):
                HandleItemButton(Player, View, Index)
            else if (View.Level = GianniLevelCategory):
                HandleCategoryButton(Player, View, Index)
            else:
                HandleTabsButton(Player, View, Index)

    HandleTabsButton(Player:player, View:gianni_view, Index:int):void =
        if (Index < View.ItemCount):
            set View.Category = View.FirstItem + Index
            set View.ListPageIndex = 0
            set View.Level = GianniLevelCategory
            ShowView(Player, View)
        # Altrimenti e CHIUDI: il popup e gia chiuso, nulla da fare.

    HandleCategoryButton(Player:player, View:gianni_view, Index:int):void =
        if (Index < View.ItemCount, ItemIndex := View.ItemIndices[View.FirstItem + Index]):
            set View.ItemIndex = ItemIndex
            set View.Level = GianniLevelItem
            ShowView(Player, View)
        else if (Index = View.MoreIndex):
            set View.ListPageIndex += 1
            ShowView(Player, View)
        else if (Index = View.BackIndex):
            set View.Level = GianniLevelTabs
            ShowView(Player, View)
        # Altrimenti e CHIUDI: il popup e gia chiuso.

    HandleItemButton(Player:player, View:gianni_view, Index:int):void =
        BackIndex := if (View.CanBuy?) then 1 else 0
        if (View.CanBuy?, Index = 0):
            if (Item := Items[View.ItemIndex]):
                Buy(Player, Item)
            ShowView(Player, View)
        else if (Index = BackIndex):
            set View.Level = GianniLevelCategory
            ShowView(Player, View)
        # Altrimenti e CHIUDI: il popup e gia chiuso.

    # Acquisto (logica invariata): ricontrolla sblocco e saldo al momento del clic.
    Buy(Player:player, Item:gianni_item):void =
        Def := Item.Def
        Unlocked := GianniUnlocked(Progression, Player, Def)
        if (not Unlocked?):
            # Bloccata: niente pagamento e niente oggetto.
            Progression.ShowMessage(Player, "BLOCCATA", "{Def.Name}: {GianniLockText(Def.UnlockQuest)}")
        else:
            # Pagamento fuori da qualsiasi condizione: la spesa deve restare (lezione della correzione 2 del noleggio).
            Paid := Progression.SpendAnchorsWithTitle(Player, Def.Price, "{ShopTitle} - {Def.Name}")
            if (Paid?):
                Item.Granter.GrantItem(Player)
                Print("[Gianni] {Def.Name}: venduto per {Def.Price} PILA a {Progression.PlayerTag(Player)}")
            else:
                Have := Progression.GetAnchors(Player)
                Progression.ShowMessage(Player, "PILA INSUFFICIENTE", "Per {Def.Name} ti mancano {Def.Price - Have} PILA")
