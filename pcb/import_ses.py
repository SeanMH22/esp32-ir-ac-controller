import pcbnew, re, sys
from pcbnew import VECTOR2I
def tok(s):
    return re.findall(r'\(|\)|"[^"]*"|[^\s()]+', s)
def parse(ts):
    st=[[]]
    for t in ts:
        if t=='(': st.append([])
        elif t==')': x=st.pop(); st[-1].append(x)
        else: st[-1].append(t.strip('"'))
    return st[0][0]
ses=parse(tok(open(sys.argv[2]).read()))
b=pcbnew.LoadBoard(sys.argv[1])
# remove existing tracks
for t in list(b.GetTracks()): b.Remove(t)
nets=b.GetNetsByName()
def find(node,key):
    for c in node:
        if isinstance(c,list) and c and c[0]==key: yield c
routes=next(find(ses,'routes')); res=None
for r in find(routes,'resolution'): res=float(r[2])  # units per um
U=lambda v: int(round(float(v)/res*1000))  # -> nm
layers={'F.Cu':pcbnew.F_Cu,'B.Cu':pcbnew.B_Cu}
no=next(find(routes,'network_out'))
nw=nv=0
for n in find(no,'net'):
    ni=nets[n[1]]
    for w in find(n,'wire'):
        p=next(find(w,'path')); L=layers[p[1]]; width=U(p[2]); pts=p[3:]
        xy=[(U(pts[i]),-U(pts[i+1])) for i in range(0,len(pts),2)]
        for a,c in zip(xy,xy[1:]):
            t=pcbnew.PCB_TRACK(b); t.SetStart(VECTOR2I(*a)); t.SetEnd(VECTOR2I(*c)); t.SetWidth(width); t.SetLayer(L); t.SetNet(ni); b.Add(t); nw+=1
    for v in find(n,'via'):
        m=re.search(r'_(\d+):(\d+)_um',v[1]); x,y=U(v[2]),-U(v[3])
        via=pcbnew.PCB_VIA(b); via.SetPosition(VECTOR2I(x,y)); via.SetWidth(int(m.group(1))*1000); via.SetDrill(int(m.group(2))*1000)
        via.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu); via.SetNet(ni); b.Add(via); nv+=1
b.BuildConnectivity()
print('segments',nw,'vias',nv,'unrouted',b.GetConnectivity().GetUnconnectedCount(True))
pcbnew.SaveBoard(sys.argv[1],b)
pcbnew.WriteDRCReport(b,'drc.rpt',pcbnew.EDA_UNITS_MILLIMETRES,True)
