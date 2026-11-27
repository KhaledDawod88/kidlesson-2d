#!/usr/bin/env python3
"""Lesson JSON -> narrated 2D animated mp4.  usage: build.py lessons/x.json out.mp4 [--fps 20] [--preview N]
Voice: ffmpeg flite filter (free, offline). Frames: Pillow, 2x supersampled. Video: ffmpeg."""
import json, sys, math, wave, subprocess, os, struct, random, tempfile, glob as _glob
TMP=os.environ.get('KIDLESSON_TMP') or os.path.join(tempfile.gettempdir(),'_k')
import numpy as np
from PIL import Image, ImageDraw, ImageFont
W, H, S = 1280, 720, 2
FQ = "/usr/share/fonts/truetype/quicksand/Quicksand-Bold.ttf"
VOICE = os.environ.get("VOICE", "slt")
_fc = {}
def font(sz):
    if sz not in _fc: _fc[sz] = ImageFont.truetype(FQ, int(sz*S))
    return _fc[sz]
def fit(d,text,size,maxw):
    while size>20 and d.textlength(text,font=font(size))/S>maxw: size-=2
    return font(size)
def P(*v): return [x*S for x in v]
SKIN=(214,160,120); HAIR=(28,22,24); SHIRT=(30,92,122); ORANGE=(240,150,50)

def tts(text, path):
    import glob
    m=os.environ.get("PIPER_MODEL") or next(iter(sorted(glob.glob("voices/*.onnx"))),None)
    if m:
        subprocess.run([sys.executable,"-m","piper","-m",m,"--length-scale","1.1","--sentence-silence","0.5","-f",path],input=text.encode(),check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); return
    subprocess.run(["ffmpeg","-v","error","-y","-f","lavfi","-i",f"flite=text='{text}':voice={VOICE}",
                    "-ar","22050","-ac","1",path],check=True)
def wav_env(path, fps):
    w=wave.open(path); n=w.getnframes(); a=np.frombuffer(w.readframes(n),dtype=np.int16).astype(float); sr=w.getframerate()
    step=sr/fps; k=int(n/step)+1
    e=np.array([np.sqrt(np.mean(a[int(i*step):int((i+1)*step)]**2)) if int(i*step)<n else 0 for i in range(k)])
    return e/(e.max() or 1), n/sr

def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def pop(lt, at, d=0.35): return ease((lt-at)/d)

def bg(d, t):
    d.rectangle(P(0,0,W,H), fill=(255,236,200))
    d.rectangle(P(0,0,W,470), fill=(255,226,170))
    d.rectangle(P(0,470,W,H), fill=(196,140,96))
    for i in range(0,W,80): d.line(P(i,470,i-60,H), fill=(180,126,86), width=2*S)
    # shelf + globe + posters
    d.rectangle(P(40,120,230,130), fill=(150,100,60))
    for i,c in enumerate([(230,80,80),(80,160,230),(90,190,110),(240,190,60)]):
        d.rectangle(P(55+i*30,70,80+i*30,120), fill=c)
    d.ellipse(P(190,85,230,125), fill=(70,150,220)); d.ellipse(P(198,95,214,110), fill=(110,200,120))
    for i,(c,tx) in enumerate([((240,120,120),"+"),((120,170,240),"\u2212"),((130,210,130),"\u00d7")]):
        d.rectangle(P(280+i*60,40,330+i*60,90), fill=c); d.text(P(305+i*60,65),tx,font=font(34),fill="white",anchor="mm")
def board(d):
    d.rounded_rectangle(P(470,60,1240,580), 24*S, fill=(70,50,40))
    d.rounded_rectangle(P(486,76,1224,564), 16*S, fill=(24,70,60))
    d.rectangle(P(560,580,1150,592), fill=(150,150,150))

_L={}
def layers():
    if _L: return _L
    import subprocess
    if not os.path.exists("assets/png/body.png"): subprocess.run([sys.executable,os.path.join(os.path.dirname(__file__),"gen_character.py"),"assets","--png"],check=True)
    for f in os.listdir("assets/png"):
        im=Image.open("assets/png/"+f).convert("RGBA"); _L[f[:-4]]=im.resize((int(im.width*0.74*S/2),int(im.height*0.74*S/2)),Image.LANCZOS)
    return _L
POSES={"wave":("armL_down","eyes_open","armR_wave"),"point":("armL_down","eyes_open","armR_point"),"thumb":("armL_down","eyes_open","armR_thumb"),
       "explain":("armL_down","eyes_open","armR_explain"),"surprised":("armL_up","eyes_wide","armR_up")}
def character_img(img, lt, mouth, pose, x=-2, y=95):
    L=layers(); aL,e,aR=POSES.get(pose,POSES["point"])
    if e=="eyes_open" and (lt%3.4)<0.12: e="eyes_blink"
    mk="mouth_closed" if mouth<0.12 else ("mouth_o" if pose=="surprised" else "mouth_small" if mouth<0.4 else "mouth_open")
    comp=Image.new("RGBA",L["body"].size,(0,0,0,0))
    arm=L[aR]
    if pose in("wave","explain","point"):
        ang={"wave":math.sin(lt*6)*9,"explain":math.sin(lt*2)*4,"point":math.sin(lt*2)*2}[pose]
        arm=arm.rotate(ang,center=(384*0.74*S,432*0.74*S),resample=Image.BICUBIC)
    for im in (L["body"],L[aL],L["head"],L[e],L[mk],arm): comp.alpha_composite(im)
    img.paste(comp,(int(x*S),int((y+math.sin(lt*3.2)*3)*S)),comp)
def character_old(d, lt, mouth, pose, ox=0):
    bob=math.sin(lt*3.2)*3
    cx=250+ox; by=bob
    # body
    d.rounded_rectangle(P(cx-110,420+by,cx+110,730), 60*S, fill=SHIRT)
    d.rectangle(P(cx-34,490+by,cx+34,520+by), fill="white")
    for i in range(7): d.rectangle(P(cx-30+i*9,494+by,cx-26+i*9,516+by), fill=(30,92,122) if i%2==0 else (120,160,190))
    d.rounded_rectangle(P(cx-110,420+by,cx+110,730), 60*S, outline=SHIRT, width=1)
    d.rectangle(P(cx-35,400+by,cx+35,440+by), fill=SKIN)
    # back arm (left side of image)
    d.line(P(cx-95,470+by,cx-130,590+by), fill=SKIN, width=34*S); d.ellipse(P(cx-150,575+by,cx-110,615+by),fill=SKIN)
    # head
    hy=300+by
    d.ellipse(P(cx-92,hy-86,cx+92,hy+96), fill=SKIN)
    d.ellipse(P(cx-92,hy-98,cx+92,hy-30), fill=HAIR)
    for k in range(-4,5): d.ellipse(P(cx+k*20-17,hy-112+abs(k)*6,cx+k*20+17,hy-76+abs(k)*6), fill=HAIR)
    d.polygon(P(cx-92,hy-30,cx-92,hy+10,cx-80,hy-30), fill=HAIR); d.polygon(P(cx+92,hy-30,cx+92,hy+8,cx+80,hy-30), fill=HAIR)
    d.polygon(P(cx-84,hy-48,cx+60,hy-66,cx+84,hy-40,cx+30,hy-40,cx-20,hy-30,cx-60,hy-22), fill=HAIR)
    d.ellipse(P(cx-97,hy-6,cx-77,hy+30), fill=(200,146,106)); d.ellipse(P(cx+77,hy-6,cx+97,hy+30), fill=(200,146,106))
    blink = (lt%3.4)<0.12
    for ex in (-36,36):
        if blink: d.line(P(cx+ex-16,hy+4,cx+ex+16,hy+4), fill=HAIR, width=4*S)
        else:
            d.ellipse(P(cx+ex-19,hy-22,cx+ex+19,hy+26), fill="white")
            d.ellipse(P(cx+ex-9+6,hy-10,cx+ex+11+6,hy+14), fill=(50,30,20)); d.ellipse(P(cx+ex+2+6,hy-6,cx+ex+8+6,hy),fill="white")
        d.arc(P(cx+ex-22,hy-40,cx+ex+22,hy-14), 200,340, fill=HAIR, width=5*S)
    d.ellipse(P(cx-6,hy+22,cx+6,hy+34), fill=(190,130,96))
    m=mouth
    if m<0.12: d.arc(P(cx-32,hy+30,cx+32,hy+64),20,160,fill=(110,40,40),width=5*S)
    else:
        h=8+34*m; d.ellipse(P(cx-26,hy+40,cx+26,hy+40+h), fill=(100,30,40))
        if m>0.3: d.rectangle(P(cx-17,hy+42,cx+17,hy+48), fill="white")
    # front arm by pose
    sx,sy=cx+90,470+by
    if pose=="point":
        ex,ey=sx+130,sy-40+math.sin(lt*2)*6
        d.line(P(sx,sy,ex,ey),fill=SKIN,width=34*S); d.ellipse(P(ex-20,ey-20,ex+20,ey+20),fill=SKIN)
        d.line(P(ex+10,ey,ex+55,ey-10),fill=SKIN,width=12*S)
    elif pose=="wave":
        a=math.sin(lt*6)*0.35; ex,ey=sx+70+math.sin(a)*50,sy-130
        d.line(P(sx,sy,ex,ey),fill=SKIN,width=34*S); d.ellipse(P(ex-24,ey-34,ex+24,ey+14),fill=SKIN)
    else: # thumbs up
        ex,ey=sx+60,sy-80
        d.line(P(sx,sy,ex,ey),fill=SKIN,width=34*S); d.ellipse(P(ex-24,ey-26,ex+24,ey+22),fill=SKIN)
        d.rounded_rectangle(P(ex-8,ey-62,ex+10,ey-20),8*S,fill=SKIN)

def board_items(d, sc, lt):
    items=sc["board"]
    for it in items:
        k=pop(lt,it["at"]); 
        if k<=0: continue
        t=it["t"]
        if t=="heading":
            d.text(P(855,118),it["text"],font=fit(d,it["text"],54,700),fill=(255,230,90),anchor="mm")
        elif t=="text":
            d.text(P(855,it["y"]),it["text"],font=font(40),fill="white",anchor="mm")
        elif t=="eq":
            col=(255,230,90) if it.get("hl") else "white"
            txt=it["text"]; n=max(1,int(len(txt)*min(1,(lt-it["at"])/0.8)))
            d.text(P(855,it["y"]),txt[:n],font=font(52 if it.get("hl") else 46),fill=col,anchor="mm")
            if it.get("hl") and k>=1: d.rounded_rectangle(P(620,it["y"]-34,1090,it["y"]+34),18*S,outline=(255,230,90),width=4*S)
        elif t=="bullets":
            n=len(it["items"]); step=(sc["_dur"]-0.9-it["at"])/n if it.get("spread") else it.get("step",1.5)
            for i,txt in enumerate(it["items"]):
                a=it["at"]+i*step
                if lt<a: continue
                k2=ease((lt-a)/0.4); y=230+i*90; dx=(1-k2)*40
                d.ellipse(P(560+dx,y-12,584+dx,y+12),fill=(255,230,90))
                d.text(P(610+dx,y),txt,font=font(40),fill="white",anchor="lm")
        elif t=="flow":
            n=len(it["items"]); step=(sc["_dur"]-0.9-it["at"])/n if it.get("spread") else it.get("step",1.5)
            bw=(700-(n-1)*60)/n; x0=505
            for i,txt in enumerate(it["items"]):
                a=it["at"]+i*step
                if lt<a: continue
                k2=ease((lt-a)/0.4); x=x0+i*(bw+60); y=330
                d.rounded_rectangle(P(x,y-60*k2,x+bw,y+60*k2),18*S,fill=[(220,90,90),(70,160,230),(90,190,110),(240,170,60)][i%4])
                d.text(P(x+bw/2,y),txt,font=fit(d,txt,34,bw-16),fill="white",anchor="mm")
                if i>0 and k2>0.5: d.polygon(P(x-46,y-14,x-24,y-14,x-24,y-26,x-6,y,x-24,y+26,x-24,y+14,x-46,y+14),fill=(255,230,90))
        elif t=="check":
            pts=[(1100,290),(1135,325),(1190,250)]; q=min(1,(lt-it["at"])/0.5)
            d.line(P(*pts[0],*pts[1]),fill=(90,230,120),width=14*S)
            if q>0.5: d.line(P(*pts[1],*pts[2]),fill=(90,230,120),width=14*S)
        elif t=="label":
            top=it["where"]=="top"
            if top: d.text(P(855,170),it["text"],font=font(34),fill=(150,220,255),anchor="mm")
            else:
                a,b=it["text"].split(" = ")
                d.text(P(1150,330),a,font=font(30),fill=(150,220,255),anchor="mm"); d.text(P(1150,368),b,font=font(30),fill=(150,220,255),anchor="mm")
        elif t=="grid":
            cols,rows=it["cols"],it["rows"]; cs=66; gx=855-cols*cs/2; gy=330-rows*cs/2+(55 if it["mode"]=="outline" else 30 if it["mode"]=="full" else 40)
            if it["mode"]=="count": gx-=10
            total=cols*rows; mode=it["mode"]
            if mode=="count": nf=int(total*min(1,(lt-it["at"])/it["fill_dur"])) if lt>=it["at"] else 0
            elif mode=="full": nf=total
            else: nf=0
            for i in range(total):
                r,c=divmod(i,cols); x=gx+c*cs; y=gy+r*cs
                if i<nf: d.rectangle(P(x,y,x+cs,y+cs),fill=(70,160,230))
                if mode=="outline" or mode=="full": pass
                d.rectangle(P(x,y,x+cs,y+cs),outline=(255,255,255),width=2*S)
            if mode=="outline":
                fa=0.6+0.4*math.sin(lt*4); d.rectangle(P(gx,gy,gx+cols*cs,gy+rows*cs),outline=(255,230,90),width=int(5*S))
            if mode=="count" and nf>0:
                i=nf-1; r,c=divmod(i,cols)
                d.text(P(gx+c*cs+cs/2,gy+r*cs+cs/2),str(nf),font=font(30),fill="white",anchor="mm")
                d.text(P(1155,420),f"{nf}",font=font(80),fill=(255,230,90),anchor="mm")
            if mode=="full": d.text(P(gx+cols*cs/2,gy+rows*cs/2),"1 cm\u00b2 each",font=font(30),fill="white",anchor="mm")

def render(args):
    (sc, lt, mouth, title, byline, caption, scene_t) = args
    img=Image.new("RGB",(W*S,H*S)); d=ImageDraw.Draw(img)
    bg(d,lt); board(d); board_items(d,sc,lt)
    character_img(img, lt, mouth, sc.get("pose","point"))
    if sc.get("big_title") and lt<4.2:
        k=ease(lt/0.6); d.rounded_rectangle(P(560,230,1150,430),30*S,fill=(255,120,80))
        d.text(P(855,300),title["title"],font=fit(d,title["title"],int(110*(0.7+0.3*k)),540),fill="white",anchor="mm")
        d.text(P(855,395),title.get("subject","")+" - "+title.get("subtitle","") if title.get("subject") else title["subtitle"],font=font(40),fill=(255,240,200),anchor="mm")
    # caption
    if caption.strip():
        cw=d.textlength(caption,font=font(36))/S
        d.rounded_rectangle(P(W/2-cw/2-24,628,W/2+cw/2+24,690),20*S,fill=(30,30,40))
        d.text(P(W/2,659),caption,font=font(36),fill="white",anchor="mm")
    d.text(P(W-24,18),byline,font=font(26),fill=(120,80,60),anchor="ra")
    return img.resize((W,H),Image.LANCZOS)

def captions(text, lt, dur):
    # show the sentence being spoken, split on . ! ?
    import re
    sents=[s.strip() for s in re.findall(r'[^.!?]+[.!?]?',text) if s.strip()]
    tot=sum(len(s) for s in sents); a=0.3
    span=max(0.1,dur-0.3)
    for s in sents:
        b=a+span*len(s)/tot
        if lt<b or s is sents[-1]: return s
        a=b
    return sents[-1]

def main():
    lesson=json.load(open(sys.argv[1])); out=sys.argv[2]
    fps=int(sys.argv[sys.argv.index("--fps")+1]) if "--fps" in sys.argv else 20
    prev=int(sys.argv[sys.argv.index("--preview")+1]) if "--preview" in sys.argv else None
    os.makedirs(TMP,exist_ok=True)
    tl=[]; wavs=[]; t0=0
    for i,sc in enumerate(lesson["scenes"]):
        p=os.path.join(TMP,f"s{i}.wav"); tts(sc["say"],p); env,sd=wav_env(p,fps)
        pre=0.4; dur=pre+sd+0.7; sc["_pre"]=pre; sc["_dur"]=dur; sc["_env"]=env; tl.append((t0,dur)); t0+=dur
        # pad audio
        subprocess.run(["ffmpeg","-v","error","-y","-i",p,"-af",f"adelay={int(pre*1000)}:all=1,apad=whole_dur={dur}",os.path.join(TMP,"p%d.wav"%i)],check=True)
    cmd=["ffmpeg","-v","error","-y"]
    for i in range(len(tl)): cmd+=["-i",os.path.join(TMP,f"p{i}.wav")]
    subprocess.run(cmd+["-filter_complex",f"concat=n={len(tl)}:v=0:a=1",os.path.join(TMP,"all.wav")],check=True)
    total=t0; nf=int(total*fps); print("duration",total,"frames",nf,flush=True)
    if not os.environ.get("RESUME"): [os.remove(x) for x in _glob.glob(os.path.join(TMP,"f_*.png"))]
    idxs=range(nf)
    if prev: idxs=[int(x) for x in np.linspace(0,nf-1,prev)]
    for n in idxs:
        if os.environ.get("RESUME") and os.path.exists(os.path.join(TMP,f"f_{n:05d}.png")): continue
        t=n/fps; si=max(j for j,(s,_) in enumerate(tl) if s<=t); sc=lesson["scenes"][si]; lt=t-tl[si][0]
        ei=int((lt-sc["_pre"])*fps); m=sc["_env"][ei] if 0<=ei<len(sc["_env"]) else 0
        mouth=min(1,m*1.6)
        cap=captions(sc["say"],lt-sc["_pre"],sc["_dur"]-sc["_pre"]-0.7) if lt>=sc["_pre"] else ""
        im=render((sc,lt,mouth,lesson,lesson["byline"],cap if cap else " ",t))
        im.save(os.path.join(TMP,f"f_{n:05d}.png"))
        if n%100==0: print("frame",n,flush=True)
    if prev: return
    subprocess.run(["ffmpeg","-v","error","-y","-framerate",str(fps),"-i",os.path.join(TMP,"f_%05d.png"),"-i",os.path.join(TMP,"all.wav"),
        "-c:v","libx264","-pix_fmt","yuv420p","-crf","20","-af","acompressor=threshold=-21dB:ratio=3:attack=5:release=120,loudnorm=I=-14:TP=-1.5:LRA=7","-ar","44100","-c:a","aac","-b:a","160k","-shortest",out],check=True)
    print("done",out)
if __name__=="__main__": main()
