# "Er Noleggio de Gino" (2026-11-28 sera; convertito al popup nativo il 2026-11-30): menu del noleggio veicoli, aperto
# parlando con Gino.
# Sostituisce i tre punti noleggio vecchi (pannelli, cartelloni e pulsanti `Noleggio_*`, nascosti e spenti; non cancellati).
# - Gino è un Personaggio (character_device, Tipo di interazione INVIA SOLO EVENTO, testo "Parla con Gino").
# - Parlandogli si apre, solo per quel giocatore, UNA pagina del popup nativo (popup_menu.verse, funziona col controller
#   su console): titolo, saldo PILA e una riga per mezzo (nome, prezzo, stato) nella descrizione; pulsanti: un mezzo per
#   pulsante ("<Nome> <prezzo> PILA" o "RIPRENDI <Nome>"), poi "MISSIONI DI GINO" e "CHIUDI" (sempre ultimo: e il tasto
#   Indietro del controller).
# - Nessuna logica di noleggio duplicata: prezzi (GetPrice), pagamento in PILA, spawn, regole "niente mezzi gratis" e fine
#   noleggio restano in vehicle_rental.verse. Il pulsante chiama vehicle_rental_device.RentFor(Player, Tipo).
# - Se il noleggio parte (o il giocatore ha già il suo mezzo e viene rimesso alla guida) il popup resta chiuso, così si
#   guida senza il cursore; se la PILA non basta o i mezzi sono tutti in uso RentFor avvisa e la pagina si riapre aggiornata.
# - Il popup si chiude da solo con CHIUDI/Indietro o dopo 60 s (opzione del popup).

using { /Fortnite.com/Devices }
using { /UnrealEngine.com/Temporary/Diagnostics }
using { /Verse.org/Simulation }

# Righe del menu: tipo di mezzo (costanti di vehicle_rental.verse) e nome mostrato (come sulla lavagna del casotto).
# Funzione e non costante: un inizializzatore di modulo non può leggere costanti di un altro file (errore 3502).
GinoRowKinds()<transacts>:[]int = array{RentKindBoat, RentKindSurf, RentKindCross}
GinoRowNames:[]string = array{"Motoscafo", "Tavola da surf", "Moto da cross"}

# Gestore del popup: uno solo per il device (lo stato sta nel popup e in RentFor, nulla è per giocatore).
gino_popup_handler := class(popup_menu_handler):
    Owner:gino_rental_device

    OnPopupButton<override>(Player:player, Index:int):void =
        Owner.HandleButton(Player, Index)

    # Il popup si è chiuso senza un clic: niente da fare (nessuno stato da ripulire).
    OnPopupClosed<override>(Player:player):void =
        return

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
    # Gestore dei popup (attore Menu_Popup_Manager).
    @editable
    Menu:popup_menu_device = popup_menu_device{}

    @editable
    MenuTitle:string = "ER NOLEGGIO DE GINO"

    var Handler:?gino_popup_handler = false

    OnBegin<override>()<suspends>:void =
        set Handler = option{gino_popup_handler{Owner := Self}}
        Renter.InteractedWithEvent.Subscribe(OnTalk)
        Print("[Gino] avviato: menu del noleggio col popup, {GinoRowKinds().Length} mezzi")

    OnTalk(Agent:agent):void =
        if (Player := player[Agent]):
            ShowMenu(Player)

    # Apre (o riapre aggiornata) la pagina del noleggio.
    ShowMenu(Player:player):void =
        if (H := Handler?):
            Shown := Menu.ShowPage(Player, BuildPage(Player), H)
            if (not Shown?):
                Print("[Gino] menu non mostrato")

    # Saldo, stato e testo dei pulsanti secondo la PILA e i mezzi liberi in questo momento.
    BuildPage(Player:player):popup_page =
        Have := Progression.GetAnchors(Player)
        var Description:string = "La tua PILA: {Have}"
        var Buttons:[]string = array{}
        for (Index -> Kind : GinoRowKinds(), RowName := GinoRowNames[Index]):
            Price := Rental.GetPrice(Kind)
            var Status:string = "Disponibile"
            var Label:string = "{RowName} {Price} PILA"
            if (Rental.HasRental[Player, Kind]):
                set Status = "È già tuo"
                set Label = "RIPRENDI {RowName}"
            else if (not Rental.HasFreeSlot[Kind]):
                set Status = "Tutti fuori"
            else if (Have < Price):
                set Status = "Ti mancano {Price - Have}"
            set Description += "\n{RowName} {Price} PILA: {Status}"
            set Buttons += array{Label}
        set Buttons += array{"MISSIONI DI GINO", "CHIUDI"}
        popup_page{Title := MenuTitle, Description := Description, Buttons := Buttons}

    # Clic su un pulsante (il popup si è già chiuso da solo).
    HandleButton(Player:player, Index:int):void =
        if (Kind := GinoRowKinds()[Index]):
            # Tutta la logica (pagamento PILA, avvisi, spawn, "già tuo") è in vehicle_rental_device.RentFor.
            # Se il mezzo era già suo RentFor lo riprende (true) ma non è un nuovo noleggio: niente progresso missione.
            WasOwned:logic = if (Rental.HasRental[Player, Kind]) then true else false
            Got := Rental.RentFor(Player, Kind)
            if (Got?):
                Print("[Gino] {RentKindName(Kind)}: noleggio a {Progression.PlayerTag(Player)}")
                if (not WasOwned?):
                    Quests.NotifyRental(Player, Kind)
            else:
                # PILA insufficiente o mezzi tutti in uso: RentFor ha già avvisato, si riapre la pagina aggiornata.
                ShowMenu(Player)
        else if (Index = GinoRowKinds().Length):
            # MISSIONI DI GINO: ClosePage richiama OnPopupClosed (innocuo), poi si apre il menu delle missioni.
            Menu.ClosePage(Player)
            Quests.OpenFor(Player, quest_giver.Gino)
        # Ultimo pulsante (CHIUDI): il popup è già chiuso, niente da fare.
