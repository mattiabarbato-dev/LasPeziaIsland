# Missioni degli NPC (passo 2, 2026-11-29; convertito al popup nativo il 2026-11-30): pannello per ogni NPC e avanzamento.
# - Dati: QuestCatalog() (quest_catalog.verse). La missione attiva e il progresso sono persistenti (progression_manager).
# - Pannello = pagine del popup nativo (popup_menu.verse, funziona col controller su console), solo per il giocatore che parla:
#   * ELENCO: titolo = nome dell'NPC, descrizione = saluto + "Missione attiva: ...", un pulsante per missione con il segno
#     di stato in testa ("OK " fatta, "> " in corso, "X " bloccata, nessun segno se disponibile; solo ASCII), poi
#     "ABBANDONA VECCHIA" (se la missione attiva non esiste piu), "ALTRI" (se servono piu pagine) e "CHIUDI" (ultimo = Indietro).
#   * MISSIONE: descrizione = riga della missione, premio, stato (o motivo del blocco), avanzamento "x/y"; pulsanti:
#     ACCETTA (disponibile e nessuna attiva) | SOSTITUISCI (disponibile con un'altra attiva, un solo clic) | ABBANDONA (in corso),
#     poi INDIETRO (all'elenco) e CHIUDI. Dopo ACCETTA/SOSTITUISCI/ABBANDONA si ripresenta la pagina aggiornata.
# - Avanzamento: guardie eliminate (GuardEliminatedEvent), punti raggiunti (NotifyPointReached dai beacon), noleggi
#   (NotifyRental da Gino), boss (NotifyBossDefeated dai boss; completa anche "boss_*" che sblocca l'arma del boss).
# - Completamento: premio con titolo, CompleteQuest, messaggio dell'arma sbloccata, riga OBIETTIVO ripulita.
# - Il popup si chiude con CHIUDI / Indietro del controller o da solo dopo 60 s (opzione del popup).
#
# Da collegare in editor: Progression, GiverNonnaPina, GiverNando (opzionale), GiverBachecaVerdi (Personaggi con
# "Solo invio evento"), Menu (Menu_Popup_Manager). Gino chiama OpenFor(Player, quest_giver.Gino) dal suo menu.

using { /Fortnite.com/Devices }
using { /UnrealEngine.com/Temporary/Diagnostics }
using { /Verse.org/Simulation }

# Stati di una missione.
QuestStatusDone:int = 0
QuestStatusActive:int = 1
QuestStatusBlocked:int = 2
QuestStatusAvailable:int = 3

# Azioni dei pulsanti della pagina di una missione.
QuestActAccept:int = 0
QuestActAbandon:int = 1
QuestActBack:int = 2
QuestActClose:int = 3

# Segno nell'elenco al posto dell'elemento "missione non piu disponibile".
QuestStaleItemId:string = "#vecchia"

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


# Segno di stato in testa al pulsante (ASCII: il font del popup potrebbe non avere simboli).
QuestStatusMark(Status:int):string =
    if (Status = QuestStatusDone):
        "OK "
    else if (Status = QuestStatusActive):
        "> "
    else if (Status = QuestStatusBlocked):
        "X "
    else:
        ""

# Cio che il giocatore sta guardando: stato per giocatore del pannello.
quest_view := class:
    Giver:quest_giver
    # Vero se e aperta la pagina di una missione (QuestId), falso se e aperto l'elenco.
    var InQuest:logic = false
    var QuestId:string = ""
    # Pagina dell'elenco (cresce con ALTRI).
    var ListPageIndex:int = 0
    # Vero finche il pannello e davanti al giocatore (azzerato quando il popup si chiude).
    var Open:logic = false
    # Disposizione dell'ultima pagina mostrata, per capire cosa fa ogni pulsante.
    var ItemIds:[]string = array{}
    var FirstItem:int = 0
    var ItemCount:int = 0
    var MoreIndex:int = -1
    var Actions:[]int = array{}

# Gestore dei popup delle missioni: uno solo per il device (lo stato sta in quest_view).
quest_popup_handler := class(popup_menu_handler):
    Owner:quest_manager_device

    OnPopupButton<override>(Player:player, Index:int):void =
        Owner.HandleButton(Player, Index)

    # Chiusura senza clic (Indietro, timeout, altro menu, uscita): il pannello non e piu aperto.
    OnPopupClosed<override>(Player:player):void =
        Owner.HandleClosed(Player)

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
    # Gestore dei popup (attore Menu_Popup_Manager).
    @editable
    Menu:popup_menu_device = popup_menu_device{}
    @editable
    LogTag:string = "Missioni"

    var Views:[player]quest_view = map{}
    var Handler:?quest_popup_handler = false

    OnBegin<override>()<suspends>:void =
        set Handler = option{quest_popup_handler{Owner := Self}}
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
        Print("[{LogTag}] avviato: {QuestCatalog().Length} missioni (popup)")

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
        var Kept:[player]quest_view = map{}
        for (Key -> View : Views, Key <> Player):
            if (set Kept[Key] = View) {}
        set Views = Kept

    # -----------------------------------------------------------------------
    # Pannello
    # -----------------------------------------------------------------------

    # Apre il pannello delle missioni di un NPC (chiamata anche dal menu di Gino): pagina elenco.
    OpenFor<public>(Player:player, Giver:quest_giver):void =
        View := quest_view{Giver := Giver}
        if (set Views[Player] = View) {}
        ShowView(Player, View)

    # Mostra la pagina corrente della vista (elenco o missione).
    ShowView(Player:player, View:quest_view):void =
        if (H := Handler?):
            Page :=
                if (View.InQuest?, Quest := FindQuest[View.QuestId]):
                    BuildQuestPage(Player, View, Quest)
                else:
                    BuildListPage(Player, View)
            Shown := Menu.ShowPage(Player, Page, H)
            set View.Open = Shown
            if (not Shown?):
                Print("[{LogTag}] pannello non mostrato")

    StatusOf(Player:player, Quest:quest_def)<transacts>:int =
        if (Progression.IsQuestCompleted[Player, Quest.Id]):
            QuestStatusDone
        else if (Progression.GetActiveQuest(Player) = Quest.Id):
            QuestStatusActive
        else if (BlockReason(Player, Quest).Length > 0):
            QuestStatusBlocked
        else:
            QuestStatusAvailable

    # Pagina elenco: una missione per pulsante (ALTRI se non stanno tutte).
    BuildListPage(Player:player, View:quest_view):popup_page =
        ActiveId := Progression.GetActiveQuest(Player)
        var Labels:[]string = array{}
        var Ids:[]string = array{}
        if (IsStale(ActiveId)?):
            set Labels += array{"ABBANDONA VECCHIA"}
            set Ids += array{QuestStaleItemId}
        for (Quest : QuestCatalog(), Quest.Giver = View.Giver):
            Mark := QuestStatusMark(StatusOf(Player, Quest))
            set Labels += array{"{Mark}{PopupTruncate(Quest.Title, PopupMaxButtonChars - Mark.Length)}"}
            set Ids += array{Quest.Id}
        ActiveLine:string =
            if (Active := FindQuest[ActiveId]):
                "Missione attiva: {Active.Title}"
            else if (ActiveId.Length > 0):
                "Missione attiva non piu disponibile"
            else:
                "Nessuna missione attiva"
        List := PopupListPage(QuestGiverName(View.Giver), "{QuestGiverGreeting(View.Giver)}\n{ActiveLine}", Labels, View.ListPageIndex, false)
        set View.ItemIds = Ids
        set View.FirstItem = List.FirstItem
        set View.ItemCount = List.ItemCount
        set View.MoreIndex = List.MoreIndex
        List.Page

    # Pagina di una missione: dettagli e pulsanti secondo lo stato.
    BuildQuestPage(Player:player, View:quest_view, Quest:quest_def):popup_page =
        Status := StatusOf(Player, Quest)
        ActiveId := Progression.GetActiveQuest(Player)
        var Description:string = "{Quest.Line}\nPremio: +{Quest.RewardAnchors} PILA, +{Quest.RewardReputation} rep"
        # Ordine pulsanti: INDIETRO, azione (se c'e), CHIUDI ultimo. INDIETRO e il primo cosi, se la selezione
        # del controller torna in cima, A non abbandona per sbaglio.
        var Buttons:[]string = array{PopupBackLabel}
        var Actions:[]int = array{QuestActBack}
        if (Status = QuestStatusDone):
            set Description += "\nGia completata"
        else if (Status = QuestStatusActive):
            Progress := Progression.GetActiveQuestProgress(Player)
            set Description += "\nIn corso: {Progress}/{Quest.Target}"
            set Buttons += array{"ABBANDONA"}
            set Actions += array{QuestActAbandon}
        else if (Status = QuestStatusBlocked):
            set Description += "\nBloccata: {BlockReason(Player, Quest)}"
        else:
            if (ActiveId.Length > 0):
                ActiveTitle:string = if (Active := FindQuest[ActiveId]) then Active.Title else "missione non piu disponibile"
                set Description += "\nSostituisce: {ActiveTitle}"
                set Buttons += array{"SOSTITUISCI"}
            else:
                set Buttons += array{"ACCETTA"}
            set Actions += array{QuestActAccept}
        set Buttons += array{PopupCloseLabel}
        set Actions += array{QuestActClose}
        set View.Actions = Actions
        popup_page{Title := Quest.Title, Description := Description, Buttons := Buttons}

    # Clic su un pulsante (il popup si e gia chiuso da solo): si decide la pagina successiva.
    HandleButton(Player:player, Index:int):void =
        if (View := Views[Player]):
            set View.Open = false
            if (View.InQuest?):
                HandleQuestButton(Player, View, Index)
            else:
                HandleListButton(Player, View, Index)

    HandleListButton(Player:player, View:quest_view, Index:int):void =
        if (Index < View.ItemCount, ItemId := View.ItemIds[View.FirstItem + Index]):
            if (ItemId = QuestStaleItemId):
                if (IsStale(Progression.GetActiveQuest(Player))?):
                    Abandon(Player)
                ShowView(Player, View)
            else:
                set View.InQuest = true
                set View.QuestId = ItemId
                ShowView(Player, View)
        else if (Index = View.MoreIndex):
            set View.ListPageIndex += 1
            ShowView(Player, View)
        # Altrimenti e CHIUDI: il popup e gia chiuso, nulla da fare.

    HandleQuestButton(Player:player, View:quest_view, Index:int):void =
        if (Action := View.Actions[Index]):
            if (Action = QuestActAccept):
                # Rivaluta lo stato: nel frattempo la missione potrebbe non essere piu accettabile.
                if (Quest := FindQuest[View.QuestId], StatusOf(Player, Quest) = QuestStatusAvailable):
                    Accept(Player, Quest)
                ShowView(Player, View)
            else if (Action = QuestActAbandon):
                if (Quest := FindQuest[View.QuestId], StatusOf(Player, Quest) = QuestStatusActive):
                    Abandon(Player)
                ShowView(Player, View)
            else if (Action = QuestActBack):
                set View.InQuest = false
                ShowView(Player, View)
            # Altrimenti e CHIUDI: il popup e gia chiuso.

    HandleClosed(Player:player):void =
        if (View := Views[Player]):
            set View.Open = false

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

    # Se il giocatore ha davanti l'elenco delle missioni lo ridisegna (IsShowing vale anche per il popup di un altro menu: serve anche il flag Open).
    # Nella pagina di una missione NON si ridisegna: la selezione del controller tornerebbe sul primo pulsante.
    RefreshOpenMenu(Player:player):void =
        if (View := Views[Player], not View.InQuest?, View.Open?, Menu.IsShowing[Player]):
            ShowView(Player, View)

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

    # Una sfida finita (Score = centesimi di secondo per Rush/Regata, ancore per la Caccia).
    # Per ora solo registro: nessuna missione collegata (le missioni sulle sfide verranno dopo).
    NotifyChallengeFinished<public>(Player:player, Kind:challenge_kind, Score:int):void =
        KindName:string =
            case (Kind):
                challenge_kind.Rush => "rush"
                challenge_kind.Regata => "regata"
                challenge_kind.Hunt => "caccia"
        Print("[{LogTag}] {Progression.PlayerTag(Player)}: sfida {KindName} finita, punteggio {Score}")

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
