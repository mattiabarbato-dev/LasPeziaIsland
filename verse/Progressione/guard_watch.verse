# Sorveglianza delle Ombre (2026-11-28 sera, verse-dev).
# Problema: dopo la prova del 28/11 le Ombre sparano ancora ai PNG non nemici, anche con i passanti nella squadra
# "Animali selvatici e creature" (stessa opzione delle guardie). Il generatore di guardie NON ha un'opzione
# "attacca solo i giocatori" e il digest non offre un modo per far dimenticare un bersaglio a una guardia.
# Questo device fa due cose:
# 1. Allineamento di squadra a runtime: alla comparsa di una guardia legge la sua squadra REALE dalla collezione delle
#    squadre (fort_team_collection.GetTeam) e la pubblica per la sessione; i passanti (passante_behavior) vi si
#    aggiungono con AddToTeam. Stessa squadra = "Friendly" per definizione del digest, quindi niente attacchi.
#    Se la squadra delle Ombre non fa parte della collezione (caso possibile per la fauna), lo scrive nel registro.
# 2. Diagnosi: quando una guardia viene allertata da un agente che NON è un giocatore, scrive nel registro
#    "[Ombre] ATTENZIONE ..." con l'atteggiamento di squadra fra i due e prova subito ad allineare quel PNG.
#
# API verificate nel digest (Fortnite.digest.verse): guard_spawner_device (SpawnedEvent, AlertedEvent),
# device_ai_interaction_result (Source, Target: ?agent), fort_playspace.GetTeamCollection,
# fort_team_collection (GetTeam, AddToTeam, GetTeamAttitude), team_attitude (Friendly, Neutral, Hostile).
# Campi singoli invece di array: lo strumento MCP non scrive array di riferimenti a device.

using { /Fortnite.com/Devices }
using { /Fortnite.com/Teams }
using { /Verse.org/Simulation }
using { /UnrealEngine.com/Temporary/Diagnostics }

# Squadra reale delle Ombre per la sessione in corso (scritta da guard_watch_device, letta da passante_behavior).
var ShadowTeamBySession:weak_map(session, team) = map{}

# Testo leggibile di un atteggiamento di squadra.
AttitudeText(Attitude:team_attitude):string =
    case (Attitude):
        team_attitude.Friendly => "AMICHEVOLE"
        team_attitude.Neutral => "NEUTRALE"
        team_attitude.Hostile => "OSTILE"

# Prova a mettere Agent nella squadra delle Ombre registrata per la sessione. Riesce solo se la squadra è nota
# e fa parte della collezione delle squadre.
JoinShadowTeam(TeamCollection:fort_team_collection, Agent:agent)<transacts><decides>:void =
    ShadowTeam := ShadowTeamBySession[GetSession()]
    if (TeamCollection.IsOnTeam[Agent, ShadowTeam]) {} else:
        TeamCollection.AddToTeam[Agent, ShadowTeam]

# Ascolto di un singolo generatore (serve il nome per il registro).
guard_watch_listener := class:
    Owner:guard_watch_device
    Name:string

    OnSpawned(Guard:agent):void =
        Owner.RecordShadowTeam(Guard, Name)

    OnAlerted(Result:device_ai_interaction_result):void =
        if (Target := Result.Target?, not player[Target]):
            Owner.OnNonPlayerAlert(Result.Source, Target, Name)

guard_watch_device := class(creative_device):

    @editable
    Guards1:guard_spawner_device = guard_spawner_device{}
    @editable
    Guards2:guard_spawner_device = guard_spawner_device{}
    @editable
    Guards3:guard_spawner_device = guard_spawner_device{}
    @editable
    Guards4:guard_spawner_device = guard_spawner_device{}
    @editable
    Guards5:guard_spawner_device = guard_spawner_device{}
    @editable
    Guards6:guard_spawner_device = guard_spawner_device{}
    @editable
    Guards7:guard_spawner_device = guard_spawner_device{}
    @editable
    Guards8:guard_spawner_device = guard_spawner_device{}
    @editable
    Guards9:guard_spawner_device = guard_spawner_device{}
    @editable
    Guards10:guard_spawner_device = guard_spawner_device{}

    # Nomi per il registro, nello stesso ordine dei generatori.
    @editable
    Names:[]string = array{"Passeggiata A", "Passeggiata B", "Mirabello", "Scorta faro", "Boss faro", "Scorta Garibaldi", "Boss Garibaldi", "Boss Verdi", "Scorta Verdi O", "Scorta Verdi E"}

    var TeamLogged:logic = false
    var AlertCount:int = 0

    OnBegin<override>()<suspends>:void =
        Spawners := array{Guards1, Guards2, Guards3, Guards4, Guards5, Guards6, Guards7, Guards8, Guards9, Guards10}
        for (Index -> Spawner : Spawners):
            Name := if (N := Names[Index]) then N else "generatore {Index + 1}"
            Listener := guard_watch_listener{Owner := Self, Name := Name}
            Spawner.SpawnedEvent.Subscribe(Listener.OnSpawned)
            Spawner.AlertedEvent.Subscribe(Listener.OnAlerted)
            # Guardie già presenti all'avvio: se ne legge subito la squadra.
            for (Guard : Spawner.GetAgents()):
                RecordShadowTeam(Guard, Name)
        Print("[Ombre] sorveglianza avviata: {Spawners.Length} generatori")

    # Registra (una volta per sessione) la squadra reale di una guardia.
    RecordShadowTeam(Guard:agent, Name:string):void =
        TeamCollection := GetPlayspace().GetTeamCollection()
        if (Team := TeamCollection.GetTeam[Guard]):
            if (ShadowTeamBySession[GetSession()]) {} else:
                if (set ShadowTeamBySession[GetSession()] = Team) {}
                Print("[Ombre] squadra delle guardie trovata ({Name}): i passanti verranno aggiunti a questa squadra")
        else if (not TeamLogged?):
            set TeamLogged = true
            Print("[Ombre] ATTENZIONE: la squadra delle guardie ({Name}) non fa parte della collezione delle squadre: allineamento a runtime impossibile")

    # Una guardia si è allertata per un agente che non è un giocatore (un PNG).
    OnNonPlayerAlert(MaybeGuard:?agent, Target:agent, Name:string):void =
        set AlertCount += 1
        TeamCollection := GetPlayspace().GetTeamCollection()
        var Attitude:string = "sconosciuto"
        if (Guard := MaybeGuard?, A := TeamCollection.GetTeamAttitude[Guard, Target]):
            set Attitude = AttitudeText(A)
        Joined := if (JoinShadowTeam[TeamCollection, Target]) then "PNG aggiunto alla squadra delle Ombre" else "allineamento non riuscito"
        # Le prime 20 segnalazioni bastano per la diagnosi: poi una ogni 20, per non intasare il registro.
        if (AlertCount <= 20 or Mod[AlertCount, 20] = 0):
            Print("[Ombre] ATTENZIONE: guardia ({Name}) allertata da un PNG non giocatore (n. {AlertCount}), atteggiamento {Attitude}; {Joined}")
