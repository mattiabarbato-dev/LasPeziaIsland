"""verdi_dati.py — dati della Piazza Verdi in terna locale (tranche 1, 2026-11-28). Nessuna dipendenza da bpy.

Scheda ref/piazza_verdi.md: origine = centroide d'area della piazza a quota 2,00 m s.l.m. (Z 0), +X az 41,3 (verso Via Vittorio Veneto),
+Y az 311,3 (verso le Poste), metri. Impronte da ref/piazza_verdi/piazza_verdi_osm_locale.geojson (© OpenStreetMap contributors, ODbL),
quote da ref/piazza_verdi/nc5/nc5_altezze_edifici.csv (Regione Liguria, NC5, CC BY 4.0).

Catene di facciata: vertici OSM semplificati dei lati che guardano la piazza e i primi metri delle vie, percorsi in modo che la normale
esterna sia n = (t.y, -t.x) (come garibaldi_facciate.Chain).
"""

# punto T della scheda §15 (posa in UEFN): locale (X; Y; Z) m -> UE = (TX + 100 X, TY - 100 Y, TZ + 100 Z) uu, yaw UE = -yaw locale
T_UE = (-50000.0, 130000.0, 30000.0)


def to_ue(x, y, z=0.0):
    return (T_UE[0] + 100.0 * x, T_UE[1] - 100.0 * y, T_UE[2] + 100.0 * z)


# quote NC5 (m s.l.m.): gronda e piede nello stesso punto [V NC5]
NC5 = {
    "A": (22.48, 1.67), "B": (6.52, 1.67), "C": (22.46, 1.67), "D": (24.12, 2.00), "E": (25.97, 1.83),
    "F": (28.84, 2.23), "G": (32.49, 2.23), "I": (25.44, 2.91), "L": (25.47, 1.84), "M": (29.76, 1.71),
    "N": (28.48, 2.28), "O": (25.76, 1.66),
    "H": (17.32, 2.64), "H_torre": (24.88, 2.64), "H_retro": (9.14, 2.64),
}
Z0_SLM = 2.00


def base_dz(letter):
    """Quota locale del piede della facciata: il suolo della piazza e' piano a Z 0; dove il piede NC5 e' piu' alto (lato NW) la casa
    parte piu' in alto e uno zoccolo copre il dislivello (cosi' la gronda resta alla quota reale)."""
    return max(0.0, NC5[letter][1] - Z0_SLM)


def gronda_z(letter):
    return NC5[letter][0] - Z0_SLM


# catene [V OSM, semplificate]: lati sulla piazza + risvolti nelle vie (lunghezza dei risvolti come il tratto giocabile §13)
CHAINS = {
    # lato SE (fronte a Y ~ -23,2 rivolto a +Y), percorso verso -X
    "A": [(-73.4, -23.2), (-95.6, -23.25), (-95.6, -37.8)],           # + risvolto su Via Tommaseo
    "B": [(-67.85, -23.2), (-73.4, -23.2)],
    "C": [(-45.6, -37.4), (-45.6, -23.1), (-67.85, -23.2)],           # risvolto su Via d'Azeglio
    "D": [(30.3, -38.0), (30.4, -24.2), (-33.3, -23.6), (-33.5, -38.0)],   # risvolti su Via P. Micca e Via d'Azeglio
    "E": [(94.7, -49.3), (94.6, -23.3), (41.7, -23.7), (41.75, -38.0)],    # risvolti su Via XX Settembre e Via P. Micca
    # lato NW (fronte a Y ~ +20 rivolto a -Y), percorso verso +X
    "F": [(-95.6, 42.0), (-95.2, 20.0), (-71.4, 20.0)],                # risvolto su Via Tommaseo
    "G": [(-71.4, 20.0), (-45.8, 20.0), (-45.9, 32.0)],                # risvolto su Via del Torretto
    "I": [(42.05, 35.0), (42.1, 20.6), (94.3, 20.7), (94.3, 40.0)],   # risvolti su Via dei Colli e Via XX Settembre
    # testate SW (oltre Via Tommaseo) e NE (oltre Via XX Settembre)
    "L": [(-135.0, 8.0), (-106.9, 8.1), (-106.9, 33.6)],              # fianco su Via Chiodo + fronte verso la piazza
    "M": [(-108.2, -40.0), (-108.2, -12.2), (-135.0, -12.3)],         # fronte verso la piazza + fianco su Via Chiodo
    "N": [(140.0, -12.0), (113.6, -11.9), (113.5, -40.0)],            # fianco su Via Veneto + fronte del Palazzo del Governo
    "O": [(113.2, 33.4), (113.7, 8.1), (138.0, 8.1)],                 # fronte verso la piazza + fianco su Via Veneto
}

# vicini (per i muri di testata sopra le case piu' basse): (lettera all'inizio della catena, lettera alla fine)
NEIGHBORS = {"A": ("B", None), "B": ("C", "A"), "C": (None, "B"), "F": (None, "G"), "G": ("F", None)}

# sezione trasversale [assi V OSM, larghezze S da C3, C4] (scheda §2)
Y_FACC_SE = -23.4
Y_BUS_SE = (-15.3, -11.8)
Y_BUS_NW = (6.3, 9.8)
Y_FACC_NW = 20.0
Y_POSTE = 27.8
X_SETT = (-40.0, 35.5)          # attraversamenti: cubetti a X -40, lastre a X +35,5 [V OSM]
X_PIAZZA = (-95.6, 94.7)        # facciate di testata dei lati lunghi
X_TOMMASEO = (-106.9, -95.6)    # Via Tommaseo fra le facciate
X_XXSETT = (94.7, 113.5)        # Via XX Settembre fra le facciate
Y_CHIODO = (-12.2, 8.1)         # Via Chiodo fra L e M (luce 20,1 m)
Y_VENETO = (-11.9, 8.1)         # Via Vittorio Veneto fra N e O (luce 20,0 m)

# sbocchi laterali (X0, X1 fra le facciate, lato, profondita' giocabile §13)
SBOCCHI = {
    "Azeglio": (-45.6, -33.5, "SE", 15.0),
    "Micca": (30.4, 41.7, "SE", 15.0),
    "Torretto": (-45.8, -30.0, "NW", 15.0),
    "Colli": (29.9, 42.05, "NW", 15.0),
}

# cavea [S, scheda §7: profondita' ~0,9 m, gradoni 0,45 m in travertino; estensione e rampe di testa stimate da C1, C10]
CAVEA = dict(x0=-32.0, x1=28.0, y0=-10.2, y1=4.7, z=-0.90, ramp=7.0, step_h=0.45, step_d=0.80)

# ---------------------------------------------------------------------------------------------------------------
# tranche 2: Daniel Buren e verde dei filari (scheda §5.3-5.6, §7, §9) [F ±10 %, posizioni S ±2 m]
# ---------------------------------------------------------------------------------------------------------------
Y_ASSE = -3.0                                              # asse dei filari [V OSM footway, nodo dell'opera (-65,1; -3,4)]
PASSO = 5.8
BUREN_E_X = [41.0 + PASSO * k for k in range(10)]          # filare E, k = 1..10 dalla cavea (+41,0 ... +93,2)
BUREN_O_X = [-44.0 - PASSO * k for k in range(10)]         # filare O (-44,0 ... -96,2)
BUREN_NERI = [(35.5, -10.5), (35.5, 5.0), (-40.0, -10.5), (-40.0, 5.0)]   # portali neri a righe agli attraversamenti, ruotati di 90°
COLONNE_TESTA = [(37.0, Y_ASSE), (-40.0, Y_ASSE)]          # colonne bianche microforate in testa ai filari
# sequenze (scheda §5.3): (faccia interna, faccia esterna) per k = 1..10; S specchio, A arancio, V verde, G giallo, B blu
SEQ_E = [("S", "S")] * 4 + [("A", "V"), ("V", "A"), ("A", "V"), ("V", "A"), ("S", "V"), ("S", "A")]
SEQ_O = [("S", "S")] * 4 + [("G", "B"), ("B", "G"), ("G", "B"), ("B", "G"), ("S", "B"), ("S", "G")]

# vasca centrale nella cavea [F U6, U13, U16: ~16-18 x 2,6-3 m; S ±20 %]: centro, lunghezza, larghezza esterna (bordo compreso)
VASCA_C = dict(xc=-2.0, yc=Y_ASSE, L=17.0, W=2.8, rim=0.25, z_rim=0.12, z_acqua=0.06)
COLONNE_VASCA = [(-2.0 - 17.0 / 2 + 1.0, Y_ASSE), (-2.0 + 17.0 / 2 - 1.0, Y_ASSE)]  # una per estremita', nell'acqua [F U6, U13]

# settore E: prati con fasce pavimentate trasversali (fra i portali 1-2, 3-4, 5-6, 7-8, 9-10) [F U10, U16]
BANDE_E = [BUREN_E_X[2 * j] + PASSO / 2 for j in range(5)]
BANDA_W = 2.4
# settore O: vasche ai lati del corridoio con piattaforme trasversali [F U2, U3, U4, U9]
PIATT_O = [BUREN_O_X[1] - PASSO / 2, BUREN_O_X[4] - PASSO / 2, BUREN_O_X[7] - PASSO / 2]
PIATT_W = 3.0
# fasce trasversali (Y) dei settori O/E: corridoio, bordi, griglie, vasche/prati, muri/cordoli
Y_CORR = (-5.4, -0.6)
XE = (37.5, 98.0)      # settore E dopo l'attraversamento in lastre
XO = (-98.0, -42.0)    # settore O prima dell'attraversamento in cubetti
