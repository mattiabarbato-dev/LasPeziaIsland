# Tappa 5: Baciccia, il guardiano del faro del Molo Italia.
# - All'inizio della partita il personaggio, il suo nome e l'interazione sono nascosti.
# - Quando il Capo delle Ombre viene sconfitto (EliminatedEvent del generatore del boss del faro) Baciccia compare
#   accanto al faro; quando il boss ricompare (SpawnedEvent) si nasconde di nuovo: esce solo quando il molo è sicuro.
# - Parlandogli (Interagisci) mostra un popup diverso a seconda del giocatore: chi ha sbloccato Piazza Garibaldi
#   riceve l'indicazione per il prossimo boss, gli altri l'invito a sconfiggere prima il Capo delle Ombre.
# Non tocca boss_faro.verse: ascolta direttamente il generatore del boss (un evento può avere più ascoltatori).
#
# API verificate nel digest (Fortnite.digest.verse): character_device (InteractedWithEvent, Enable, Disable, Show,
# Hide), popup_dialog_device.Show(Agent), billboard_device (ShowText, HideText), guard_spawner_device
# (SpawnedEvent, EliminatedEvent), map_indicator_device (Enable, Disable).
# 2026-11-28: segnalino sulla mappa (Marker) acceso e spento insieme al personaggio; il cartellone col nome resta nel
# codice ma è spento (ShowNameBoard = false, e il device ha "Abilitato durante la fase" NESSUNA).

using { /Fortnite.com/Devices }
using { /Verse.org/Simulation }
using { /UnrealEngine.com/Temporary/Diagnostics }

faro_keeper_device<public> := class(creative_device):

    @editable
    Progression:progression_manager = progression_manager{}
    # Il generatore del Capo delle Ombre (Boss_Faro_Generatore).
    @editable
    BossSpawner:guard_spawner_device = guard_spawner_device{}

    # Il personaggio (Tipo di interazione: SOLO INVIO EVENTO), il cartellone con il nome e i due popup.
    @editable
    Keeper:character_device = character_device{}
    @editable
    NameBoard:billboard_device = billboard_device{}
    # Per chi ha sbloccato Piazza Garibaldi: indica il prossimo boss.
    @editable
    DialogUnlocked:popup_dialog_device = popup_dialog_device{}
    # Per chi non l'ha ancora sbloccata.
    @editable
    DialogLocked:popup_dialog_device = popup_dialog_device{}
    # Segnalino sulla minimappa e sulla mappa (NPC_Faro_Baciccia_Segnalino, "Abilitato all'avvio" NO). Facoltativo:
    # se non è collegato, Enable/Disable non fanno nulla.
    @editable
    Marker:map_indicator_device = map_indicator_device{}
    # Il cartellone col nome sopra la testa è sostituito dal segnalino: si riaccende solo mettendo true.
    @editable
    ShowNameBoard:logic = false

    var KeeperVisible:logic = false

    OnBegin<override>()<suspends>:void =
        HideKeeper()
        BossSpawner.EliminatedEvent.Subscribe(OnBossEliminated)
        BossSpawner.SpawnedEvent.Subscribe(OnBossSpawned)
        Keeper.InteractedWithEvent.Subscribe(OnTalk)
        Print("[Guardiano] avviato: nascosto finché il Capo delle Ombre non viene sconfitto")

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
        if (not KeeperVisible?):
            Print("[Guardiano] il Capo delle Ombre è stato sconfitto: Baciccia esce accanto al faro")
            ShowKeeper()

    OnBossSpawned(Guard:agent):void =
        if (KeeperVisible?):
            Print("[Guardiano] il Capo delle Ombre è tornato: Baciccia rientra nel faro")
            HideKeeper()

    OnTalk(Agent:agent):void =
        # Cintura e bretelle: se per qualche motivo il personaggio è interagibile mentre il boss c'è, non risponde.
        if (not KeeperVisible?):
            return
        if (Player := player[Agent]):
            if (Progression.IsGaribaldiUnlocked[Player]):
                Print("[Guardiano] {Progression.PlayerTag(Player)}: indicazioni per Piazza Garibaldi")
                DialogUnlocked.Show(Player)
            else:
                Print("[Guardiano] {Progression.PlayerTag(Player)}: piazza non ancora sbloccata")
                DialogLocked.Show(Player)
