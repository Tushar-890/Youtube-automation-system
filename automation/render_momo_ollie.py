"""BrambleBop Momo & Ollie: animated Hindi vertical cartoon.
Hand-drawn vector-style characters with movement, gestures, expressions and scene blocking.
Free Edge TTS + Pillow + FFmpeg; no paid generation service.
"""
import argparse, asyncio, math, subprocess, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import edge_tts

W,H,FPS=720,1280,18
LINES=[
("Narrator","सुबह-सुबह मोमो अपने रंग-बिरंगे बगीचे में नई पतंग लेकर आई।","hi-IN-SwaraNeural","momo"),
("Momo","वाह! आज मेरी पतंग सबसे ऊँची उड़ेगी!","hi-IN-SwaraNeural","momo"),
("Narrator","तभी एक शरारती हवा का झोंका आया और पतंग दूर उड़ने लगी।","hi-IN-MadhurNeural","kite"),
("Momo","अरे! मेरी पतंग! कोई मेरी मदद करो!","hi-IN-SwaraNeural","kite"),
("Narrator","पास के पेड़ पर ओली उल्लू आराम कर रहा था। उसने मोमो की आवाज़ सुनी।","hi-IN-MadhurNeural","ollie"),
("Ollie","रुको मोमो! मैं आसमान से देखकर आता हूँ!","hi-IN-MadhurNeural","flight"),
("Narrator","ओली ने अपने पंख फैलाए और नीले आसमान में उड़ चला। वह पतंग के पीछे-पीछे गया।","hi-IN-MadhurNeural","flight"),
("Ollie","पतंग उस बड़े पेड़ की डाल में फँसी है!","hi-IN-MadhurNeural","tree"),
("Narrator","तभी वहाँ गोलू भालू आया। उसने एक मजबूत सीढ़ी उठाई।","hi-IN-MadhurNeural","golu"),
("Golu","दोस्तों, मैं आ गया! चलो मिलकर पतंग उतारते हैं!","hi-IN-MadhurNeural","golu"),
("Narrator","गोलू ने सीढ़ी पकड़ी, ओली ने रास्ता दिखाया और मोमो ने पतंग की डोर खींची।","hi-IN-MadhurNeural","rescue"),
("Momo","येय! मेरी पतंग वापस मिल गई!","hi-IN-SwaraNeural","rescue"),
("Narrator","तीनों दोस्त हँस पड़े। मिलकर काम करने से मुश्किल काम भी आसान हो जाता है!","hi-IN-MadhurNeural","end"),
]
def font(size):
    for p in ["/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf","/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        if Path(p).exists(): return ImageFont.truetype(p,size)
    return ImageFont.load_default()
FONTS={s:font(s) for s in (23,25,27,30,34,40)}
def rr(d,b,r,fill,outline=None,w=2): d.rounded_rectangle(b,radius=r,fill=fill,outline=outline,width=w)
def character(d,kind,x,ground,s=1.0,phase=0.0,speaking=False,action="idle"):
    bob=math.sin(phase*2*math.pi)*7
    if action=="jump": bob-=abs(math.sin(phase*math.pi))*52
    if action=="fly": bob-=95+abs(math.sin(phase*math.pi*2))*25
    y=ground+bob
    walk=math.sin(phase*2*math.pi)
    fur=(239,119,49); dark=(125,58,29); cream=(255,225,190)
    if kind=="Golu":
        brown=(151,103,66); dark=(83,55,37); cream=(245,218,174)
        d.ellipse((x-85*s,y-165*s,x+85*s,y+8*s),fill=brown,outline=dark,width=4)
        d.ellipse((x-55*s,y-145*s,x+55*s,y-25*s),fill=cream)
        for side in (-1,1):
            fx=x+side*42*s
            d.line((fx,y-12*s,fx+side*8*s,y+40*s),fill=dark,width=12)
            d.ellipse((fx-20*s,y+30*s,fx+20*s,y+52*s),fill=dark)
        arm=math.sin(phase*2*math.pi)*18
        for side in (-1,1):
            d.line((x+side*68*s,y-125*s,x+side*(105+arm/4)*s,y-65*s,x+side*(115+arm/3)*s,y-25*s),fill=brown,width=max(12,int(25*s)))
        d.ellipse((x-90*s,y-330*s,x+90*s,y-150*s),fill=brown,outline=dark,width=4)
        d.ellipse((x-60*s,y-285*s,x-8*s,y-230*s),fill=(255,255,245),outline=dark,width=3)
        d.ellipse((x+8*s,y-285*s,x+60*s,y-230*s),fill=(255,255,245),outline=dark,width=3)
        for ex in (x-34*s,x+34*s): d.ellipse((ex-7*s,y-275*s,ex+7*s,y-248*s),fill=(35,30,25))
        d.ellipse((x-13*s,y-225*s,x+13*s,y-207*s),fill=(45,35,30))
        if speaking: d.ellipse((x-12*s,y-195*s,x+12*s,y-174*s),fill=(85,35,30))
        else: d.arc((x-18*s,y-200*s,x+18*s,y-175*s),0,180,fill=dark,width=3)
    elif kind=="Momo":
        # fluffy tail, body, swinging arms and stepping feet
        d.ellipse((x+35*s,y-145*s,x+190*s,y-45*s),fill=fur,outline=dark,width=4)
        d.ellipse((x+135*s,y-125*s,x+195*s,y-55*s),fill=cream,outline=dark,width=2)
        rr(d,(x-68*s,y-178*s,x+68*s,y+4*s),38*s,fur,dark,4)
        d.ellipse((x-43*s,y-160*s,x+43*s,y-62*s),fill=cream)
        # feet move opposite each other while walking
        for side in (-1,1):
            lift=max(0,walk*side)*22*s
            fx=x+side*36*s
            d.line((fx,y-10*s,fx+side*walk*13*s,y+45*s-lift),fill=dark,width=max(7,int(12*s)))
            d.ellipse((fx-17*s+side*walk*13*s,y+32*s-lift,fx+19*s+side*walk*13*s,y+53*s-lift),fill=(255,220,180),outline=dark,width=2)
        # arms wave, reach or hang
        arm=math.sin(phase*2*math.pi+0.8)*22
        for side in (-1,1):
            shoulder=(x+side*57*s,y-135*s)
            if action in ("reach","catch") and side==1:
                elbow=(x+side*105*s,y-220*s); hand=(x+side*145*s,y-265*s)
            elif action=="wave":
                elbow=(x+side*95*s,y-190*s+arm); hand=(x+side*110*s,y-250*s+arm)
            else:
                elbow=(x+side*92*s,y-95*s+arm); hand=(x+side*102*s,y-55*s+arm)
            d.line((shoulder,elbow,hand),fill=fur,width=max(10,int(22*s)),joint="curve")
            d.ellipse((hand[0]-12*s,hand[1]-12*s,hand[0]+12*s,hand[1]+12*s),fill=cream,outline=dark,width=2)
        # head and ears
        d.polygon([(x-70*s,y-250*s),(x-98*s,y-390*s),(x-8*s,y-310*s)],fill=fur,outline=dark)
        d.polygon([(x+8*s,y-310*s),(x+98*s,y-390*s),(x+70*s,y-250*s)],fill=fur,outline=dark)
        d.polygon([(x-72*s,y-285*s),(x-80*s,y-355*s),(x-30*s,y-300*s)],fill=(255,190,170))
        d.polygon([(x+30*s,y-300*s),(x+80*s,y-355*s),(x+72*s,y-285*s)],fill=(255,190,170))
        d.ellipse((x-87*s,y-330*s,x+87*s,y-160*s),fill=fur,outline=dark,width=4)
        d.ellipse((x-59*s,y-270*s,x+59*s,y-185*s),fill=cream)
        blink=(int(phase*8)%17==0)
        for ex in (x-33*s,x+33*s):
            if blink: d.line((ex-9*s,y-285*s,ex+9*s,y-285*s),fill=dark,width=4)
            else:
                d.ellipse((ex-10*s,y-298*s,ex+10*s,y-270*s),fill=(255,255,255))
                d.ellipse((ex-5*s,y-291*s,ex+6*s,y-274*s),fill=(38,40,48))
                d.ellipse((ex-3*s,y-289*s,ex,y-284*s),fill="white")
        d.ellipse((x-11*s,y-245*s,x+11*s,y-230*s),fill=(70,35,35))
        if speaking: d.ellipse((x-14*s,y-222*s,x+14*s,y-194*s),fill=(105,35,45),outline=dark,width=2)
        else: d.arc((x-22*s,y-225*s,x+22*s,y-195*s),5,175,fill=dark,width=3)
        # tiny cheek blush
        d.ellipse((x-67*s,y-235*s,x-43*s,y-220*s),fill=(247,160,145))
        d.ellipse((x+43*s,y-235*s,x+67*s,y-220*s),fill=(247,160,145))
    else:
        brown=(139,91,60); dark=(70,43,31); belly=(242,225,194)
        wing=math.sin(phase*2*math.pi)*28
        # feet and round body
        d.ellipse((x-75*s,y-185*s,x+75*s,y+8*s),fill=brown,outline=dark,width=4)
        d.ellipse((x-49*s,y-150*s,x+49*s,y-28*s),fill=belly)
        for side in (-1,1):
            fx=x+side*37*s
            d.line((fx,y-3*s,fx+side*10*s,y+39*s),fill=(235,164,38),width=9)
        # flapping wings
        for side in (-1,1):
            d.ellipse((x+side*48*s-28*s,y-155*s-wing,x+side*48*s+30*s,y-35*s+wing),fill=(116,72,50),outline=dark,width=3)
        # head and ear tufts
        d.ellipse((x-88*s,y-335*s,x+88*s,y-155*s),fill=brown,outline=dark,width=4)
        d.polygon([(x-65*s,y-300*s),(x-92*s,y-380*s),(x-15*s,y-330*s)],fill=brown,outline=dark)
        d.polygon([(x+15*s,y-330*s),(x+92*s,y-380*s),(x+65*s,y-300*s)],fill=brown,outline=dark)
        d.ellipse((x-60*s,y-280*s,x+60*s,y-180*s),fill=belly)
        for ex in (x-32*s,x+32*s):
            d.ellipse((ex-25*s,y-290*s,ex+25*s,y-238*s),fill=(255,255,245),outline=dark,width=3)
            d.ellipse((ex-8*s,y-279*s,ex+8*s,y-250*s),fill=(30,25,20))
            d.ellipse((ex-4*s,y-277*s,ex+1*s,y-270*s),fill="white")
        # expressive grumpy eyebrows soften during reassuring line
        brow_y=-300 if not speaking else -305
        d.line((x-58*s,y+brow_y*s,x-8*s,y+(brow_y+13)*s),fill=dark,width=7)
        d.line((x+8*s,y+(brow_y+13)*s,x+58*s,y+brow_y*s),fill=dark,width=7)
        d.polygon([(x-13*s,y-230*s),(x+13*s,y-230*s),(x,y-210*s)],fill=(245,166,35),outline=dark)
        if speaking: d.ellipse((x-12*s,y-204*s,x+12*s,y-180*s),fill=(75,30,25))
        else: d.arc((x-14*s,y-202*s,x+14*s,y-181*s),0,180,fill=dark,width=3)
def balloon(d,x,y,phase,scale=1):
    sway=math.sin(phase*2*math.pi)*10
    x+=sway
    d.line((x,y+40*scale,x-15*scale,y+170*scale),fill=(70,65,75),width=3)
    d.ellipse((x-43*scale,y-48*scale,x+43*scale,y+48*scale),fill=(236,43,60),outline=(145,20,35),width=4)
    d.ellipse((x-23*scale,y-32*scale,x-7*scale,y-15*scale),fill=(255,180,185))
    d.polygon([(x-9*scale,y+45*scale),(x+9*scale,y+45*scale),(x,y+60*scale)],fill=(190,30,45))
def background(d,scene,phase):
    d.rectangle((0,0,W,H),fill=(137,211,249))
    # drifting clouds
    for cx,cy,r in [(110,190,1),(480,270,.8),(650,130,.6)]:
        xx=(cx+int(18*math.sin(phase*2*math.pi)))%760
        d.ellipse((xx-65*r,cy-20*r,xx+10*r,cy+28*r),fill=(255,255,255))
        d.ellipse((xx-20*r,cy-48*r,xx+55*r,cy+28*r),fill=(255,255,255))
        d.ellipse((xx+20*r,cy-20*r,xx+85*r,cy+28*r),fill=(255,255,255))
    d.ellipse((535,65,655,185),fill=(255,224,100))
    # distant rolling hills
    d.ellipse((-180,520,450,1060),fill=(135,202,130))
    d.ellipse((280,490,900,1060),fill=(105,190,116))
    d.rectangle((0,820,W,H),fill=(105,184,91))
    # garden path with perspective
    d.polygon([(250,1280),(475,1280),(420,820),(320,820)],fill=(220,194,145))
    # tree on left, leafy canopy
    d.rectangle((25,400,95,880),fill=(123,78,48))
    for bx,by,br in [(45,370,100),(120,420,90),(10,470,80),(120,320,75)]:
        d.ellipse((bx-br/2,by-br/2,bx+br/2,by+br/2),fill=(54,145,78),outline=(43,120,67),width=3)
    # bushes and flowers
    for x in range(20,710,85):
        d.ellipse((x,825,x+78,915),fill=(57,145,75))
        d.ellipse((x+27,850,x+42,865),fill=(255,220,75))
        d.ellipse((x+23,862,x+47,886),fill=(255,240,180))
    # butterflies
    fx=130+int(30*math.sin(phase*2*math.pi))
    d.ellipse((fx-13,630,fx,648),fill=(255,180,80)); d.ellipse((fx,630,fx+13,648),fill=(255,180,80))
    d.line((fx,640,fx,660),fill=(55,55,55),width=2)
def frame(path,speaker,scene,caption,p,mouth):
    im=Image.new("RGB",(W,H)); d=ImageDraw.Draw(im)
    background(d,scene,p)
    if scene in ("kite","flight","tree","golu","rescue","end"):
        if scene=="kite": kx=350+int(280*p); ky=430-int(190*p)
        elif scene=="flight": kx=570-int(110*p); ky=210+int(60*math.sin(p*math.pi))
        else: kx=570; ky=260
        d.polygon([(kx,ky-48),(kx+38,ky),(kx,ky+48),(kx-38,ky)],fill=(255,80,105),outline=(125,40,65))
        d.line((kx,ky-48,kx,ky+48),fill=(255,235,190),width=3)
        d.line((kx-38,ky,kx+38,ky),fill=(255,235,190),width=3)
        for n in range(5):
            tx=kx+int(24*math.sin(p*7+n)); ty=ky+60+n*27
            d.ellipse((tx-5,ty-5,tx+5,ty+5),fill=[(255,220,75),(80,190,235),(255,255,255)][n%3])
    mx=190; mg=875; ox=520; og=875; gx=520; gg=875
    show_momo=True; show_ollie=scene in ("ollie","flight","tree","golu","rescue","end")
    show_golu=scene in ("golu","rescue","end")
    ma="idle"; oa="idle"; ga="idle"
    if scene=="momo":
        mx=220+int(18*math.sin(p*2*math.pi)); ma="wave" if speaker=="Momo" else "idle"
        d.line((mx+80,650,360,420),fill=(65,65,75),width=3)
    elif scene=="kite":
        mx=205+int(70*p); ma="reach"
        d.line((mx+65,655,350+int(280*p),430-int(190*p)),fill=(70,65,75),width=3)
        for n in range(6):
            xx=100+n*23+int(18*math.sin(p*9+n)); yy=400+n*45
            d.arc((xx,yy,xx+40,yy+22),190,330,fill=(255,255,255),width=4)
    elif scene=="ollie":
        mx=225; ox=535; oa="wave"
    elif scene=="flight":
        mx=185; ox=360+int(160*p); og=520-int(260*math.sin(p*math.pi/2)); oa="fly"
        for n in range(7):
            yy=300+n*55; xx=(int(40+n*93-260*p))%700
            d.line((xx,yy,xx+70,yy-18),fill=(245,255,255),width=5)
    elif scene=="tree":
        mx=190; ox=500; og=620; oa="point"
    elif scene=="golu":
        mx=185; ox=520; gx=430; ga="wave"
    elif scene=="rescue":
        mx=235; ox=480; gx=625; ga="hold"; oa="point"; ma="reach"
        d.line((gx-40,880,570,360),fill=(145,91,49),width=13)
        d.line((gx+20,880,630,360),fill=(145,91,49),width=13)
        for n in range(6):
            yy=820-n*80
            d.line((gx-30+n*13,yy,gx+22+n*13,yy-2),fill=(235,192,115),width=8)
    elif scene=="end":
        mx=235; ox=430; gx=605; ma=oa=ga="jump"
    if show_momo: d.ellipse((mx-80,875,mx+80,905),fill=(75,145,78))
    if show_ollie and scene!="flight": d.ellipse((ox-70,875,ox+70,905),fill=(75,145,78))
    if show_golu: d.ellipse((gx-85,875,gx+85,905),fill=(75,145,78))
    if show_momo: character(d,"Momo",mx,mg,1.0,p,mouth and speaker=="Momo",ma)
    if show_ollie: character(d,"Ollie",ox,og,.92,p,mouth and speaker=="Ollie",oa)
    if show_golu: character(d,"Golu",gx,gg,1.05,p,mouth and speaker=="Golu",ga)
    rr(d,(24,24,696,105),22,(255,255,255),(72,103,138),3)
    d.text((48,43),"मोमो और दोस्तों की पतंग बचाओ!",font=FONTS[30],fill=(48,64,100))
    rr(d,(26,1030,694,1245),30,(255,255,255),(65,96,132),4)
    label={"Momo":"मोमो 🦊","Ollie":"ओली 🦉","Golu":"गोलू 🐻","Narrator":"कहानी सुनिए"}.get(speaker,"कहानी सुनिए")
    d.text((52,1050),label,font=FONTS[25],fill=(118,65,145))
    words=caption.split(); rows=[]; row=""
    for word in words:
        trial=(row+" "+word).strip()
        if d.textbbox((0,0),trial,font=FONTS[30])[2]>610 and row:
            rows.append(row); row=word
        else: row=trial
    if row: rows.append(row)
    for j,line in enumerate(rows[:3]): d.text((52,1092+j*42),line,font=FONTS[30],fill=(38,48,68))
    im.save(path)
async def tts(text,path,voice):
    last=None
    for attempt in range(4):
        try:
            await edge_tts.Communicate(text,voice,rate="-3%",volume="+0%").save(str(path))
            if path.exists() and path.stat().st_size>1000: return
        except Exception as e: last=e
        await asyncio.sleep(2+attempt*3)
    raise RuntimeError(f"Edge TTS failed: {last}")
def run(cmd): subprocess.run(cmd,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--output",required=True); a=ap.parse_args()
    out=Path(a.output); out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        td=Path(t); clips=[]
        for i,(speaker,line,voice,scene) in enumerate(LINES):
            audio=td/f"line{i}.mp3"; asyncio.run(tts(line,audio,voice))
            dur=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=nw=1:nk=1",str(audio)],text=True).strip())+0.65
            frames=td/f"frames{i}"; frames.mkdir()
            count=max(1,int(dur*FPS))
            for k in range(count):
                p=k/max(1,count-1)
                frame(frames/f"{k:05d}.png",speaker,scene,line,p,(k//4)%2==0 and speaker!="Narrator")
            silent=td/f"silent{i}.mp4"
            run(["ffmpeg","-y","-framerate",str(FPS),"-i",str(frames/"%05d.png"),"-c:v","libx264","-preset","veryfast","-pix_fmt","yuv420p",str(silent)])
            clip=td/f"clip{i}.mp4"
            run(["ffmpeg","-y","-i",str(silent),"-i",str(audio),"-c:v","copy","-c:a","aac","-b:a","160k","-shortest",str(clip)])
            clips.append(clip)
        concat=td/"list.txt"; concat.write_text("".join(f"file '{p.as_posix()}'\n" for p in clips),encoding="utf-8")
        # Soft original two-tone ambience; keep dialogue clearly in front.
        run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(concat),"-f","lavfi","-i","sine=frequency=330:sample_rate=44100","-filter_complex","[1:a]volume=0.012[bg];[0:a][bg]amix=inputs=2:duration=first:dropout_transition=2[a]","-map","0:v","-map","[a]","-vf","scale=1080:1920:flags=lanczos","-r","30","-c:v","libx264","-preset","medium","-crf","18","-c:a","aac","-b:a","160k","-movflags","+faststart",str(out)])
    print(f"VIDEO_CREATED={out}")
if __name__=="__main__": main()
