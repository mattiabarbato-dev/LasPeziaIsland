# Catalogo delle missioni (passo 2, 2026-11-29): dati puri, nessun riferimento a device.
# Ogni missione sblocca un'arma dell'armeria (UnlocksItem = id di armory_item).
# Kind:
#   EliminateGuards = elimina Target guardie nella zona Zone
#   ReachPoint      = raggiungi il punto PointId (beacon)
#   RentVehicle     = noleggia il veicolo PointId (Boat, Surf, Cross)
#   DefeatBoss      = sconfiggi il boss della zona Zone
# RequiresQuest: id della missione precedente dello stesso NPC ("" = nessuna).
# RequiresZone: zona da aver sbloccato per poter accettare la missione.

quest_kind<public> := enum:
    EliminateGuards
    ReachPoint
    RentVehicle
    DefeatBoss

quest_giver<public> := enum:
    NonnaPina
    Gino
    Nando
    BachecaVerdi

quest_def<public> := class<final>:
    Id<public>:string
    Giver<public>:quest_giver
    Title<public>:string
    Line<public>:string
    Kind<public>:quest_kind
    Zone<public>:guard_zone
    PointId<public>:string
    Target<public>:int
    RewardAnchors<public>:int
    RewardReputation<public>:int
    UnlocksItem<public>:string
    RequiresQuest<public>:string
    RequiresZone<public>:?unlock_zone

MakeGuardQuest(Id:string, Giver:quest_giver, Title:string, Line:string, Zone:guard_zone, Target:int, Anchors:int, Rep:int, Unlocks:string, Requires:string, ReqZone:?unlock_zone)<transacts>:quest_def =
    quest_def{Id := Id, Giver := Giver, Title := Title, Line := Line, Kind := quest_kind.EliminateGuards, Zone := Zone, PointId := "",
        Target := Target, RewardAnchors := Anchors, RewardReputation := Rep, UnlocksItem := Unlocks, RequiresQuest := Requires, RequiresZone := ReqZone}

MakePointQuest(Id:string, Giver:quest_giver, Title:string, Line:string, Zone:guard_zone, PointId:string, Anchors:int, Rep:int, Unlocks:string, Requires:string, ReqZone:?unlock_zone)<transacts>:quest_def =
    quest_def{Id := Id, Giver := Giver, Title := Title, Line := Line, Kind := quest_kind.ReachPoint, Zone := Zone, PointId := PointId,
        Target := 1, RewardAnchors := Anchors, RewardReputation := Rep, UnlocksItem := Unlocks, RequiresQuest := Requires, RequiresZone := ReqZone}

MakeRentQuest(Id:string, Giver:quest_giver, Title:string, Line:string, VehicleId:string, Anchors:int, Rep:int, Unlocks:string, Requires:string)<transacts>:quest_def =
    quest_def{Id := Id, Giver := Giver, Title := Title, Line := Line, Kind := quest_kind.RentVehicle, Zone := guard_zone.Passeggiata, PointId := VehicleId,
        Target := 1, RewardAnchors := Anchors, RewardReputation := Rep, UnlocksItem := Unlocks, RequiresQuest := Requires, RequiresZone := false}

MakeBossQuest(Id:string, Giver:quest_giver, Title:string, Line:string, Zone:guard_zone, Anchors:int, Rep:int, Unlocks:string, Requires:string, ReqZone:?unlock_zone)<transacts>:quest_def =
    quest_def{Id := Id, Giver := Giver, Title := Title, Line := Line, Kind := quest_kind.DefeatBoss, Zone := Zone, PointId := "",
        Target := 1, RewardAnchors := Anchors, RewardReputation := Rep, UnlocksItem := Unlocks, RequiresQuest := Requires, RequiresZone := ReqZone}

QuestCatalog<public>()<transacts>:[]quest_def =
    G:?unlock_zone = option{unlock_zone.Garibaldi}
    V:?unlock_zone = option{unlock_zone.Verdi}
    N:?unlock_zone = false
    P := quest_giver.NonnaPina
    I := quest_giver.Gino
    A := quest_giver.Nando
    B := quest_giver.BachecaVerdi
    array{
        MakeGuardQuest("np1", P, "Primi passi", "Elimina 5 Ombre sulla passeggiata", guard_zone.Passeggiata, 5, 30, 50, "Pistol_SemiAuto_Suppressed", "", N),
        MakePointQuest("np2", P, "Il ponte bianco", "Raggiungi il centro del Ponte Thaon di Revel", guard_zone.Passeggiata, "ponte", 30, 50, "Launcher_Snowball", "np1", N),
        MakeGuardQuest("np3", P, "Pulizia a Mirabello", "Elimina 6 Ombre a Porto Mirabello", guard_zone.Mirabello, 6, 50, 80, "Pistol_Auto", "np2", N),
        MakePointQuest("np4", P, "Il gazebo", "Raggiungi il gazebo dei Giardini a Mare", guard_zone.Passeggiata, "gazebo", 30, 50, "Pistol_RapidFireSMG", "np3", N),
        MakeGuardQuest("np5", P, "Ronda serale", "Elimina 15 Ombre sulla passeggiata", guard_zone.Passeggiata, 15, 80, 120, "Sniper_BoltAction_Scope", "np4", N),
        MakeRentQuest("gi1", I, "Primo giro", "Noleggia il motoscafo", "Boat", 40, 60, "Pistol_SixShooter", ""),
        MakeRentQuest("gi2", I, "Onde del golfo", "Noleggia la tavola da surf", "Surf", 40, 60, "Launcher_Egg", "gi1"),
        MakeRentQuest("gi3", I, "Fuori strada", "Noleggia la moto da cross", "Cross", 40, 60, "Pistol_BurstFireSMG", "gi2"),
        MakePointQuest("gi4", I, "Il faro dal mare", "Raggiungi la testata del Molo Italia", guard_zone.Faro, "faro", 60, 90, "Shotgun_Combat", "gi3", N),
        MakeBossQuest("np6", P, "Il Capo delle Ombre", "Sconfiggi il Capo delle Ombre al faro", guard_zone.Faro, 150, 200, "Assault_PistolCaliber_AR", "np5", N),
        MakeGuardQuest("np7", P, "La scorta del faro", "Elimina 8 Ombre al faro", guard_zone.Faro, 8, 100, 150, "Sniper_NoScope", "np6", N),
        MakePointQuest("gi5", I, "I Piccioni", "Raggiungi la terrazza dei Piccioni", guard_zone.Passeggiata, "piccioni", 50, 80, "Pistol_Scavenger", "gi4", N),
        MakePointQuest("na1", A, "Benvenuto a Garibaldi", "Raggiungi la fontana al centro di Piazza Garibaldi", guard_zone.Garibaldi, "garibaldi_fontana", 60, 90, "Assault_Heavy", "", G),
        MakeGuardQuest("na2", A, "Piazza sicura", "Elimina 8 Ombre in Piazza Garibaldi", guard_zone.Garibaldi, 8, 120, 180, "Launcher_Pumpkin", "na1", G),
        MakePointQuest("na3", A, "Il totem della piazza", "Trova il totem informativo all'angolo della piazza", guard_zone.Garibaldi, "garibaldi_totem", 60, 90, "Shotgun_Charge", "na2", G),
        MakeGuardQuest("na4", A, "Ronda in piazza", "Elimina 15 Ombre in Piazza Garibaldi", guard_zone.Garibaldi, 15, 180, 250, "Pistol_AutoHeavyPDW", "na3", G),
        MakeBossQuest("na5", A, "Il Signore delle Ombre", "Sconfiggi il Signore delle Ombre", guard_zone.Garibaldi, 250, 350, "DualPistol_SemiAuto", "na4", G),
        MakePointQuest("na6", A, "Il varco di Verdi", "Raggiungi il varco per Piazza Verdi in fondo alla passeggiata", guard_zone.Passeggiata, "verdi_varco", 60, 90, "Launcher_Grenade", "na5", G),
        MakePointQuest("bv1", B, "Gli archi di Buren", "Raggiungi gli archi di Piazza Verdi", guard_zone.Verdi, "verdi_archi", 80, 120, "Sniper_Crossbow", "", V),
        MakeGuardQuest("bv2", B, "Guardiani degli specchi", "Elimina 10 Ombre in Piazza Verdi", guard_zone.Verdi, 10, 200, 300, "Shotgun_BreakBarrel", "bv1", V),
        MakePointQuest("bv3", B, "La cavea", "Raggiungi la cavea della Regina", guard_zone.Verdi, "verdi_cavea", 80, 120, "Assault_Suppressed", "bv2", V),
        MakeGuardQuest("bv4", B, "Ronda tra gli archi", "Elimina 20 Ombre in Piazza Verdi", guard_zone.Verdi, 20, 300, 400, "Pistol_HandCannon", "bv3", V),
        MakeBossQuest("bv5", B, "La Regina degli Specchi", "Sconfiggi la Regina degli Specchi in squadra", guard_zone.Verdi, 400, 600, "Assault_Surgical", "bv4", V),
        MakeGuardQuest("np8", P, "Veterano della passeggiata", "Elimina 40 Ombre sulla passeggiata", guard_zone.Passeggiata, 40, 250, 350, "Sniper_Suppressed_Scope", "np7", N),
        MakePointQuest("gi6", I, "Giro del golfo", "Raggiungi Porto Mirabello in motoscafo", guard_zone.Mirabello, "mirabello_pontile", 80, 120, "Launcher_Rocket", "gi5", N),
        MakeBossQuest("na7", A, "Il ritorno del Signore", "Sconfiggi di nuovo il Signore delle Ombre", guard_zone.Garibaldi, 300, 400, "Pistol_Scoped", "na6", G),
        MakeBossQuest("np9", P, "Il ritorno del Capo", "Sconfiggi di nuovo il Capo delle Ombre", guard_zone.Faro, 200, 300, "Shotgun_AutoDrum", "np8", N),
        MakeBossQuest("bv6", B, "Specchi in frantumi", "Sconfiggi di nuovo la Regina degli Specchi", guard_zone.Verdi, 500, 700, "Assault_LMG", "bv5", V),
        MakeGuardQuest("bv7", B, "Difensore di Verdi", "Elimina 40 Ombre in Piazza Verdi", guard_zone.Verdi, 40, 400, 500, "Shotgun_HighSemiAuto", "bv6", V),
        MakeGuardQuest("na8", A, "Leggenda di Garibaldi", "Elimina 40 Ombre in Piazza Garibaldi", guard_zone.Garibaldi, 40, 400, 500, "Assault_Surgical_Thermal", "na7", G)}

# Cerca una missione per id.
FindQuest<public>(Id:string)<transacts><decides>:quest_def =
    Matches := for (Quest : QuestCatalog(), Quest.Id = Id):
        Quest
    Matches[0]
