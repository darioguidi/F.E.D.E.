# F.E.D.E. - analisi fisica: masse, baricentro, carichi sugli appoggi, ribaltamento, movimento.
# Stand-alone: legge gli STL di preview/modello/ (sola lettura) e scrive hardware/fisica.md.
# Coordinate (mm): x = dal fronte (0) al retro, y = larghezza (0 = fianco sinistro), z = altezza da terra.
# Il robot va AVANTI verso x decrescenti (muso a x = 0).
import json, math, os, struct, sys
import numpy as np

# ============================================================================
# MASSE (g) - correggerle pesando i pezzi veri.
# Pezzi stampati: massa = volume STL * densita' PLA * riempimento.
PLA_RHO = 1.24          # g/cm3
PLA_FILL = 0.90         # pareti 2,5 mm quasi piene: stima 90% (perimetri + infill)
# Componenti: masse tipiche da datasheet / misure comuni.
MASSE = {
    "servo_sx": 9.0,          # FEETECH FS90R
    "servo_dx": 9.0,          # FEETECH FS90R
    "ruota_sx": 10.0,         # ruota 60 x 7 con gomma
    "ruota_dx": 10.0,
    "shield_18650": 66.0,     # shield ~20 g + cella 18650 ~46 g (la sagoma include la batteria)
    "shield_typec": 0.0,      # presa sullo shield: gia' nella massa dello shield
    "ruotino": 30.0,          # CY-15A (corpo metallo + sfera acciaio)
    "radar_LD2450": 3.0,      # HLK-LD2450
    "display": 35.0,          # ILI9341 2.4" con PCB e lettore SD
    "esp32": 10.0,            # devkit ESP32
    "spina_usba": 5.0,        # testa USB-A a gomito + meta' cavo
    "spina_usbc": 5.0,        # testa USB-C + meta' cavo
    "breadboard": 6.0,        # mini breadboard
    "breadboard_cavi": 15.0,  # cavi Dupont (totale), messi nello spazio cavi
    "mpu6050": 2.0,           # GY-521
}
VITI = 5.0                    # viti/dadi: messe nel baricentro dei pezzi stampati
# ============================================================================

# Geometria appoggi e dati motori
AX, AZ = 36.0, 30.0           # asse ruote (x, z)
R_RUOTA = 0.030               # m
CX = 85.0                     # ruotino (fallback se non si ricava dall'STL)
G = 9.81
RPM_48V = 110.0               # FS90R a 4,8 V senza carico
RPM_5V = RPM_48V * 5.0 / 4.8  # stima lineare a 5 V
STALLO_KGCM = 1.3             # coppia di stallo a 4,8-5 V (1,5 a 6 V)
UTILE = 0.5                   # coppia utilizzabile in marcia ~ 50% dello stallo
CRR = 0.02                    # attrito di rotolamento
MU = 0.7                      # gomma su pavimento

HERE = os.path.dirname(os.path.abspath(__file__))
HW = os.path.dirname(HERE)
ROOT = os.path.dirname(HW)
MOD = os.path.join(ROOT, "preview", "modello")
OUT_MD = os.path.join(HW, "fisica.md")


def leggi_stl(path):
    """Restituisce array (n, 3, 3) dei triangoli. Binario o ASCII."""
    with open(path, "rb") as f:
        data = f.read()
    if len(data) >= 84:
        n = struct.unpack("<I", data[80:84])[0]
        if 84 + 50 * n == len(data):
            dt = np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
            return np.frombuffer(data, dtype=dt, count=n, offset=84)["v"].astype(float)
    vs = [list(map(float, l.split()[1:4])) for l in data.decode("ascii", "ignore").splitlines()
          if l.strip().startswith("vertex")]
    return np.array(vs, float).reshape(-1, 3, 3)


def volume_baricentro(tri):
    """Volume (mm3) e baricentro (mm) di una mesh chiusa (teorema della divergenza)."""
    a, b, c = tri[:, 0], tri[:, 1], tri[:, 2]
    v6 = np.einsum("ij,ij->i", a, np.cross(b, c))           # 6 x volume tetraedri con origine
    vol = v6.sum() / 6.0
    if abs(vol) < 1e-6:                                    # mesh aperta: centro del bounding box
        pts = tri.reshape(-1, 3)
        return 0.0, (pts.min(0) + pts.max(0)) / 2
    cg = (v6[:, None] * (a + b + c)).sum(0) / (24.0 * vol)
    return abs(vol), cg


def dist_punto_retta(p, a, b):
    d = b - a
    return abs(d[0] * (p[1] - a[1]) - d[1] * (p[0] - a[0])) / math.hypot(*d)


def main():
    cfg = json.load(open(os.path.join(MOD, "modello.json")))
    parti = []          # (nome, massa g, cg, volume cm3, nota)
    mesh = {}
    for p in cfg["parti"]:
        nome = p["file"][:-4]
        tri = leggi_stl(os.path.join(MOD, p["file"]))
        mesh[nome] = tri
        vol, cg = volume_baricentro(tri)
        if p["shell"]:
            m = vol / 1000.0 * PLA_RHO * PLA_FILL
            parti.append((nome, m, cg, vol / 1000.0, "PLA"))
        else:
            if nome not in MASSE:
                print("ATTENZIONE: massa mancante per", nome); continue
            parti.append((nome, MASSE[nome], cg, vol / 1000.0, "datasheet"))
    # viti nel baricentro dei pezzi stampati
    st = [q for q in parti if q[4] == "PLA"]
    cg_st = sum(q[1] * q[2] for q in st) / sum(q[1] for q in st)
    parti.append(("viti", VITI, cg_st, 0.0, "stima"))

    M = sum(q[1] for q in parti)                   # g
    CG = sum(q[1] * q[2] for q in parti) / M      # mm
    m_kg, W = M / 1000.0, M / 1000.0 * G

    # punti di appoggio a terra
    def contatto_ruota(nome):
        pts = mesh[nome].reshape(-1, 3)
        return np.array([AX, (pts[:, 1].min() + pts[:, 1].max()) / 2])
    PL, PR = contatto_ruota("ruota_sx"), contatto_ruota("ruota_dx")
    pts = mesh["ruotino"].reshape(-1, 3)
    low = pts[pts[:, 2] < pts[:, 2].min() + 1.0]
    PC = np.array([low[:, 0].mean(), low[:, 1].mean()]) if len(low) else np.array([CX, 67.5])

    # equilibrio statico: somma forze e momenti attorno a x e y
    A = np.array([[1, 1, 1], [PL[0], PR[0], PC[0]], [PL[1], PR[1], PC[1]]], float)
    N = np.linalg.solve(A, np.array([W, W * CG[0], W * CG[1]]))   # N sx, dx, ruotino
    h = CG[2]
    L = PC[0] - AX                                       # passo ruote-ruotino (mm)
    d_av = CG[0] - AX                                    # CoG dietro l'asse (>0 = stabile in avanti)
    d_ind = PC[0] - CG[0]                                # margine verso il ruotino
    d_lat = min(dist_punto_retta(CG[:2], PL, PC), dist_punto_retta(CG[:2], PR, PC))
    ang = lambda d: math.degrees(math.atan2(d, h))
    a_frena = G * d_av / h                               # frenata (o accelerazione in retromarcia) che solleva il ruotino
    a_impenna = G * d_ind / h                            # accelerazione in avanti che solleva le ruote
    # aderenza: carico ruote varia col trasferimento di carico (asse ruote - ruotino)
    a_ader_acc = MU * G * d_ind / (L + MU * h)           # accelerazione in avanti
    a_ader_fre = MU * G * d_ind / (L - MU * h) if L > MU * h else float("inf")

    # motori
    T_st = STALLO_KGCM * 0.0980665                       # N m per servo
    T_ut = T_st * UTILE
    F_st, F_ut = 2 * T_st / R_RUOTA, 2 * T_ut / R_RUOTA  # N, due ruote
    v_max = math.pi * 2 * R_RUOTA * RPM_5V / 60
    v_48 = math.pi * 2 * R_RUOTA * RPM_48V / 60
    a_mot = (F_st - CRR * W) / m_kg

    # pendenze
    pend = []
    for deg in (0, 5, 10, 15, 20):
        t = math.radians(deg)
        F_req = W * (math.sin(t) + CRR * math.cos(t))
        T_req = F_req * R_RUOTA / 2                      # per ruota
        # muso in salita: componente lungo il piano spinge il CoG verso il ruotino (scarica le ruote)
        Nw_su = W * (math.cos(t) * d_ind - math.sin(t) * h) / L
        Nw_giu = W * (math.cos(t) * d_ind + math.sin(t) * h) / L   # ruotino in salita (retromarcia)
        pend.append((deg, F_req, T_req, T_req / T_st * 100, Nw_su, MU * Nw_su >= F_req,
                     Nw_giu, MU * Nw_giu >= F_req))

    # pendenza max per aderenza (muso in salita / in retromarcia)
    def pend_max(segno):
        for d10 in range(0, 900):
            t = math.radians(d10 / 10)
            nw = W * (math.cos(t) * d_ind + segno * math.sin(t) * h) / L
            if MU * nw < W * (math.sin(t) + CRR * math.cos(t)):
                return d10 / 10
        return 90.0
    p_su, p_retro = pend_max(-1), pend_max(+1)

    # --- controlli coerenza
    assert abs(N.sum() - W) < 1e-9
    assert abs((N * A[1]).sum() - W * CG[0]) < 1e-6 and abs((N * A[2]).sum() - W * CG[1]) < 1e-6

    # --- correzione: zavorra posteriore per avere >= 30% del peso sul ruotino
    target = 0.30
    xz = PC[0] + 5.0                                     # zavorra subito dietro il ruotino (sul fondo)
    # (M*d_av + mz*(xz-AX)) / (M+mz) / L = target
    mz = max(0.0, (target * L * M - M * d_av) / ((xz - AX) - target * L))
    # oppure spostare la batteria: dx necessario a parita' di massa
    m_bat = MASSE["shield_18650"]
    dx_bat = max(0.0, (target * L - d_av) * M / m_bat)

    # --- report
    verdetto_ok = N[2] > 0.15 * W and d_lat > 15 and d_av > 0
    righe = []
    w = righe.append
    w("# F.E.D.E. - analisi fisica\n")
    w(f"Generato da `hardware/cad/fisica.py` dagli STL di `preview/modello/`. Masse componenti: valori tipici "
      f"(dizionario `MASSE` in cima allo script, da correggere pesando). PLA {PLA_RHO} g/cm3 al {PLA_FILL*100:.0f}% di riempimento (stima).\n")
    if d_av <= 0:
        w(f"**VERDETTO: PROBLEMA GRAVE** - baricentro {(-d_av):.1f} mm DAVANTI all'asse ruote: il robot cade sul muso.\n")
    elif not verdetto_ok:
        w(f"**VERDETTO: PROBLEMI** - baricentro solo {d_av:.1f} mm dietro l'asse ruote: ruotino con il {N[2]/W*100:.0f}% del peso, "
          f"frenate oltre {a_frena:.2f} m/s2 o discese oltre {ang(d_av):.0f} gradi lo fanno cadere sul muso.\n")
    else:
        w(f"**VERDETTO: OK, con 2 attenzioni** - baricentro {d_av:.1f} mm dietro l'asse ruote, ruotino con il {N[2]/W*100:.0f}% del peso: "
          "da fermo e in marcia normale e' stabile.\n")
        w(f"1. **Frenata brusca**: oltre {a_frena:.2f} m/s2 si impenna in avanti sul muso. Da {v_max:.2f} m/s vuol dire fermarsi in meno di "
          f"{v_max/a_frena*1000:.0f} ms: un FS90R portato di colpo a stop ci riesce. Rampa la velocita' nel firmware (>= {v_max/a_frena*1000*1.5:.0f} ms da max a 0).")
        w(f"2. **Aderenza**: le ruote motrici portano solo il {(N[0]+N[1])/W*100:.0f}% del peso: in salita col muso a monte slittano oltre ~{p_su:.0f} gradi, "
          f"accelerazione max {a_ader_acc:.2f} m/s2. Non serve zavorra; se servisse piu' spinta, spostare peso verso l'asse ruote, non dietro.\n")

    w("## Masse e baricentri\n")
    w("| Pezzo | Fonte | Vol. STL cm3 | Massa g | x | y | z |")
    w("|---|---|---:|---:|---:|---:|---:|")
    for nome, m, cg, vol, nota in sorted(parti, key=lambda q: -q[1]):
        w(f"| {nome} | {nota} | {vol:.1f} | {m:.1f} | {cg[0]:.1f} | {cg[1]:.1f} | {cg[2]:.1f} |")
    w(f"| **Totale** | | | **{M:.0f}** | **{CG[0]:.1f}** | **{CG[1]:.1f}** | **{CG[2]:.1f}** |\n")
    w(f"Pezzi stampati: {sum(q[1] for q in st):.0f} g. Componenti: {M - sum(q[1] for q in st):.0f} g. "
      f"Peso {W:.2f} N. Centro larghezza = {(PL[1]+PR[1])/2:.1f} mm.\n")

    w("## Appoggi e carichi (statica)\n")
    w("| Appoggio | x | y | Carico N | g equiv. | % |")
    w("|---|---:|---:|---:|---:|---:|")
    for nn, P, n in (("ruota sx", PL, N[0]), ("ruota dx", PR, N[1]), ("ruotino", PC, N[2])):
        w(f"| {nn} | {P[0]:.1f} | {P[1]:.1f} | {n:.3f} | {n/G*1000:.0f} | {n/W*100:.0f} |")
    w(f"| somma | | | {N.sum():.3f} | {N.sum()/G*1000:.0f} | 100 |\n")
    w(f"Passo ruote-ruotino L = {L:.1f} mm, carreggiata {PR[1]-PL[1]:.1f} mm. Somma carichi = peso (verificato).\n")

    w("## Ribaltamento\n")
    w("| Direzione | Margine mm | Inclinazione max | Accelerazione limite |")
    w("|---|---:|---:|---:|")
    w(f"| Avanti (sul muso, sopra l'asse ruote) | {d_av:.1f} | {ang(d_av):.1f} gradi | frenata {a_frena:.2f} m/s2 ({a_frena/G:.2f} g) |")
    w(f"| Indietro (sopra il ruotino) | {d_ind:.1f} | {ang(d_ind):.1f} gradi | accelerazione {a_impenna:.2f} m/s2 ({a_impenna/G:.2f} g) |")
    w(f"| Laterale (linea ruota-ruotino) | {d_lat:.1f} | {ang(d_lat):.1f} gradi | curva {G*d_lat/h:.2f} m/s2 |\n")
    w(f"Altezza baricentro h = {h:.1f} mm. Inclinazione max = atan(margine / h). "
      "Avanti = robot rivolto in discesa o frenata in marcia avanti (anche partenza in retromarcia).\n")

    w("## Movimento (FS90R a 5 V)\n")
    w("| Grandezza | Valore |")
    w("|---|---|")
    w(f"| Velocita' max (110 rpm a 4,8 V / ~{RPM_5V:.0f} rpm a 5 V) | {v_48:.2f} / {v_max:.2f} m/s |")
    w(f"| Coppia stallo per servo | {T_st*100:.1f} N cm ({STALLO_KGCM} kg cm) |")
    w(f"| Spinta a terra 2 ruote: stallo / utile ({UTILE*100:.0f}%) | {F_st:.2f} / {F_ut:.2f} N |")
    w(f"| Resistenza rotolamento in piano | {CRR*W:.3f} N |")
    w(f"| Accelerazione max dai motori (stallo) | {a_mot:.1f} m/s2 |")
    w(f"| Accelerazione max per aderenza (mu {MU}) | {a_ader_acc:.2f} m/s2 |")
    w(f"| Accelerazione max prima dell'impennata | {a_impenna:.2f} m/s2 |")
    w(f"| Frenata max prima di cadere sul muso | {a_frena:.2f} m/s2 |")
    w(f"| Frenata max per aderenza | {a_ader_fre:.2f} m/s2 |\n")
    a_lim_acc = min(a_mot, a_ader_acc, a_impenna)
    a_lim_fre = min(a_ader_fre, a_frena)
    w(f"Accelerazione reale limitata a {a_lim_acc:.2f} m/s2, frenata a {a_lim_fre:.2f} m/s2 "
      f"(da 0 a {v_max:.2f} m/s in {v_max/a_lim_acc*1000:.0f} ms; stop in {v_max/a_lim_fre*1000:.0f} ms, "
      f"{v_max**2/(2*a_lim_fre)*1000:.0f} mm). Lo stop brusco del servo e' piu' rapido: rampa la velocita' nel firmware.\n")

    w("## Pendenze (muso in salita)\n")
    w("| Pendenza | Forza richiesta N | Coppia/ruota N cm | % stallo | Carico ruote N | Aderenza ok | Carico ruote in retro N | Aderenza ok |")
    w("|---|---:|---:|---:|---:|---|---:|---|")
    for deg, F, T, pc, n1, ok1, n2, ok2 in pend:
        w(f"| {deg} gradi | {F:.3f} | {T*100:.2f} | {pc:.0f} | {n1:.2f} | {'si' if ok1 else 'NO'} | {n2:.2f} | {'si' if ok2 else 'NO'} |")
    w(f"\nPendenza max per aderenza: {p_su:.1f} gradi col muso a monte, {p_retro:.1f} in retromarcia, ma in retromarcia si ribalta sulle ruote oltre {ang(d_av):.1f}. I motori bastano ovunque (<25% dello stallo).")
    w(f"In discesa col muso in avanti cade oltre {ang(d_av):.0f} gradi (tabella ribaltamento). "
      "'Retro' = salita in retromarcia (ruotino a monte).\n")

    w("## Correzioni\n")
    if d_av <= 0 or N[2] < target * W:
        w(f"Obiettivo: ruotino con il {target*100:.0f}% del peso (CoG ~{target*L:.0f} mm dietro l'asse, oggi {d_av:.1f}).\n")
        w("| Opzione | Quanto |")
        w("|---|---|")
        w(f"| Zavorra dietro il ruotino (x ~ {xz:.0f}, sul fondo) | {mz:.0f} g |")
        w(f"| Spostare lo shield 18650 ({m_bat:.0f} g) verso il retro | +{dx_bat:.0f} mm in x |")
        w(f"| Spostare l'asse ruote in avanti | {target*L - d_av:.0f} mm circa (a parita' di resto) |\n")
    else:
        w("Nessuna zavorra necessaria. Firmware: rampe di accelerazione/frenata (max ~2 m/s2). "
          f"Se il peso reale del PLA e' minore (meno riempimento) il baricentro si sposta verso lo shield: ricontrollare dopo aver pesato.\n")

    open(OUT_MD, "w", encoding="utf-8").write("\n".join(righe))
    # stampa riassunto
    # risultati per preview/fisica.html
    # json importato in testa
    with open(os.path.join(MOD, "fisica.json"), "w", encoding="utf-8") as fh:
        json.dump({"massa_g": round(M, 1), "cog": [round(float(v), 2) for v in CG],
                   "appoggi": {"sx": [float(PL[0]), float(PL[1])], "dx": [float(PR[0]), float(PR[1])], "ruotino": [float(PC[0]), float(PC[1])]},
                   "carichi_g": {"sx": round(N[0] / G * 1000, 1), "dx": round(N[1] / G * 1000, 1), "ruotino": round(N[2] / G * 1000, 1)},
                   "margini_mm": {"avanti": round(d_av, 1), "indietro": round(d_ind, 1), "laterale": round(d_lat, 1)},
                   "angoli_deg": {"avanti": round(ang(d_av), 1), "indietro": round(ang(d_ind), 1), "laterale": round(ang(d_lat), 1)},
                   "v_max": round(v_max, 2), "a_frena": round(a_frena, 2), "a_impenna": round(a_impenna, 2),
                   "t_frenata_ms": round(v_max / a_frena * 1000), "pend_max_su": p_su, "pend_max_retro": p_retro,
                   "coppia_10deg_pct": round(pend[2][3], 1),
                   "parti": [{"nome": q[0], "g": round(q[1], 1), "cg": [round(float(v), 1) for v in q[2]]} for q in parti]},
                  fh, indent=1)
    print(f"Massa {M:.0f} g  CoG ({CG[0]:.1f}, {CG[1]:.1f}, {CG[2]:.1f})")
    print(f"Carichi N: sx {N[0]:.3f} dx {N[1]:.3f} ruotino {N[2]:.3f} somma {N.sum():.3f} peso {W:.3f}")
    print(f"Margini mm: avanti {d_av:.1f} indietro {d_ind:.1f} laterale {d_lat:.1f}  ang {ang(d_av):.1f}/{ang(d_ind):.1f}/{ang(d_lat):.1f}")
    print(f"v {v_max:.2f} m/s  a_frena {a_frena:.2f}  a_impenna {a_impenna:.2f}  zavorra {mz:.0f} g  dx_bat {dx_bat:.0f}")
    for q in parti:
        print(f"  {q[0]:20s} {q[1]:6.1f} g  {q[2].round(1)} vol {q[3]:.1f}")
    print("PC", PC, "PL", PL, "PR", PR)


if __name__ == "__main__":
    main()
