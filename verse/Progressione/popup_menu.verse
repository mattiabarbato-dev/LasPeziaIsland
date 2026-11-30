# Modulo comune dei menu col dispositivo Popup (2026-11-30, correzioni console).
# I menu fatti con i widget (GetPlayerUI + ui_input_mode.All) non si usano col controller su console:
# qui ogni menu e una "pagina" mostrata con un popup_dialog_device nativo, comandato da Verse.
#
# - Riserva: un popup per giocatore (32 attori Menu_Popup_01..32, massimo giocatori dell'isola 32). Il popup si assegna
#   all'ingresso del giocatore (o pigramente alla prima ShowPage) e si libera quando esce.
# - Una pagina = titolo + descrizione + pulsanti (al massimo PopupMaxButtons). Per regola l'ULTIMO pulsante e sempre CHIUDI:
#   in editor ogni popup ha "BackActionBoundButton" = LastButton, quindi il tasto Indietro del controller preme quel pulsante.
# - Chi apre una pagina passa un gestore (popup_menu_handler): riceve OnPopupButton per i clic e OnPopupClosed quando il
#   menu si chiude senza un clic (timeout di 60 s, chiusura da parte del giocatore, ClosePage, un altro gestore che prende
#   il popup, uscita del giocatore).
# - Dopo un clic il dispositivo si chiude da solo: il gestore riceve SOLO OnPopupButton e decide se mostrare la pagina
#   successiva (ShowPage) o chiudere (ClosePage).
#
# DismissedEvent e clic: il digest non dice se un clic genera anche DismissedEvent, ne se lo genera un Hide del codice.
# Per non chiudere per errore un menu, un DismissedEvent viene valutato dopo PopupDismissSettle secondi e conta come
# chiusura solo se nel frattempo: la stessa pagina e ancora aperta (numero di pagina invariato), non e arrivato un clic
# per quella pagina e il codice non ha nascosto il popup negli ultimi PopupCodeHideGrace secondi.

using { /Fortnite.com/Devices }
using { /Verse.org/Simulation }
using { /UnrealEngine.com/Temporary/Diagnostics }

# Numero massimo di pulsanti del popup (opzione TemplateResponseType dell'editor: "1 Button".."12 Buttons").
PopupMaxButtons:int = 12
# Limiti dei testi indicati dal digest Verse (SetButtonText 24, SetTitleText 32, SetDescriptionText 350).
PopupMaxButtonChars:int = 24
PopupMaxTitleChars:int = 32
PopupMaxDescriptionChars:int = 350
# Attesa prima di considerare un DismissedEvent una vera chiusura (secondi).
PopupDismissSettle:float = 0.25
# Un DismissedEvent arrivato entro questo tempo da un Hide fatto dal codice viene ignorato (secondi).
PopupCodeHideGrace:float = 0.5

# Testi dei pulsanti fissi delle pagine a elenco.
PopupMoreLabel:string = "ALTRI"
PopupBackLabel:string = "INDIETRO"
PopupCloseLabel:string = "CHIUDI"

# Una pagina del menu. L'ultimo pulsante deve essere CHIUDI (tasto Indietro del controller).
popup_page<public> := class<final>:
    Title<public>:string
    Description<public>:string
    Buttons<public>:[]string

# Chi apre una pagina riceve qui i clic e le chiusure. <unique>: serve per riconoscere se il gestore e cambiato.
popup_menu_handler<public> := interface<unique>:
    # Clic sul pulsante Index (0 = primo) della pagina aperta. Il popup si e gia chiuso da solo.
    OnPopupButton<public>(Player:player, Index:int):void
    # Il menu si e chiuso senza un clic (timeout, chiusura, ClosePage, altro gestore, uscita del giocatore).
    OnPopupClosed<public>(Player:player):void

# Pagina di un elenco lungo diviso in pagine, con gli indici dei pulsanti fissi (-1 se assenti).
popup_list_page := class<final>:
    Page:popup_page
    # Indice in Labels del primo elemento mostrato e numero di elementi mostrati (pulsanti 0..ItemCount-1).
    FirstItem:int
    ItemCount:int
    MoreIndex:int
    BackIndex:int
    CloseIndex:int

# Costruisce una pagina di elenco. In coda sempre: [ALTRI se ci sono altri elementi] [INDIETRO se HasBack] [CHIUDI];
# gli elementi riempiono i pulsanti restanti. PageIndex si riduce modulo il numero di pagine: chi riceve ALTRI chiama
# di nuovo con PageIndex + 1 e dall'ultima pagina si torna alla prima.
PopupListPage(Title:string, Description:string, Labels:[]string, PageIndex:int, HasBack:logic):popup_list_page =
    FixedCount := if (HasBack?) then 2 else 1
    Total := Labels.Length
    SinglePageCapacity := PopupMaxButtons - FixedCount
    HasMore := if (Total > SinglePageCapacity) then true else false
    PerPage := if (HasMore?) then SinglePageCapacity - 1 else SinglePageCapacity
    PageCount := if (HasMore?, Pages := Quotient[Total + PerPage - 1, PerPage]) then Pages else 1
    Page := if (P := Mod[PageIndex, PageCount]) then P else 0
    FirstItem := Page * PerPage
    ItemCount := Min(PerPage, Max(0, Total - FirstItem))
    Items := for (I := FirstItem..FirstItem + ItemCount - 1, Label := Labels[I]):
        Label
    var Buttons:[]string = Items
    var MoreIndex:int = -1
    var BackIndex:int = -1
    if (HasMore?):
        set MoreIndex = Buttons.Length
        set Buttons += array{PopupMoreLabel}
    if (HasBack?):
        set BackIndex = Buttons.Length
        set Buttons += array{PopupBackLabel}
    CloseIndex := Buttons.Length
    set Buttons += array{PopupCloseLabel}
    popup_list_page:
        Page := popup_page{Title := Title, Description := Description, Buttons := Buttons}
        FirstItem := FirstItem
        ItemCount := ItemCount
        MoreIndex := MoreIndex
        BackIndex := BackIndex
        CloseIndex := CloseIndex

# Byte di continuazione UTF-8 (0x80-0xBF): non si taglia un testo in mezzo a un carattere accentato.
PopupUtf8Continuation:[]char = array{
    0o80, 0o81, 0o82, 0o83, 0o84, 0o85, 0o86, 0o87, 0o88, 0o89, 0o8A, 0o8B, 0o8C, 0o8D, 0o8E, 0o8F,
    0o90, 0o91, 0o92, 0o93, 0o94, 0o95, 0o96, 0o97, 0o98, 0o99, 0o9A, 0o9B, 0o9C, 0o9D, 0o9E, 0o9F,
    0oA0, 0oA1, 0oA2, 0oA3, 0oA4, 0oA5, 0oA6, 0oA7, 0oA8, 0oA9, 0oAA, 0oAB, 0oAC, 0oAD, 0oAE, 0oAF,
    0oB0, 0oB1, 0oB2, 0oB3, 0oB4, 0oB5, 0oB6, 0oB7, 0oB8, 0oB9, 0oBA, 0oBB, 0oBC, 0oBD, 0oBE, 0oBF}

# Tronca Text a MaxChars byte senza spezzare un carattere UTF-8 (il limite in byte e piu severo di quello in caratteri).
PopupTruncate(Text:string, MaxChars:int):string =
    if (Text.Length <= MaxChars):
        Text
    else:
        var Cut:int = Max(0, MaxChars)
        loop:
            if (Cut <= 0):
                break
            if (C := Text[Cut], PopupUtf8Continuation.Find[C]):
                set Cut -= 1
            else:
                break
        if (Result := Text.Slice[0, Cut]) then Result else ""

# Stato di un popup della riserva.
popup_slot := class:
    Popup:popup_dialog_device
    # Giocatore a cui e assegnato (resta assegnato finche il giocatore e nell'isola).
    var Owner:?player = false
    # Gestore della pagina corrente; false = nessun menu in corso.
    var Handler:?popup_menu_handler = false
    # Numero della pagina corrente: cresce a ogni ShowPage / ClosePage, invalida eventi e attese vecchi.
    var Serial:int = 0
    # Pagina visibile secondo il codice (false dopo un clic, una chiusura o un timeout).
    var Open:logic = false
    # Numero dell'ultima pagina che ha ricevuto un clic.
    var AnsweredSerial:int = -1
    # Ultimo Hide fatto dal codice (secondi di simulazione).
    var LastCodeHide:float = -100.0
    # Numero della pagina mostrata davvero (Show fatto in RevealPage): un clic vale solo se e uguale a Serial.
    var RevealedSerial:int = -1
    # Pagina con piu di PopupMaxButtons pulsanti: il dodicesimo pulsante mostrato e l'ultima etichetta originale,
    # che ha questo indice originale (-1 = nessuna rimappatura).
    var LastButtonOriginalIndex:int = -1

# Iscrizione agli eventi di un popup (Verse non ha chiusure con parametri nelle iscrizioni).
popup_slot_listener := class:
    Manager:popup_menu_device
    Slot:popup_slot
    OnButton(Payload:tuple(agent, int)):void = Manager.HandleButton(Slot, Payload(0), Payload(1))
    OnDismissed(Agent:agent):void = Manager.HandleDismissed(Slot, Agent)
    OnTimeOut(Agent:agent):void = Manager.HandleTimeOut(Slot, Agent)

# Device Verse che gestisce la riserva di popup (attore Menu_Popup_Manager, Visibile in gioco DISABILITATO).
popup_menu_device<public> := class(creative_device):

    # Riserva di popup: uno per giocatore (Menu_Popup_01..32). Opzioni in editor: BackActionBoundButton = LastButton,
    # UseDialogTimeout = true, TimeoutDuration = 60, DoNotCloseOnButtonPress = false.
    @editable
    Popups:[]popup_dialog_device = array{}
    # Per il messaggio "Riprova tra poco" quando la riserva e esaurita.
    @editable
    Progression:progression_manager = progression_manager{}

    var Slots:[]popup_slot = array{}
    var SlotOf:[player]popup_slot = map{}

    OnBegin<override>()<suspends>:void =
        set Slots = for (Device : Popups):
            popup_slot{Popup := Device}
        for (Slot : Slots):
            Listener := popup_slot_listener{Manager := Self, Slot := Slot}
            Slot.Popup.RespondingButtonEvent.Subscribe(Listener.OnButton)
            Slot.Popup.DismissedEvent.Subscribe(Listener.OnDismissed)
            Slot.Popup.TimeOutEvent.Subscribe(Listener.OnTimeOut)
        Playspace := GetPlayspace()
        Playspace.PlayerAddedEvent().Subscribe(OnPlayerAdded)
        Playspace.PlayerRemovedEvent().Subscribe(OnPlayerRemoved)
        for (Player : Playspace.GetPlayers()):
            OnPlayerAdded(Player)
        Print("popup_menu: riserva di {Slots.Length} popup")

    # Mostra Page a Player con il gestore Handler. false se la riserva e esaurita o se il giocatore non e piu nell'isola
    # (in quel caso senza messaggio).
    ShowPage<public>(Player:player, Page:popup_page, Handler:popup_menu_handler):logic =
        MaybeSlot := SlotFor(Player)
        if (Slot := MaybeSlot?):
            # Un altro gestore aveva il popup: riceve prima la chiusura.
            if (Old := Slot.Handler?, Old <> Handler):
                set Slot.Handler = false
                set Slot.Open = false
                Old.OnPopupClosed(Player)
            set Slot.Serial += 1
            set Slot.Handler = option{Handler}
            set Slot.Open = true
            # SetButtonCount non agisce su un popup aperto: Hide, imposta, poi Show (un frame dopo).
            set Slot.LastCodeHide = GetSimulationElapsedTime()
            Slot.Popup.Hide(Player)
            Original := if (Page.Buttons.Length > 0) then Page.Buttons else array{PopupCloseLabel}
            # Troppi pulsanti: le prime 11 etichette + l'ultima (CHIUDI resta l'ultimo, per il tasto Indietro).
            var Labels:[]string = Original
            set Slot.LastButtonOriginalIndex = -1
            if (Original.Length > PopupMaxButtons, LastLabel := Original[Original.Length - 1]):
                Print("[Menu] pagina con troppi pulsanti: {Original.Length} (massimo {PopupMaxButtons})")
                set Labels = for (Index -> Label : Original, Index < PopupMaxButtons - 1):
                    Label
                set Labels += array{LastLabel}
                set Slot.LastButtonOriginalIndex = Original.Length - 1
            Count := Min(Labels.Length, PopupMaxButtons)
            Slot.Popup.SetTitleText(ShopLabelText(PopupTruncate(Page.Title, PopupMaxTitleChars)))
            Slot.Popup.SetDescriptionText(ShopLabelText(PopupTruncate(Page.Description, PopupMaxDescriptionChars)))
            Slot.Popup.SetButtonCount(Count)
            for (Index -> Label : Labels, Index < Count):
                Slot.Popup.SetButtonText(ShopLabelText(PopupTruncate(Label, PopupMaxButtonChars)), Index)
            spawn{ RevealPage(Slot, Player, Slot.Serial) }
            true
        else if (not Player.IsActive[]):
            # Giocatore uscito: nessun popup, nessun messaggio.
            false
        else:
            Print("popup_menu: riserva esaurita")
            Progression.ShowMessage(Player, "MENU", "Riprova tra poco")
            false

    # Chiude il menu del giocatore: nasconde, OnPopupClosed al gestore, libera il gestore (il popup resta assegnato).
    ClosePage<public>(Player:player):void =
        if (Slot := SlotOf[Player]):
            set Slot.Serial += 1
            set Slot.Open = false
            set Slot.LastCodeHide = GetSimulationElapsedTime()
            Slot.Popup.Hide(Player)
            if (Handler := Slot.Handler?):
                set Slot.Handler = false
                Handler.OnPopupClosed(Player)

    # Riesce se il giocatore ha una pagina visibile (non dopo un clic finche il gestore non mostra la pagina successiva).
    IsShowing<public>(Player:player)<transacts><decides>:void =
        Slot := SlotOf[Player]
        Slot.Open?

    # Mostra la pagina un frame dopo l'Hide, se nel frattempo non e stata sostituita o chiusa.
    RevealPage(Slot:popup_slot, Player:player, PageSerial:int)<suspends>:void =
        Sleep(0.0)
        if (Slot.Serial = PageSerial, Slot.Open?):
            set Slot.RevealedSerial = PageSerial
            Slot.Popup.Show(Player)

    # Popup del giocatore: quello gia assegnato o il primo libero, ma un popup nuovo solo a un giocatore ancora
    # nell'isola (un gestore puo chiamare ShowPage dopo un'attesa o dentro l'OnPopupClosed dell'uscita: senza
    # questo controllo il popup resterebbe assegnato per sempre a chi e uscito).
    # <transacts>: si chiama dentro le condizioni degli if (contesto che puo annullare le modifiche).
    SlotFor(Player:player)<transacts>:?popup_slot =
        if (Existing := SlotOf[Player]):
            option{Existing}
        else:
            Free := for (Slot : Slots, not Slot.Owner?):
                Slot
            if (Player.IsActive[], First := Free[0]):
                set First.Owner = option{Player}
                if (set SlotOf[Player] = First) {}
                option{First}
            else:
                false

    OnPlayerAdded(Player:player):void =
        # Fuori dall'if: un `not` annullerebbe l'assegnazione fatta da SlotFor.
        MaybeSlot := SlotFor(Player)
        if (not MaybeSlot?):
            Print("popup_menu: nessun popup libero per un giocatore entrato")

    # Il giocatore esce: il gestore riceve la chiusura e il popup torna libero.
    OnPlayerRemoved(Player:player):void =
        if (Slot := SlotOf[Player]):
            set Slot.Serial += 1
            set Slot.Open = false
            set Slot.Owner = false
            MaybeHandler := Slot.Handler
            set Slot.Handler = false
            var Kept:[player]popup_slot = map{}
            for (Key -> Value : SlotOf, Key <> Player):
                if (set Kept[Key] = Value) {}
            set SlotOf = Kept
            if (Handler := MaybeHandler?):
                Handler.OnPopupClosed(Player)

    # Clic su un pulsante: si inoltra SOLO OnPopupButton (il dispositivo si e gia chiuso da solo).
    # Vale solo se la pagina cliccata e quella corrente: aperta e gia mostrata (RevealedSerial = Serial). Un clic
    # arrivato dopo una ShowPage di un altro sistema porterebbe l'indice della pagina vecchia al gestore nuovo: si ignora.
    HandleButton(Slot:popup_slot, Agent:agent, Index:int):void =
        if (Player := player[Agent], Owner := Slot.Owner?, Owner = Player, Handler := Slot.Handler?, Slot.Open?, Slot.RevealedSerial = Slot.Serial):
            set Slot.AnsweredSerial = Slot.Serial
            set Slot.Open = false
            # Pagina con troppi pulsanti: il dodicesimo e l'ultima etichetta originale.
            OriginalIndex := if (Slot.LastButtonOriginalIndex >= 0, Index = PopupMaxButtons - 1) then Slot.LastButtonOriginalIndex else Index
            Handler.OnPopupButton(Player, OriginalIndex)
        else:
            Print("[Menu] clic ignorato: pagina non piu corrente")

    # Chiusura senza clic: si valuta dopo PopupDismissSettle secondi (vedi il commento in testa al file).
    HandleDismissed(Slot:popup_slot, Agent:agent):void =
        Now := GetSimulationElapsedTime()
        if (Player := player[Agent], Owner := Slot.Owner?, Owner = Player, Now - Slot.LastCodeHide >= PopupCodeHideGrace):
            spawn{ SettleDismiss(Slot, Player, Slot.Serial) }

    SettleDismiss(Slot:popup_slot, Player:player, PageSerial:int)<suspends>:void =
        Sleep(PopupDismissSettle)
        if (Slot.Serial = PageSerial, Slot.Open?, Slot.AnsweredSerial <> PageSerial):
            CloseFromDevice(Slot, Player)

    # Timeout del dispositivo (60 s): chiusura senza clic.
    HandleTimeOut(Slot:popup_slot, Agent:agent):void =
        if (Player := player[Agent], Owner := Slot.Owner?, Owner = Player, Slot.Open?):
            CloseFromDevice(Slot, Player)

    # Il popup si e gia chiuso da solo (timeout o chiusura del giocatore): niente Hide, solo OnPopupClosed.
    CloseFromDevice(Slot:popup_slot, Player:player):void =
        set Slot.Serial += 1
        set Slot.Open = false
        if (Handler := Slot.Handler?):
            set Slot.Handler = false
            Handler.OnPopupClosed(Player)
