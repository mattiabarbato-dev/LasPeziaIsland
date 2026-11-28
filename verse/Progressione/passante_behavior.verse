# Comportamento dei passanti (NPC non nemici, Generatori di PNG `NPC_Passante_*`), 2026-11-28.
# Problema: col comportamento predefinito del tipo Personalizzato i passanti restavano fermi.
# Questo npc_behavior li fa passeggiare intorno al punto in cui sono comparsi:
# - sceglie un punto a caso entro WanderRadius dal punto di comparsa (mai dalla posizione attuale: non si allontanano);
# - ci va camminando (NavigateTo sulla navmesh, niente percorsi parziali: se il punto è in acqua o fuori dalla navmesh
#   la richiesta fallisce e ne sceglie un altro);
# - si ferma qualche secondo (a volte di più, come chi guarda il mare) e riparte.
# Inoltre li rende non danneggiabili (SetVulnerability false), oltre all'opzione Salute della definizione.
# La squadra (perché le Ombre non li prendano di mira) si imposta nella NPC Character Definition (vedi design_progressione.md).
#
# API verificate nel digest (Fortnite.digest.verse, modulo /Fortnite.com/AI): npc_behavior (OnBegin, GetAgent, GetEntity),
# npc_actions_component (NavigateTo, Idle, MovementSpeedMultiplier), MakeNavigationTarget, movement_type;
# fort_character (GetTransform, SetVulnerability). Ripiego: l'interfaccia navigatable (deprecata ma funzionante) se il
# componente npc_actions_component non è disponibile sull'entità del PNG.

using { /Fortnite.com/AI }
using { /Fortnite.com/Characters }
using { /Verse.org/Simulation }
using { /Verse.org/SceneGraph }
using { /Fortnite.com/Playspaces }
using { /Verse.org/Random }
using { /UnrealEngine.com/Temporary/SpatialMath }
using { /UnrealEngine.com/Temporary/Diagnostics }

passante_behavior<public> := class(npc_behavior):

    # Raggio massimo della passeggiata intorno al punto di comparsa (cm).
    @editable
    WanderRadius:float = 900.0
    # Distanza minima di un tratto (cm): niente passi minuscoli sul posto.
    @editable
    MinStep:float = 250.0
    # Pausa normale fra un tratto e l'altro (s).
    @editable
    PauseMin:float = 2.5
    @editable
    PauseMax:float = 7.0
    # Probabilità (0-1) di una sosta lunga (PauseLong s), come chi si ferma a guardare.
    @editable
    LongPauseChance:float = 0.2
    @editable
    PauseLong:float = 15.0
    # Velocità: 0,5-2 volte quella di camminata (passeggio tranquillo).
    @editable
    SpeedMultiplier:float = 0.75

    OnBegin<override>()<suspends>:void =
        if (Agent := GetAgent[], Character := Agent.GetFortCharacter[]):
            # Arredo vivo: nessuno deve poterlo eliminare.
            Character.SetVulnerability(false)
            Home := Character.GetTransform().Translation
            # In parallelo: entra nella squadra reale delle Ombre appena guard_watch_device l'ha letta (correzione 28/11 sera).
            if (Entity := GetEntity[]):
                branch:
                    JoinShadowTeamWhenKnown(Entity, Agent)
            # Piccola attesa a caso: i passanti di una stessa piazza non partono tutti insieme.
            Sleep(GetRandomFloat(0.5, 3.0))
            if (Entity := GetEntity[], Actions := Entity.GetComponent[npc_actions_component]):
                set Actions.MovementSpeedMultiplier = Clamp(SpeedMultiplier, 0.5, 2.0)
                WanderWithActions(Actions, Home)
            else if (Nav := Character.GetNavigatable[]):
                Print("[Passante] npc_actions_component assente: uso navigatable")
                Nav.SetMovementSpeedMultiplier(Clamp(SpeedMultiplier, 0.5, 2.0))
                WanderWithNavigatable(Nav, Home)
            else:
                Print("[Passante] ATTENZIONE: nessuna interfaccia di navigazione, il passante resta fermo")
        else:
            Print("[Passante] ATTENZIONE: personaggio non trovato")

    # Riprova ogni 5 s (per 10 minuti) finché la squadra delle Ombre è nota, poi si aggiunge e smette.
    JoinShadowTeamWhenKnown(Entity:entity, Agent:agent)<suspends>:void =
        var Tries:int = 0
        loop:
            if (Playspace := Entity.GetPlayspaceForEntity[], JoinShadowTeam[Playspace.GetTeamCollection(), Agent]):
                Print("[Passante] nella squadra delle Ombre")
                break
            set Tries += 1
            if (Tries >= 120):
                Print("[Passante] ATTENZIONE: squadra delle Ombre mai disponibile, resta la squadra della definizione")
                break
            Sleep(5.0)

    # Punto a caso nella corona MinStep..WanderRadius intorno a Home (stessa quota: la navmesh la corregge).
    PickTarget(Home:vector3)<transacts>:vector3 =
        Angle := GetRandomFloat(0.0, 2.0 * PiFloat)
        Low := Min(MinStep, WanderRadius)
        StepLength := GetRandomFloat(Low, WanderRadius)
        vector3{X := Home.X + StepLength * Cos(Angle), Y := Home.Y + StepLength * Sin(Angle), Z := Home.Z}

    NextPause()<transacts>:float =
        if (GetRandomFloat(0.0, 1.0) < LongPauseChance):
            PauseLong
        else:
            GetRandomFloat(PauseMin, Max(PauseMin, PauseMax))

    WanderWithActions(Actions:npc_actions_component, Home:vector3)<suspends>:void =
        var Failures:int = 0
        loop:
            # Dopo 3 tentativi falliti di fila torna verso il punto di comparsa (sempre raggiungibile).
            Target := if (Failures >= 3) then Home else PickTarget(Home)
            Result := Actions.NavigateTo(MakeNavigationTarget(Target), ?MovementType := movement_type.Walking, ?ReachRadius := 75.0, ?AllowPartialPath := false)
            if (Result.GetSuccess[]):
                set Failures = 0
                Actions.Idle(?Duration := NextPause())
            else:
                set Failures += 1
                # Punto irraggiungibile (acqua, ostacolo, fuori navmesh): breve attesa e nuovo punto.
                Actions.Idle(?Duration := 1.0)

    WanderWithNavigatable(Nav:navigatable, Home:vector3)<suspends>:void =
        var Failures:int = 0
        loop:
            Target := if (Failures >= 3) then Home else PickTarget(Home)
            Result := Nav.NavigateTo(MakeNavigationTarget(Target), ?MovementType := movement_type.Walking, ?ReachRadius := 75.0, ?AllowPartialPath := false)
            if (Result = navigation_result.Reached):
                set Failures = 0
                Nav.Wait(?Duration := NextPause())
            else:
                set Failures += 1
                Nav.Wait(?Duration := 1.0)

# Varianti con raggi diversi, da assegnare ai Generatori di PNG secondo lo spazio libero intorno.
# (Si usano sottoclassi perché l'override del comportamento del generatore sceglie una classe, non i suoi valori.)

# Piazze ampie (Piazza Garibaldi): passeggiata fino a 12 m.
passante_behavior_piazza<public> := class(passante_behavior):
    WanderRadius<override>:float = 1200.0

# Spazi stretti (fascia delle palme, piazzale di Mirabello): fino a 6 m, così restano lontani dal ciglio dell'acqua.
passante_behavior_stretto<public> := class(passante_behavior):
    WanderRadius<override>:float = 600.0
    MinStep<override>:float = 200.0
