# Tappa 2: noleggio dei veicoli a pagamento con la PILA.
# - Un pulsante (button_device) per tipo: motoscafo, tavola da surf, moto da cross. In gioco il pulsante è
#   invisibile: si interagisce ai piedi del cartello "NOLEGGIO ..." (pannello + cartellone).
# - Gli spawner hanno "Abilitato durante la fase" = NESSUNA: nessun mezzo esiste finché qualcuno non paga.
#   Pagando, lo spawner si abilita, il mezzo compare e il giocatore viene messo alla guida (AssignDriver).
#   Se il mezzo non compare entro ~1 s la PILA viene restituita.
# - Il noleggio finisce quando il mezzo viene distrutto, quando chi l'ha noleggiato lo lascia per
#   RentAbandonSeconds secondi o esce dalla partita: lo spawner si disabilita e il mezzo torna disponibile.
# - Un noleggio attivo per giocatore per tipo; chi ripreme il pulsante viene rimesso sul suo mezzo, gratis.
# - Niente mezzi gratis (richiesta dell'utente 2026-11-28): chi sale su un mezzo senza averlo noleggiato
#   viene fatto scendere (fort_vehicle.RemoveAgent). Sul mezzo noleggiato possono stare passeggeri solo
#   mentre il noleggiatore è a bordo, e mai alla guida. Un mezzo comparso senza noleggio viene tolto.
# - Dal 2026-11-28 sera si noleggia dal menu di Gino ("Er Noleggio de Gino", gino_rental.verse), che chiama RentFor.
#   I tre pulsanti vecchi restano collegati ma, con UseOldButtons = false, vengono spenti all'avvio.

using { /Fortnite.com/Devices }
using { /Fortnite.com/Vehicles }
using { /Verse.org/Simulation }
using { /UnrealEngine.com/Temporary/Diagnostics }

# ---------------------------------------------------------------------------
# Costanti di bilanciamento
# ---------------------------------------------------------------------------
RentPriceBoat<public>:int = 80
RentPriceSurf<public>:int = 20
RentPriceCross<public>:int = 40

# Secondi senza il noleggiatore a bordo prima che il mezzo torni al noleggio (4 minuti dal 2026-11-29, richiesta dell'utente;
# prima 45 s). Finche il noleggiatore e a bordo il noleggio non scade.
RentAbandonSeconds<public>:float = 240.0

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

# Riesce se Agent è nell'elenco.
IsAgentIn(Agent:agent, Agents:[]agent)<transacts><decides>:void =
    Found := for (A : Agents, A = Agent):
        A
    Found.Length > 0

# ---------------------------------------------------------------------------
# Un posto di noleggio = uno spawner
# ---------------------------------------------------------------------------
rental_slot := class:
    Owner:vehicle_rental_device
    Spawner:vehicle_spawner_device
    Kind:int
    Price:int
    Label:string
    var Renter:?player = false
    var RenterInside:logic = false
    # Diventa vero quando lo spawner segnala un mezzo comparso dopo l'ultimo Start.
    var SpawnedSinceStart:logic = false
    # Cambia a ogni inizio/fine noleggio: ferma il controllo del noleggio precedente.
    var Token:int = 0

    Init():void =
        Spawner.AgentEntersVehicleEvent.Subscribe(OnEnter)
        Spawner.AgentExitsVehicleEvent.Subscribe(OnExit)
        Spawner.DestroyedEvent.Subscribe(OnDestroyed)
        Spawner.SpawnedEvent.Subscribe(OnSpawned)
        # Sicurezza: con la fase NESSUNA lo spawner è già spento; se un mezzo fosse comparso lo stesso
        # ("Distruggi il veicolo quando disabilitato" è SÌ) sparisce qui.
        Spawner.Disable()

    IsRentedBy(Player:player)<transacts><decides>:void =
        R := Renter?
        R = Player

    IsFree()<transacts><decides>:void =
        not Renter?

    # Chi può restare sul mezzo: il noleggiatore; un passeggero solo se il noleggiatore è a bordo e
    # il passeggero non è alla guida. Senza noleggio nessuno.
    CanStay(Agent:agent, Drivers:[]agent)<transacts><decides>:void =
        R := Renter?
        (Agent = R) or (RenterInside? and (not IsAgentIn[Agent, Drivers]))

    # Fa scendere Agent e gli spiega dove si noleggia.
    Eject(Vehicle:fort_vehicle, Agent:agent):void =
        if (Vehicle.RemoveAgent[Agent]):
            Print("[Noleggio] {Label}: fatto scendere un giocatore senza noleggio")
        if (Player := player[Agent]):
            if (Renter?):
                Owner.Progression.ShowMessage(Player, "MEZZO A NOLEGGIO",
                    "Questo mezzo l'ha noleggiato un altro giocatore")
            else:
                Owner.Progression.ShowMessage(Player, "MEZZO A NOLEGGIO",
                    "Noleggialo da Gino, al Noleggio de Gino: {Price} PILA")

    # Controlla tutti gli occupanti del mezzo e fa scendere chi non ha diritto.
    Enforce():void =
        if (Vehicle := Spawner.Vehicle?):
            Drivers := Vehicle.GetDrivers()
            for (Agent : Vehicle.GetOccupants()):
                if (not CanStay[Agent, Drivers]):
                    Eject(Vehicle, Agent)

    OnEnter(Agent:agent):void =
        if (Player := player[Agent], IsRentedBy[Player]):
            set RenterInside = true
        else if (not Renter?):
            # Mezzo comparso senza noleggio (non dovrebbe succedere): via chi sale e via il mezzo.
            if (Vehicle := Spawner.Vehicle?):
                Eject(Vehicle, Agent)
            else if (Player := player[Agent]):
                Owner.Progression.ShowMessage(Player, "MEZZO A NOLEGGIO",
                    "Noleggialo da Gino, al Noleggio de Gino: {Price} PILA")
            Print("[Noleggio] {Label}: mezzo senza noleggio, tolto")
            Spawner.DestroyVehicle()
            Spawner.Disable()
        else:
            # Mezzo noleggiato da un altro: resta solo come passeggero del noleggiatore, mai alla guida.
            Enforce()

    OnExit(Agent:agent):void =
        if (Player := player[Agent], IsRentedBy[Player]):
            set RenterInside = false
            # Sceso il noleggiatore, nessun altro resta a bordo.
            Enforce()

    OnSpawned(Vehicle:fort_vehicle):void =
        set SpawnedSinceStart = true

    OnDestroyed():void =
        if (Renter?):
            End("mezzo distrutto")

    Start(Player:player):void =
        set Renter = option{Player}
        set RenterInside = false
        set SpawnedSinceStart = false
        set Token += 1
        MyToken := Token
        Spawner.Enable()
        spawn{ RunRental(MyToken, Player) }

    HasVehicle()<transacts><decides>:void =
        Spawner.Vehicle? or SpawnedSinceStart?

    RunRental(MyToken:int, Player:player)<suspends>:void =
        Sleep(0.3)
        if (Token <> MyToken):
            return
        if (not HasVehicle[]):
            # "Rigenera il veicolo quando abilitato" non è attivo (rigenerazione automatica NO): lo chiediamo noi.
            Spawner.RespawnVehicle()
            Sleep(0.7)
            if (Token <> MyToken):
                return
        if (not HasVehicle[]):
            # Il mezzo non è comparso: si chiude il posto e si restituisce la PILA.
            Release("mezzo non comparso, PILA restituita")
            if (Player.IsActive[]):
                Owner.Progression.AddAnchors(Player, Price)
                Owner.Progression.ShowMessage(Player, "NOLEGGIO NON RIUSCITO",
                    "Il {RentKindName(Kind)} non è disponibile: PILA restituita")
            return
        Enforce()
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
            # Anche chi cambia posto (passeggero che passa alla guida) viene fatto scendere.
            Enforce()
            if (RenterInside?):
                set Idle = 0.0
            else:
                set Idle += 1.0
            if (Idle >= RentAbandonSeconds):
                End("mezzo lasciato")
                return

    # Libera il posto: prima si azzera il noleggio, poi si distrugge il mezzo, così il DestroyedEvent
    # generato qui sotto non chiude una seconda volta. Restituisce il noleggiatore, se c'era.
    Release(Reason:string):?player =
        Old := Renter
        set Renter = false
        set RenterInside = false
        set Token += 1
        Spawner.DestroyVehicle()
        Spawner.Disable()
        Print("[Noleggio] {Label}: noleggio finito ({Reason})")
        Old

    End(Reason:string):void =
        if (Renter?):
            # Release ha effetti (distrugge il mezzo): va chiamata fuori dalla condizione dell'if.
            Old := Release(Reason)
            if (Player := Old?, Player.IsActive[]):
                Owner.Progression.ShowMessage(Player, "NOLEGGIO TERMINATO", "Il {RentKindName(Kind)} è tornato al noleggio")

# ---------------------------------------------------------------------------
# Device del noleggio (un solo esemplare nel livello)
# ---------------------------------------------------------------------------
vehicle_rental_device<public> := class(creative_device):
    @editable
    Progression:progression_manager = progression_manager{}

    # Punti di noleggio (pulsanti, invisibili in gioco, ai piedi dei cartelli NOLEGGIO).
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

    # Falso (dal 2026-11-28 sera): i pulsanti vecchi vengono spenti all'avvio e si noleggia solo dal menu di Gino.
    @editable
    UseOldButtons:logic = false

    var Slots:[]rental_slot = array{}

    OnBegin<override>()<suspends>:void =
        set Slots = array:
            rental_slot{Owner := Self, Spawner := Boat1, Kind := RentKindBoat, Price := RentPriceBoat, Label := "Motoscafo_01"}
            rental_slot{Owner := Self, Spawner := Boat2, Kind := RentKindBoat, Price := RentPriceBoat, Label := "Motoscafo_02"}
            rental_slot{Owner := Self, Spawner := Boat3, Kind := RentKindBoat, Price := RentPriceBoat, Label := "Motoscafo_03"}
            rental_slot{Owner := Self, Spawner := Surf1, Kind := RentKindSurf, Price := RentPriceSurf, Label := "Surf_01"}
            rental_slot{Owner := Self, Spawner := Surf2, Kind := RentKindSurf, Price := RentPriceSurf, Label := "Surf_02"}
            rental_slot{Owner := Self, Spawner := Surf3, Kind := RentKindSurf, Price := RentPriceSurf, Label := "Surf_03"}
            rental_slot{Owner := Self, Spawner := Cross1, Kind := RentKindCross, Price := RentPriceCross, Label := "Cross_01"}
            rental_slot{Owner := Self, Spawner := Cross2, Kind := RentKindCross, Price := RentPriceCross, Label := "Cross_02"}
        for (Slot : Slots):
            Slot.Init()
        BoatButton.SetInteractionText(RentButtonText(RentKindName(RentKindBoat), RentPriceBoat))
        SurfButton.SetInteractionText(RentButtonText(RentKindName(RentKindSurf), RentPriceSurf))
        CrossButton.SetInteractionText(RentButtonText(RentKindName(RentKindCross), RentPriceCross))
        if (UseOldButtons?):
            BoatButton.InteractedWithEvent.Subscribe(OnBoatButton)
            SurfButton.InteractedWithEvent.Subscribe(OnSurfButton)
            CrossButton.InteractedWithEvent.Subscribe(OnCrossButton)
            Print("[Noleggio] avviato: {Slots.Length} mezzi, tutti al noleggio (pulsanti vecchi attivi)")
        else:
            # Punti noleggio vecchi spenti: niente prompt, nessuna risposta. Si noleggia da Gino.
            BoatButton.Disable()
            SurfButton.Disable()
            CrossButton.Disable()
            Print("[Noleggio] avviato: {Slots.Length} mezzi, tutti al noleggio (pulsanti vecchi spenti, menu di Gino)")

    OnBoatButton(Agent:agent):void = OnRentRequest(Agent, RentKindBoat)
    OnSurfButton(Agent:agent):void = OnRentRequest(Agent, RentKindSurf)
    OnCrossButton(Agent:agent):void = OnRentRequest(Agent, RentKindCross)

    GetPrice<public>(Kind:int)<transacts>:int =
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

    # Sfide: riesce se Player e a bordo del proprio mezzo noleggiato di tipo Kind (tracciato da
    # AgentEntersVehicleEvent/AgentExitsVehicleEvent degli spawner: RenterInside).
    IsDriving<public>(Player:player, Kind:int)<transacts><decides>:void =
        Slot := FindRentedBy[Player, Kind]
        Slot.RenterInside?

    # Riesce se Player e a bordo di un qualsiasi mezzo noleggiato.
    IsDrivingAny<public>(Player:player)<transacts><decides>:void =
        Found := for (Slot : Slots, Slot.IsRentedBy[Player], Slot.RenterInside?):
            Slot
        Found.Length > 0

    # Riesce se Player e a bordo di un qualsiasi mezzo noleggiato, anche come passeggero di un amico
    # (occupanti reali del mezzo di ogni posto, non solo il noleggiatore).
    IsAboardAny<public>(Player:player)<transacts><decides>:void =
        Found := for (Slot : Slots, Vehicle := Slot.Spawner.Vehicle?, IsAgentIn[Player, Vehicle.GetOccupants()]):
            Slot
        Found.Length > 0

    # Interrogazioni per il menu di Gino.
    # Riesce se Player ha già un mezzo di tipo Kind a noleggio.
    HasRental<public>(Player:player, Kind:int)<transacts><decides>:void =
        FindRentedBy[Player, Kind]
    # Riesce se c'è almeno un mezzo di tipo Kind libero.
    HasFreeSlot<public>(Kind:int)<transacts><decides>:void =
        FindFree[Kind]

    OnRentRequest(Agent:agent, Kind:int):void =
        if (Player := player[Agent]):
            RentFor(Player, Kind)

    # Unico punto di noleggio (pulsanti vecchi e menu di Gino). Restituisce true se il giocatore ha, o sta per avere,
    # il suo mezzo (noleggio pagato oppure mezzo già suo). Pagamento e spawn restano in rental_slot.
    RentFor<public>(Player:player, Kind:int):logic =
        What := RentKindName(Kind)
        # Ha già un mezzo di questo tipo: lo rimettiamo alla guida, senza far pagare di nuovo.
        if (Mine := FindRentedBy[Player, Kind]):
            if (Mine.Spawner.Vehicle?):
                Mine.Enforce()
                Mine.Spawner.AssignDriver(Player)
                Progression.ShowMessage(Player, RentKindTitle(Kind), "Hai già un {What} a noleggio: eccolo!")
            else:
                Progression.ShowMessage(Player, RentKindTitle(Kind), "Il tuo {What} sta arrivando...")
            return true
        if (Slot := FindFree[Kind]):
            Price := GetPrice(Kind)
            # Pagamento fuori da qualsiasi `not`/condizione: la spesa deve restare (vedi correzione 2).
            Paid := Progression.SpendAnchorsWithTitle(Player, Price, RentKindTitle(Kind))
            if (Paid?):
                Slot.Start(Player)
                return true
            Have := Progression.GetAnchors(Player)
            Progression.ShowMessage(Player, "PILA INSUFFICIENTE", "Ti servono {Price} PILA (ne hai {Have})")
            return false
        Progression.ShowMessage(Player, "NOLEGGIO PIENO", "Tutti i {RentKindPlural(Kind)} sono in uso: riprova tra poco")
        false
