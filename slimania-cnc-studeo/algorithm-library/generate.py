import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "output"
TAU = 2.0 * math.pi


def pair(code, value):
    return f"{code}\n{value}\n"


def poly(points, layer="ORNAMENT"):
    s = pair(0, "POLYLINE") + pair(8, layer) + pair(66, 1) + pair(70, 1)
    for x, y in points:
        s += pair(0, "VERTEX") + pair(8, layer) + pair(10, f"{x:.5f}") + pair(20, f"{y:.5f}") + pair(30, "0")
    return s + pair(0, "SEQEND") + pair(8, layer)


def regular(cx, cy, r, n, rot=0):
    return [(cx + r * math.cos(rot + TAU*i/n), cy + r * math.sin(rot + TAU*i/n)) for i in range(n)]


def star(cx, cy, r, n, inner=0.48, rot=math.pi/2):
    return [(cx + (r if i%2==0 else r*inner)*math.cos(rot+math.pi*i/n),
             cy + (r if i%2==0 else r*inner)*math.sin(rot+math.pi*i/n)) for i in range(2*n)]


def motif(kind, cx, cy, r, n):
    if kind == "lattice":
        return [star(cx,cy,r,n,.58), star(cx,cy,r*.78,n,.58,math.pi/2+math.pi/n),
                regular(cx,cy,r*.52,n,math.pi/n), regular(cx,cy,r*.26,n)]
    if kind == "flower":
        shapes=[]
        for i in range(n):
            a=TAU*i/n
            pts=[]
            for j in range(25):
                t=-math.pi/n + (2*math.pi/n)*j/24
                rr=r*(.53+.47*math.cos(t*n/2)**2)
                pts.append((cx+rr*math.cos(a+t),cy+rr*math.sin(a+t)))
            shapes.append(pts)
        shapes += [regular(cx,cy,r*.48,n,math.pi/n),regular(cx,cy,r*.22,n)]
        return shapes
    return [star(cx,cy,r,n,.46), regular(cx,cy,r*.72,n,math.pi/n),
            star(cx,cy,r*.48,n,.50,math.pi/2+math.pi/n),regular(cx,cy,r*.23,n,math.pi/n)]


def detect(prompt):
    p=prompt.lower()
    n=12
    for token,value in [("16",16),("12",12),("10",10),("8",8),("ستة عشر",16),("اثنا عشر",12),("عشرة",10),("ثمانية",8)]:
        if token in p:
            n=value
            break
    kind="rosette"
    if any(w in p for w in ["lattice","شبكة","مشبك","متداخل","grille"]): kind="lattice"
    if any(w in p for w in ["flower","زهرة","ورد","floral"]): kind="flower"
    layout="grid" if any(w in p for w in ["grid","تكرار","repeat","allover"]) else "panel"
    return n,kind,layout


def make_design(width,height,n,kind,layout,margin,stem):
    safe=min(width,height)/2-margin
    if width<=0 or height<=0 or safe<=5: raise ValueError("Check dimensions and safety margin.")
    shapes=[]
    if layout=="grid":
        cols=3 if width>=height*.75 else 2
        rows=max(3,round(height/width*cols*1.15))
        r=min(width/cols,height/rows)*.39
        for ix in range(cols):
            for iy in range(rows):
                shapes.extend(motif(kind,width*(ix+.5)/cols,height*(iy+.5)/rows,r,n))
    else:
        shapes.extend(motif(kind,width/2,height/2,safe*.72,n))
        cr=min(safe*.19,width*.105,height*.105)
        for sx in (-1,1):
            for sy in (-1,1):
                shapes.extend(motif(kind,width/2+sx*width*.34,height/2+sy*height*.34,cr,n))

    head=pair(0,"SECTION")+pair(2,"HEADER")+pair(9,"$ACADVER")+pair(1,"AC1009")+pair(0,"ENDSEC")
    tables=pair(0,"SECTION")+pair(2,"TABLES")+pair(0,"TABLE")+pair(2,"LAYER")+pair(70,2)
    for name,color in [("ORNAMENT",7),("BORDER",8)]:
        tables+=pair(0,"LAYER")+pair(2,name)+pair(70,0)+pair(62,color)+pair(6,"CONTINUOUS")
    tables+=pair(0,"ENDTAB")+pair(0,"ENDSEC")
    entities=pair(0,"SECTION")+pair(2,"ENTITIES")
    entities+=poly([(0,0),(width,0),(width,height),(0,height)],"BORDER")
    for pts in shapes: entities+=poly(pts)
    entities+=pair(0,"ENDSEC")+pair(0,"EOF")
    OUT.mkdir(exist_ok=True)
    dxf=OUT/(stem+".dxf")
    dxf.write_text(head+tables+entities,encoding="ascii")

    # A separate monochrome SVG preview accompanies every DXF.
    sw=max(width,height)*.0007
    svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}mm" height="{height}mm" viewBox="0 0 {width} {height}">',
         '<rect width="100%" height="100%" fill="white"/>',
         f'<rect x="0" y="0" width="{width}" height="{height}" fill="none" stroke="black" stroke-width="{sw}"/>']
    for pts in shapes:
        coords=" ".join(f"{x:.3f},{height-y:.3f}" for x,y in pts)
        svg.append(f'<polygon points="{coords}" fill="none" stroke="black" stroke-width="{sw}" stroke-linejoin="round"/>')
    svg.append("</svg>")
    preview=OUT/(stem+".svg")
    preview.write_text("\n".join(svg),encoding="utf-8")
    return dxf,preview


def ask(label,default):
    raw=input(f"{label} [{default}]: ").strip()
    return float(raw) if raw else float(default)


def main():
    print("\nAYOUB CNC - PROMPT TO DXF (R12 / ASPIRE)")
    print("----------------------------------------")
    print("Examples: porte slimania 12-point 1000x2000")
    print("          flower 8-point grid")
    prompt=input("Design prompt: ").strip() or "slimania rosette 12-point"
    n,kind,layout=detect(prompt)
    width=ask("Panel width mm",1000)
    height=ask("Panel height mm",2000)
    margin=ask("Safety margin mm",35)
    stem=re.sub(r"[^a-zA-Z0-9_-]+","_",f"ayoub_{kind}_{n}fold_{int(width)}x{int(height)}")[:80]
    try:
        dxf,preview=make_design(width,height,n,kind,layout,margin,stem)
    except Exception as exc:
        print(f"Generation error: {exc}")
        return
    print("\nCreated:")
    print(f"DXF: {dxf}")
    print(f"Separate preview: {preview}")
    print("Open DXF in Aspire; inspect vectors and simulate toolpaths before cutting.")


if __name__=="__main__":
    main()
