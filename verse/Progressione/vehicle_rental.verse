# Tappa 2: noleggio dei veicoli a pagamento con la PILA.
# - Un pulsante (button_device) per tipo: motoscafo, tavola da surf, moto da cross.
# - Gli spawner restano disabilitati (nessun mezzo) finché qualcuno non paga; pagando, lo spawner si abilita,
#   il mezzo compare e il giocatore viene messo alla guida (AssignDriver).
# - Il noleggio finisce quando il mezzo viene distrutto, quando chi l'ha noleggiato lo lascia per
#   RentAbandonSeconds secondi o esce dalla partita: lo spawner si disabilita e il mezzo torna disponibile.
# - Un noleggio attivo per giocatore per tipo; chi ripreme il pulsante viene rimesso sul suo mezzo, gratis.
#
# Limiti dell'API (digest Fortnite): non esiste un modo per riservare un mezzo a un solo guidatore né per
# far scendere qualcuno. Un altro giocatore può salire su un mezzo noleggiato (PvP aperto): riceve solo un avviso.

using { /Fortnite.com/Devices }
using { /Verse.org/Simulation }
using { /UnrealEngine.com/Temporary/Diagnostics }

# ---------------------------------------------------------------------------
# Costanti di bilanciamento
# ---------------------------------------------------------------------------
RentPriceBoat<public>:int = 80
RentPriceSurf<public>:int = 20
RentPriceCross<public>:int = 40

# Secondi senza il noleggiatore a bordo prima che il mezzo torni al noleggio.
RentAbandonSeconds<public>:float = 45.0

# Tipi di mezzo (indici delle tabelle qui sotto).
RentKindBoat:int = 0
RentKindSurf:int = 1
RentKindCross:int = 2
RentKindNames:[]string = array{"motoscafo", "tavola da surf", "moto da cross"}
RentKindPlurals:[]string = array{"motoscafi", "tavole da surf", "moto da cross"}
RentKindTitles:[]string = array{"NOLEGGIO MOTOSCAFO", "NOLEGGIO SURF", "NOLEGGIO MOTO"}

RentButtonText<localizes>(What:string, Price:int):message = "Noleggia {What} - {Price} PILA"

RentKindName(Kind:int)<transacts>:string = if (N := RentKindNames[Kind]) then N else "mezzo"
RentKindPlural(Kind:int)<transacts>:string = if (N := RentKindPlurals[Kind]) then N else "mezzi"
RentKindTitle(Kind:int)<transacts>:string = if (N := RentKindTitles[Kind]) then N else "NOLEGGIO"

# ---------------------------------------------------------------------------
# Un posto di noleggio = uno spawner
# ---------------------------------------------------------------------------
rental_slot := class:
    Owner:vehicle_rental_device
    Spawner:vehicle_spawner_device
    Kind:int
    Label:string
    var Renter:?player = false
    var RenterInside:logic = false
    # Cambia a ogni inizio/fine noleggio: ferma il controllo del noleggio precedente.
    var Token:int = 0

    Init():void =
        Spawner.AgentEntersVehicleEvent.Subscribe(OnEnter)
        Spawner.AgentExitsVehicleEvent.Subscribe(OnExit)
        Spawner.DestroyedEvent.Subscribe(OnDestroyed)
        # All'avvio nessun mezzo: "Distruggi il veicolo quando disabilitato" è SÌ sugli spawner.
        Spawner.Disable()

    IsRentedBy(Player:player)<transacts><decides>:void =
        R := Renter?
        R = Player

    IsFree()<transacts><decides>:void =
        not Renter?

    OnEnter(Agent:agent):void =
        if (Player := player[Agent]):
            if (IsRentedBy[Player]):
                set RenterInside = true
            else if (Renter?):
                Print("[Noleggio] {Label}: un altro giocatore è salito su un mezzo noleggiato")
                Owner.Progression.ShowMessage(Player, "MEZZO A NOLEGGIO", "Questo mezzo l'ha noleggiato un altro giocatore")

    OnExit(Agent:agent):void =
        if (Player := player[Agent], IsRentedBy[Player]):
            set RenterInside = false

    OnDestroyed():void =
        if (Renter?):
            End("mezzo distrutto")

    Start(Player:player):void =
        set Renter = option{Player}
        set RenterInside = false
        set Token += 1
        MyToken := Token
        # "Rigenera il veicolo quando abilitato" è SÌ: abilitando, il mezzo compare.
        Spawner.Enable()
        spawn{ RunRental(MyToken, Player) }

    RunRental(MyToken:int, Player:player)<suspends>:void =
        Sleep(0.3)
        if (Token <> MyToken):
            return
        if (not Spawner.Vehicle?):
            Spawner.RespawnVehicle()
            Sleep(0.3)
            if (Token <> MyToken):
                return
        Spawner.AssignDriver(Player)
        Print("[Noleggio] {Label}: noleggio iniziato")
        var Idle:float = 0.0
        loop:
            Sleep(1.0)
            if (Token <> MyToken):
                return
            if (not Player.IsActive[]):
                End("giocatore uscito")
                return
            if (RenterInside?):
                set Idle = 0.0
            else:
                set Idle += 1.0
            if (Idle >= RentAbandonSeconds):
                End("mezzo lasciato")
                return

    # Fine del noleggio: il posto si libera prima di distruggere il mezzo, così il DestroyedEvent
    # generato qui sotto non chiude una seconda volta.
    End(Reason:string):void =
        if (Player := Renter?):
            set Renter = false
            set RenterInside = false
            set Token += 1
            Spawner.DestroyVehicle()
            Spawner.Disable()
            Print("[Noleggio] {Label}: noleggio finito ({Reason})")
            if (Player.IsActive[]):
                Owner.Progression.ShowMessage(Player, "NOLEGGIO TERMINATO", "Il {RentKindName(Kind)} è tornato al noleggio")

# ---------------------------------------------------------------------------
# Device del noleggio (un solo esemplare nel livello)
# ---------------------------------------------------------------------------
vehicle_rental_device<public> := class(creative_device):
    @editable
    Progression:progression_manager = progression_manager{}

    # Punti di noleggio (pulsanti).
    @editable
    BoatButton:button_device = button_device{}
    @editable
    SurfButton:button_device = button_device{}
    @editable
    CrossButton:button_device = button_device{}

    # Spawner esistenti. Campi singoli: lo strumento MCP non scrive array di riferimenti a device.
    @editable
    Boat1:vehicle_spawner_boat_device = vehicle_spawner_boat_device{}
    @editable
    Boat2:vehicle_spawner_boat_device = vehicle_spawner_boat_device{}
    @editable
    Boat3:vehicle_spawner_boat_device = vehicle_spawner_boat_device{}
    @editable
    Surf1:vehicle_spawner_surfboard_device = vehicle_spawner_surfboard_device{}
    @editable
    Surf2:vehicle_spawner_surfboard_device = vehicle_spawner_surfboard_device{}
    @editable
    Surf3:vehicle_spawner_surfboard_device = vehicle_spawner_surfboard_device{}
    @editable
    Cross1:vehicle_spawner_dirtbike_device = vehicle_spawner_dirtbike_device{}
    @editable
    Cross2:vehicle_spawner_dirtbike_device = vehicle_spawner_dirtbike_device{}

    var Slots:[]rental_slot = array{}

    OnBegin<override>()<suspends>:void =
        set Slots = array:
            rental_slot{Owner := Self, Spawner := Boat1, Kind := RentKindBoat, Label := "Motoscafo_01"}
            rental_slot{Owner := Self, Spawner := Boat2, Kind := RentKindBoat, Label := "Motoscafo_02"}
            rental_slot{Owner := Self, Spawner := Boat3, Kind := RentKindBoat, Label := "Motoscafo_03"}
            rental_slot{Owner := Self, Spawner := Surf1, Kind := RentKindSurf, Label := "Surf_01"}
            rental_slot{Owner := Self, Spawner := Surf2, Kind := RentKindSurf, Label := "Surf_02"}
            rental_slot{Owner := Self, Spawner := Surf3, Kind := RentKindSurf, Label := "Surf_03"}
            rental_slot{Owner := Self, Spawner := Cross1, Kind := RentKindCross, Label := "Cross_01"}
            rental_slot{Owner := Self, Spawner := Cross2, Kind := RentKindCross, Label := "Cross_02"}
        for (Slot : Slots):
            Slot.Init()
        BoatButton.SetInteractionText(RentButtonText(RentKindName(RentKindBoat), RentPriceBoat))
        SurfButton.SetInteractionText(RentButtonText(RentKindName(RentKindSurf), RentPriceSurf))
        CrossButton.SetInteractionText(RentButtonText(RentKindName(RentKindCross), RentPriceCross))
        BoatButton.InteractedWithEvent.Subscribe(OnBoatButton)
        SurfButton.InteractedWithEvent.Subscribe(OnSurfButton)
        CrossButton.InteractedWithEvent.Subscribe(OnCrossButton)
        Print("[Noleggio] avviato: {Slots.Length} mezzi, tutti al noleggio")

    OnBoatButton(Agent:agent):void = OnRentRequest(Agent, RentKindBoat)
    OnSurfButton(Agent:agent):void = OnRentRequest(Agent, RentKindSurf)
    OnCrossButton(Agent:agent):void = OnRentRequest(Agent, RentKindCross)

    GetPrice(Kind:int)<transacts>:int =
        if (Kind = RentKindBoat) then RentPriceBoat
        else if (Kind = RentKindSurf) then RentPriceSurf
        else RentPriceCross

    FindRentedBy(Player:player, Kind:int)<transacts><decides>:rental_slot =
        Found := for (Slot : Slots, Slot.Kind = Kind, Slot.IsRentedBy[Player]):
            Slot
        Found[0]

    FindFree(Kind:int)<transacts><decides>:rental_slot =
        Found := for (Slot : Slots, Slot.Kind = Kind, Slot.IsFree[]):
            Slot
        Found[0]

    OnRentRequest(Agent:agent, Kind:int):void =
        if (Player := player[Agent]):
            HandleRent(Player, Kind)

    HandleRent(Player:player, Kind:int):void =
        What := RentKindName(Kind)
        # Ha già un mezzo di questo tipo: lo rimettiamo alla guida, senza far pagare di nuovo.
        if (Mine := FindRentedBy[Player, Kind]):
            if (Mine.Spawner.Vehicle?):
                Mine.Spawner.AssignDriver(Player)
                Progression.ShowMessage(Player, RentKindTitle(Kind), "Hai già un {What} a noleggio: eccolo!")
            else:
                Progression.ShowMessage(Player, RentKindTitle(Kind), "Il tuo {What} sta arrivando...")
            return
        if (Slot := FindFree[Kind]):
            Price := GetPrice(Kind)
            # Pagamento fuori da qualsiasi `not`/condizione: la spesa deve restare (vedi correzione 2).
            Paid := Progression.SpendAnchorsWithTitle(Player, Price, RentKindTitle(Kind))
            if (Paid?):
                Slot.Start(Player)
            else:
                Have := Progression.GetAnchors(Player)
                Progression.ShowMessage(Player, "PILA INSUFFICIENTE", "Ti servono {Price} PILA (ne hai {Have})")
        else:
            Progression.ShowMessage(Player, "NOLEGGIO PIENO", "Tutti i {RentKindPlural(Kind)} sono in uso: riprova tra poco")
