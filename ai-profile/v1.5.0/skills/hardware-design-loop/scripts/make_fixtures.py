import pcbnew, math
U = 1_000_000  # mm -> iu
def V(x, y): return pcbnew.VECTOR2I(int(x*U), int(y*U))

def board(name):
    b = pcbnew.CreateEmptyBoard()
    b.SetFileName(name)
    return b

def add_fp(b, ref, x, y, label_dx=0.0, label_dy=0.0):
    fp = pcbnew.FOOTPRINT(b)
    fp.SetReference(ref)
    fp.SetPosition(V(x, y))
    try:
        fp.SetFPID(pcbnew.LIB_ID("test", "part"))
    except Exception:
        pass
    b.Add(fp)
    txt = fp.Reference()
    txt.SetPosition(V(x + label_dx, y + label_dy))
    return fp

def add_track(b, x1, y1, x2, y2, layer=pcbnew.F_Cu, w=0.25):
    t = pcbnew.PCB_TRACK(b)
    t.SetStart(V(x1, y1)); t.SetEnd(V(x2, y2))
    t.SetWidth(int(w*U)); t.SetLayer(layer)
    b.Add(t)

def add_via(b, x, y):
    v = pcbnew.PCB_VIA(b)
    v.SetPosition(V(x, y)); v.SetWidth(int(0.6*U)); v.SetDrill(int(0.3*U))
    try: v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
    except Exception: pass
    b.Add(v)

# BAD: 5 LEDs (one unrequested), uneven pitch, far labels, 90deg bends, redundant trace, vias
b = board('bad.kicad_pcb')
for i, x in enumerate([10, 18, 31, 38, 52]):
    add_fp(b, f'D{i+1}', x, 20, label_dx=0, label_dy=-9)
add_fp(b, 'R1', 10, 35, label_dx=6, label_dy=0)
add_fp(b, 'R2', 18, 35, label_dx=6, label_dy=0)
add_track(b, 0, 0, 10, 0); add_track(b, 10, 0, 10, 10)      # 90deg
add_track(b, 20, 0, 20, 10); add_track(b, 20, 10, 30, 10)   # 90deg
add_track(b, 0, 0, 10, 0)                                   # redundant duplicate
add_via(b, 12, 5); add_via(b, 24, 6)
b.Save('bad.kicad_pcb')

# GOOD: 4 LEDs, even pitch 10mm, labels near, 45deg corners, no dup
b2 = board('good.kicad_pcb')
for i in range(4):
    add_fp(b2, f'D{i+1}', 10 + i*10, 20, label_dx=0, label_dy=-2.5)
add_fp(b2, 'R1', 10, 35, label_dx=2, label_dy=0)
add_fp(b2, 'R2', 20, 35, label_dx=2, label_dy=0)
add_track(b2, 0, 0, 10, 0); add_track(b2, 10, 0, 20, 10)    # 45deg-ish
add_track(b2, 20, 10, 30, 10)
b2.Save('good.kicad_pcb')
print('fixtures written')
