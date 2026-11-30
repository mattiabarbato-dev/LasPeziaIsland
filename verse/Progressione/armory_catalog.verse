# Catalogo dell'armeria (passo 2, 2026-11-29): dati puri, nessun riferimento a device.
# Ogni articolo ha: id corto (<= MaxQuestIdLength), categoria (indice in ArmoryCategoryNames), nome mostrato,
# rarita (indice in RarityNames), prezzo in PILA, missione che lo sblocca e percorso completo dell'item di Fortnite
# (usato dal negozio per configurare i concessori di oggetti).
# UnlockQuest: "" = sbloccata dall'inizio; altrimenti id della missione (o "boss_faro"/"boss_garibaldi"/"boss_verdi").
# "notte" e un segnaposto: nessuna missione lo completa ancora (capitolo notturno, passo 4).

ArmoryCategoryNames<public>:[]string = array{"PISTOLE", "MITRAGLIETTE", "A POMPA", "D'ASSALTO", "PRECISIONE", "ESPLOSIVI", "MUNIZIONI"}
RarityNames<public>:[]string = array{"Comune", "Non comune", "Raro", "Epico", "Leggendario", "Mitico"}

armory_item<public> := class<final>:
    Id<public>:string
    Category<public>:int
    Name<public>:string
    # Nome corto per i pulsanti del popup (max 18 caratteri; vuoto = si usa Name).
    ShortName<public>:string = ""
    Rarity<public>:int
    Price<public>:int
    UnlockQuest<public>:string
    ItemPath<public>:string

# Codice di rarita nel nome del WID (C, UC, R, VR, SR) dall'indice di RarityNames.
RarityCode(Rarity:int)<transacts>:string =
    Codes:[]string = array{"C", "UC", "R", "VR", "SR"}
    if (Code := Codes[Rarity]):
        Code
    else:
        "C"

# Percorso completo del WID: /Game/Athena/Items/Weapons/WID_<Id>_Athena_<rarita>_Ore_T03.WID_<Id>_Athena_<rarita>_Ore_T03
WidPath(WidName:string, Rarity:int)<transacts>:string =
    Full := "WID_{WidName}_Athena_{RarityCode(Rarity)}_Ore_T03"
    "/Game/Athena/Items/Weapons/{Full}.{Full}"

# Arma normale: l'id e il nome del WID senza prefisso e suffisso.
MakeWeapon(Category:int, WidName:string, Name:string, ShortName:string, Rarity:int, Price:int, UnlockQuest:string)<transacts>:armory_item =
    armory_item{Id := WidName, Category := Category, Name := Name, ShortName := ShortName, Rarity := Rarity, Price := Price,
        UnlockQuest := UnlockQuest, ItemPath := WidPath(WidName, Rarity)}

# Arma stagionale: il WID sta in /Weapons/Seasonal/.
MakeSeasonalWeapon(Category:int, WidName:string, Name:string, ShortName:string, Rarity:int, Price:int, UnlockQuest:string)<transacts>:armory_item =
    Full := "WID_{WidName}_Athena_{RarityCode(Rarity)}_Ore_T03"
    armory_item{Id := WidName, Category := Category, Name := Name, ShortName := ShortName, Rarity := Rarity, Price := Price,
        UnlockQuest := UnlockQuest, ItemPath := "/Game/Athena/Items/Weapons/Seasonal/{Full}.{Full}"}

# Arma di un boss: id proprio (stesso WID di un'arma normale ma rarita diversa).
MakeBossWeapon(Id:string, WidName:string, Name:string, ShortName:string, Rarity:int, Price:int, UnlockQuest:string)<transacts>:armory_item =
    armory_item{Id := Id, Category := 3, Name := Name, ShortName := ShortName, Rarity := Rarity, Price := Price,
        UnlockQuest := UnlockQuest, ItemPath := WidPath(WidName, Rarity)}

MakeAmmo(Id:string, Name:string, ShortName:string, Price:int, AssetName:string)<transacts>:armory_item =
    armory_item{Id := Id, Category := 6, Name := Name, ShortName := ShortName, Rarity := 0, Price := Price,
        UnlockQuest := "", ItemPath := "/Game/Athena/Items/Ammo/{AssetName}.{AssetName}"}

# Rarita: 1 = UC, 2 = R, 3 = VR, 4 = SR. Categorie: 0 pistole, 1 mitragliette, 2 a pompa, 3 d'assalto, 4 precisione, 5 esplosivi, 6 munizioni.
ArmoryCatalog<public>()<transacts>:[]armory_item =
    array{
        # PISTOLE
        MakeWeapon(0, "Pistol_SemiAuto", "Pistola", "Pistola", 1, 50, ""),
        MakeWeapon(0, "Pistol_SemiAuto_Suppressed", "Pistola silenziata", "Pist. silenziata", 1, 60, "np1"),
        MakeWeapon(0, "Pistol_SixShooter", "Revolver", "Revolver", 2, 90, "gi1"),
        MakeWeapon(0, "DualPistol_SemiAuto", "Pistole doppie", "Pistole doppie", 3, 140, "na5"),
        MakeWeapon(0, "Pistol_HandCannon", "Cannone a mano", "Cannone a mano", 3, 160, "bv4"),
        MakeWeapon(0, "Pistol_Scoped", "Pistola con mirino", "Pistola con mirino", 4, 220, "na7"),
        # MITRAGLIETTE
        # Pistol_Auto: il WID esiste senza il suffisso _Ore_T03 (WID_Pistol_Auto_Athena_UC), quindi percorso esplicito.
        armory_item{Id := "Pistol_Auto", Category := 1, Name := "Mitraglietta d'ordinanza", ShortName := "Mitr. d'ordinanza", Rarity := 1, Price := 80, UnlockQuest := "np3", ItemPath := "/Game/Athena/Items/Weapons/WID_Pistol_Auto_Athena_UC.WID_Pistol_Auto_Athena_UC"},
        MakeWeapon(1, "Pistol_RapidFireSMG", "Mitraglietta rapida", "Mitr. rapida", 1, 90, "np4"),
        MakeWeapon(1, "Pistol_BurstFireSMG", "Mitraglietta a raffica", "Mitr. a raffica", 2, 120, "gi3"),
        MakeWeapon(1, "Pistol_Scavenger", "Mitraglietta del recupero", "Mitr. recupero", 2, 130, "gi5"),
        MakeWeapon(1, "Pistol_AutoHeavyPDW", "Mitraglietta PDW", "Mitr. PDW", 3, 180, "na4"),
        MakeWeapon(1, "Pistol_AutoHeavySuppressed", "Mitraglietta silenziata", "Mitr. silenziata", 4, 260, "notte"),
        # A POMPA
        MakeWeapon(2, "Shotgun_Standard", "Fucile a pompa", "Pompa", 1, 100, ""),
        MakeWeapon(2, "Shotgun_Combat", "Pompa da combattimento", "Pompa da combatt.", 2, 150, "gi4"),
        MakeWeapon(2, "Shotgun_Charge", "Pompa a carica", "Pompa a carica", 3, 200, "na3"),
        MakeWeapon(2, "Shotgun_BreakBarrel", "Doppietta", "Doppietta", 3, 210, "bv2"),
        MakeWeapon(2, "Shotgun_AutoDrum", "Pompa a tamburo", "Pompa a tamburo", 4, 300, "np9"),
        MakeWeapon(2, "Shotgun_HighSemiAuto", "Pompa semiautomatico", "Pompa semiauto", 4, 320, "bv7"),
        # D'ASSALTO
        MakeWeapon(3, "Assault_Auto", "Fucile d'assalto", "Fucile d'assalto", 1, 150, ""),
        MakeWeapon(3, "Assault_PistolCaliber_AR", "Fucile a calibro pistola", "Fucile cal. pist.", 2, 190, "np6"),
        MakeWeapon(3, "Assault_Heavy", "Fucile pesante", "Fucile pesante", 2, 200, "na1"),
        MakeWeapon(3, "Assault_Suppressed", "Fucile silenziato", "Fucile silenziato", 3, 260, "bv3"),
        MakeWeapon(3, "Assault_Surgical", "Fucile chirurgico", "Fucile chirurgico", 3, 270, "bv5"),
        MakeWeapon(3, "Assault_LMG", "Mitragliatrice leggera", "Mitragl. leggera", 4, 380, "bv6"),
        # PRECISIONE
        MakeWeapon(4, "Sniper_BoltAction_Scope", "Cecchino a otturatore", "Cecch. otturatore", 1, 160, "np5"),
        MakeWeapon(4, "Sniper_NoScope", "Cecchino senza mirino", "Cecch. no mirino", 2, 200, "np7"),
        MakeWeapon(4, "Sniper_Crossbow", "Balestra", "Balestra", 3, 250, "bv1"),
        MakeWeapon(4, "Sniper_Suppressed_Scope", "Cecchino silenziato", "Cecch. silenziato", 3, 280, "np8"),
        MakeWeapon(4, "Assault_Surgical_Thermal", "Fucile termico", "Fucile termico", 4, 360, "na8"),
        MakeWeapon(4, "Sniper_Heavy", "Cecchino pesante", "Cecch. pesante", 4, 420, "notte"),
        # ESPLOSIVI
        MakeSeasonalWeapon(5, "Launcher_Snowball", "Lancia palle di neve", "Lancia palle neve", 1, 120, "np2"),
        MakeSeasonalWeapon(5, "Launcher_Egg", "Lancia uova", "Lancia uova", 2, 160, "gi2"),
        MakeSeasonalWeapon(5, "Launcher_Pumpkin", "Lancia zucche", "Lancia zucche", 2, 200, "na2"),
        MakeWeapon(5, "Launcher_Grenade", "Lanciagranate", "Lanciagranate", 2, 260, "na6"),
        MakeWeapon(5, "Launcher_Rocket", "Lanciarazzi", "Lanciarazzi", 3, 350, "gi6"),
        MakeWeapon(5, "Launcher_Military", "Lanciarazzi militare", "Lanciarazzi milit.", 4, 480, "notte"),
        # ARMI DEI BOSS (si sbloccano anche nel negozio)
        MakeBossWeapon("Assault_Auto_VR", "Assault_Auto", "Fucile del Capo delle Ombre", "Fucile Capo Ombre", 3, 300, "boss_faro"),
        MakeBossWeapon("Assault_Auto_SR", "Assault_Auto", "Fucile di Garibaldi", "Fucile Garibaldi", 4, 450, "boss_garibaldi"),
        MakeBossWeapon("Assault_Heavy_SR", "Assault_Heavy", "Fucile della Regina", "Fucile Regina", 4, 450, "boss_verdi"),
        # MUNIZIONI (iniziali)
        MakeAmmo("ammo_leggere", "Munizioni leggere", "Munizioni leggere", 15, "AthenaAmmoDataBulletsLight"),
        MakeAmmo("ammo_medie", "Munizioni medie", "Munizioni medie", 20, "AthenaAmmoDataBulletsMedium"),
        MakeAmmo("ammo_cartucce", "Cartucce", "Cartucce", 15, "AthenaAmmoDataShells"),
        MakeAmmo("ammo_pesanti", "Munizioni pesanti", "Munizioni pesanti", 25, "AthenaAmmoDataBulletsHeavy"),
        MakeAmmo("ammo_razzi", "Razzi", "Razzi", 40, "AmmoDataRockets")}

# Nome per i pulsanti: ShortName se c'e, altrimenti Name.
ArmoryShortName<public>(Item:armory_item)<transacts>:string =
    if (Item.ShortName.Length > 0) then Item.ShortName else Item.Name
