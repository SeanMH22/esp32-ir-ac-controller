import pcbnew, sys
from pcbnew import VECTOR2I, FromMM as MM
OX, OY = 100.0, 100.0
W, H = 44.0, 30.0
def P(x, y): return VECTOR2I(MM(OX+x), MM(OY+y))

b = pcbnew.BOARD()
ds = b.GetDesignSettings()
ds.SetCopperLayerCount(2)
nets = {}
def net(n):
    if n not in nets:
        ni = pcbnew.NETINFO_ITEM(b, n); b.Add(ni); nets[n] = ni
    return nets[n]

def silk_text(txt, x, y, size=0.8, layer=pcbnew.F_SilkS, parent=None, angle=0):
    t = pcbnew.PCB_TEXT(b); t.SetText(txt); t.SetPosition(P(x, y))
    t.SetTextSize(VECTOR2I(MM(size), MM(size))); t.SetTextThickness(MM(size*0.15))
    t.SetLayer(layer)
    if angle: t.SetTextAngleDegrees(angle)
    b.Add(t); return t

def seg(x1,y1,x2,y2,layer=pcbnew.F_SilkS,w=0.15):
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(P(x1,y1)); s.SetEnd(P(x2,y2)); s.SetLayer(layer); s.SetWidth(MM(w)); b.Add(s)
def rect(x1,y1,x2,y2,layer=pcbnew.F_SilkS,w=0.15):
    for a in [(x1,y1,x2,y1),(x2,y1,x2,y2),(x2,y2,x1,y2),(x1,y2,x1,y1)]: seg(*a,layer=layer,w=w)
def circle(x,y,r,layer=pcbnew.F_SilkS,w=0.15):
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_CIRCLE)
    s.SetCenter(P(x,y)); s.SetEnd(P(x+r,y)); s.SetLayer(layer); s.SetWidth(MM(w)); b.Add(s)

def footprint(ref, value, pads, refpos=None, hidevalue=True):
    """pads: list of (name, x, y, netname, shape, size, drill)"""
    fp = pcbnew.FOOTPRINT(b); fp.SetReference(ref); fp.SetValue(value)
    fp.SetFPID(pcbnew.LIB_ID('irac', ref))
    fp.SetPosition(P(pads[0][1], pads[0][2]))
    b.Add(fp)
    for (name, x, y, nn, shape, size, drill) in pads:
        pd = pcbnew.PAD(fp); pd.SetNumber(name)
        pd.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
        pd.SetShape({'rect': pcbnew.PAD_SHAPE_RECT, 'circle': pcbnew.PAD_SHAPE_CIRCLE, 'oval': pcbnew.PAD_SHAPE_OVAL}[shape])
        pd.SetSize(VECTOR2I(MM(size), MM(size))); pd.SetDrillSize(VECTOR2I(MM(drill), MM(drill)))
        pd.SetLayerSet(pcbnew.PAD.PTHMask())
        pd.SetPosition(P(x, y))
        pd.SetPos0(VECTOR2I(MM(x-pads[0][1]), MM(y-pads[0][2])))
        if nn: pd.SetNet(net(nn))
        fp.Add(pd)
    fp.Reference().SetTextSize(VECTOR2I(MM(0.8), MM(0.8))); fp.Reference().SetTextThickness(MM(0.12))
    if refpos: fp.Reference().SetPosition(P(*refpos))
    fp.Value().SetVisible(False)
    return fp

# ---------- U1: ESP32-C3 Super Mini, face up, USB at bottom edge ----------
LX, RX, Y0 = 2.38, 17.62, 28.6
left  = ['5V','GND','3V3','IO4','IO3','IO2','IO1','IO0']
right = ['IO5','IO6','IO7','IO8','IO9','IO10','IO20','IO21']
netmap = {'5V':'+5V','GND':'GND','3V3':'+3V3','IO4':'IR_TX','IO3':'IR_RX','IO5':'SDA','IO6':'SCL'}
pads = []
for i,n in enumerate(left):
    pads.append((n, LX, Y0-2.54*i, netmap.get(n), 'rect' if n=='5V' else 'circle', 1.55, 1.0))
for i,n in enumerate(right):
    pads.append((n, RX, Y0-2.54*i, netmap.get(n), 'circle', 1.55, 1.0))
footprint('U1','ESP32-C3 Super Mini', pads, refpos=(10, 18.5))
for i,n in enumerate(left):  silk_text(n, LX+2.6, Y0-2.54*i, 0.8)
for i,n in enumerate(right): silk_text(n, RX-2.9, Y0-2.54*i, 0.8)
rect(1.1, 7.45, 18.9, 29.73)
silk_text('USB-C', 10, 28.6, 0.8)
silk_text('FACE UP', 10, 15.9, 0.8)
silk_text('ANTENNA', 10, 9.0, 0.7)
silk_text('no copper', 10, 4.0, 0.7)

# ---------- IR receiver U2 (TSOP38238: OUT GND VS) ----------
footprint('U2','TSOP38238', [('1',23.5,3.5,'IR_RX','rect',1.6,0.8),('2',26.04,3.5,'GND','circle',1.6,0.8),('3',28.58,3.5,'+3V3','circle',1.6,0.8)], refpos=(21.4,3.5))
silk_text('OUT GND VS', 26.04, 1.3, 0.7)
rect(22.4, 2.4, 29.7, 4.6)
silk_text('lens', 26.04, 5.6, 0.7)

# ---------- IR LEDs D1, D2 in series (pad1 = cathode, square) ----------
for ref,y,a,k in [('D1',5.0,'LED_A1','LED_K1'),('D2',13.5,'LED_K1','LED_K2')]:
    footprint(ref,'IR LED 940nm', [('1',34.73,y,k,'rect',1.8,0.9),('2',37.27,y,a,'circle',1.8,0.9)], refpos=(36, y-3.6))
    circle(36, y, 2.9)
    seg(33.4, y-1.6, 33.4, y+1.6)  # flat = cathode side
    silk_text('K', 32.4, y, 0.7); silk_text('A', 39.9, y, 0.7)

# ---------- Q1 S8050 (E B C) ----------
footprint('Q1','S8050', [('1',23.5,10.0,'GND','rect',1.5,0.8),('2',26.04,10.0,'BASE','circle',1.5,0.8),('3',28.58,10.0,'LED_K2','circle',1.5,0.8)], refpos=(31.0,10.0))
seg(22.4, 11.4, 29.7, 11.4)   # flat face toward bottom (E B C left to right)
silk_text('E  B  C', 26.04, 8.4, 0.7)
silk_text('flat', 26.04, 12.4, 0.7)

# ---------- Resistors ----------
for ref,val,y,n1,n2 in [('R1','1k',16.5,'IR_TX','BASE'),('R2','10k',20.0,'BASE','GND'),('R3','22R',23.5,'+5V','LED_A1')]:
    rf=footprint(ref,val, [('1',21.0,y,n1,'circle',1.6,0.8),('2',31.16,y,n2,'circle',1.6,0.8)], refpos=(26.08, y))
    rect(23.0, y-0.9, 29.16, y+0.9)
    rf.Reference().SetVisible(False)
    silk_text(ref+' '+val, 26.08, y, 0.8)

# ---------- J2 sensor header (matches SHT40 order) ----------
footprint('J2','SHT40', [('1',22.5,28.0,'+3V3','rect',1.7,1.0),('2',25.04,28.0,'GND','circle',1.7,1.0),('3',27.58,28.0,'SCL','circle',1.7,1.0),('4',30.12,28.0,'SDA','circle',1.7,1.0)], refpos=(36.0,28.0))
silk_text('3V3 GND SCL SDA', 26.3, 26.2, 0.6)

# ---------- Mounting holes (M2.5) ----------
for i,(x,y) in enumerate([(3.0,3.0),(41.5,2.5),(41.5,27.5)]):
    fp = pcbnew.FOOTPRINT(b); fp.SetReference(f'H{i+1}'); fp.SetFPID(pcbnew.LIB_ID('irac','MountingHole')); fp.SetPosition(P(x,y)); b.Add(fp)
    pd = pcbnew.PAD(fp); pd.SetAttribute(pcbnew.PAD_ATTRIB_NPTH); pd.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
    pd.SetSize(VECTOR2I(MM(2.7),MM(2.7))); pd.SetDrillSize(VECTOR2I(MM(2.7),MM(2.7)))
    pd.SetLayerSet(pcbnew.PAD.UnplatedHoleMask()); pd.SetPosition(P(x,y)); pd.SetPos0(VECTOR2I(0,0)); fp.Add(pd)
    fp.Reference().SetVisible(False); fp.Value().SetVisible(False)

silk_text('IR A/C v1', 36.5, 20.5, 0.9)
silk_text('D1+D2 in series', 36.5, 22.0, 0.6)

# ---------- Edge cuts ----------
rect(0,0,W,H,layer=pcbnew.Edge_Cuts,w=0.1)

# ---------- Antenna keepout (no copper, both layers) ----------
z = pcbnew.ZONE(b)
z.SetIsRuleArea(True); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowCopperPour(True)
z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
ls = pcbnew.LSET(); ls.AddLayer(pcbnew.F_Cu); ls.AddLayer(pcbnew.B_Cu); z.SetLayerSet(ls)
o = z.Outline(); o.NewOutline()
for (x,y) in [(0,0),(20.5,0),(20.5,11.5),(0,11.5)]: o.Append(MM(OX+x), MM(OY+y))
b.Add(z)

# design rules
ds.SetCustomTrackWidth(MM(0.5)) if hasattr(ds,'SetCustomTrackWidth') else None
nc = ds.m_NetSettings.m_DefaultNetClass
nc.SetTrackWidth(MM(0.4)); nc.SetClearance(MM(0.2)); nc.SetViaDiameter(MM(0.9)); nc.SetViaDrill(MM(0.45))
ds.m_MinClearance = MM(0.2); ds.m_CopperEdgeClearance = MM(0.3); ds.m_MinSilkTextHeight = MM(0.6)

out = sys.argv[1]
pcbnew.SaveBoard(out, b)
print('saved', out)
