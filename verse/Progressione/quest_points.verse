# Punti delle missioni "raggiungi un luogo": un volume che, quando un giocatore ci entra, avvisa il gestore missioni.
# Uno per luogo (PointId come nel catalogo: "ponte", "gazebo", "faro"...). Il volume e il gestore si collegano in editor.
# API verificata nel digest: volume_device.AgentEntersEvent (listenable(agent)).

using { /Fortnite.com/Devices }
using { /Verse.org/Simulation }

quest_point_device<public> := class(creative_device):

    # Volume (Volume device) che copre il luogo.
    @editable
    Volume:volume_device = volume_device{}
    # Identificativo del punto, uguale a quello della missione nel catalogo.
    @editable
    PointId:string = ""
    # Gestore missioni.
    @editable
    Quests:quest_manager_device = quest_manager_device{}

    OnBegin<override>()<suspends>:void =
        Volume.AgentEntersEvent.Subscribe(OnEntered)

    OnEntered(Agent:agent):void =
        if (Player := player[Agent], PointId.Length > 0):
            Quests.NotifyPointReached(Player, PointId)
