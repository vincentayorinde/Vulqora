#!/usr/bin/env python3
"""Original narrated Vulqora product film; real UI state captures plus motion graphics.

Offline: pip install pillow numpy; install ffmpeg.  The soundtrack is an original
mixed voice-over and score; film-audio.m4a is the finished mix, not private stems.
"""
import argparse, math, json, subprocess, os
from pathlib import Path
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np

ROOT=Path(__file__).resolve().parents[2]; HERE=Path(__file__).parent
CAP=HERE/"film-captures"; OUT=ROOT/"docs/media"; OUT.mkdir(exist_ok=True)
W,H,FPS=1600,900,30
INK=(29,28,43); PURPLE=(114,93,229); LAV=(188,175,254); WHITE=(249,248,253)
BG=(13,13,22); PAPER=(246,245,241); GRAY=(167,163,183)
FONT=Path(os.environ.get("VULQORA_FONT_DIR","/usr/share/fonts/truetype/artifacts/inter"))
@lru_cache(None)
def f(n,bold=False,mono=False):
    n=max(1,int(n)); candidates=[Path("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf")] if mono else [FONT/("Inter_700Bold.ttf" if bold else "Inter_400Regular.ttf"),Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")]
    return ImageFont.truetype(str(next(p for p in candidates if p.exists())),n)
def clamp(x):return max(0,min(1,x))
def ease(x):x=clamp(x);return x*x*(3-2*x)
def out(x):return 1-(1-clamp(x))**3
def lerp(a,b,p):return a+(b-a)*p
def blend(a,b,p):return tuple(round(lerp(x,y,p)) for x,y in zip(a,b))
def rect(d,b,fill,rad=16,outline=None,width=1):d.rounded_rectangle(tuple(map(int,b)),radius=rad,fill=fill,outline=outline,width=width)
def text(d,xy,s,n,color=WHITE,bold=False,anchor="lt",mono=False):d.text(tuple(map(int,xy)),s,font=f(n,bold,mono),fill=color,anchor=anchor)
def brand(d,x,y,scale=1,markcolor=LAV,word=WHITE):
    for i,h in enumerate((19,31,44)):
        xx=x+i*14*scale
        d.polygon([(xx,y),(xx+9*scale,y),(xx+9*scale,y+h*scale),(xx,y+(h-8)*scale)],fill=markcolor)
    text(d,(x+49*scale,y-3*scale),"vulqora.",37*scale,word,True)
def glow_bg():
    y,x=np.mgrid[0:H,0:W].astype(np.float32)
    g=np.exp(-(((x-W*.62)/(W*.55))**2+((y-H*.52)/(H*.7))**2)*3.2)
    h=np.exp(-(((x-W*.15)/(W*.63))**2+((y-H*.98)/(H*.72))**2)*3.6)
    arr=np.zeros((H,W,3),np.float32)
    for c,v in enumerate((12,12,22)):arr[:,:,c]=v+g*(22,13,50)[c]+h*(9,5,13)[c]
    return Image.fromarray(np.uint8(np.clip(arr,0,255)),"RGB")
DARK=glow_bg()
LIGHT=Image.new("RGB",(W,H),PAPER)
SHOTS={p.stem:Image.open(p).convert("RGB") for p in CAP.glob("*.jpg")}
META=json.loads((CAP/"targets.json").read_text())
def tw(d,xy,s,n,color=WHITE,delay=0,t=1,bold=True,anchor="lt",base=BG):
    p=out((t-delay)/.55)
    if p<=0:return
    x,y=xy; text(d,(x,y+43*(1-p)),s,n,blend(base,color,p),bold,anchor)
def bottom(d,label,step=None,dark=True):
    color=GRAY if dark else (100,98,108)
    text(d,(84,844),label,22,color)
    if step:text(d,(W-84,844),step,22,color,False,"rt")
def line(d,x0,y,x1,color=PURPLE,width=4):d.line((x0,y,x1,y),fill=color,width=width)
@lru_cache(32)
def mask(w,h,r):
    im=Image.new("L",(w,h),0);ImageDraw.Draw(im).rounded_rectangle((0,0,w-1,h-1),r,fill=255);return im
def camera(im,name,box,crop=None):
    """Composite a real screenshot. Return mapping from captured coordinates."""
    x,y,w,h=map(int,box); src=SHOTS[name]; sw,sh=src.size
    if crop is None:crop=(0,0,sw,sh)
    cx,cy,cw,ch=crop; cw=max(10,cw);ch=max(10,ch)
    # Fit the crop without stretching. Dynamic crop has same aspect when warranted.
    scale=min(w/cw,h/ch); ww=max(2,round(cw*scale));hh=max(2,round(ch*scale))
    px=x+(w-ww)//2; py=y+(h-hh)//2
    d=ImageDraw.Draw(im)
    rect(d,(px-2,py+9,px+ww+2,py+hh+18),(8,8,17),20)
    cut=src.transform((ww,hh),Image.Transform.EXTENT,(cx,cy,cx+cw,cy+ch),Image.Resampling.BICUBIC)
    im.paste(cut,(px,py),mask(ww,hh,14))
    ImageDraw.Draw(im).rounded_rectangle((px-1,py-1,px+ww,py+hh),14,outline=(116,109,142),width=1)
    return px,py,scale,cx,cy
def coord(m,x,y):px,py,s,cx,cy=m;return px+(x-cx)*s,py+(y-cy)*s
def boxcoord(m,r):
    x,y=coord(m,r["x"],r["y"]);s=m[2];return x,y,x+r["w"]*s,y+r["h"]*s
def cursor(d,x,y,click=-1):
    # vector cursor with subtle drop shadow; precisely animated over real UI
    pts=[(x,y),(x+2,y+33),(x+11,y+23),(x+19,y+39),(x+26,y+35),(x+18,y+19),(x+32,y+18)]
    d.polygon([(a+2,b+3) for a,b in pts],fill=(42,37,66))
    d.polygon(pts,fill=(248,248,255),outline=(31,29,46),width=2)
    if 0<=click<=.58:
        r=8+39*out(click/.58);col=blend(LAV,(60,52,100),clamp(click/.58))
        d.ellipse((x-r,y-r,x+r,y+r),outline=col,width=max(1,int(5*(1-clamp(click/.58)))))
def target(d,m,name,key):
    r=META.get(name,{}).get(key)
    if not r:return
    xy=boxcoord(m,r);d.rounded_rectangle(tuple(map(int,(xy[0]-4,xy[1]-4,xy[2]+4,xy[3]+4))),8,outline=PURPLE,width=4)
def cur_to(d,m,name,key,t,start,end,origin=(690,620),pulse=True):
    r=META.get(name,{}).get(key)
    if not r:return
    p=ease((t-start)/(end-start));xx,yy=coord(m,r["cx"],r["cy"]);x=lerp(origin[0],xx,p);y=lerp(origin[1],yy,p)
    cursor(d,x,y,t-end if pulse else -1)
def header(d,headline,step,t):
    brand(d,66,42,.83)
    text(d,(W-66,53),step,22,GRAY,False,"rt")
    # Animated headline in a dedicated strip rather than static side-by-side slide.
    tw(d,(W/2,112),headline,54,WHITE,t=t,anchor="mt",delay=0,base=(24,20,43))
def bcam(im,name,t,headline,step,cut=None,key=None,click=1.5,from_xy=(690,620),caption=None,zoom=.035):
    d=ImageDraw.Draw(im);header(d,headline,step,t);q=out(t/.72)
    # Camera dolly; independent screen movement plus cursor movement.
    width=int(1470*lerp(.93,1,q));height=int(690*lerp(.93,1,q));x=(W-width)//2;y=int(180+52*(1-q))
    sw,sh=SHOTS[name].size
    if cut is None:cut=(0,0,sw,sh)
    a,b,c,e=cut;z=1+zoom*ease(t/3.0)
    # Zoom towards center of framed crop only.
    c2=c/z;e2=e/z;crop=(a+(c-c2)/2,b+(e-e2)/2,c2,e2)
    m=camera(im,name,(x,y,width,height),crop)
    d=ImageDraw.Draw(im)
    if key and t>.25:
        if t>click-.35:target(d,m,name,key)
        cur_to(d,m,name,key,t,.18,click,from_xy)
    if caption:
        txt,delay=caption
        q=out((t-delay)/.45)
        if q>0:
            fnt=f(24,True);ww=d.textlength(txt,font=fnt)+48
            yy=800+24*(1-q);rect(d,(W/2-ww/2,yy-6,W/2+ww/2,yy+36),(29,25,49),18,outline=(88,74,158))
            text(d,(W/2,yy+5),txt,24,LAV,True,"mt")
    return m
def filecard(d,x,y,name,p):
    # Slides in and contracts into the real import control.
    a=out(p);ww=290;hh=92;xx=int(x);yy=int(y)
    rect(d,(xx+7,yy+9,xx+ww+7,yy+hh+9),(12,12,21),15)
    rect(d,(xx,yy,xx+ww,yy+hh),(249,248,255),15,outline=(165,150,240),width=2)
    rect(d,(xx+12,yy+13,xx+72,yy+79),(225,217,255),11)
    text(d,(xx+42,yy+31),"{}",32,(97,76,195),True,"mt",True)
    text(d,(xx+88,yy+18),name,23,INK,True)
    text(d,(xx+88,yy+53),"JSON report",18,(104,100,115))
def open_frame(t):
    im=DARK.copy();d=ImageDraw.Draw(im);brand(d,66,48,.9);text(d,(W-66,57),"OPEN SOURCE / APPLICATION SECURITY",20,GRAY,False,"rt")
    # Kinetic typography and an independently animated line of light.
    if t<3.15:
        tw(d,(W/2,300),"Security",144,WHITE,t=t,anchor="mt",delay=.15,base=(24,20,43))
        tw(d,(W/2,458),"findings.",144,WHITE,t=t,anchor="mt",delay=.62,base=(24,20,43))
        q=ease((t-.8)/1.1);d.line((W/2-295,639,W/2-295+590*q,639),fill=LAV,width=5)
    else:
        s=t-3.15
        tw(d,(W/2,290),"Into",138,WHITE,t=s,anchor="mt",delay=0,base=(24,20,43))
        tw(d,(W/2,442),"action.",156,LAV,t=s,anchor="mt",delay=.28,base=(24,20,43))
        q=out((s-.65)/.8)
        if q>0:
            text(d,(W/2,676),"Evidence. Comparison. Remediation.",29,blend((24,20,43),GRAY,q),False,"mt")
    # Three evolving slim brand strokes.
    for i in range(3):
        q=ease((t-i*.22)/.9);x=77+i*22;hh=25+i*13
        d.line((x,807,x,807+hh*q),fill=PURPLE,width=7)
    return im
def screen_frame(t):
    im=DARK.copy();d=ImageDraw.Draw(im)
    if t<12.0:
        q=t-6
        # Reveal actual website; first big wordmark then camera opens.
        if q<.85:
            brand(d,W/2-190,340,3.15,LAV,WHITE);tw(d,(W/2,520),"Meet Vulqora.",50,GRAY,t=q,anchor="mt",bold=False,base=(24,20,43))
        else:
            bcam(im,"home",q-.85,"Meet Vulqora.","01  /  EXPLORE",cut=(0,62,1348,780),key="cta",click=3.65,from_xy=(850,700),caption=("Open the workspace",2.3),zoom=.065)
    elif t<18:
        q=t-12
        m=bcam(im,"workspace",q,"Your security workspace.","01  /  EXPLORE",cut=(248,74,1080,806),key="nav",click=5.35,from_xy=(780,620),caption=("Explore the synthetic demo",.65),zoom=.03)
        # Accurate metrics lift as independent UI cards with counting.
        if 1.25<q<4.55:
            d=ImageDraw.Draw(im);p=out((q-1.25)/.55);xx=95;yy=722+40*(1-p)
            vals=[("8","Observed"),("2","New"),("1","Not observed")]
            for i,(n,l) in enumerate(vals):
                a=out((q-1.25-i*.17)/.45)
                if a<=0:continue
                x=xx+i*225; y=int(yy+22*(1-a))
                rect(d,(x,y,x+203,y+90),(249,248,253),16,outline=(214,205,244),width=2)
                text(d,(x+18,y+12),str(round(int(n)*a)),46,INK,True)
                text(d,(x+83,y+28),l,18,(93,89,111),True)
    elif t<20.7:
        q=t-18
        bcam(im,"templates",q,"Start with templates.","02  /  CREATE",cut=(0,95,1348,730),key="create",click=2.1,from_xy=(290,650),zoom=.06)
    elif t<24.1:
        q=t-20.7;name="builder-empty" if q<1.08 else "builder-filled"
        m=bcam(im,name,q,"Create your report.","02  /  CREATE",cut=(18,76,1308,740),key=None,zoom=.035)
        d=ImageDraw.Draw(im)
        if q<1.08:
            target(d,m,name,"name");cur_to(d,m,name,"name",q,.25,.85,(770,670))
        else:
            key="name" if q<1.65 else "scope" if q<2.2 else "coverage" if q<2.66 else "download"
            target(d,m,name,key);r=META[name][key];x,y=coord(m,r["cx"],r["cy"]);cursor(d,x,y,(q%0.7) if key!="download" else q-2.85)
        text(d,(W/2,841),"Name · authorised scope · coverage · observations",22,LAV,True,"mt")
    elif t<28.25:
        q=t-24.1;name="workspace" if q<1.9 else "import-current"
        m=bcam(im,name,q,"Import the current report.","03  /  IMPORT",cut=(261,151,1060,500),zoom=.04)
        d=ImageDraw.Draw(im);r=META[name]["current"];x,y=coord(m,r["cx"],r["cy"])
        if q<1.9:
            p=ease((q-.13)/1.55);filecard(d,lerp(126,x-145,p),lerp(700,y-110,p),"current.json",p);target(d,m,name,"current");cur_to(d,m,name,"current",q,.1,1.7,(300,690))
        else:
            target(d,m,name,"current");cursor(d,x,y,q-1.9);filecard(d,112,715,"current.json",1);rect(d,(423,729,598,792),(49,132,107),18);text(d,(510,744),"Imported",25,WHITE,True,"mt")
    elif t<31.65:
        q=t-28.25;name="import-current" if q<1.75 else "import-both"
        m=bcam(im,name,q,"Add a matching baseline.","04  /  COMPARE",cut=(260,151,1060,500),zoom=.04)
        d=ImageDraw.Draw(im);r=META[name]["baseline"];x,y=coord(m,r["cx"],r["cy"])
        if q<1.75:
            p=ease((q-.15)/1.35);filecard(d,lerp(120,x-145,p),lerp(690,y-110,p),"baseline.json",p);target(d,m,name,"baseline");cur_to(d,m,name,"baseline",q,.1,1.55,(300,690))
        else:
            target(d,m,name,"baseline");cursor(d,x,y,q-1.75);filecard(d,112,715,"baseline.json",1);rect(d,(423,729,598,792),(49,132,107),18);text(d,(510,744),"Imported",25,WHITE,True,"mt")
    elif t<35.8:
        q=t-31.65
        if q<2.4:
            d=ImageDraw.Draw(im);header(d,"See what changed.","04  /  COMPARE",q)
            items=[("2","New observations",(232,181,184)),("6","Persisting",(205,190,255)),("1","Not observed",(173,222,205))]
            for i,(n,label,col) in enumerate(items):
                a=out((q-i*.19)/.65)
                if a<=0:continue
                x=98+i*478;y=270+95*(1-a);rect(d,(x,y,x+448,y+355),(37,32,61),28,outline=(80,67,128),width=2)
                text(d,(x+34,y+33),str(round(int(n)*a)),148,col,True)
                text(d,(x+34,y+243),label,29,WHITE,True)
                line(d,x+34,y+308,x+34+(370*a),col,4)
            text(d,(W/2,729),"Matching scope and coverage · synthetic example",25,GRAY,False,"mt")
        else:
            q2=q-2.4
            bcam(im,"filter-new",q2,"Focus on what matters.","04  /  COMPARE",cut=(260,370,1065,550),key="status",click=.8,from_xy=(840,750),zoom=.04)
    elif t<39.8:
        q=t-35.8
        if q<.9:
            bcam(im,"filter-new",q,"Inspect the evidence.","05  /  REVIEW",cut=(260,540,1065,380),key="finding",click=.6,from_xy=(800,650))
        else:
            z=q-.9
            # Detail modal is an actual opened dialog, cropped close enough to read.
            m=bcam(im,"detail",z,"Inspect the evidence.","05  /  REVIEW",cut=(365,208,619,508),zoom=.06)
            d=ImageDraw.Draw(im);key="evidence" if z<1.35 else "guidance";target(d,m,"detail",key)
            r=META["detail"][key];cx,cy=coord(m,r["cx"],r["cy"]);cursor(d,cx,cy,-1)
    elif t<46.3:
        q=t-39.8;d=ImageDraw.Draw(im);header(d,"Reassess on your machine.","06  /  LOCAL LAB",q)
        # Real CLI commands, actual loopback lab evidence verified during build.
        p=out(q/.65);x=104;y=211+50*(1-p);ww=1392;hh=478
        rect(d,(x,y,x+ww,y+hh),(20,18,34),23,outline=(91,80,135),width=2)
        for i,col in enumerate([(234,135,145),(229,187,121),(131,200,163)]):d.ellipse((x+21+i*22,y+22,x+33+i*22,y+34),fill=col)
        text(d,(x+ww/2,y+24),"Local assessment  ·  terminal",23,GRAY,False,"mt")
        d.line((x,y+62,x+ww,y+62),fill=(62,52,88),width=2)
        lines=[(0.25,"$ python3 -m vulqora.lab",LAV),(.95,"$ python3 -m vulqora --url http://127.0.0.1:8765 --output baseline.json",WHITE),(2.05,"Saved 4 configuration observations to baseline.json",(159,221,192)),(2.8,"$ python3 -m vulqora.lab --hardened",LAV),(3.58,"$ python3 -m vulqora --url http://127.0.0.1:8765 --output current.json",WHITE),(4.68,"Saved 0 configuration observations to current.json",(159,221,192))]
        for i,(st,s,col) in enumerate(lines):
            t0=q-st
            if t0<0:continue
            n=min(len(s),int(t0*110));text(d,(x+34,y+83+i*59),s[:n],25,col,False,mono=True)
        if q>4.9:
            text(d,(W/2,738),"No account. No hosted scanning.",36,LAV,True,"mt")
        else:
            text(d,(W/2,738),"Use separate terminal sessions · local guide has every command",24,GRAY,False,"mt")
    else:
        q=t-46.3;d=ImageDraw.Draw(im)
        if q<3.7:
            tw(d,(W/2,230),"Open source.",96,WHITE,t=q,anchor="mt",base=(23,19,41))
            for i,s in enumerate(["Explore","Star","Fork","Contribute"]):
                p=out((q-.55-i*.17)/.5)
                if p<=0:continue
                x=134+i*342;y=440+52*(1-p)
                rect(d,(x,y,x+305,y+116),(40,34,66),25,outline=(100,83,174),width=2)
                text(d,(x+152,y+37),s,30,LAV,True,"mt")
            text(d,(W/2,674),"github.com/vincentayorinde/Vulqora",32,WHITE,False,"mt")
        else:
            z=q-3.7;p=out(z/.7);scale=2.9+0.12*p
            brand(d,W/2-220,330+34*(1-p),scale,LAV,WHITE)
            tw(d,(W/2,519),"Find. Fix. Verify.",55,WHITE,t=z,anchor="mt",delay=.18,base=(23,19,41))
            tw(d,(W/2,636),"github.com/vincentayorinde/Vulqora",29,LAV,t=z,anchor="mt",delay=.65,bold=False,base=(23,19,41))
    return im
def frame(t):
    im=open_frame(t) if t<6 else screen_frame(t)
    # purposeful micro-progress treatment for film continuity, not decorative dashboard counters.
    d=ImageDraw.Draw(im);d.rectangle((0,H-5,W,H),fill=(40,34,65));d.rectangle((0,H-5,int(W*t/54),H),fill=PURPLE)
    return im
def render():
    main=OUT/"tutorial-v2.mp4"
    cmd=["ffmpeg","-hide_banner","-loglevel","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",str(HERE/"film-audio.m4a"),"-map","0:v:0","-map","1:a:0","-vf","scale=1920:1080:flags=lanczos","-c:v","libx264","-preset","veryfast","-crf","27","-pix_fmt","yuv420p","-threads","4","-c:a","copy","-movflags","+faststart","-t","54",str(main)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        for i in range(54*FPS):
            t=i/FPS;im=frame(t)
            # 0.18-second scene transitions using restrained cross dissolve at major cut points.
            for cut in (6,12,18,20.7,24.1,28.25,31.65,35.8,39.8,46.3,50):
                if cut<=t<cut+.18:
                    last=frame(cut-.04);im=Image.blend(last,im,ease((t-cut)/.18));break
            proc.stdin.write(im.tobytes())
            if i%180==0:print(f"Rendered {i/FPS:.1f}s / 54s",flush=True)
    finally:proc.stdin.close()
    if proc.wait():raise RuntimeError("ffmpeg render failed")
    # Purpose-built social cut: keep complete narration thoughts; preserve score continuity using fades.
    social=OUT/"announcement-v2.mp4"
    # Intro, report workflow, review, CTA: 39.4 seconds. No interrupted phrases.
    segments=[(0,12.7),(18,35.8),(46.3,54)]
    graph=[]
    for i,(a,b) in enumerate(segments):
        graph.append(f"[0:v]trim=start={a}:end={b},setpts=PTS-STARTPTS[v{i}]")
        graph.append(f"[0:a]atrim=start={a}:end={b},asetpts=PTS-STARTPTS,afade=t=in:d=0.045,afade=t=out:st={b-a-.045}:d=0.045[a{i}]")
    graph.append("".join(f"[v{i}][a{i}]" for i in range(len(segments)))+f"concat=n={len(segments)}:v=1:a=1[v][a]")
    subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-i",str(main),"-filter_complex",";".join(graph),"-map","[v]","-map","[a]","-c:v","libx264","-preset","veryfast","-crf","27","-pix_fmt","yuv420p","-threads","4","-c:a","aac","-b:a","160k","-movflags","+faststart",str(social)],check=True)
    for name,t in [("tutorial-v2",8.8),("announcement-v2",4.4)]:
        frame(t).resize((1920,1080),Image.Resampling.LANCZOS).save(OUT/(name+"-poster.jpg"),quality=90,optimize=True)
    print("Films ready.",flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--preview",type=float);p.add_argument("--out",default="/tmp/vulqora-film-preview.jpg");a=p.parse_args()
    if a.preview is not None:frame(a.preview).save(a.out,quality=91)
    else:render()
