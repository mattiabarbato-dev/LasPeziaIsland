# Missioni degli NPC (passo 2, 2026-11-29): pannello per ogni NPC e avanzamento della missione attiva.
# - Dati: QuestCatalog() (quest_catalog.verse). La missione attiva e il progresso sono persistenti (progression_manager).
# - Pannello (solo per il giocatore che parla): una riga per missione dell'NPC con titolo, stato e pulsante:
#   DISPONIBILE -> ACCETTA | ATTIVA -> ABBANDONA (con "3/5") | COMPLETATA -> FATTA grigio | BLOCCATA -> "Prima: ..." grigio.
#   Accettare con un'altra missione attiva la sostituisce, ma serve un secondo clic (CONFERMA, con "Sostituisce: ...").
# - Avanzamento: guardie eliminate (GuardEliminatedEvent), punti raggiunti (NotifyPointReached dai beacon), noleggi
#   (NotifyRental da Gino), boss (NotifyBossDefeated dai boss; completa anche "boss_*" che sblocca l'arma del boss).
# - Completamento: premio con titolo, CompleteQuest, messaggio dell'arma sbloccata, riga OBIETTIVO ripulita.
# - Il pannello si chiude con CHIUDI, allontanandosi dal punto in cui e stato aperto o restando fermi.
#
# Da collegare in editor (task 6): Progression, GiverNonnaPina, GiverNando, GiverBachecaVerdi (Personaggi con
# "Solo invio evento"). Gino chiama OpenFor(Player, quest_giver.Gino) dal suo menu.

using { /Fortnite.com/Devices }
using { /Fortnite.com/UI }
using { /Fortnite.com/Characters }
using { /UnrealEngine.com/Temporary/UI }
using { /UnrealEngine.com/Temporary/SpatialMath }
using { /UnrealEngine.com/Temporary/Diagnostics }
using { /Verse.org/Colors }
using { /Verse.org/Simulation }

QuestLabelText<localizes>(Line:string):message = "{Line}"

# Larghezza (px) di nome e stato in una riga: 380 meno pulsante 120, progresso e margini.
QuestNameWrapWidth:float = 190.0

# Stati di una riga.
QuestStatusDone:int = 0
QuestStatusActive:int = 1
QuestStatusBlocked:int = 2
QuestStatusAvailable:int = 3

QuestGiverName(Giver:quest_giver):string =
    case (Giver):
        quest_giver.NonnaPina => "NONNA PINA"
        quest_giver.Gino => "GINO"
        quest_giver.Nando => "BACHECA DI PIAZZA GARIBALDI"
        quest_giver.BachecaVerdi => "BACHECA DI PIAZZA VERDI"

# Nome in minuscolo/maiuscolo misto, per i testi corti (es. blocco dell'armeria). Nando = la Bacheca di Garibaldi.
QuestGiverShortName<public>(Giver:quest_giver)<transacts>:string =
    case (Giver):
        quest_giver.NonnaPina => "Nonna Pina"
        quest_giver.Gino => "Gino"
        quest_giver.Nando => "Bacheca di Piazza Garibaldi"
        quest_giver.BachecaVerdi => "Bacheca di Piazza Verdi"

QuestGiverGreeting(Giver:quest_giver):string =
    case (Giver):
        quest_giver.NonnaPina => "Fammi un favore, caro!"
        quest_giver.Gino => "Ho un lavoretto per te"
        quest_giver.Nando => "Incarichi di Piazza Garibaldi"
        quest_giver.BachecaVerdi => "Incarichi di Piazza Verdi"

QuestZoneLockText(Zone:unlock_zone)<transacts>:string =
    case (Zone):
        unlock_zone.Garibaldi => "Sblocca Piazza Garibaldi"
        unlock_zone.Verdi => "Sblocca Piazza Verdi"

# Una riga del pannello.
quest_row := class:
    Quest:quest_def
    TitleText:text_block
    StateText:text_block
    ProgressText:text_block
    Button:shop_button

# ---------------------------------------------------------------------------
# Pannello di un giocatore
# ---------------------------------------------------------------------------
quest_menu := class:
    Owner:quest_manager_device
    Player:player
    Giver:quest_giver
    Rows:[]quest_row
    Footer:text_block
    CloseButton:shop_button
    # Riga della missione non piu in catalogo (ABBANDONA); presente solo se serve.
    StaleButton:?shop_button
    Root:canvas
    var IsOpen<public>:logic = false
    var OpenToken:int = 0
    var LastActivity:float = 0.0
    var OpenPosition:vector3 = vector3{}
    # Missione per cui e stata chiesta la conferma di sostituzione ("" = nessuna).
    var Pending:string = ""

    Open():void =
        if (IsOpen?):
            return
        if (PlayerUI := GetPlayerUI[Player]):
            PlayerUI.AddWidget(Root, player_ui_slot{ZOrder := 5, InputMode := ui_input_mode.All})
            set IsOpen = true
            set OpenToken += 1
            set LastActivity = GetSimulationElapsedTime()
            if (Character := Player.GetFortCharacter[]):
                set OpenPosition = Character.GetTransform().Translation
            set Pending = ""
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

    StatusOf(Quest:quest_def)<transacts>:int =
        if (Owner.Progression.IsQuestCompleted[Player, Quest.Id]):
            QuestStatusDone
        else if (Owner.Progression.GetActiveQuest(Player) = Quest.Id):
            QuestStatusActive
        else if (Owner.BlockReason(Player, Quest).Length > 0):
            QuestStatusBlocked
        else:
            QuestStatusAvailable

    # Testi e pulsanti secondo lo stato attuale.
    Refresh():void =
        ActiveId := Owner.Progression.GetActiveQuest(Player)
        ActiveTitle:string = if (Active := FindQuest[ActiveId]) then Active.Title else ""
        for (Row : Rows):
            Quest := Row.Quest
            Row.TitleText.SetText(QuestLabelText(Quest.Title))
            Row.ProgressText.SetText(QuestLabelText(""))
            Status := StatusOf(Quest)
            if (Status = QuestStatusDone):
                Row.StateText.SetText(QuestLabelText("Completata"))
                Row.Button.Set("FATTA", false)
            else if (Status = QuestStatusActive):
                Progress := Owner.Progression.GetActiveQuestProgress(Player)
                Row.StateText.SetText(QuestLabelText("In corso"))
                Row.ProgressText.SetText(QuestLabelText("{Progress}/{Quest.Target}"))
                Row.Button.Set("ABBANDONA", true)
            else if (Status = QuestStatusBlocked):
                Row.StateText.SetText(QuestLabelText(Owner.BlockReason(Player, Quest)))
                Row.Button.Set("BLOCCATA", false)
            else:
                if (Pending = Quest.Id and ActiveId.Length > 0):
                    Row.StateText.SetText(QuestLabelText("Sostituisce: {ActiveTitle}"))
                    Row.Button.Set("CONFERMA", true)
                else:
                    Row.StateText.SetText(QuestLabelText("+{Quest.RewardAnchors} PILA, +{Quest.RewardReputation} rep"))
                    Row.Button.Set("ACCETTA", true)
        if (Stale := StaleButton?):
            IsStaleNow := Owner.IsStale(ActiveId)
            Stale.Set(if (IsStaleNow?) then "ABBANDONA" else "FATTO", IsStaleNow)
        if (Active := FindQuest[ActiveId]):
            Footer.SetText(QuestLabelText("Missione attiva: {Active.Title}"))
        else if (ActiveId.Length > 0):
            Footer.SetText(QuestLabelText("Missione non piu disponibile"))
        else:
            Footer.SetText(QuestLabelText("Nessuna missione attiva"))

    Click(Index:int):void =
        if (not IsOpen?):
            return
        set LastActivity = GetSimulationElapsedTime()
        if (Row := Rows[Index]):
            Quest := Row.Quest
            Status := StatusOf(Quest)
            if (Status = QuestStatusActive):
                Owner.Abandon(Player)
                set Pending = ""
            else if (Status = QuestStatusAvailable):
                ActiveId := Owner.Progression.GetActiveQuest(Player)
                if (ActiveId.Length > 0 and Pending <> Quest.Id):
                    # Prima pressione: chiede conferma della sostituzione.
                    set Pending = Quest.Id
                else:
                    set Pending = ""
                    Owner.Accept(Player, Quest)
        Refresh()

    ClickStale():void =
        if (not IsOpen?):
            return
        set LastActivity = GetSimulationElapsedTime()
        if (Owner.IsStale(Owner.Progression.GetActiveQuest(Player))?):
            Owner.Abandon(Player)
        Refresh()

    WatchClose(MyToken:int)<suspends>:void =
        loop:
            Sleep(0.5)
            if (OpenToken <> MyToken or not IsOpen?):
                break
            if (not Player.IsActive[]):
                set IsOpen = false
                break
            TooFar:logic = if (Character := Player.GetFortCharacter[]) then (if (Distance(Character.GetTransform().Translation, OpenPosition) > Owner.CloseDistance) then true else false) else true
            Idle:logic = if (GetSimulationElapsedTime() - LastActivity > Owner.AutoCloseSeconds) then true else false
            if (TooFar? or Idle?):
                Close()
                break

# Gestori dei pulsanti (un oggetto per pulsante).
quest_click_handler := class:
    Menu:quest_menu
    Index:int
    OnClick(Message:widget_message):void = Menu.Click(Index)

quest_stale_handler := class:
    Menu:quest_menu
    OnClick(Message:widget_message):void = Menu.ClickStale()

quest_close_handler := class:
    Menu:quest_menu
    OnClick(Message:widget_message):void = Menu.Close()

# ---------------------------------------------------------------------------
# Device
# ---------------------------------------------------------------------------
quest_manager_device<public> := class(creative_device):
    @editable
    Progression:progression_manager = progression_manager{}
    # Personaggi degli NPC (Tipo di interazione SOLO INVIO EVENTO). Gino apre il pannello dal suo menu.
    @editable
    GiverNonnaPina:character_device = character_device{}
    @editable
    # Opzionale: la Bacheca di Piazza Garibaldi (sempre presente). Nando conserva il popup originale di zone_informant.
    GiverNando:?character_device = false
    @editable
    GiverBachecaVerdi:character_device = character_device{}

    # Il pannello si chiude se il giocatore si allontana piu di CloseDistance cm dal punto di apertura o resta fermo.
    @editable
    CloseDistance:float = 600.0
    @editable
    AutoCloseSeconds:float = 60.0
    @editable
    LogTag:string = "Missioni"

    var Menus:[player]quest_menu = map{}

    OnBegin<override>()<suspends>:void =
        GiverNonnaPina.InteractedWithEvent.Subscribe(OnTalkPina)
        if (Nando := GiverNando?):
            Nando.InteractedWithEvent.Subscribe(OnTalkNando)
        GiverBachecaVerdi.InteractedWithEvent.Subscribe(OnTalkBacheca)
        Progression.GuardEliminatedEvent.Subscribe(OnGuardEliminated)
        Playspace := GetPlayspace()
        Playspace.PlayerAddedEvent().Subscribe(OnPlayerAdded)
        Playspace.PlayerRemovedEvent().Subscribe(OnPlayerRemoved)
        for (Player : Playspace.GetPlayers()):
            OnPlayerAdded(Player)
        Print("[{LogTag}] avviato: {QuestCatalog().Length} missioni")

    OnTalkPina(Agent:agent):void =
        if (Player := player[Agent]):
            OpenFor(Player, quest_giver.NonnaPina)

    OnTalkNando(Agent:agent):void =
        if (Player := player[Agent]):
            OpenFor(Player, quest_giver.Nando)

    OnTalkBacheca(Agent:agent):void =
        if (Player := player[Agent]):
            OpenFor(Player, quest_giver.BachecaVerdi)

    # Ripristina la riga OBIETTIVO dalla missione salvata.
    OnPlayerAdded(Player:player):void =
        RefreshObjective(Player)

    OnPlayerRemoved(Player:player):void =
        if (Existing := Menus[Player]):
            Existing.Close()
        var Kept:[player]quest_menu = map{}
        for (Key -> Menu : Menus, Key <> Player):
            if (set Kept[Key] = Menu) {}
        set Menus = Kept

    # -----------------------------------------------------------------------
    # Pannello
    # -----------------------------------------------------------------------

    # Apre il pannello delle missioni di un NPC (chiamata anche dal menu di Gino).
    OpenFor<public>(Player:player, Giver:quest_giver):void =
        if (Old := Menus[Player]):
            Old.Close()
        Menu := BuildMenu(Player, Giver)
        if (set Menus[Player] = Menu) {}
        Menu.Open()

    BuildMenu(Player:player, Giver:quest_giver):quest_menu =
        Balance := ShopText(20.0, ShopGold)
        Balance.SetText(QuestLabelText(""))
        Footer := ShopText(16.0, ShopCream)
        var Rows:[]quest_row = array{}
        var RowWidgets:[]widget = array{}
        var StaleButton:?shop_button = false
        ActiveId := Progression.GetActiveQuest(Player)
        IsStaleNow := IsStale(ActiveId)
        if (IsStaleNow?):
            StaleTitle := ShopWrapText(19.0, ShopCream, QuestNameWrapWidth)
            StaleTitle.SetText(QuestLabelText("Missione non piu disponibile"))
            StaleBtn := MakeShopButton(120.0, "ABBANDONA")
            set StaleButton = option{StaleBtn}
            set RowWidgets += array{MakeShopRow(StaleTitle, ShopText(18.0, ShopGold), StaleBtn, ShopRowHeight + 10.0)}
        for (Quest : QuestCatalog(), Quest.Giver = Giver):
            TitleText := ShopWrapText(19.0, ShopCream, QuestNameWrapWidth)
            StateText := ShopWrapText(14.0, ShopGrey, QuestNameWrapWidth)
            ProgressText := ShopText(18.0, ShopGold)
            Btn := MakeShopButton(120.0, "ACCETTA")
            NameBox := stack_box:
                Orientation := orientation.Vertical
                Slots := array:
                    stack_box_slot{Widget := TitleText, HorizontalAlignment := horizontal_alignment.Left}
                    stack_box_slot{Widget := StateText, HorizontalAlignment := horizontal_alignment.Left}
            set Rows += array{quest_row{Quest := Quest, TitleText := TitleText, StateText := StateText, ProgressText := ProgressText, Button := Btn}}
            set RowWidgets += array{MakeShopRow(NameBox, ProgressText, Btn, ShopRowHeight + 10.0)}
        CloseBtn := MakeShopButton(140.0, "CHIUDI")
        CloseBtn.Set("CHIUDI", false)
        Columns:[]widget = array{MakeShopColumn("MISSIONI", RowWidgets)}
        Root := MakeShopPanel(QuestGiverName(Giver), QuestGiverGreeting(Giver), Balance, Columns, option{Footer}, CloseBtn)
        Menu := quest_menu{Owner := Self, Player := Player, Giver := Giver, Rows := Rows, Footer := Footer, CloseButton := CloseBtn, StaleButton := StaleButton, Root := Root}
        for (Index -> Row : Rows):
            Handler := quest_click_handler{Menu := Menu, Index := Index}
            Row.Button.Button.OnClick().Subscribe(Handler.OnClick)
        if (Stale := StaleButton?):
            StaleHandler := quest_stale_handler{Menu := Menu}
            Stale.Button.OnClick().Subscribe(StaleHandler.OnClick)
        CloseHandler := quest_close_handler{Menu := Menu}
        CloseBtn.Button.OnClick().Subscribe(CloseHandler.OnClick)
        Menu

    # Vero se il giocatore ha una missione salvata che non e piu nel catalogo.
    IsStale<public>(ActiveId:string)<transacts>:logic =
        if (ActiveId.Length > 0 and not FindQuest[ActiveId]) then true else false

    # Motivo per cui una missione non si puo ancora accettare ("" = accettabile).
    BlockReason<public>(Player:player, Quest:quest_def)<transacts>:string =
        var Reason:string = ""
        if (Quest.RequiresQuest.Length > 0, not Progression.IsQuestCompleted[Player, Quest.RequiresQuest]):
            Previous:string = if (Before := FindQuest[Quest.RequiresQuest]) then Before.Title else Quest.RequiresQuest
            set Reason = "Prima: {Previous}"
        else if (Zone := Quest.RequiresZone?, not IsZoneUnlocked[Progression, Player, Zone]):
            set Reason = QuestZoneLockText(Zone)
        Reason

    # -----------------------------------------------------------------------
    # Stato della missione attiva
    # -----------------------------------------------------------------------

    ObjectiveFor(Quest:quest_def, Progress:int):string =
        "{Quest.Title}: {Quest.Line} ({Progress}/{Quest.Target})"

    # Allinea la riga OBIETTIVO alla missione attiva salvata.
    RefreshObjective(Player:player):void =
        ActiveId := Progression.GetActiveQuest(Player)
        if (ActiveId.Length = 0):
            Progression.ClearQuestObjective(Player)
        else if (Quest := FindQuest[ActiveId]):
            Progression.SetQuestObjective(Player, ObjectiveFor(Quest, Progression.GetActiveQuestProgress(Player)))
        else:
            Progression.SetQuestObjective(Player, "Missione non piu disponibile: abbandonala da un NPC")

    Accept(Player:player, Quest:quest_def):void =
        Ok := Progression.SetActiveQuest(Player, Quest.Id)
        if (Ok?):
            Print("[{LogTag}] {Progression.PlayerTag(Player)}: accettata {Quest.Id}")
            Progression.ShowMessage(Player, "NUOVA MISSIONE", Quest.Title)
        else:
            Print("[{LogTag}] {Progression.PlayerTag(Player)}: accettazione di {Quest.Id} non riuscita")
        RefreshObjective(Player)

    Abandon(Player:player):void =
        ActiveId := Progression.GetActiveQuest(Player)
        Cleared := Progression.ClearActiveQuest(Player)
        if (Cleared?):
            Print("[{LogTag}] {Progression.PlayerTag(Player)}: abbandonata {ActiveId}")
        RefreshObjective(Player)

    # Aggiunge Amount al progresso della missione attiva e la completa al raggiungimento del traguardo.
    Advance(Player:player, Quest:quest_def, Amount:int):void =
        Progress := Min(Progression.GetActiveQuestProgress(Player) + Amount, Quest.Target)
        Saved := Progression.SetActiveQuestProgress(Player, Progress)
        if (not Saved?):
            Print("[{LogTag}] {Progression.PlayerTag(Player)}: progresso di {Quest.Id} non salvato")
            return
        if (Progress >= Quest.Target):
            Complete(Player, Quest)
        else:
            RefreshObjective(Player)
            RefreshOpenMenu(Player)

    Complete(Player:player, Quest:quest_def):void =
        # Prima si libera la missione attiva: se non riesce non si paga, cosi un premio non si ripete.
        Cleared := Progression.ClearActiveQuest(Player)
        if (not Cleared?):
            Print("[{LogTag}] {Progression.PlayerTag(Player)}: completamento di {Quest.Id} fermato (missione attiva non liberata)")
            return
        Marked := Progression.CompleteQuest(Player, Quest.Id)
        if (not Marked?):
            Print("[{LogTag}] {Progression.PlayerTag(Player)}: {Quest.Id} non registrata tra le completate (gia fatta o elenco pieno)")
        Progression.AddRewardWithTitle(Player, Quest.RewardAnchors, Quest.RewardReputation, "MISSIONE COMPLETATA!")
        Progression.ClearQuestObjective(Player)
        Print("[{LogTag}] {Progression.PlayerTag(Player)}: completata {Quest.Id}")
        spawn{ AnnounceUnlock(Player, Quest) }
        RefreshOpenMenu(Player)

    # L'avviso dell'arma arriva dopo quello del premio, per non coprirlo.
    AnnounceUnlock(Player:player, Quest:quest_def)<suspends>:void =
        Sleep(3.0)
        for (Item : ArmoryCatalog(), Item.Id = Quest.UnlocksItem):
            Progression.ShowMessage(Player, "ARMA SBLOCCATA", "Sbloccata da Gianni: {Item.Name}")

    RefreshOpenMenu(Player:player):void =
        if (Menu := Menus[Player], Menu.IsOpen?):
            Menu.Refresh()

    # La missione attiva del giocatore, solo se esiste nel catalogo.
    ActiveQuestOf(Player:player)<transacts><decides>:quest_def =
        FindQuest[Progression.GetActiveQuest(Player)]

    # -----------------------------------------------------------------------
    # Avanzamento
    # -----------------------------------------------------------------------

    OnGuardEliminated(Payload:tuple(player, guard_zone)):void =
        Player := Payload(0)
        Zone := Payload(1)
        if (Quest := ActiveQuestOf[Player], Quest.Kind = quest_kind.EliminateGuards, Quest.Zone = Zone):
            Advance(Player, Quest, 1)

    # Un beacon raggiunto (PointId come nel catalogo: "ponte", "gazebo", "faro"...).
    NotifyPointReached<public>(Player:player, PointId:string):void =
        if (Quest := ActiveQuestOf[Player], Quest.Kind = quest_kind.ReachPoint, Quest.PointId = PointId):
            Advance(Player, Quest, 1)

    # Un noleggio riuscito (Kind = RentKindBoat/Surf/Cross di vehicle_rental.verse).
    NotifyRental<public>(Player:player, Kind:int):void =
        VehicleId:string =
            if (Kind = RentKindBoat) then "Boat"
            else if (Kind = RentKindSurf) then "Surf"
            else if (Kind = RentKindCross) then "Cross"
            else ""
        if (VehicleId.Length > 0, Quest := ActiveQuestOf[Player], Quest.Kind = quest_kind.RentVehicle, Quest.PointId = VehicleId):
            Advance(Player, Quest, 1)

    # Un boss sconfitto ("boss_faro", "boss_garibaldi", "boss_verdi"): registra l'id (sblocca l'arma del boss nel
    # negozio) e fa avanzare una missione DefeatBoss della stessa zona.
    NotifyBossDefeated<public>(Player:player, BossId:string):void =
        Registered := Progression.CompleteQuest(Player, BossId)
        if (Registered?):
            Print("[{LogTag}] {Progression.PlayerTag(Player)}: registrato {BossId}")
        BossZone:?guard_zone =
            if (BossId = "boss_faro") then option{guard_zone.Faro}
            else if (BossId = "boss_garibaldi") then option{guard_zone.Garibaldi}
            else if (BossId = "boss_verdi") then option{guard_zone.Verdi}
            else false
        if (Zone := BossZone?, Quest := ActiveQuestOf[Player], Quest.Kind = quest_kind.DefeatBoss, Quest.Zone = Zone):
            Advance(Player, Quest, 1)
