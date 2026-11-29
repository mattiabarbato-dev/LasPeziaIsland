# Informatore che compare dopo la sconfitta di un boss (2026-11-28). Generalizza faro_keeper.verse (Baciccia, che resta com'è).
# Primo uso: Nando del Prione in Piazza Garibaldi, dopo il Signore delle Ombre: ringrazia e manda a Piazza Verdi.
# - All'inizio il personaggio, il nome e il segnalino sulla mappa sono nascosti.
# - Sconfitta del boss (EliminatedEvent del generatore) -> compare; ricomparsa del boss (SpawnedEvent) -> si nasconde
#   (solo se HideWhenBossReturns è vero): esce solo quando la piazza è sicura.
# - Parlandogli (Interagisci) mostra un popup per giocatore: DialogUnlocked a chi ha sbloccato la zona Zone, DialogLocked agli altri.
#
# API verificate nel digest (Fortnite.digest.verse): character_device (InteractedWithEvent, Enable, Disable, Show, Hide),
# popup_dialog_device.Show(Agent), billboard_device (ShowText, HideText), guard_spawner_device (SpawnedEvent, EliminatedEvent),
# map_indicator_device (Enable, Disable).

using { /Fortnite.com/Devices }
using { /Verse.org/Simulation }
using { /UnrealEngine.com/Temporary/Diagnostics }

zone_informant_device<public> := class(creative_device):

    @editable
    Progression:progression_manager = progression_manager{}
    # Il generatore del boss dopo il quale l'informatore compare.
    @editable
    BossSpawner:guard_spawner_device = guard_spawner_device{}
    # Zona che decide quale popup vede il giocatore.
    @editable
    Zone:unlock_zone = unlock_zone.Verdi

    # Personaggio (Tipo di interazione: SOLO INVIO EVENTO), cartellone col nome, due popup, segnalino sulla mappa.
    @editable
    Keeper:character_device = character_device{}
    @editable
    NameBoard:billboard_device = billboard_device{}
    @editable
    DialogUnlocked:popup_dialog_device = popup_dialog_device{}
    @editable
    DialogLocked:popup_dialog_device = popup_dialog_device{}
    @editable
    Marker:map_indicator_device = map_indicator_device{}
    @editable
    ShowNameBoard:logic = true
    @editable
    HideWhenBossReturns:logic = true
    # Tappa 6 (2026-11-28): modalità inversa. Se vero l'informatore c'è mentre il boss è in giro (avvisa chi arriva)
    # e si nasconde quando il boss viene sconfitto; ricompare col boss. HideWhenBossReturns non conta in questa modalità.
    @editable
    VisibleWhileBossAlive:logic = false
    # Se vero, a chi ha sbloccato la zona si apre il pannello missioni di Nando (Quests) al posto di DialogUnlocked.
    @editable
    Quests:quest_manager_device = quest_manager_device{}
    @editable
    UseQuestPanel:logic = false
    @editable
    LogTag:string = "Informatore"

    var KeeperVisible:logic = false

    OnBegin<override>()<suspends>:void =
        BossSpawner.EliminatedEvent.Subscribe(OnBossEliminated)
        BossSpawner.SpawnedEvent.Subscribe(OnBossSpawned)
        Keeper.InteractedWithEvent.Subscribe(OnTalk)
        if (VisibleWhileBossAlive?):
            # Il boss compare all'inizio della partita: l'informatore c'è già.
            ShowKeeper()
            Print("[{LogTag}] avviato: visibile finché il boss non viene sconfitto")
        else:
            HideKeeper()
            Print("[{LogTag}] avviato: nascosto finché il boss non viene sconfitto")

    ShowKeeper():void =
        set KeeperVisible = true
        Keeper.Show()
        Keeper.Enable()
        Marker.Enable()
        if (ShowNameBoard?):
            NameBoard.ShowText()

    HideKeeper():void =
        set KeeperVisible = false
        Keeper.Disable()
        Keeper.Hide()
        Marker.Disable()
        NameBoard.HideText()

    OnBossEliminated(Result:device_ai_interaction_result):void =
        if (VisibleWhileBossAlive?):
            if (KeeperVisible?):
                Print("[{LogTag}] boss sconfitto: l'informatore se ne va")
                HideKeeper()
        else if (not KeeperVisible?):
            Print("[{LogTag}] boss sconfitto: l'informatore compare")
            ShowKeeper()

    OnBossSpawned(Guard:agent):void =
        if (VisibleWhileBossAlive?):
            if (not KeeperVisible?):
                Print("[{LogTag}] il boss è tornato: l'informatore torna ad avvisare")
                ShowKeeper()
        else if (HideWhenBossReturns?, KeeperVisible?):
            Print("[{LogTag}] il boss è tornato: l'informatore si nasconde")
            HideKeeper()

    OnTalk(Agent:agent):void =
        if (not KeeperVisible?):
            return
        if (Player := player[Agent]):
            if (IsZoneUnlocked[Progression, Player, Zone]):
                Print("[{LogTag}] {Progression.PlayerTag(Player)}: dialogo per chi ha sbloccato la zona")
                if (UseQuestPanel?):
                    # Nando: il pannello missioni sostituisce il popup (un solo UI per volta).
                    Quests.OpenFor(Player, quest_giver.Nando)
                else:
                    DialogUnlocked.Show(Player)
            else:
                Print("[{LogTag}] {Progression.PlayerTag(Player)}: dialogo per chi non l'ha sbloccata")
                DialogLocked.Show(Player)
