"""BrambleBop Momo & Ollie vertical limited-animation renderer.
Uses free Edge TTS Hindi voices and Pillow/FFmpeg; no AI video generator.
"""
import argparse, asyncio, math, subprocess, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import edge_tts

W,H,FPS=720,1280,12
LINES=[
("Narrator","एक हरे-भरे बगीचे में मोमो नाम की नन्ही लोमड़ी खेल रही थी।","hi-IN-SwaraNeural","garden"),
("Momo","अरे वाह! मेरा लाल गुब्बारा कितना सुंदर है!","hi-IN-SwaraNeural","garden"),
("Narrator","तभी अचानक तेज़ हवा चली और गुब्बारा उड़ गया!","hi-IN-MadhurNeural","fly"),
("Momo","अरे नहीं! मेरा गुब्बारा! ओली! मेरी मदद करो!","hi-IN-SwaraNeural","fly"),
("Ollie","अरे-अरे, घबराओ मत। मैं हूँ ना!","hi-IN-MadhurNeural","help"),
("Narrator","ओली ने आसमान देखा और मोमो को गुब्बारे तक पहुँचने का रास्ता दिखाया।","hi-IN-MadhurNeural","help"),
("Ollie","अब धीरे से... पकड़ लिया!","hi-IN-MadhurNeural","catch"),
("Momo","येय! धन्यवाद ओली!","hi-IN-SwaraNeural","catch"),
("Narrator","उस दिन मोमो ने सीखा—मुश्किल समय में दोस्त हमेशा मदद करते हैं!","hi-IN-MadhurNeural","end"),
]
def font(size):
    for p in ["/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf","/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        if Path(p).exists(): return ImageFont.truetype(p,size)
    return ImageFont.load_default()
def rr(d,box,r,fill,outline=None,w=2): d.rounded_rectangle(box,radius=r,fill=fill,outline=outline,width=w)
def character(d,kind,x,y,scale=1,mouth=False):
    s=scale
    if kind=="Momo":
        fur=(239,119,49); cream=(255,224,190)
        # fox ears and body
        d.polygon([(x-72*s,y-245*s),(x-92*s,y-390*s),(x-5*s,y-300*s)],fill=fur,outline=(120,55,25))
        d.polygon([(x+5*s,y-300*s),(x+92*s,y-390*s),(x+72*s,y-245*s)],fill=fur,outline=(120,55,25))
        d.ellipse((x-85*s,y-325*s,x+85*s,y-165*s),fill=fur,outline=(120,55,25),width=max(2,int(4*s)))
        d.ellipse((x-55*s,y-270*s,x+55*s,y-190*s),fill=cream)
        for ex in [x-32*s,x+32*s]:
            d.ellipse((ex-8*s,y-290*s,ex+8*s,y-270*s),fill=(35,35,45))
        d.ellipse((x-10*s,y-242*s,x+10*s,y-228*s),fill=(45,35,35))
        if mouth: d.ellipse((x-13*s,y-220*s,x+13*s,y-193*s),fill=(100,35,35))
        else: d.arc((x-22*s,y-225*s,x+22*s,y-195*s),5,175,fill=(90,35,35),width=3)
        rr(d,(x-68*s,y-170*s,x+68*s,y+3*s),35*s,(238,119,49),(120,55,25),3)
        d.ellipse((x+38*s,y-110*s,x+180*s,y-35*s),fill=fur,outline=(120,55,25),width=3)
        d.ellipse((x+135*s,y-100*s,x+185*s,y-48*s),fill=cream)
        d.line((x-35*s,y-10*s,x-40*s,y+45*s),fill=(90,55,40),width=13)
        d.line((x+35*s,y-10*s,x+40*s,y+45*s),fill=(90,55,40),width=13)
    else:
        brown=(139,91,60); belly=(241,223,190)
        d.polygon([(x-68*s,y-245*s),(x-85*s,y-355*s),(x-10*s,y-290*s)],fill=brown,outline=(65,40,30))
        d.polygon([(x+10*s,y-290*s),(x+85*s,y-355*s),(x+68*s,y-245*s)],fill=brown,outline=(65,40,30))
        d.ellipse((x-82*s,y-320*s,x+82*s,y-155*s),fill=brown,outline=(65,40,30),width=4)
        d.ellipse((x-57*s,y-270*s,x+57*s,y-180*s),fill=belly)
        for ex in [x-30*s,x+30*s]:
            d.ellipse((ex-24*s,y-285*s,ex+24*s,y-237*s),fill=(255,255,245),outline=(65,40,30),width=3)
            d.ellipse((ex-7*s,y-272*s,ex+7*s,y-249*s),fill=(30,25,20))
        d.line((x-56*s,y-295*s,x-10*s,y-280*s),fill=(50,35,30),width=7)
        d.line((x+10*s,y-280*s,x+56*s,y-295*s),fill=(50,35,30),width=7)
        d.polygon([(x-12*s,y-232*s),(x+12*s,y-232*s),(x,y-210*s)],fill=(245,166,35))
        if mouth: d.ellipse((x-11*s,y-202*s,x+11*s,y-180*s),fill=(70,30,25))
        else: d.line((x-10*s,y-194*s,x+10*s,y-194*s),fill=(70,30,25),width=3)
        d.ellipse((x-72*s,y-165*s,x+72*s,y+8*s),fill=brown,outline=(65,40,30),width=3)
        d.ellipse((x-48*s,y-135*s,x+48*s,y-25*s),fill=belly)
        d.line((x-35*s,y+2*s,x-43*s,y+35*s),fill=(245,166,35),width=10)
        d.line((x+35*s,y+2*s,x+43*s,y+35*s),fill=(245,166,35),width=10)
def frame(path,speaker,scene,caption,progress,mouth):
    im=Image.new("RGB",(W,H),(135,211,250)); d=ImageDraw.Draw(im)
    d.ellipse((520,80,650,210),fill=(255,226,91))
    d.ellipse((-130,520,430,1080),fill=(103,195,112)); d.ellipse((320,480,900,1100),fill=(77,177,102))
    d.rectangle((0,860,W,H),fill=(125,194,95))
    # bushes/flowers
    for x in range(30,700,95):
        d.ellipse((x,840,x+65,915),fill=(60,145,78))
        d.ellipse((x+22,865,x+37,880),fill=(255,210,60))
    rr(d,(28,30,692,118),24,(255,255,255),(75,110,145),3)
    d.text((52,54),"मोमो और ओली का लाल गुब्बारा",font=font(27),fill=(50,65,100))
    # balloon drifts right/up across scenes
    bx=int(500+100*progress); by=int(350-200*progress)
    d.line((bx,by+40,bx-18,by+185),fill=(65,65,65),width=3)
    d.ellipse((bx-42,by-45,bx+42,by+45),fill=(235,45,58),outline=(145,20,35),width=4)
    d.ellipse((bx-23,by-30,bx-8,by-15),fill=(255,175,175))
    # character staging
    character(d,"Momo",205,850,1.18,speaker=="Momo" and mouth)
    character(d,"Ollie",510,850,1.08,speaker=="Ollie" and mouth)
    # narrator captions keep both characters visible
    rr(d,(30,1050,690,1235),28,(255,255,255),(80,110,150),4)
    label={"Momo":"मोमो 🦊","Ollie":"ओली 🦉","Narrator":"कथावाचक"}.get(speaker,"कथावाचक")
    d.text((55,1070),label,font=font(25),fill=(100,65,145))
    # wrap Devanagari caption
    words=caption.split(); rows=[]; row=""
    for word in words:
        trial=(row+" "+word).strip()
        if d.textbbox((0,0),trial,font=font(27))[2]>600 and row:
            rows.append(row); row=word
        else: row=trial
    if row: rows.append(row)
    for j,line in enumerate(rows[:3]): d.text((55,1110+j*38),line,font=font(27),fill=(40,50,75))
    im.save(path)
async def tts(text,path,voice):
    last=None
    for attempt in range(4):
        try:
            await edge_tts.Communicate(text,voice,rate="-5%").save(str(path))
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
            probe=subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=nw=1:nk=1",str(audio)],text=True)
            dur=float(probe.strip())+0.35
            frames=td/f"frames{i}"; frames.mkdir()
            count=max(1,int(dur*FPS))
            for k in range(count):
                p=k/max(1,count-1)
                f=frames/f"{k:05d}.png"
                frame(f,speaker,scene,line,p,(k//3)%2==0 and speaker!="Narrator")
            silent=td/f"silent{i}.mp4"
            run(["ffmpeg","-y","-framerate",str(FPS),"-i",str(frames/"%05d.png"),"-c:v","libx264","-preset","veryfast","-pix_fmt","yuv420p",str(silent)])
            clip=td/f"clip{i}.mp4"
            run(["ffmpeg","-y","-i",str(silent),"-i",str(audio),"-c:v","copy","-c:a","aac","-b:a","128k","-shortest",str(clip)])
            clips.append(clip)
        concat=td/"list.txt"; concat.write_text("".join(f"file '{p.as_posix()}'\n" for p in clips),encoding="utf-8")
        # Generate a quiet original ambient bed (soft sine tones), mixed under speech.
        run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(concat),"-f","lavfi","-i","sine=frequency=220:sample_rate=44100","-filter_complex","[1:a]volume=0.025[bg];[0:a][bg]amix=inputs=2:duration=first:dropout_transition=2[a]","-map","0:v","-map","[a]","-vf","scale=1080:1920","-c:v","libx264","-preset","veryfast","-crf","20","-c:a","aac","-b:a","128k","-movflags","+faststart",str(out)])
    print(f"VIDEO_CREATED={out}")
if __name__=="__main__": main()
