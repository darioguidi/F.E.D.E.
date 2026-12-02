# F.E.D.E. - telaio in 3 pezzi (blocco 1, blocco 2, tettuccio) -> STEP / STL per Fusion 360
# v2: posizionato sui modelli reali in "F.E.D.E Components" + controllo collisioni automatico.
# Coordinate (mm): x = dal fronte (0) al retro, y = larghezza (0 = fianco sinistro), z = altezza da terra.
import math, os, sys
import cadquery as cq
from OCP.IGESControl import IGESControl_Reader
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.GProp import GProp_GProps
from OCP.gp import gp_Trsf
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepGProp import BRepGProp

HERE = os.path.dirname(os.path.abspath(__file__))
HW = os.path.dirname(HERE)                # cartella hardware/
OUT_STEP = os.path.join(HW, "step")
OUT_STL = os.path.join(HW, "stl")
COMP = os.path.join(HW, "components")      # modelli dei componenti (solo in locale, non nella repo)

W, D, T = 135.0, 108.0, 2.5               # +10 mm: radar accanto al display
B1_BOT, B1_TOP, B2_FLOOR = 21.0, 51.0, 54.0
ZF = B1_BOT + 3                           # piano interno blocco 1
PL, ANG = 64.0, 15.0
RF, RB, RT = 10.0, 5.0, 2.5
G = 0.3                                   # gioco incastri tra pezzi stampati
CL = 0.4                                  # gioco attorno ai componenti
a = math.radians(ANG); s, c = math.sin(a), math.cos(a)
ZTOP = B2_FLOOR + PL * c
XTOP = PL * s

# ruote: kit FS90R AliExpress (disegno dell'annuncio): 56 mm con gomma, larga 8 mm
WHEEL_D, WHEEL_W = 56.0, 8.0
AZ = WHEEL_D / 2                          # asse ruote
AX = 36.0
# servo FS90R: sedi per il piu' grande tra modello (22,5 x 12,1) e annuncio (23,2 x 12,5; aletta 32,6)
SV_BODY = (12.5, 23.2)
SV_FL = (12.5, 32.6)
SV_HOLE = (13.5, 13.85)                   # fori asolati: interasse 27 (annuncio) .. 27,7 (datasheet)
SV_OFF = 5.2                              # albero spostato di 5,2 mm dal centro del corpo
PAD = 3.0                                 # rinforzo interno fiancata per le viti del servo
# shield 18650 Type-C di traverso sul retro, ruotato di 180 gradi: Type-C e pulsante verso la parete
SH_RAIL = 2.0
SH_X0 = D - T - 0.6 + 0.7                 # x modello 0,7 (bordo lato Type-C) a 0,6 mm dalla parete
SH_Y0 = 20.0                              # estremo USB-A del PCB (z modello = 0)
SH_Z0 = ZF + SH_RAIL + 3.05               # z del modello = 0 (il fondo del modello e' a -3)
# ruotino CY-15A
CX = 85.0
# radar LD2450 (datasheet Hi-Link: 15 x 44 x 1,3) sul frontale, a sinistra del display, lato lungo lungo il pendio
RD = (15.0, 44.0, 1.3)
RD_N = 1.5                                # faccia antenne del PCB (n dal filo interno del frontale)
RD_U0 = 14.0                              # bordo inferiore (sotto: spina e cavo)
# display ILI9341 2.4" (PCB 77,1 x 42,7)
DSP_U = 32.0                              # centro PCB lungo il frontale (dal piano del fondo blocco 2)
DSP_PCB = (77.1, 42.7, 1.6)
DSP_GLASS = 3.7
# gruppo radar + display centrato sul frontale: guide radar 21, spazio 1, guide display 2,3 + PCB + 2,3
G0 = W / 2 - (21 + 1 + DSP_PCB[0] + 4.6) / 2
RD_V = G0 + 10.5                          # centro del radar
DSP_V = G0 + 21 + 1 + 2.3 + DSP_PCB[0] / 2   # centro del PCB del display
WIN_U = (13.0, 51.0)                      # finestre display e radar alla stessa altezza
U_TOP = 59.0
# ESP32 rovesciato (pin in alto)
# misure dalle foto dell'annuncio Type-C: PCB ~48,5 x 28, file di pin a 22,86
XE, YE = 88.0, W - 78.0
ZE = B2_FLOOR + 6.6                       # faccia lato pin del PCB
ESP_L, ESP_W, ESP_ROW = 49.0, 28.0, 22.86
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


def load_step(name):
    return shape_of(cq.importers.importStep(os.path.join(COMP, name)))


def load_iges(name):
    r = IGESControl_Reader(); r.ReadFile(os.path.join(COMP, name)); r.TransferRoots()
    return cq.Shape.cast(r.OneShape())


# ===================== COMPONENTI (modelli reali) =====================
comp = {}
servo = load_step("Fitec FS90R Micro Servo NoWires.STEP")
# aletta (y modello 5,5..8) incassata a filo della fiancata; albero verso l'esterno
comp["servo_sx"] = place(servo, ((0, 0, 1), (0, -1, 0), (1, 0, 0)), (AX + SV_OFF, 8.0, AZ))
comp["servo_dx"] = place(servo, ((0, 0, -1), (0, 1, 0), (1, 0, 0)), (AX + SV_OFF, W - 8.0, AZ))


def wheel(y_in, sign):
    r = WHEEL_D / 2
    tire = cq.Solid.makeCylinder(r, WHEEL_W, cq.Vector(AX, y_in, AZ), cq.Vector(0, sign, 0))
    hole = cq.Solid.makeCylinder(2.6, 4.5, cq.Vector(AX, y_in - sign, AZ), cq.Vector(0, sign, 0))
    return tire.cut(hole)


# mozzo appoggiato sulla torretta del servo (y modello 15,5 -> 7,5 mm fuori dalla fiancata)
comp["ruota_sx"] = wheel(-7.6, -1)
comp["ruota_dx"] = wheel(W + 7.6, 1)

shield = load_step("Wemos Battery Shield V3.step")
comp["shield_18650"] = place(shield, ((-1, 0, 0), (0, 0, 1), (0, 1, 0)), (SH_X0, SH_Y0, SH_Z0))
# presa Type-C (sotto il PCB, bordo verso la parete, 70,4..80,2 mm dall'estremo USB-A)
comp["shield_typec"] = shape_of(bx(SH_X0 - 0.7 - 7.3, SH_X0 - 0.7 + 0.5, SH_Y0 + 70.9, SH_Y0 + 79.7, SH_Z0 - 3.2, SH_Z0))

caster = load_step("CY-15A.STEP")
comp["ruotino"] = place(caster, ((0, 1, 0), (0, 0, -1), (-1, 0, 0)), (CX, W / 2, 20.0 - 0.05))


def lbox(u0, u1, n0, n1, v0, v1):
    return cq.Workplane("XY").box(u1 - u0, n1 - n0, v1 - v0, centered=False).translate((u0, n0, v0))


def ld2450():
    w, h, t = RD
    u0, n0, v = RD_U0, RD_N, RD_V
    parts = lbox(u0, u0 + h, n0, n0 + t, v - w / 2, v + w / 2)
    parts = parts.union(lbox(u0 + 3, u0 + h - 3, n0 - 1.05, n0, v - 6, v + 6))                  # antenne / chip
    parts = parts.union(lbox(u0 + 11, u0 + 33, n0 + t, n0 + t + 1.25, v - 6, v + 6))            # componenti retro
    parts = parts.union(lbox(u0 + 33, u0 + 43, n0 + t, n0 + t + 8.0, v - 5, v + 5))             # pettine 2x4 (stima)
    parts = parts.union(lbox(u0 + 1.25, u0 + 7.25, n0 + t, n0 + t + 3.7, v - 4.55, v + 4.55))   # presa 1,5 mm
    parts = parts.union(lbox(u0 - 6.0, u0 + 1.25, n0 + t, n0 + t + 3.7, v - 4.5, v + 4.5))      # spina
    parts = parts.union(lbox(u0 - 9.5, u0 - 6.0, n0 + t, n0 + t + 10.0, v - 4.5, v + 4.5))      # cavo verso dietro
    return place(shape_of(parts), SLOPE, SLOPE_O)


comp["radar_LD2450"] = ld2450()

# display: modello IGES (solo superfici) per l'assieme + blocchi solidi per il controllo
disp_cols = ((0, 1, 0), (-c, 0, s), (s, 0, c))
cU = (SLOPE_O[0] + DSP_U * s + 0.2 * c, W / 2, SLOPE_O[2] + DSP_U * c - 0.2 * s)
disp_t = (cU[0] + 5.3 * c, DSP_V, cU[2] - 5.3 * s)
display_vis = place(load_iges("DISPLAY LCD TFT 2_4 240x320 TOUCH SPI.IGS"), disp_cols, disp_t)
dm = (cq.Workplane("XY").box(77.1, 1.6, 42.7, centered=False).translate((-38.55, 0, -21.35))
      .union(cq.Workplane("XY").box(60.3, 3.7, 42.2, centered=False).translate((-31.65, 1.6, -21.1)))
      .union(cq.Workplane("XY").box(2.54, 8.5, 35.6, centered=False).translate((35.78, -8.5, -18.4)))     # pettine 14 pin
      .union(cq.Workplane("XY").box(2.54, 14.0, 35.6, centered=False).translate((35.78, -22.5, -18.4)))   # Dupont F
      .union(cq.Workplane("XY").box(60.0, 2.0, 36.0, centered=False).translate((-32.0, -2.0, -18.0)))     # componenti retro
      .union(cq.Workplane("XY").box(30.0, 3.0, 16.0, centered=False).translate((-25.0, -3.0, -21.35))))   # slot SD (stima)
comp["display"] = place(shape_of(dm), disp_cols, disp_t)

def esp32():
    hl, hw, zb = ESP_L / 2, ESP_W / 2, ZE - 2.0                 # PCB 1,6 appoggiato sui binari
    parts = bx(XE - hw, XE + hw, YE - hl, YE + hl, zb, zb + 1.6)
    parts = parts.union(bx(XE - 9, XE + 9, YE + hl - 25.5, YE + hl, zb - 3.2, zb))         # modulo WROOM (sotto)
    parts = parts.union(bx(XE - 9, XE + 9, YE - hl + 4, YE + hl - 25.5, zb - 2.0, zb))     # altri componenti
    parts = parts.union(bx(XE - 4.5, XE + 4.5, YE - hl - 1.5, YE - hl + 6, zb - 3.2, zb))  # USB-C
    for sg in (-1, 1):
        xr = XE + sg * ESP_ROW / 2
        parts = parts.union(bx(xr - 0.6, xr + 0.6, YE - 24.13, YE + 24.13, zb - 2.0, zb))            # code dei pin
        parts = parts.union(bx(xr - 1.27, xr + 1.27, YE - 24.13, YE + 24.13, zb + 1.6, zb + 4.1))    # pettine
        parts = parts.union(bx(xr - 1.27, xr + 1.27, YE - 24.13, YE + 24.13, zb + 4.1, zb + 18.1))   # Dupont F
    return shape_of(parts)


comp["esp32"] = esp32()
# spina USB-C del cavo piatto (testa ~ 9 x 4 x 10)
comp["spina_usbc"] = shape_of(bx(XE - 4.5, XE + 4.5, YE - ESP_L / 2 - 11.5, YE - ESP_L / 2 - 1.5, ZE - 5.6, ZE - 1.6))
# spina USB-A a gomito sullo shield (testa ~ 6 mm oltre la presa) + cavo piatto che sale
ua_x0, ua_x1 = SH_X0 - 21.9, SH_X0 - 6.7
comp["spina_usba"] = shape_of(bx(ua_x0, ua_x1, SH_Y0 - 11.9, SH_Y0 - 5.9, SH_Z0 + 0.5, SH_Z0 + 9.0)
                              .union(bx(ua_x0 + 1.5, ua_x1 - 1.5, SH_Y0 - 10.4, SH_Y0 - 9.4, SH_Z0 + 9.0, B2_FLOOR)))

bb_model = load_step("Mini-Breadboard YELLOW.STEP")
comp["breadboard"] = place(bb_model, ((0, 1, 0), (0, 0, 1), (1, 0, 0)), (XB, YB, B2_FLOOR + 4.5 + 0.1))
mpu = load_step("MPU6050 Accelerometer.step")
# innestato nella breadboard: PCB sopra il pettine (2,5 mm) sulla meta' anteriore
comp["mpu6050"] = place(mpu, ((0, 1, 0), (-1, 0, 0), (0, 0, 1)), (XB - 12.0, YB, B2_FLOOR + 9.1 + 2.5 + 1.7))

# ===================== BLOCCO 1: base motrice =====================
b1 = rbox(0, D, 0, W, B1_BOT, B1_TOP, RF).faces("<Z").edges().fillet(RB)
b1 = b1.cut(rbox(T, D - T, T, W - T, ZF, B1_TOP + 1, RF - T))
# servo: rinforzo interno, sede dell'aletta a filo esterno, foro del corpo, fori guida M2 (1,6 mm)
sx0, sx1 = AX + SV_OFF - SV_FL[1] / 2, AX + SV_OFF + SV_FL[1] / 2
for side in (0, 1):
    yw0, yw1 = (0, T + PAD) if side == 0 else (W - T - PAD, W)
    yi0, yi1 = (T, T + PAD) if side == 0 else (W - T - PAD, W - T)
    b1 = b1.union(bx(sx0 - 3, sx1 + 3, yi0, yi1, ZF, AZ + SV_FL[0] / 2 + 3))
    yp0, yp1 = (-1, T) if side == 0 else (W - T, W + 1)
    b1 = b1.cut(bx(sx0 - CL / 2, sx1 + CL / 2, yp0, yp1, AZ - SV_FL[0] / 2 - CL / 2, AZ + SV_FL[0] / 2 + CL / 2))
    b1 = b1.cut(bx(AX + SV_OFF - SV_BODY[1] / 2 - CL, AX + SV_OFF + SV_BODY[1] / 2 + CL, yw0 - 1, yw1 + 1,
                   AZ - SV_BODY[0] / 2 - CL, AZ + SV_BODY[0] / 2 + CL))
    for sg in (-1, 1):                       # asola 1,6 mm tra interasse 27 e 27,7
        for hd in SV_HOLE:
            b1 = b1.cut(cyl(0.8, (AX + SV_OFF + sg * hd, yw0 - 1, AZ), (0, 1, 0), T + PAD + 2))
        xa, xb_ = sorted((AX + SV_OFF + sg * SV_HOLE[0], AX + SV_OFF + sg * SV_HOLE[1]))
        b1 = b1.cut(bx(xa, xb_, yw0 - 1, yw1 + 1, AZ - 0.8, AZ + 0.8))
# fondo aperto sotto il corpo dei servo (con ruote da 56 il corpo scende a 0,75 mm dal fondo)
for yy0, yy1 in ((T + PAD, T + 20), (W - T - 20, W - T - PAD)):
    b1 = b1.cut(bx(AX + SV_OFF - SV_BODY[1] / 2 - 1, AX + SV_OFF + SV_BODY[1] / 2 + 1, yy0, yy1, B1_BOT - 1, ZF + 0.01))
# shield: 2 binari, battute avanti e ai lati
for xm in (9.0, 26.0):                    # binario a x modello 9: lascia libera la presa Type-C sotto il PCB
    b1 = b1.union(bx(SH_X0 - xm - 3, SH_X0 - xm, SH_Y0 + 0.5, SH_Y0 + 99.0, ZF, ZF + SH_RAIL))
b1 = b1.union(bx(SH_X0 - 31.6 - CL - 2, SH_X0 - 31.6 - CL, SH_Y0 + 30, SH_Y0 + 60, ZF, ZF + SH_RAIL + 5))   # battuta avanti
for xm0, xm1 in ((1.0, 5.0), (26.0, 29.5)):
    b1 = b1.union(bx(SH_X0 - xm1, SH_X0 - xm0, SH_Y0 + 99.3 + CL, SH_Y0 + 99.3 + CL + 2, ZF, ZF + SH_RAIL + 5))
    b1 = b1.union(bx(SH_X0 - xm1, SH_X0 - xm0, SH_Y0 - CL - 2, SH_Y0 - CL, ZF, ZF + SH_RAIL + 5))
# aperture sul retro: presa Type-C (70,4..80,2 mm dall'estremo USB-A) e pulsante laterale (7..15 mm)
yc = SH_Y0 + 75.3
b1 = b1.cut(bx(D - T - 1, D + 1, yc - 8, yc + 8, SH_Z0 - 3.5, SH_Z0 + 5.5))
b1 = b1.cut(bx(D - T - 1, D + 1, SH_Y0 + 5, SH_Y0 + 17, SH_Z0 - 3.5, SH_Z0 + 5.5))
# ruotino: fori ciechi per viti autofilettanti M3 x 6 (2,5 mm, profondi 4,5) con rialzi interni
for yy in (W / 2 - 20, W / 2 + 20):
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
body = prism(0, B2_FLOOR, ZTOP, RF).cut(prism(T, B2_FLOOR - 0.01, ZTOP + 1, RF - T))
floor = rbox(0, D, 0, W, B1_TOP, B2_FLOOR, RF)
# FIX v3: incastro verso il blocco 1 PIENO (prima era un anello da 1,5 mm che sporgeva sotto il fondo:
# in stampa il pezzo poggiava solo sull'anello e il fondo restava sospeso a 3 mm dal piatto).
# Ora il fondo scende tutto fino a B1_TOP - 3 dentro le pareti del blocco 1: si stampa con il fondo sul piatto.
plug = rbox(T + G, D - T - G, T + G, W - T - G, B1_TOP - 3, B1_TOP + 0.01, RF - T - G)
floor = floor.union(plug)
# tasca sopra la 18650 (la cima della batteria arriva a z 49,3): larga 12 mm, gioco 0,5 mm
floor = floor.cut(bx(84.5, 96.0, 39.9, 106.5, B1_TOP - 4, 49.8))
# passacavi: davanti (servo + radar), dietro a destra (cavo USB piatto)
floor = floor.cut(bx(22, 42, W / 2 - 8, W / 2 + 8, B1_TOP - 4, B2_FLOOR + 1))
floor = floor.cut(rbox(ua_x0 - 2, ua_x1 + 2, T + 2.5, YE - ESP_L / 2 - ESP_ECL - 2.5, B1_TOP - 4, B2_FLOOR + 1, 2))
b2 = body.union(floor)
# finestra laterale (fianco destro, davanti alla breadboard)
b2 = b2.cut(bx(XTOP + RF + 4, D - RF - 4, W - T - 1, W + 1, B2_FLOOR + 5, ZTOP - 6))
# finestra display 50 x 38 centrata sul vetro
b2 = b2.cut(sbox(WIN_U[0], WIN_U[1], -T - 3, 1, DSP_V - 3.25 - 25, DSP_V - 3.25 + 25))   # area attiva ~1,75 verso J4
# radar: finestra 13 mm + guide lungo il pendio, si infila dall'alto come il display
b2 = b2.cut(sbox(WIN_U[0], WIN_U[1], -T - 3, 1, RD_V - 6.5, RD_V + 6.5))
for sgn in (-1, 1):
    ve = RD_V + sgn * RD[0] / 2
    va, vb = sorted((ve - sgn * 1.2, ve + sgn * 3.0))
    b2 = b2.union(sbox(RD_U0 - 3, U_TOP, -0.5, RD_N + RD[2] + 2.0, va, vb)
                  .cut(sbox(RD_U0 - 0.3, U_TOP + 1, RD_N - 0.25, RD_N + RD[2] + 0.25,
                            *sorted((ve - sgn * 1.3, ve + sgn * 0.3)))))
# guide del display: si infila dall'alto lungo il frontale
e = DSP_U - DSP_PCB[1] / 2
vL, vR = DSP_V - DSP_PCB[0] / 2, DSP_V + DSP_PCB[0] / 2
nb = 0.2 + DSP_GLASS + DSP_PCB[2]                     # retro del PCB
b2 = b2.union(sbox(e - 2.3, e - 0.3, -0.5, nb + 1.8, vL + 1, vR - 1))           # appoggio inferiore
for v0_, v1_ in ((vL + 1, DSP_V - 26), (DSP_V + 6, vR - 1)):     # labbro inferiore, libero sullo slot SD
    b2 = b2.union(sbox(e - 0.3, e + 1.5, nb + 0.3, nb + 1.8, v0_, v1_))
b2 = b2.union(sbox(e - 2.3, U_TOP, -0.5, nb + 1.8, vL - 0.3 - 2, vL - 0.3))     # guida sinistra
b2 = b2.union(sbox(e - 0.3, U_TOP, nb + 0.3, nb + 1.8, vL - 0.3, vL + 1.5))     # labbro sinistro
b2 = b2.union(sbox(e - 2.3, U_TOP, -0.5, nb, vR + 0.3, vR + 2.3))               # battuta destra (pettine libero)
# culla ESP32 rovesciato: 2 binari sotto i bordi, sponde laterali, battute di testa
for sg in (-1, 1):
    # binario sul bordo esterno del PCB, oltre le code dei pin (|x - XE| <= 13,12)
    hw, hl = ESP_W / 2 + CL, ESP_L / 2 + ESP_ECL
    r_in = ESP_ROW / 2 + 1.2                   # binario oltre le code dei pin
    b2 = b2.union(bx(XE + r_in if sg > 0 else XE - hw, XE + hw if sg > 0 else XE - r_in,
                     YE - hl + 2, YE + hl - 2, B2_FLOOR, ZE - 2 - 0.05))
    xw0 = XE + hw if sg > 0 else XE - hw - 1.6
    b2 = b2.union(bx(xw0, xw0 + 1.6, YE - hl + 1, YE + hl - 1, B2_FLOOR, ZE + 1))
    xs0, xs1 = sorted((XE + sg * 10, XE + sg * (hw + 1.6)))
    b2 = b2.union(bx(xs0, xs1, YE - hl - 2, YE - hl, B2_FLOOR, ZE + 1))
    b2 = b2.union(bx(xs0, xs1, YE + hl, YE + hl + 2, B2_FLOOR, ZE + 1))
# angolari della breadboard
hx, hy = 24.0 + CL, 17.75 + CL                # sede 48 x 35,5 (SYB-170 fino a 47,5 x 35)
for sx in (-1, 1):
    for sy in (-1, 1):
        cx_, cy_ = XB + sx * hx, YB + sy * hy
        b2 = b2.union(bx(min(cx_, cx_ + sx * 1.5), max(cx_, cx_ + sx * 1.5), min(cy_, cy_ - sy * 7), max(cy_, cy_ - sy * 7), B2_FLOOR, B2_FLOOR + 3))
        b2 = b2.union(bx(min(cx_, cx_ - sx * 7), max(cx_, cx_ - sx * 7), min(cy_, cy_ + sy * 1.5), max(cy_, cy_ + sy * 1.5), B2_FLOOR, B2_FLOOR + 3))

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
    cq.exporters.export(wp, os.path.join(OUT_STL, name + ".stl"), tolerance=0.02, angularTolerance=0.1)
    asm.add(wp, name=name, color=cq.Color(*yellow[name], 1))
    full.add(wp, name=name, color=cq.Color(*yellow[name], 0.6))
asm.save(os.path.join(OUT_STEP, "FEDE_telaio_assemblato.step"))
ccol = {"servo": (0.17, 0.18, 0.23), "ruota": (0.1, 0.1, 0.1), "shield": (0.16, 0.62, 0.56), "ruotino": (0.75, 0.75, 0.75),
        "radar": (0.18, 0.49, 0.2), "display": (0.78, 0.16, 0.16), "esp32": (0.1, 0.1, 0.1), "spina": (0.5, 0.5, 0.5),
        "breadboard": (0.95, 0.95, 0.9), "mpu": (0.08, 0.4, 0.75)}
for cn, cs in comp.items():
    if cn == "display":
        cs = display_vis
    col = next(v for k, v in ccol.items() if cn.startswith(k))
    full.add(cs, name=cn, color=cq.Color(*col, 1))
full.save(os.path.join(OUT_STEP, "FEDE_assieme_componenti.step"))
print("ZTOP", round(ZTOP, 2), "XTOP", round(XTOP, 2), "larghezza con ruote", round(W + 2 * (7.6 + WHEEL_W), 1))
