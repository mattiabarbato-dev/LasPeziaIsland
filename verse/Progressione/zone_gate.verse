# Varchi di zona per giocatore (2026-11-28): primo uso Piazza Verdi.
# Stesso schema del varco di Piazza Garibaldi in boss_faro.verse, ma riusabile:
# - andata: un volume sulle "strisce magiche"; chi ha sbloccato la zona viene portato al teletrasporto d'arrivo
#   (Teleport), gli altri ricevono un messaggio (al massimo una volta ogni ClosedMessageCooldown s (nome diverso dalla costante GateMessageCooldown di boss_faro.verse: stesso modulo));
# - ritorno (facoltativo): un volume nella zona riporta TUTTI al teletrasporto di destinazione sulla passeggiata.
# I teletrasporti usati come arrivo e destinazione restano "inerti" (gruppo senza destinazione): li muove solo Verse.
#
# API verificate nel digest (Fortnite.digest.verse): volume_device.AgentEntersEvent(agent), teleporter_device.Teleport(Agent).

using { /Fortnite.com/Devices }
using { /Verse.org/Simulation }
using { /UnrealEngine.com/Temporary/Diagnostics }

# Zone sbloccabili per giocatore (campi persistenti in progression_data).
unlock_zone<public> := enum:
    Garibaldi
    Verdi

# Riesce se il giocatore ha sbloccato la zona.
IsZoneUnlocked<public>(Progression:progression_manager, Player:player, Zone:unlock_zone)<transacts><decides>:void =
    case (Zone):
        unlock_zone.Garibaldi => Progression.IsGaribaldiUnlocked[Player]
        unlock_zone.Verdi => Progression.IsVerdiUnlocked[Player]

zone_gate_device<public> := class(creative_device):

    @editable
    Progression:progression_manager = progression_manager{}
    @editable
    Zone:unlock_zone = unlock_zone.Verdi

    # Andata: volume sulle strisce e teletrasporto d'arrivo nella zona.
    @editable
    GateVolume:volume_device = volume_device{}
    @editable
    ArrivalTeleporter:teleporter_device = teleporter_device{}

    # Ritorno (facoltativo, libero per tutti): volume nella zona e teletrasporto di destinazione sulla passeggiata.
    @editable
    ReturnVolume:volume_device = volume_device{}
    @editable
    ReturnTeleporter:teleporter_device = teleporter_device{}

    @editable
    LogTag:string = "VarcoVerdi"
    @editable
    ClosedTitle:string = "STRADA CHIUSA"
    @editable
    ClosedLine:string = "Piazza Verdi si apre a chi sconfigge il Signore delle Ombre in Piazza Garibaldi"
    @editable
    ClosedMessageCooldown:float = 6.0

    var LastGateMessage:[player]float = map{}

    OnBegin<override>()<suspends>:void =
        GateVolume.AgentEntersEvent.Subscribe(OnGateEntered)
        ReturnVolume.AgentEntersEvent.Subscribe(OnReturnEntered)
        Print("[{LogTag}] avviato")

    OnGateEntered(Agent:agent):void =
        if (Player := player[Agent]):
            if (IsZoneUnlocked[Progression, Player, Zone]):
                Print("[{LogTag}] teletrasporto CONCESSO a {Progression.PlayerTag(Player)}")
                ArrivalTeleporter.Teleport(Player)
            else:
                Now := GetSimulationElapsedTime()
                LastShown := if (L := LastGateMessage[Player]) then L else -1000.0
                if (Now - LastShown >= ClosedMessageCooldown):
                    if (set LastGateMessage[Player] = Now) {}
                    Print("[{LogTag}] teletrasporto NEGATO a {Progression.PlayerTag(Player)} (zona non sbloccata)")
                    Progression.ShowMessage(Player, ClosedTitle, ClosedLine)

    OnReturnEntered(Agent:agent):void =
        if (Player := player[Agent]):
            Print("[{LogTag}] ritorno alla passeggiata per {Progression.PlayerTag(Player)}")
            ReturnTeleporter.Teleport(Player)
