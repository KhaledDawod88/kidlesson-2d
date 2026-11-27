#!/usr/bin/env python3
"""Original cartoon teacher character, drawn as SVG layers.
usage: gen_character.py OUTDIR [--png]   writes OUTDIR/svg/*.svg, character-sheet.svg and (with --png, needs google-chrome) OUTDIR/png/*.png"""
import shutil, sys, os, subprocess
OL="#2b1a16"
DEFS='''<defs>
<linearGradient id="skin" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f3c6a0"/><stop offset="1" stop-color="#dba074"/></linearGradient>
<linearGradient id="skinD" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#d9996d"/><stop offset="1" stop-color="#eab58c"/></linearGradient>
<linearGradient id="hair" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#3a2d31"/><stop offset="0.5" stop-color="#1b1417"/><stop offset="1" stop-color="#0d0a0b"/></linearGradient>
<linearGradient id="tee" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2f7ea3"/><stop offset="1" stop-color="#1a4a66"/></linearGradient>
<linearGradient id="shorts" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#27496b"/><stop offset="1" stop-color="#16293f"/></linearGradient>
<radialGradient id="iris" cx="0.4" cy="0.35" r="0.7"><stop offset="0" stop-color="#8a5a3a"/><stop offset="1" stop-color="#3a2216"/></radialGradient>
</defs>'''
def limb(pts, w, color="url(#skin)"):
    d="M"+" L".join(f"{x},{y}" for x,y in pts)
    return (f'<path d="{d}" fill="none" stroke="{OL}" stroke-width="{w+7}" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')
def sleeve(p0,p1,w=64):
    return limb([p0,p1],w,"url(#tee)")
def hand(x,y,kind,rot=0,flip=1):
    f=lambda inner: f'<g transform="translate({x},{y}) rotate({rot}) scale({1.45*flip},1.45)" stroke="{OL}" stroke-width="3.5" stroke-linejoin="round" fill="url(#skin)">{inner}</g>'
    if kind=="open":
        fingers="".join(f'<rect x="{-20+i*10.5-5}" y="-52" width="11" height="34" rx="5.5" transform="rotate({(i-1.5)*9} {-20+i*10.5} -18)"/>' for i in range(4))
        return f(fingers+'<ellipse cx="0" cy="0" rx="25" ry="25"/><rect x="-44" y="-12" width="12" height="30" rx="6" transform="rotate(-50 -32 8)"/>')
    if kind=="point":
        return f('<rect x="-6" y="-62" width="13" height="50" rx="6.5"/><ellipse cx="0" cy="0" rx="24" ry="22"/>'+"".join(f'<ellipse cx="{-14+i*14}" cy="12" rx="8" ry="10"/>' for i in range(3))+'<rect x="-30" y="-8" width="11" height="22" rx="5.5" transform="rotate(30 -24 4)"/>')
    if kind=="thumb":
        return f('<ellipse cx="0" cy="4" rx="25" ry="23"/>'+"".join(f'<ellipse cx="{-15+i*10}" cy="-14" rx="6" ry="9"/>' for i in range(4))+'<rect x="-12" y="-52" width="22" height="46" rx="11" transform="rotate(-12 0 -6)"/>')
    return f('<ellipse cx="0" cy="0" rx="22" ry="25"/>'+"".join(f'<ellipse cx="{-14+i*9.5}" cy="22" rx="5.5" ry="9"/>' for i in range(4)))  # relaxed
L={}
# body: legs, shorts, torso, neck
pat=lambda x,y,w,h: f'<g><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#fff" stroke="{OL}" stroke-width="2.5"/>'+"".join(f'<rect x="{x+4+i*((w-8)/9)}" y="{y+4}" width="{(w-8)/18}" height="{h-8}" fill="{"#2a7ea3" if i%2==0 else "#8fb4cc"}"/>' for i in range(9))+'</g>'
L["body"]=(f'<rect x="138" y="735" width="92" height="80" fill="url(#skin)" stroke="{OL}" stroke-width="4"/><rect x="270" y="735" width="92" height="80" fill="url(#skin)" stroke="{OL}" stroke-width="4"/>'
 f'<path d="M122,585 L378,585 L396,742 L266,742 L250,672 L234,742 L104,742 Z" fill="url(#shorts)" stroke="{OL}" stroke-width="4.5" stroke-linejoin="round"/>'
 +pat(125,706,52,20)+
 f'<rect x="224" y="326" width="52" height="60" fill="url(#skinD)" stroke="{OL}" stroke-width="4"/>'
 f'<path d="M168,378 Q250,358 332,378 L402,412 Q408,430 400,452 L386,600 Q250,626 114,600 L100,452 Q92,430 98,412 Z" fill="url(#tee)" stroke="{OL}" stroke-width="4.5" stroke-linejoin="round"/>'
 f'<path d="M212,372 Q250,404 288,372" fill="url(#skinD)" stroke="{OL}" stroke-width="4"/><path d="M204,370 Q250,414 296,370" fill="none" stroke="#173f57" stroke-width="7"/>'
 f'<path d="M120,590 Q250,630 380,590" fill="none" stroke="#143a52" stroke-width="10" opacity=".5"/>'
 +pat(204,486,92,34))
# head
bumps="".join(f'<circle cx="{x}" cy="{y}" r="{r}"/>' for x,y,r in [(165,150,30),(200,118,34),(250,104,36),(302,114,34),(340,140,32),(358,182,26),(142,190,24)])
L["head"]=(f'<g fill="url(#hair)" stroke="{OL}" stroke-width="4"><ellipse cx="250" cy="215" rx="116" ry="112"/>{bumps}</g>'
 f'<ellipse cx="150" cy="262" rx="15" ry="24" fill="url(#skinD)" stroke="{OL}" stroke-width="4"/><ellipse cx="350" cy="262" rx="15" ry="24" fill="url(#skinD)" stroke="{OL}" stroke-width="4"/>'
 f'<ellipse cx="250" cy="262" rx="101" ry="106" fill="url(#skin)" stroke="{OL}" stroke-width="4.5"/>'
 '<ellipse cx="190" cy="300" rx="22" ry="13" fill="#f08a7a" opacity=".5"/><ellipse cx="310" cy="300" rx="22" ry="13" fill="#f08a7a" opacity=".5"/>'
 f'<path d="M246,278 Q250,292 262,290" fill="none" stroke="#b06c4a" stroke-width="4" stroke-linecap="round"/>'
 f'<path d="M142,238 C128,150 190,112 252,112 C318,110 372,150 358,238 C352,196 328,170 290,168 C262,190 214,192 182,176 C160,184 148,206 142,238 Z" fill="url(#hair)" stroke="{OL}" stroke-width="4" stroke-linejoin="round"/>'
 '<g fill="none" stroke="#5b4a50" stroke-width="5" stroke-linecap="round" opacity=".8"><path d="M190,140 Q220,118 252,124"/><path d="M270,126 Q310,124 336,150"/><path d="M168,200 Q172,176 196,168"/></g>')
def eyes(kind):
    brow=lambda x,flip,dy=0: f'<path d="M{x-24},{228+dy} Q{x},{216+dy} {x+24},{{}}" fill="none" stroke="{OL}" stroke-width="8" stroke-linecap="round"/>'
    b=""
    dy=-12 if kind=="wide" else 0
    b+=f'<path d="M185,{226+dy} Q210,{212+dy} 236,{224+dy}" fill="none" stroke="#1b1417" stroke-width="9" stroke-linecap="round"/><path d="M264,{224+dy} Q290,{212+dy} 315,{226+dy}" fill="none" stroke="#1b1417" stroke-width="9" stroke-linecap="round"/>'
    if kind=="blink":
        return b+f'<path d="M192,258 Q210,270 228,258" fill="none" stroke="{OL}" stroke-width="5" stroke-linecap="round"/><path d="M272,258 Q290,270 308,258" fill="none" stroke="{OL}" stroke-width="5" stroke-linecap="round"/>'
    ry=27 if kind=="wide" else 22; ir=16 if kind=="wide" else 14
    e=""
    for x in (210,290):
        e+=(f'<ellipse cx="{x}" cy="256" rx="20" ry="{ry}" fill="#fff" stroke="{OL}" stroke-width="3.5"/>'
            f'<circle cx="{x+2}" cy="258" r="{ir}" fill="url(#iris)"/><circle cx="{x+2}" cy="258" r="{ir*0.5}" fill="#150d0a"/>'
            f'<circle cx="{x+8}" cy="251" r="5" fill="#fff"/><circle cx="{x-4}" cy="266" r="2.5" fill="#fff" opacity=".8"/>')
    return b+e
L["eyes_open"]=eyes("open"); L["eyes_blink"]=eyes("blink"); L["eyes_wide"]=eyes("wide")
L["mouth_closed"]=f'<path d="M218,312 Q250,342 282,312" fill="none" stroke="{OL}" stroke-width="5" stroke-linecap="round"/><path d="M214,316 Q218,311 222,313" fill="none" stroke="{OL}" stroke-width="3"/>'
L["mouth_small"]=f'<path d="M222,314 Q250,330 278,314 Q250,346 222,314 Z" fill="#7a2230" stroke="{OL}" stroke-width="4" stroke-linejoin="round"/><path d="M230,316 Q250,322 270,316 L268,321 Q250,326 232,321 Z" fill="#fff"/>'
L["mouth_open"]=f'<path d="M214,310 Q250,318 286,310 Q282,360 250,362 Q218,360 214,310 Z" fill="#7a2230" stroke="{OL}" stroke-width="4.5" stroke-linejoin="round"/><path d="M219,313 Q250,320 281,313 L279,326 Q250,331 221,326 Z" fill="#fff"/><ellipse cx="250" cy="349" rx="16" ry="9" fill="#e8707a"/>'
L["mouth_o"]=f'<ellipse cx="250" cy="332" rx="14" ry="18" fill="#7a2230" stroke="{OL}" stroke-width="4.5"/><ellipse cx="250" cy="340" rx="8" ry="6" fill="#e8707a"/>'
# arms. left = viewer left (hanging or raised), right = viewer right
L["armL_down"]=sleeve((112,430),(92,500))+limb([(96,500),(88,625)],36)+hand(87,648,"relaxed")
L["armL_up"]=sleeve((112,430),(80,402))+limb([(80,402),(50,350),(60,292)],36)+hand(60,262,"open",flip=-1)
L["armR_wave"]=limb([(380,432),(432,360),(452,292)],36)+sleeve((384,430),(414,388))+hand(452,262,"open")
L["armR_point"]=limb([(380,436),(470,420),(540,402)],36)+sleeve((384,436),(430,428))+hand(566,396,"point",rot=82)
L["armR_thumb"]=limb([(382,436),(438,500),(452,430)],36)+sleeve((384,436),(414,470))+hand(452,404,"thumb")
L["armR_explain"]=limb([(382,436),(446,516),(500,470)],36)+sleeve((384,436),(414,474))+hand(522,452,"open",rot=70)
L["armR_up"]=limb([(380,432),(440,402),(446,330)],36)+sleeve((384,430),(420,414))+hand(446,298,"open")
POSES={"wave":("armL_down","eyes_open","armR_wave"),"point":("armL_down","eyes_open","armR_point"),"thumb":("armL_down","eyes_open","armR_thumb"),
       "explain":("armL_down","eyes_open","armR_explain"),"surprised":("armL_up","eyes_wide","armR_up")}
W,H=640,820
def svg(inner,w=W,h=H,vb=None): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb or f"0 0 {W} {H}"}" width="{w}" height="{h}">{DEFS}{inner}</svg>'
def pose_group(p,mouth="mouth_closed"):
    aL,e,aR=POSES[p]; return L["body"]+L[aL]+L["head"]+L[e]+L[mouth]+L[aR]
def main():
    out=sys.argv[1]; os.makedirs(out+"/svg",exist_ok=True)
    for k,v in L.items(): open(f"{out}/svg/{k}.svg","w").write(svg(v))
    cells="".join(f'<g transform="translate({i*330},60) scale(0.5)">{pose_group(p,"mouth_open" if p in("wave","explain") else "mouth_o" if p=="surprised" else "mouth_closed")}</g><text x="{i*330+165}" y="40" font-family="Arial" font-size="28" text-anchor="middle" fill="#3c281e">{p}</text>' for i,p in enumerate(POSES))
    open(out+"/character-sheet.svg","w").write(svg(f'<rect width="1650" height="520" fill="#ffe2aa"/>{cells}',1650,520,"0 0 1650 520"))
    if "--png" in sys.argv:
        os.makedirs(out+"/png",exist_ok=True)
        for k in L:
            subprocess.run([os.environ.get("CHROME") or shutil.which("google-chrome") or "google-chrome","--headless","--no-sandbox","--disable-gpu","--hide-scrollbars","--default-background-color=00000000","--force-device-scale-factor=2",f"--screenshot={out}/png/{k}.png",f"--window-size={W},{H}",f"file://{os.path.abspath(out)}/svg/{k}.svg"],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
main()
