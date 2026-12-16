# F.E.D.E. - telaio in 3 pezzi (blocco 1, blocco 2, tettuccio) -> STEP / STL per Fusion 360
# v2: posizionato sui modelli reali in "F.E.D.E Components" + controllo collisioni automatico.
# v3: niente modelli scaricati: i componenti sono sagome costruite dalle quote di misure.py.
# Coordinate (mm): x = dal fronte (0) al retro, y = larghezza (0 = fianco sinistro), z = altezza da terra.
import math, os, sys
import cadquery as cq
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.GProp import GProp_GProps
from OCP.gp import gp_Trsf
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepGProp import BRepGProp

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from misure import *                      # quote dei componenti reali

HW = os.path.dirname(HERE)                # cartella hardware/
OUT_STEP = os.path.join(HW, "step")
OUT_STL = os.path.join(HW, "stl")

W, D, T = 135.0, 108.0, 2.5               # +10 mm: radar accanto al display
B1_BOT = CS_H                               # fondo del blocco 1 = faccia di appoggio del ruotino
B1_TOP, B2_FLOOR = B1_BOT + 30.0, B1_BOT + 33.0   # altezze relative al fondo: se cambia il ruotino si sposta tutto
ZF = B1_BOT + 3                           # piano interno blocco 1
PL, ANG = 64.0, 15.0
RF, RB, RT = 10.0, 5.0, 2.5
G = 0.3                                   # gioco incastri tra pezzi stampati
CL = 0.4                                  # gioco attorno ai componenti
MARG = 0.6                                # gioco per lato dove le misure sono prese con la squadretta (+-0,5)
a = math.radians(ANG); s, c = math.sin(a), math.cos(a)
ZTOP = B2_FLOOR + PL * c
XTOP = PL * s

# ruote: asse e posizione lungo il robot
AZ = WHEEL_D / 2                          # asse ruote
AX = 36.0
# servo: aletta incassata nella fiancata, appoggiata al rinforzo interno; albero verso l'esterno
PAD = 3.0                                 # rinforzo interno fiancata per le viti del servo
SVX = AX + SV_OFF                         # centro del corpo del servo lungo x
WHEEL_IN = SV_TOP_H - T + 0.1             # faccia interna della ruota: fuori dalla fiancata (mozzo sulla torretta)
# shield 18650 Type-C di traverso sul retro, ruotato di 180 gradi: Type-C e pulsante verso la parete
SH_RAIL = 2.0                             # altezza rialzi interni (oggi usata solo per i rialzi del ruotino)
SH_POST_H = SH_UNDER + 0.5                # colonnine dello shield: PCB 0,5 mm sopra i componenti sotto
SH_POST_D = 6.0                           # colonnine: diametro (6,5 finirebbe a 0,15 mm dalla parete)
SH_X0 = D - T - 0.6                       # bordo lato Type-C (w = 0) a 0,6 mm dalla parete
SH_Y0 = 20.0                              # bordo lato USB-A del PCB (l = 0)
SH_Z0 = ZF + SH_POST_H                    # faccia inferiore del PCB (h = 0), appoggiata sulle colonnine
# ruotino CY-15A
CX = 85.0
# radar LD2450 sul frontale, a sinistra del display, lato lungo lungo il pendio
RD_N = 1.5                                # faccia antenne del PCB (n dal filo interno del frontale)
RD_U0 = 14.0                              # bordo inferiore (sotto: spina e cavo)
# display ILI9341 2.4"
DSP_U = 32.0                              # centro PCB lungo il frontale (dal piano del fondo blocco 2)
# gruppo radar + display centrato sul frontale: guide radar 21, spazio 1, guide display 2,3 + PCB + 2,3
G0 = W / 2 - (21 + 1 + DSP_PCB[0] + 4.6) / 2
RD_V = G0 + 10.5                          # centro del radar
DSP_V = G0 + 21 + 1 + 2.3 + DSP_PCB[0] / 2   # centro del PCB del display
WIN_U = (DSP_U - DSP_ACT[1] / 2, DSP_U + DSP_ACT[1] / 2)   # finestre display e radar alla stessa altezza
U_TOP = 59.0
# ESP32 rovesciato (pin in alto)
XE, YE = 88.0, W - 78.0
ZE = B2_FLOOR + 6.6                       # faccia lato pin del PCB
ESP_ECL = 0.8                             # gioco in lunghezza (misura stimata +-1 mm)
# breadboard
XB, YB = 68.5, W - 25.25


def bx(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def rbox(x0, x1, y0, y1, z0, z1, r):
    return bx(x0, x1, y0, y1, z0, z1).edges("|Z").fillet(r)


def cyl(r, p, d, h):
    return cq.Workplane("XY").add(cq.Solid.makeCylinder(r, h, cq.Vector(*p), cq.Vector(*d)))


def ring(x0, x1, y0, y1, z0, z1, r, w):
    outer = rbox(x0, x1, y0, y1, z0, z1, r)
    inner = rbox(x0 + w, x1 - w, y0 + w, y1 - w, z0 - 1, z1 + 1, max(r - w, 0.5))
    return outer.cut(inner)


def place(shape, cols, t):
    """cols = immagini degli assi x, y, z del modello; t = traslazione."""
    (a1, a2, a3), (b1, b2, b3), (c1, c2, c3) = cols
    tr = gp_Trsf()
    tr.SetValues(a1, b1, c1, t[0], a2, b2, c2, t[1], a3, b3, c3, t[2])
    return cq.Shape.cast(BRepBuilderAPI_Transform(shape.wrapped, tr, True).Shape())


# frontale inclinato: u = lungo il frontale, n = profondita' verso l'interno, v = y
SLOPE = ((s, 0, c), (c, 0, -s), (0, 1, 0))
SLOPE_O = (T * c, 0, B2_FLOOR - T * s)


def sbox(u0, u1, n0, n1, v0, v1):
    b = cq.Workplane("XY").box(u1 - u0, n1 - n0, v1 - v0, centered=False).translate((u0, n0, v0)).val()
    return cq.Workplane("XY").add(place(b, SLOPE, SLOPE_O))


def shape_of(wp):
    v = wp.vals()
    return v[0] if len(v) == 1 else cq.Compound.makeCompound(v)


# ===================== COMPONENTI (sagome dalle quote di misure.py) =====================
comp = {}


def servo(side):
    """Servo sinistro (side 0) o destro (side 1): aletta contro il rinforzo interno, albero verso l'esterno."""
    z0, z1 = AZ - SV_BODY_W / 2, AZ + SV_BODY_W / 2
    parts = bx(SVX - SV_BODY_L / 2, SVX + SV_BODY_L / 2, T, T + SV_BODY_H, z0, z1)                 # corpo
    parts = parts.union(bx(SVX - SV_FL_L / 2, SVX + SV_FL_L / 2, T - SV_FL_T, T, z0, z1))          # alette
    parts = parts.union(cyl(SV_TUR_D / 2, (AX, T - SV_FL_T + 0.01, AZ), (0, -1, 0), SV_TOP_H - SV_FL_T))   # torretta
    parts = parts.union(cyl(SV_SPL_D / 2, (AX, T - SV_TOP_H + 0.01, AZ), (0, -1, 0), SV_TIP - SV_TOP_H))  # albero
    if side == 1:
        parts = parts.mirror("XZ", (0, W / 2, 0))
    return shape_of(parts)


comp["servo_sx"] = servo(0)
comp["servo_dx"] = servo(1)


def wheel(y_in, sign):
    r = WHEEL_D / 2
    tire = cq.Solid.makeCylinder(r, WHEEL_W, cq.Vector(AX, y_in, AZ), cq.Vector(0, sign, 0))
    hole = cq.Solid.makeCylinder(WHEEL_HUB_D / 2, WHEEL_HUB_DEPTH, cq.Vector(AX, y_in, AZ), cq.Vector(0, sign, 0))
    return tire.cut(hole)


# mozzo appoggiato sulla torretta del servo
comp["ruota_sx"] = wheel(-WHEEL_IN, -1)
comp["ruota_dx"] = wheel(W + WHEEL_IN, 1)


def shb(w0, w1, l0, l1, h0, h1):
    """Box nelle coordinate locali dello shield (w, l, h)."""
    return bx(SH_X0 - w1, SH_X0 - w0, SH_Y0 + l0, SH_Y0 + l1, SH_Z0 + h0, SH_Z0 + h1)


def shield():
    bat_h = SH_TOP - BAT_D / 2                                     # asse della batteria
    parts = shb(0, SH_PCB_W, 0, SH_L, 0, SH_PCB_T)                 # PCB
    parts = parts.union(shb(SH_BAT_WC - SH_HOLDER[0] / 2, SH_BAT_WC + SH_HOLDER[0] / 2,
                            SH_BAT_LC - SH_HOLDER[1] / 2, SH_BAT_LC + SH_HOLDER[1] / 2, SH_PCB_T, bat_h))   # portabatteria
    parts = parts.union(cyl(BAT_D / 2, (SH_X0 - SH_BAT_WC, SH_Y0 + SH_BAT_LC - BAT_L / 2, SH_Z0 + bat_h),
                            (0, 1, 0), BAT_L))                                                             # batteria
    parts = parts.union(shb(SH_USBA_WC - SH_USBA_W / 2, SH_USBA_WC + SH_USBA_W / 2,
                            -SH_USBA_OUT, 8.2, SH_PCB_T, SH_PCB_T + SH_USBA_H))                            # presa USB-A
    parts = parts.union(shb(-0.5, 4.0, SH_SW[0], SH_SW[1], SH_PCB_T, SH_PCB_T + SH_SW_H))                 # tasto di accensione (lato Type-C, sopra il PCB)
    return shape_of(parts)


comp["shield_18650"] = shield()
# presa Type-C (sotto il PCB, bordo verso la parete)
comp["shield_typec"] = shape_of(shb(-0.5, SH_TC_DEPTH, SH_TC[0], SH_TC[1], -SH_TC_H, 0))

# ruotino: corpo sotto il fondo del blocco 1 + sfera appoggiata a terra
comp["ruotino"] = shape_of(bx(CX - CS_W / 2, CX + CS_W / 2, W / 2 - CS_L / 2, W / 2 + CS_L / 2,
                              CS_H - 0.05 - CS_BODY_H, CS_H - 0.05)
                           .union(cq.Workplane("XY").sphere(CS_BALL_D / 2).translate((CX, W / 2, CS_BALL_D / 2 - 0.05))))


def lbox(u0, u1, n0, n1, v0, v1):
    return cq.Workplane("XY").box(u1 - u0, n1 - n0, v1 - v0, centered=False).translate((u0, n0, v0))


def ld2450():
    w, h, t = RD
    u0, n0, v = RD_U0, RD_N, RD_V
    parts = lbox(u0, u0 + h, n0, n0 + t, v - w / 2, v + w / 2)
    parts = parts.union(lbox(u0 + 3, u0 + h - 3, n0 - RD_FRONT_H, n0, v - 6, v + 6))               # antenne / chip
    parts = parts.union(lbox(u0 + 11, u0 + 33, n0 + t, n0 + t + RD_BACK_H, v - 6, v + 6))          # componenti retro
    # pin perpendicolari al retro (5 mm, misurati) + Dupont F infilati (14): ingombro generoso in fondo alla scheda
    parts = parts.union(lbox(u0 + 30, u0 + h - 1, n0 + t, n0 + t + RD_PIN + DUPONT_H, v - 6, v + 6))
    return place(shape_of(parts), SLOPE, SLOPE_O)


comp["radar_LD2450"] = ld2450()


def display():
    """Display in coordinate locali: x lungo il lato lungo, y = normale (vetro verso +y), z sul lato corto."""
    L, Wd, t = DSP_PCB
    xp = L / 2 - DSP_PIN_EDGE                                      # pettine
    sd0, sd1, sdw, sdt = DSP_SD

    def b(x0, y0, z0, dx, dy, dz):
        return cq.Workplane("XY").box(dx, dy, dz, centered=False).translate((x0, y0, z0))

    dm = (b(-L / 2, 0, -Wd / 2, L, t, Wd)                                                       # PCB
          .union(b(-L / 2 + DSP_GLASS_OFF, t, -DSP_GLASS_W / 2, DSP_GLASS_L, DSP_GLASS, DSP_GLASS_W))   # vetro
          .union(b(xp, -DSP_PIN_OUT, DSP_PIN_Z0, 2.54, DSP_PIN_OUT, DSP_PIN_LEN))                 # pettine 14 pin
          .union(b(xp, -DSP_PIN_OUT - DUPONT_H, DSP_PIN_Z0, 2.54, DUPONT_H, DSP_PIN_LEN))         # Dupont F
          .union(b(-32.0, -DSP_BACK_H, -18.0, 60.0, DSP_BACK_H, 36.0))                            # componenti retro
          .union(b(sd0, -sdt, -Wd / 2, sd1 - sd0, sdt, sdw)))                                     # slot SD
    return dm


disp_cols = ((0, 1, 0), (-c, 0, s), (s, 0, c))
cU = (SLOPE_O[0] + DSP_U * s + 0.2 * c, W / 2, SLOPE_O[2] + DSP_U * c - 0.2 * s)
nd = DSP_GLASS + DSP_PCB[2]                                        # dal vetro al retro del PCB
disp_t = (cU[0] + nd * c, DSP_V, cU[2] - nd * s)
comp["display"] = place(shape_of(display()), disp_cols, disp_t)


def esp32():
    hl, hw, zb = ESP_L / 2, ESP_W / 2, ZE - 2.0                 # PCB appoggiato sui binari
    mw, ml, mh = ESP_WROOM
    uw, uo, uh, ul = ESP_USB
    hp = ESP_PINS * 2.54 / 2                                    # mezza lunghezza delle file di pin
    parts = bx(XE - hw, XE + hw, YE - hl, YE + hl, zb, zb + ESP_T)
    parts = parts.union(bx(XE - mw / 2, XE + mw / 2, YE + hl - ml, YE + hl, zb - mh, zb))            # modulo WROOM (sotto)
    parts = parts.union(bx(XE - mw / 2, XE + mw / 2, YE - hl + 4, YE + hl - ml, zb - ESP_COMP_H, zb))  # altri componenti
    parts = parts.union(bx(XE - uw / 2, XE + uw / 2, YE - hl - uo, YE - hl - uo + ul, zb - uh, zb))  # USB
    for sg in (-1, 1):
        xr = XE + sg * ESP_ROW / 2
        zt = zb + ESP_T + ESP_HDR_H
        parts = parts.union(bx(xr - 0.6, xr + 0.6, YE - hp, YE + hp, zb - ESP_PIN_TAIL, zb))          # code dei pin
        parts = parts.union(bx(xr - 1.27, xr + 1.27, YE - hp, YE + hp, zb + ESP_T, zt))                # pettine
        parts = parts.union(bx(xr - 1.27, xr + 1.27, YE - hp, YE + hp, zt, zt + DUPONT_H))             # Dupont F
    return shape_of(parts)


comp["esp32"] = esp32()
# spina USB-C del cavo piatto, centrata sulla presa dell'ESP32
_yc = YE - ESP_L / 2 - ESP_USB[1]
_zc = ZE - 2.0 - ESP_USB[2] / 2
comp["spina_usbc"] = shape_of(bx(XE - USBC_HEAD[0] / 2, XE + USBC_HEAD[0] / 2, _yc - USBC_HEAD[1], _yc,
                                 _zc - USBC_HEAD[2] / 2, _zc + USBC_HEAD[2] / 2))
# spina USB-A a gomito sullo shield (0,8 mm oltre la presa) + cavo piatto che sale
ua_x0 = SH_X0 - SH_USBA_WC - USBA_HEAD[0] / 2
ua_x1 = SH_X0 - SH_USBA_WC + USBA_HEAD[0] / 2
ua_y1 = SH_Y0 - SH_USBA_OUT - 0.8
ua_y0 = ua_y1 - USBA_HEAD[1]
ua_z1 = SH_Z0 + 0.5 + USBA_HEAD[2]
comp["spina_usba"] = shape_of(bx(ua_x0, ua_x1, ua_y0, ua_y1, SH_Z0 + 0.5, ua_z1)
                              .union(bx(ua_x0 + 1.5, ua_x1 - 1.5, ua_y0 + 1.5, ua_y0 + 1.5 + CABLE_T, ua_z1, B2_FLOOR)))

# breadboard appoggiata sul fondo del blocco 2
bb_z1 = B2_FLOOR + 0.1 + BB[2]
comp["breadboard"] = shape_of(bx(XB - BB[0] / 2, XB + BB[0] / 2, YB - BB[1] / 2, YB + BB[1] / 2, B2_FLOOR + 0.1, bb_z1))
# cavi Dupont maschi infilati dall'alto nella breadboard: 20 mm liberi sopra (foto 2026-12-10)
comp["breadboard_cavi"] = shape_of(bx(XB - BB[0] / 2 + 2, XB + BB[0] / 2 - 2, YB - BB[1] / 2 + 2, YB + BB[1] / 2 - 2,
                                      bb_z1 + 0.05, bb_z1 + 20))
# MPU NON nella breadboard: appoggiato sul fondo del blocco 2 in una sede, pin dritti verso l'alto con Dupont F
MX, MY = 58.0, 16.0                       # centro: lato lungo lungo y, pettine sul bordo verso il retro (+x)
MPU_POST = 3.0                            # colonnine M3: PCB sopra le code dei pin
mz = B2_FLOOR + MPU_POST
comp["mpu6050"] = shape_of(bx(MX - MPU[1] / 2, MX + MPU[1] / 2, MY - MPU[0] / 2, MY + MPU[0] / 2, mz, mz + MPU[2])
                           .union(bx(MX - 2, MX + 2, MY - 2, MY + 2, mz + MPU[2], mz + MPU[2] + MPU_COMP_H))
                           .union(bx(MX + MPU[1] / 2 - 2.6, MX + MPU[1] / 2 - 0.1, MY - 10.2, MY + 10.2,
                                     mz + MPU[2], mz + MPU[2] + 2.5 + DUPONT_H)))

def rrloft(i0, z0, i1, z1):
    """Tronco tra due rettangoli raccordati (impronta del telaio rientrata di i0 a quota z0 e di i1 a quota z1)."""
    def sk(i, z):
        return cq.Sketch().rect(D - 2 * i, W - 2 * i).vertices().fillet(RF - i).moved(cq.Location(cq.Vector(D / 2, W / 2, z)))
    return cq.Workplane("XY").placeSketch(sk(i0, z0), sk(i1, z1)).loft()


# giunto base / testa (v4): sede a 45 gradi, cosi' il fondo della testa si stampa senza sbalzi
JW = 1.0                                  # piano d'appoggio esterno della parete del blocco 1
JH = T - JW                               # altezza (= larghezza) dello smusso a 45 gradi
CH_B = 1.5                                # smusso 45 gradi sul bordo inferiore del blocco 1 (al posto del raccordo)
# viti M3 tra blocco 1 e blocco 2: dall'interno della testa, nel fondo, fino alle colonne del blocco 1
SCREWS = [(T + 4.5, T + 4.5), (T + 4.5, W - T - 4.5), (D - T - 4.5, W - T - 4.5)]
BOSS_R, PILOT_R, CLEAR_R = 3.5, 1.25, 1.7   # colonna, foro per autofilettante M3, foro passante M3
BOSS_TOP = B1_TOP - 3 - 0.1               # 0,1 mm sotto l'incastro della testa

# ===================== BLOCCO 1: base motrice =====================
# FIX v4: smusso a 45 gradi sul bordo che tocca il piatto (il raccordo R5 partiva in orizzontale)
b1 = rbox(0, D, 0, W, B1_BOT, B1_TOP, RF).faces("<Z").edges().chamfer(CH_B)
b1 = b1.cut(rbox(T, D - T, T, W - T, ZF, B1_TOP + 1, RF - T))
b1 = b1.cut(rrloft(JW, B1_TOP + 0.01, T + 0.01, B1_TOP - JH))   # sede a 45 gradi per la testa
for sx_, sy_ in SCREWS:
    b1 = b1.union(cyl(BOSS_R, (sx_, sy_, ZF - 0.01), (0, 0, 1), BOSS_TOP - ZF + 0.01))
    b1 = b1.cut(cyl(PILOT_R, (sx_, sy_, BOSS_TOP - 10), (0, 0, 1), 10.1))
# servo: rinforzo interno, sede dell'aletta a filo esterno, foro del corpo, fori guida M2 (1,6 mm)
sx0, sx1 = SVX - SV_FL_L / 2, SVX + SV_FL_L / 2
hr = SV_HOLE_D / 2
for side in (0, 1):
    yw0, yw1 = (0, T + PAD) if side == 0 else (W - T - PAD, W)
    yi0, yi1 = (T, T + PAD) if side == 0 else (W - T - PAD, W - T)
    b1 = b1.union(bx(sx0 - 3, sx1 + 3, yi0, yi1, ZF, AZ + SV_BODY_W / 2 + 3))
    yp0, yp1 = (-1, T) if side == 0 else (W - T, W + 1)
    b1 = b1.cut(bx(sx0 - MARG, sx1 + MARG, yp0, yp1, AZ - SV_BODY_W / 2 - MARG, AZ + SV_BODY_W / 2 + MARG))   # sede alette
    b1 = b1.cut(bx(SVX - SV_BODY_L / 2 - MARG, SVX + SV_BODY_L / 2 + MARG, yw0 - 1, yw1 + 1,
                   AZ - SV_BODY_W / 2 - MARG, AZ + SV_BODY_W / 2 + MARG))
    for sg in (-1, 1):                       # asola tra interasse minimo e massimo
        for hd in SV_HOLE:
            b1 = b1.cut(cyl(hr, (SVX + sg * hd / 2, yw0 - 1, AZ), (0, 1, 0), T + PAD + 2))
        xa, xb_ = sorted((SVX + sg * SV_HOLE[0] / 2, SVX + sg * SV_HOLE[1] / 2))
        # FIX v5.1: il foro interno era tangente al foro del corpo (spigolo non-manifold in Bambu Studio):
        # l'asola arriva fino al foro del corpo (in quel punto il materiale era gia' spessore zero)
        xbody = SVX + sg * (SV_BODY_L / 2 + MARG - 0.1)
        xa, xb_ = (xa, max(xb_, xbody)) if sg < 0 else (min(xa, xbody), xb_)
        b1 = b1.cut(bx(xa, xb_, yw0 - 1, yw1 + 1, AZ - hr, AZ + hr))
# fondo aperto sotto il corpo dei servo (con ruote da 56 il corpo scende a 0,75 mm dal fondo)
for yy0, yy1 in ((T + PAD, T + 20), (W - T - 20, W - T - PAD)):
    b1 = b1.cut(bx(SVX - SV_BODY_L / 2 - 1, SVX + SV_BODY_L / 2 + 1, yy0, yy1, B1_BOT - 1, ZF + 0.01))
# shield: 4 colonnine nei fori d'angolo del PCB, foro guida 2,5 mm per viti autofilettanti M3 (profondo 6)
for wh in (SH_HOLE_E, SH_PCB_W - SH_HOLE_E):
    for lh in (SH_HOLE_E, SH_L - SH_HOLE_E):
        b1 = b1.union(cyl(SH_POST_D / 2, (SH_X0 - wh, SH_Y0 + lh, ZF - 0.01), (0, 0, 1), SH_POST_H + 0.01))
        b1 = b1.cut(cyl(1.25, (SH_X0 - wh, SH_Y0 + lh, SH_Z0 - 6), (0, 0, 1), 6.1))
# aperture sul retro, larghe SH_CUT_W: presa Type-C (sotto il PCB) e tasto di accensione (sopra il PCB), stesso lato
yc = SH_Y0 + (SH_TC[0] + SH_TC[1]) / 2
b1 = b1.cut(bx(D - T - 1, D + 1, yc - SH_CUT_W / 2, yc + SH_CUT_W / 2, ZF - 1.5, SH_Z0 + 4.0))   # alta: margine se i fori stampati vengono piu' alti
yc = SH_Y0 + (SH_SW[0] + SH_SW[1]) / 2
b1 = b1.cut(bx(D - T - 1, D + 1, yc - SH_CUT_W / 2, yc + SH_CUT_W / 2,
               SH_Z0 + SH_PCB_T - 2.5, SH_Z0 + SH_PCB_T + SH_SW_H + 6))
# ruotino: fori ciechi per viti autofilettanti M3 x 6 (2,5 mm, profondi 4,5) con rialzi interni
for yy in (W / 2 - CS_HOLE / 2, W / 2 + CS_HOLE / 2):
    b1 = b1.union(cyl(3.5, (CX, yy, ZF - 0.01), (0, 0, 1), SH_RAIL))
    b1 = b1.cut(cyl(1.25, (CX, yy, B1_BOT - 1), (0, 0, 1), 1 + 4.5))


# ===================== BLOCCO 2: cervello + volto =====================
def prism(off, z0, z1, r):
    """Profilo del blocco 2 rientrato di 'off' su fronte, retro e fianchi, spigoli raccordati r."""
    xf0 = off / c + (z0 - B2_FLOOR) * math.tan(a)
    xf1 = off / c + (z1 - B2_FLOOR) * math.tan(a)
    prof = [(xf0, z0), (D - off, z0), (D - off, z1), (xf1, z1)]
    body = cq.Workplane("XZ").polyline(prof).close().extrude(-(W - 2 * off)).translate((0, off, 0))
    bb = body.val().BoundingBox()
    assert abs(bb.ymin - off) < 1e-6 and abs(bb.ymax - (W - off)) < 1e-6, (bb.ymin, bb.ymax)
    sel = []
    for e in body.edges().vals():
        p0, p1 = e.startPoint(), e.endPoint()
        on_side = abs(p0.y - p1.y) < 1e-6 and (abs(p0.y - off) < 1e-6 or abs(p0.y - (W - off)) < 1e-6)
        if on_side and abs(p0.z - p1.z) > 1:          # retro e frontale inclinato
            sel.append(e)
    assert len(sel) == 4, len(sel)
    return body.newObject(sel).fillet(r)


# FIX v1: la cavita' ha gli spigoli raccordati con raggio RF - T (prima erano vivi e
# il raccordo esterno R10 bucava la parete da 2,5 mm lungo i 4 spigoli)
outer = prism(0, B2_FLOOR, ZTOP, RF)
body = outer.cut(prism(T, B2_FLOOR - 0.01, ZTOP + 1, RF - T))
# FIX v5.1: il fondo e' l'estrusione verticale della sezione inferiore della testa. Prima era un rbox R10:
# sugli spigoli frontali inclinati la sezione del raccordo e' un'ellisse (10,35 x 10), non un cerchio,
# e la striscia sottile tra le due curve dava bordi aperti nella mesh (Bambu Studio)
floor = cq.Workplane("XY").add(cq.Solid.extrudeLinear(outer.faces("<Z").val(), cq.Vector(0, 0, B1_TOP - B2_FLOOR)))
# FIX v3: incastro verso il blocco 1 PIENO (prima era un anello da 1,5 mm che sporgeva sotto il fondo:
# in stampa il pezzo poggiava solo sull'anello e il fondo restava sospeso a 3 mm dal piatto).
# Ora il fondo scende tutto fino a B1_TOP - 3 dentro le pareti del blocco 1: si stampa con il fondo sul piatto.
# FIX v4: tra fondo e incastro c'era un bordo sospeso di 2,8 mm su tutto il giro a 3 mm dal piatto.
# Ora il fondo scende con uno smusso a 45 gradi (sbalzo orizzontale residuo 1,3 mm) che entra nella sede del blocco 1.
plug = rbox(T + G, D - T - G, T + G, W - T - G, B1_TOP - 3, B1_TOP - JH + 0.01, RF - T - G)
floor = floor.union(plug).union(rrloft(JW + G, B1_TOP + 0.01, T + G, B1_TOP - JH))
for sx_, sy_ in SCREWS:                   # fori passanti per le viti verso il blocco 1
    floor = floor.cut(cyl(CLEAR_R, (sx_, sy_, B1_TOP - 4), (0, 0, 1), B2_FLOOR - B1_TOP + 5))
# tasca sopra la 18650 (la cima della batteria arriva a z 49,3): larga 12 mm, gioco 0,5 mm
floor = floor.cut(bx(SH_X0 - SH_BAT_WC - 5.75, SH_X0 - SH_BAT_WC + 5.75,
                     SH_Y0 + SH_BAT_LC - BAT_L / 2 - 0.8, SH_Y0 + SH_BAT_LC + BAT_L / 2 + 0.8,
                     B1_TOP - 4, SH_Z0 + SH_TOP + 0.5))
# passacavi: davanti (servo + radar), dietro a destra (cavo USB piatto)
floor = floor.cut(bx(19, 45, W / 2 - 10, W / 2 + 10, B1_TOP - 4, B2_FLOOR + 1))   # 26 x 20: passano i connettori dei servo
floor = floor.cut(rbox(ua_x0 - 2, ua_x1 + 2, T + 2.5, YE - ESP_L / 2 - ESP_ECL - 2.5, B1_TOP - 4, B2_FLOOR + 1, 2))
b2 = body.union(floor)
# finestra laterale (fianco destro, davanti alla breadboard)
b2 = b2.cut(bx(XTOP + RF + 4, D - RF - 4, W - T - 1, W + 1, B2_FLOOR + 5, ZTOP - 6))
# finestra display 50 x 38 centrata sul vetro
b2 = b2.cut(sbox(WIN_U[0], WIN_U[1], -T - 3, 1, DSP_V + DSP_ACT_OFF - DSP_ACT[0] / 2,
                 DSP_V + DSP_ACT_OFF + DSP_ACT[0] / 2))   # area attiva ~1,75 verso J4
# radar: finestra 13 mm + guide lungo il pendio, si infila dall'alto come il display
b2 = b2.cut(sbox(WIN_U[0], WIN_U[1], -T - 3, 1, RD_V - 6.5, RD_V + 6.5))
for sgn in (-1, 1):
    ve = RD_V + sgn * RD[0] / 2
    va, vb = sorted((ve - sgn * 1.2, ve + sgn * (MARG + 2.7)))
    b2 = b2.union(sbox(-1.0, U_TOP, -0.5, RD_N + RD[2] + 2.0, va, vb)      # FIX v4: guide fino al fondo
                  .cut(sbox(RD_U0 - 0.3, U_TOP + 1, RD_N - 0.25, RD_N + RD[2] + 0.4,
                            *sorted((ve - sgn * 1.3, ve + sgn * MARG)))))
# guide del display: si infila dall'alto lungo il frontale
e = DSP_U - DSP_PCB[1] / 2
vL, vR = DSP_V - DSP_PCB[0] / 2, DSP_V + DSP_PCB[0] / 2
nb = 0.2 + DSP_GLASS + DSP_PCB[2]                     # retro del PCB
# FIX v4: appoggio e guide partono dal fondo (prima erano mensole sospese a 5,5 mm dal fondo)
b2 = b2.union(sbox(-1.0, e - 0.3, -0.5, nb + 1.8, vL + 1, vR - 1))              # appoggio inferiore
for v0_, v1_ in ((vL + 1, DSP_V + DSP_SD[0] - 1), (DSP_V + DSP_SD[1] + 1, vR - 1)):     # labbro inferiore, libero sullo slot SD
    b2 = b2.union(sbox(e - 0.3, e + 1.5, nb + 0.3, nb + 1.8, v0_, v1_))
b2 = b2.union(sbox(-1.0, U_TOP, -0.5, nb + 1.8, vL - MARG - 2, vL - MARG))     # guida sinistra
b2 = b2.union(sbox(e - 0.3, U_TOP, nb + 0.3, nb + 1.8, vL - MARG, vL + 1.5))     # labbro sinistro
b2 = b2.union(sbox(-1.0, U_TOP, -0.5, nb, vR + MARG, vR + MARG + 2))           # battuta destra (pettine libero)
# culla ESP32 rovesciato: 2 binari sotto i bordi, sponde laterali, battute di testa
for sg in (-1, 1):
    # binario sul bordo esterno del PCB, oltre le code dei pin (|x - XE| <= 13,12)
    hw, hl = ESP_W / 2 + MARG, ESP_L / 2 + ESP_ECL
    r_in = ESP_ROW / 2 + 1.2                   # binario oltre le code dei pin
    b2 = b2.union(bx(XE + r_in if sg > 0 else XE - hw, XE + hw if sg > 0 else XE - r_in,
                     YE - hl + 2, YE + hl - 2, B2_FLOOR, ZE - 2 - 0.05))
    xw0 = XE + hw if sg > 0 else XE - hw - 1.6
    b2 = b2.union(bx(xw0, xw0 + 1.6, YE - hl + 1, YE + hl - 1, B2_FLOOR, ZE + 1))
    xs0, xs1 = sorted((XE + sg * 10, XE + sg * (hw + 1.6)))
    b2 = b2.union(bx(xs0, xs1, YE - hl - 2, YE - hl, B2_FLOOR, ZE + 1))
    b2 = b2.union(bx(xs0, xs1, YE + hl, YE + hl + 2, B2_FLOOR, ZE + 1))
# angolari della breadboard
hx, hy = BB[0] / 2 + 0.25 + CL, BB[1] / 2 + 0.25 + CL   # sede breadboard + 0,5 mm
for sx in (-1, 1):
    for sy in (-1, 1):
        cx_, cy_ = XB + sx * hx, YB + sy * hy
        # FIX v5.1: il braccio lungo y copre anche il quadratino d'angolo (prima i due bracci si toccavano
        # solo lungo uno spigolo: spigolo non-manifold in Bambu Studio)
        b2 = b2.union(bx(min(cx_, cx_ + sx * 1.5), max(cx_, cx_ + sx * 1.5), min(cy_ + sy * 1.5, cy_ - sy * 7), max(cy_ + sy * 1.5, cy_ - sy * 7), B2_FLOOR, B2_FLOOR + 3))
        b2 = b2.union(bx(min(cx_, cx_ - sx * 7), max(cx_, cx_ - sx * 7), min(cy_, cy_ + sy * 1.5), max(cy_, cy_ + sy * 1.5), B2_FLOOR, B2_FLOOR + 3))

# MPU: 2 colonnine (fori 3 mm a MPU_HOLE di distanza, sul lato lungo opposto al pettine), foro guida 1,6 per M2 autofilettante
for sy in (-1, 1):
    hx_, hy_ = MX - MPU[1] / 2 + MPU_HOLE_E, MY + sy * MPU_HOLE / 2
    b2 = b2.union(cyl(2.75, (hx_, hy_, B2_FLOOR - 0.01), (0, 0, 1), MPU_POST + 0.01))
    b2 = b2.cut(cyl(0.8, (hx_, hy_, B2_FLOOR - 2), (0, 0, 1), MPU_POST + 2.1))   # vite M2 nel foro da 3: 0,5 di gioco

# ===================== TETTUCCIO =====================
roof = rbox(XTOP, D, 0, W, ZTOP, ZTOP + 3, RF).faces(">Z").edges().fillet(RT)
vcx, vcy = (XTOP + D) / 2, W / 2
for i in range(6):
    for j in range(4):
        roof = roof.cut(cyl(1.3, (vcx + (i - 2.5) * 5, vcy + (j - 1.5) * 5, ZTOP - 1), (0, 0, 1), 5))
lx0 = XTOP + T / c + G
roof = roof.union(ring(lx0, D - T - G, T + G, W - T - G, ZTOP - 3, ZTOP, RF - T - G, 1.5))

# ===================== controllo collisioni =====================
parts = {"FEDE_blocco1_base": b1, "FEDE_blocco2_testa": b2, "FEDE_tettuccio": roof}


def vol(sh):
    p = GProp_GProps(); BRepGProp.VolumeProperties_s(sh, p); return p.Mass()


def common_vol(s1, s2):
    op = BRepAlgoAPI_Common(s1.wrapped, s2.wrapped); op.Build()
    return vol(op.Shape()) if op.IsDone() else float("nan")


def dist(s1, s2):
    d = BRepExtrema_DistShapeShape(s1.wrapped, s2.wrapped); d.Perform()
    return d.Value() if d.IsDone() else float("nan")


print("== componenti contro telaio (volume compenetrato mm3 / distanza minima mm)")
bad = 0
for cn, cs in comp.items():
    for pn, pw in parts.items():
        ps = pw.val()
        bb1, bb2 = cs.BoundingBox(), ps.BoundingBox()
        if bb1.xmin > bb2.xmax or bb2.xmin > bb1.xmax or bb1.ymin > bb2.ymax or bb2.ymin > bb1.ymax \
                or bb1.zmin > bb2.zmax or bb2.zmin > bb1.zmax:
            continue
        v = common_vol(cs, ps)
        dmin = dist(cs, ps)
        flag = "  <-- COLLISIONE" if v > 0.01 else ""
        bad += v > 0.01
        print(f"  {cn:15s} / {pn:20s} vol {v:8.3f}  dist {dmin:6.2f}{flag}")
print("== componenti tra loro")
names = list(comp)
for i in range(len(names)):
    for j in range(i + 1, len(names)):
        v = common_vol(comp[names[i]], comp[names[j]])
        if v > 0.01:
            bad += 1
            print(f"  {names[i]} / {names[j]}: {v:.3f} mm3  <-- COLLISIONE")
print("== pezzi stampati tra loro")
pn = list(parts)
for i in range(len(pn)):
    for j in range(i + 1, len(pn)):
        v = common_vol(parts[pn[i]].val(), parts[pn[j]].val())
        bad += v > 0.01
        print(f"  {pn[i]} / {pn[j]}: {v:.3f} mm3{'  <-- COLLISIONE' if v > 0.01 else ''}")
print("COLLISIONI:", bad)

# ===================== export =====================
yellow = {"FEDE_blocco1_base": (0.88, 0.69, 0.0), "FEDE_blocco2_testa": (0.96, 0.77, 0.09), "FEDE_tettuccio": (0.8, 0.6, 0.0)}
asm = cq.Assembly(name="FEDE_telaio")
full = cq.Assembly(name="FEDE_assieme_componenti")
for name, wp in parts.items():
    solid = wp.val()
    assert solid.isValid(), name
    bb = solid.BoundingBox()
    print(f"{name}: valido, volume {solid.Volume() / 1000:.1f} cm3, "
          f"ingombro {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, solidi {len(wp.solids().vals())}")
    cq.exporters.export(wp, os.path.join(OUT_STEP, name + ".step"))
    # STL gia' orientati per la stampa: il tettuccio va capovolto (faccia superiore sul piatto)
    wps = wp.rotate((0, 0, 0), (1, 0, 0), 180) if name == "FEDE_tettuccio" else wp
    cq.exporters.export(wps, os.path.join(OUT_STL, name + ".stl"), tolerance=0.02, angularTolerance=0.1)
    asm.add(wp, name=name, color=cq.Color(*yellow[name], 1))
    full.add(wp, name=name, color=cq.Color(*yellow[name], 0.6))
asm.save(os.path.join(OUT_STEP, "FEDE_telaio_assemblato.step"))
ccol = {"servo": (0.17, 0.18, 0.23), "ruota": (0.1, 0.1, 0.1), "shield": (0.16, 0.62, 0.56), "ruotino": (0.75, 0.75, 0.75),
        "radar": (0.18, 0.49, 0.2), "display": (0.78, 0.16, 0.16), "esp32": (0.1, 0.1, 0.1), "spina": (0.5, 0.5, 0.5),
        "breadboard": (0.95, 0.95, 0.9), "mpu": (0.08, 0.4, 0.75)}
for cn, cs in comp.items():
    col = next(v for k, v in ccol.items() if cn.startswith(k))
    full.add(cs, name=cn, color=cq.Color(*col, 1))
full.save(os.path.join(OUT_STEP, "FEDE_assieme_componenti.step"))

# anteprima 3D (preview/fede_preview.html): pezzi e componenti in posizione di montaggio, STL leggeri + elenco
import json
OUT_PRV = os.path.join(os.path.dirname(HW), "preview", "modello")
os.makedirs(OUT_PRV, exist_ok=True)
prv = []
for name, wp in parts.items():
    cq.exporters.export(wp, os.path.join(OUT_PRV, name + ".stl"), tolerance=0.1, angularTolerance=0.3)
    prv.append({"file": name + ".stl", "group": name, "color": yellow[name], "shell": True})
for cn, cs in comp.items():
    cq.exporters.export(cq.Workplane().add(cs), os.path.join(OUT_PRV, cn + ".stl"), tolerance=0.1, angularTolerance=0.3)
    grp = "FEDE_tettuccio" if cn.startswith("radar") else "FEDE_blocco2_testa" if cn.startswith(
        ("display", "esp32", "spina_usbc", "breadboard", "mpu")) else "FEDE_blocco1_base"
    prv.append({"file": cn + ".stl", "group": grp, "color": next(v for k, v in ccol.items() if cn.startswith(k)), "shell": False})
with open(os.path.join(OUT_PRV, "modello.json"), "w", encoding="utf-8") as fh:
    json.dump({"parti": prv, "ztop": round(ZTOP, 1), "larghezza": W, "profondita": D,
               "larghezza_ruote": round(W + 2 * (WHEEL_IN + WHEEL_W), 1), "altezza": round(ZTOP + 3, 1),
               "ruota": WHEEL_D, "da_terra": B1_BOT}, fh, indent=1)
print("ZTOP", round(ZTOP, 2), "XTOP", round(XTOP, 2), "larghezza con ruote", round(W + 2 * (WHEEL_IN + WHEEL_W), 1))
