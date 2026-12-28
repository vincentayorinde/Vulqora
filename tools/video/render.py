#!/usr/bin/env python3
"""Render the original Vulqora product films. Requires Pillow and FFmpeg.
No external services, footage, music, or proprietary animation plugins.
"""
import argparse, math, os, subprocess, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
CAP = Path(__file__).parent / "captures"
OUT = ROOT / "docs" / "media"
W,H,FPS = 1920,1080,24
PAPER="#f6f5f1"; INK="#23222a"; MUTED="#676570"; VIOLET="#6952cf"
DARK="#1e1d29"; WHITE="#ffffff"; LIGHT="#d8d2ff"; PALE="#e6e0fa"
FONTDIR=Path(os.environ.get("VULQORA_FONT_DIR","/usr/share/fonts/truetype/artifacts/inter"))
def font(n, bold=False, mono=False):
    candidates = [Path("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf")] if mono else [
        FONTDIR / ("Inter_700Bold.ttf" if bold else "Inter_400Regular.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")]
    for p in candidates:
        if p.exists(): return ImageFont.truetype(str(p),n)
    return ImageFont.load_default(size=n)

def block(d, txt, xy, n, colour, maxwidth, bold=False, linegap=12, mono=False):
    f=font(n,bold,mono); x,y=xy
    for para in txt.split("\n"):
        lines=[]; s=""
        if not para: lines=[""]
        else:
            for word in para.split():
                a=(s+" "+word).strip()
                if s and d.textlength(a,font=f)>maxwidth: lines.append(s); s=word
                else:s=a
            if s:lines.append(s)
        for line in lines:
            d.text((x,y),line,font=f,fill=colour,anchor="lt")
            y+=n+linegap
    return y

def mark(d,x,y,scale=1,colour=VIOLET):
    # Three original slanted bars echo the Vulqora website mark.
    for i,hh in enumerate((21,36,50)):
        xx=x+i*17*scale
        d.polygon([(xx,y),(xx+10*scale,y),(xx+10*scale,y+hh*scale),(xx,y+(hh-9)*scale)],fill=colour)
def brand(d,dark=False,x=90,y=66):
    mark(d,x,y+4,.83,LIGHT if dark else VIOLET)
    d.text((x+55,y),"vulqora.",font=font(38,True),fill=WHITE if dark else INK,anchor="lt")

def background(dark=False):
    im=Image.new("RGB",(W,H),DARK if dark else PAPER)
    d=ImageDraw.Draw(im)
    # Very restrained architectural grid; avoids busy cyber imagery.
    col="#2b2939" if dark else "#eeece7"
    for x in range(1000,2000,104):d.line((x,0,x,H),fill=col,width=1)
    for y in range(0,H,104):d.line((1000,y,W,y),fill=col,width=1)
    return im

def screen(name,crop, w,h):
    im=Image.open(CAP/(name+".jpg")).convert("RGB")
    if crop: im=im.crop(crop)
    im.thumbnail((w,h),Image.Resampling.LANCZOS)
    # Scale up a genuine UI capture when cropped to a small area.
    factor=min(w/im.width,h/im.height)
    if factor>1.02:im=im.resize((round(im.width*factor),round(im.height*factor)),Image.Resampling.LANCZOS)
    return im

# Each scene pairs editorial text with an actual product screenshot or exact commands.
# Duration in seconds, chapter label, heading, explanation, capture/crop, focus bounds.
TUTORIAL=[
 (6,"INTRODUCTION","Find. Fix.\nVerify.","A practical guide to open-source application security.", "home",None,None),
 (9,"01 / EXPLORE","Open the\nworkspace.","Select Explore workspace. The synthetic demo is ready to use — no account or setup.", "workspace",None,None),
 (9,"02 / UNDERSTAND","See what\nchanged.","The sample shows 8 observations, 2 new and 1 no longer observed. Compare evidence, not just counts.", "workspace",(240,220,1315,870),None),
 (9,"03 / DOWNLOAD","Start with\nbetter evidence.","Download the baseline and current JSON templates. Use the findings register or worksheet to organise your assessment.", "templates",(0,150,1348,926),None),
 (10,"04 / CREATE","Build a\nreport.","Open Create a report. Add the assessment name, authorised scope, coverage and findings. Mark partial coverage as incomplete.", "templates",(0,0,1348,570),None),
 (10,"05 / COMPARE","Import both\nassessments.","Import current first, then baseline. Match declared scope and coverage. Keep finding identifiers stable.", "workspace",(245,100,1325,565),None),
 (10,"06 / REVIEW","Read the\nevidence.","Filter by severity or status. Open a finding to review its evidence and remediation guidance. Not observed does not mean fixed.", "detail",(365,205,1010,735),None),
 (11,"07 / LOCAL SETUP","Run on your machine.","Install Git and Python 3.11+. Use Terminal A to serve the static workspace. Open the URL in your browser.","terminal",
    [("TERMINAL A","git clone https://github.com/vincentayorinde/Vulqora.git\ncd Vulqora\npython3 -m http.server 8000 --bind 127.0.0.1 --directory docs"),("BROWSER","http://127.0.0.1:8000/workspace.html")],None),
 (10,"08 / BASELINE","Create a local baseline.","Run the included lab in Terminal B. Leave it running, then use Terminal C to check the four header-presence controls.","terminal",
    [("TERMINAL B","python3 -m vulqora.lab"),("TERMINAL C","python3 -m vulqora --url http://127.0.0.1:8765 --output baseline.json"),("EXPECTED","4 configuration observations · baseline.json")],None),
 (11,"09 / REASSESS","Check the change.","Stop the lab with Ctrl+C in Terminal B. Restart hardened, then run the checker again. Import current.json and baseline.json.","terminal",
    [("TERMINAL B","python3 -m vulqora.lab --hardened"),("TERMINAL C","python3 -m vulqora --url http://127.0.0.1:8765 --output current.json"),("EXPECTED","0 current · 4 not observed · not proof of complete security")],None),
 (7,"OPEN SOURCE","Make security\nmore accessible.","Explore the demo. Report an issue. Star, fork or contribute on GitHub.", "outro",None,None),
]
TRAILER=[
 (4,"OPEN-SOURCE APPLICATION SECURITY","Security findings.\nMade clearer.","Meet Vulqora.", "home",None,None),
 (5,"COMPARE","See what\nchanged.","Compare current and baseline assessments. Prioritise the evidence.", "workspace",(240,190,1315,906),None),
 (5,"CREATE","Start with\nbetter evidence.","Download editable templates and build compatible reports.", "templates",(0,130,1348,926),None),
 (5,"REVIEW","From finding\nto next step.","Read evidence, remediation guidance and assessment changes.", "detail",(365,205,1010,735),None),
 (5,"RUN LOCALLY","Your machine.\nYour reports.","Try the included local header-checking lab. Hosted workspace reviews reports, not websites.", "guide",None,None),
 (5,"APACHE 2.0 / OPEN SOURCE","Explore. Star.\nContribute.","Built for developers, security teams and everyone learning application security.", "outro",None,None),
]

def compose(scene, i, title, total):
    duration,label,heading,desc,element,crop,_=scene
    dark=element in ("terminal","outro")
    im=background(dark); d=ImageDraw.Draw(im)
    brand(d,dark)
    d.text((1830,84),title,font=font(26),fill=LIGHT if dark else MUTED,anchor="rt")
    d.line((90,145,1830,145),fill="#464353" if dark else "#dedbd5",width=2)
    accent=LIGHT if dark else VIOLET
    fg=WHITE if dark else INK
    subtle="#d0cddd" if dark else MUTED
    # Actual screenshot or terminal cards.
    d.text((90,226),label,font=font(26,True),fill=accent,anchor="lt")
    if element=="outro":
        y=block(d,heading,(90,320),104,fg,1480,True,12)
        block(d,desc,(96,y+36),39,subtle,1300,linegap=16)
        d.rounded_rectangle((96,795,1125,888),radius=17,fill="#383447")
        d.text((130,824),"github.com/vincentayorinde/Vulqora",font=font(36,True),fill=WHITE,anchor="lt")
        d.text((96,920),"vincentayorinde.github.io/Vulqora/",font=font(30),fill=LIGHT,anchor="lt")
        mark(d,1490,340,5.6,LIGHT)
        return im
    if element=="terminal":
        y=block(d,heading,(90,292),74,fg,1750,True,8)
        y=block(d,desc,(92,y+18),32,subtle,1720,linegap=13)
        top=max(y+28,490)
        for ix,(tag,cmd) in enumerate(crop):
            f=font(33 if tag=="EXPECTED" else 29,mono=tag!="EXPECTED")
            lines=cmd.split("\n")
            # Long exact command wraps visually only, not changed.
            yy=top+53
            texts=[]
            for line in lines:
                if d.textlength(line,font=f)>1660:
                    # All commands currently fit; if not, resize.
                    f=font(26,mono=tag!="EXPECTED")
                texts.append(line)
            height=68+len(lines)*43
            d.rounded_rectangle((90,top,1830,top+height),radius=14,fill="#2c2a38",outline="#464353",width=2)
            d.text((120,top+18),tag,font=font(22,True),fill=accent,anchor="lt")
            for line in texts:
                d.text((120,yy),line,font=f,fill=fg,anchor="lt"); yy+=43
            top+=height+17
        return im
    y=block(d,heading,(90,318),78,fg,705,True,8)
    block(d,desc,(93,y+44),37,subtle,660,linegap=16)
    # browser frame, image centred without distortion
    bx,by,bw,bh=810,200,1020,740
    d.rounded_rectangle((bx+10,by+14,bx+bw+10,by+bh+14),radius=23,fill="#e0ddd5")
    d.rounded_rectangle((bx,by,bx+bw,by+bh),radius=23,fill=WHITE,outline="#d9d6ce",width=2)
    d.rounded_rectangle((bx+1,by+1,bx+bw-1,by+54),radius=18,fill="#eeece8")
    for j in range(3): d.ellipse((bx+24+j*23,by+22,bx+34+j*23,by+32),fill="#b6b1b2")
    d.text((bx+bw//2,by+27),"Vulqora · Product interface",font=font(21),fill=MUTED,anchor="mm")
    cap=screen(element,crop,bw-26,bh-73)
    px=bx+(bw-cap.width)//2; py=by+56+(bh-56-cap.height)//2
    im.paste(cap,(px,py))
    # bottom note distinguishes the recorded capture from assessment results
    d=ImageDraw.Draw(im)
    d.text((bx+3,970),"Recorded product interface · synthetic data where shown",font=font(23),fill=MUTED,anchor="lt")
    return im

def poster(im,filename):
    im.save(filename,quality=91,optimize=True)

def render(name, scenes):
    OUT.mkdir(parents=True,exist_ok=True)
    title="PRODUCT WALKTHROUGH" if name=="tutorial" else "PRODUCT INTRODUCTION"
    total=sum(s[0] for s in scenes)
    # Encode each scene independently; smooth eased drift and crossfade without external dependencies.
    with tempfile.TemporaryDirectory(prefix="vulqora-film-") as tmp:
        tmp=Path(tmp); clips=[]
        for i,s in enumerate(scenes):
            im=compose(s,i,title,total)
            if i==0:poster(im,OUT/(name+"-poster.jpg"))
            master=tmp/("%02d.png"%i); im.save(master)
            clip=tmp/("%02d.mp4"%i); clips.append(clip)
            duration=s[0]; n=int(duration*FPS)
            # Motion is an eased, subtle dolly. Progress animation and gentle fade in/out.
            # 1920x1080 output; supersample first to eliminate zoom jitter.
            # Keep titles within safe margins and terminal commands fully visible.
            z="1+0.010*(1-cos(PI*on/"+str(n-1)+"))/2"
            vf=f"scale=3840:2160,zoompan=z='{z}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={n}:s={W}x{H}:fps={FPS},fade=t=in:st=0:d=0.22,fade=t=out:st={duration-0.18}:d=0.18"
            if s[3] and s[4]!="terminal":
                pass
            subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-threads","2","-i",str(master),
                 "-vf",vf,"-frames:v",str(n),"-c:v","libx264","-threads","2","-preset","fast","-crf","29",
                 "-pix_fmt","yuv420p","-movflags","+faststart",str(clip)],check=True)
            print(f"{name}: {i+1}/{len(scenes)} {s[1]}",flush=True)
        listing=tmp/"concat.txt"; listing.write_text("".join("file '"+str(p)+"'\n" for p in clips))
        subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","concat","-safe","0","-i",str(listing),"-c","copy","-movflags","+faststart",str(OUT/(name+".mp4"))],check=True)
    def ts(sec):
        return f"{int(sec//3600):02d}:{int(sec//60)%60:02d}:{int(sec)%60:02d}.000"
    start=0; subtitles=["WEBVTT",""]
    for duration,label,heading,desc,element,crop,_ in scenes:
        subtitles.extend([f"{ts(start)} --> {ts(start+duration)}",heading.replace("\n"," ")+". "+desc,""])
        start+=duration
    (OUT/(name+".vtt")).write_text("\n".join(subtitles)+"\n")
    print(f"Created {name}.mp4: {total}s",flush=True)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--film",choices=["tutorial","announcement","both"],default="both")
    args=p.parse_args()
    if args.film in ("announcement","both"):render("announcement",TRAILER)
    if args.film in ("tutorial","both"):render("tutorial",TUTORIAL)
