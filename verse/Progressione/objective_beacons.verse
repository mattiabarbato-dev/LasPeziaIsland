# Fasci di luce dell'obiettivo (2026-11-29, "primi 5 minuti").
# Ogni giocatore vede SOLO il segnalatore del suo obiettivo corrente (progression_manager.GetObjectiveStep):
#   0 = Ombre sulla passeggiata, 1 = boss del faro, 2 = strisce per Piazza Garibaldi, 3 = varco per Piazza Verdi, 4 = nessuno.
# I segnalatori (Beacon) vanno impostati in editor con "Visibilità squadra" su una squadra che non esiste, così li vede
# solo chi è nella lista di Verse (AddToShowList / RemoveFromShowList, API verificata nel digest).
# Si ricalcola a ogni ObjectiveChangedEvent (ingresso del giocatore, guardia eliminata, sblocco).
# Fascio e segnalino separati (2026-11-29): il fascio di Fortnite parte ~2 m sopra il dispositivo, quindi i Beacon* sono
# interrati di 3 m e mostrano solo la particella; i Badge* (facoltativi) mostrano solo il distintivo, 1,5 m sopra terra.

using { /Fortnite.com/Devices }
using { /Verse.org/Simulation }
using { /UnrealEngine.com/Temporary/Diagnostics }

objective_beacons_device<public> := class(creative_device):
    @editable
    Progression:progression_manager = progression_manager{}
    @editable
    BeaconShadows:beacon_device = beacon_device{}
    @editable
    BeaconLighthouse:beacon_device = beacon_device{}
    @editable
    BeaconGaribaldi:beacon_device = beacon_device{}
    @editable
    BeaconVerdi:beacon_device = beacon_device{}
    @editable
    BadgeShadows:?beacon_device = false
    @editable
    BadgeLighthouse:?beacon_device = false
    @editable
    BadgeGaribaldi:?beacon_device = false
    @editable
    BadgeVerdi:?beacon_device = false

    Beacons()<transacts>:[]beacon_device = array{BeaconShadows, BeaconLighthouse, BeaconGaribaldi, BeaconVerdi}

    # Distintivi per passo (stesso ordine dei fasci); quelli non collegati si saltano.
    Badges()<transacts>:[]?beacon_device = array{BadgeShadows, BadgeLighthouse, BadgeGaribaldi, BadgeVerdi}

    OnBegin<override>()<suspends>:void =
        Progression.ObjectiveChangedEvent.Subscribe(OnObjectiveChanged)
        GetPlayspace().PlayerRemovedEvent().Subscribe(OnPlayerRemoved)
        # Giocatori già presenti: il loro primo evento può essere arrivato prima dell'iscrizione.
        for (Player : GetPlayspace().GetPlayers()):
            OnObjectiveChanged(Player)
        Print("[Obiettivo] avviato: {Beacons().Length} segnalatori")

    OnObjectiveChanged(Player:player):void =
        Step := Progression.GetObjectiveStep(Player)
        for (Index -> Beacon : Beacons()):
            if (Index = Step):
                Beacon.AddToShowList(Player)
            else:
                Beacon.RemoveFromShowList(Player)
        for (Index -> MaybeBadge : Badges(), Badge := MaybeBadge?):
            if (Index = Step):
                Badge.AddToShowList(Player)
            else:
                Badge.RemoveFromShowList(Player)

    OnPlayerRemoved(Player:player):void =
        for (Beacon : Beacons()):
            Beacon.RemoveFromShowList(Player)
        for (MaybeBadge : Badges(), Badge := MaybeBadge?):
            Badge.RemoveFromShowList(Player)
