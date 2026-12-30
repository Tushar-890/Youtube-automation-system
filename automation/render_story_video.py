"""Render BrambleBop as a colourful Hindi character-cartoon episode.

Uses recurring illustrated animal characters, colourful environments, scene-specific
poses and expressions, Hindi dialogue narration, and slow readable camera movement.
This is limited 2D character animation, not frame-by-frame studio animation.
"""
import argparse, asyncio, json, math, re, subprocess, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import edge_tts

W, H = 1280, 720
BG = [(104,205,255),(255,190,112),(141,220,164),(186,164,255),(255,151,174)]
VOICES = {"Narrator":"hi-IN-MadhurNeural","Golu":"hi-IN-MadhurNeural","Chiku":"hi-IN-SwaraNeural","Mili":"hi-IN-SwaraNeural"}

def normalise_speaker(value):
    raw=str(value or "Narrator").strip().casefold()
    aliases={
        "golu": ("golu","गोलू","গোলু"),
        "chiku": ("chiku","चिकू"),
        "mili": ("mili","मिली"),
    }
    for canonical, names in aliases.items():
        if any(name in raw for name in names):
            return canonical.title()
    return "Narrator"

def get_font(size, bold=False):
    paths = [
      "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf" if bold else "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf",
      "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    ]
    for p in paths:
        if Path(p).exists(): return ImageFont.truetype(p,size)
    return ImageFont.load_default()

def rr(d, box, radius, fill, outline=None, width=1):
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)

def character(d, kind, x, y, scale=1.0, mood="happy", pose=0):
    # Coordinates are the centre-bottom of a friendly, front/three-quarter facing character.
    s=scale
    left_lift = 70 if pose % 4 in (0, 2) else 0
    right_lift = 70 if pose % 4 in (1, 2) else 0
    def b(a): return tuple(int(v) for v in a)
    if kind=="Golu":
        fur=(239,166,45); muzzle=(255,220,174); shirt=(0,165,190); shorts=(45,94,170)
        # legs and shoes
        rr(d,b((x-43*s,y-70*s,x-8*s,y+2*s)),12*s,shorts); rr(d,b((x+8*s,y-70*s,x+43*s,y+2*s)),12*s,shorts)
        d.ellipse(b((x-55*s,y-13*s,x-2*s,y+17*s)),fill=(255,255,255),outline=(30,60,90),width=max(2,int(3*s)))
        d.ellipse(b((x+2*s,y-13*s,x+55*s,y+17*s)),fill=(255,255,255),outline=(30,60,90),width=max(2,int(3*s)))
        rr(d,b((x-75*s,y-250*s,x+75*s,y-65*s)),42*s,shirt, (25,95,120),max(2,int(4*s)))
        # hoodie pocket
        rr(d,b((x-35*s,y-125*s,x+35*s,y-88*s)),10*s,(0,125,150))
        d.arc(b((x-45*s,y-250*s,x+45*s,y-175*s)),0,180,fill=(240,245,255),width=max(2,int(4*s)))
        # arms
        d.line([b((x-65*s,y-220*s)),b((x-105*s,y-(145+left_lift)*s))],fill=fur,width=max(12,int(25*s)))
        d.line([b((x+65*s,y-220*s)),b((x+105*s,y-(145+right_lift)*s))],fill=fur,width=max(12,int(25*s)))
        d.ellipse(b((x-118*s,y-(165+left_lift)*s,x-85*s,y-(132+left_lift)*s)),fill=fur)
        d.ellipse(b((x+88*s,y-(165+right_lift)*s,x+121*s,y-(132+right_lift)*s)),fill=fur)
        # ears/head
        d.ellipse(b((x-82*s,y-365*s,x-20*s,y-290*s)),fill=fur,outline=(120,75,30),width=max(2,int(4*s)))
        d.ellipse(b((x+20*s,y-365*s,x+82*s,y-290*s)),fill=fur,outline=(120,75,30),width=max(2,int(4*s)))
        d.ellipse(b((x-92*s,y-350*s,x+92*s,y-185*s)),fill=fur,outline=(120,75,30),width=max(2,int(4*s)))
        d.ellipse(b((x-54*s,y-292*s,x+54*s,y-215*s)),fill=muzzle)
        d.ellipse(b((x-39*s,y-300*s,x-23*s,y-278*s)),fill=(35,35,45)); d.ellipse(b((x+23*s,y-300*s,x+39*s,y-278*s)),fill=(35,35,45))
        d.ellipse(b((x-12*s,y-267*s,x+12*s,y-251*s)),fill=(45,35,35))
        if mood=="sad": d.arc(b((x-24*s,y-252*s,x+24*s,y-218*s)),190,350,fill=(80,35,35),width=max(2,int(4*s)))
        elif mood=="surprised": d.ellipse(b((x-14*s,y-245*s,x+14*s,y-210*s)),fill=(90,35,35))
        else: d.arc(b((x-28*s,y-255*s,x+28*s,y-215*s)),5,175,fill=(90,35,35),width=max(2,int(4*s)))
    elif kind=="Chiku":
        fur=(238,105,44); cream=(255,220,180); shirt=(244,75,145); over=(113,75,185)
        # tail
        d.ellipse(b((x+35*s,y-145*s,x+175*s,y-50*s)),fill=fur,outline=(125,55,30),width=max(2,int(4*s)))
        d.ellipse(b((x+120*s,y-125*s,x+180*s,y-65*s)),fill=cream)
        rr(d,b((x-42*s,y-75*s,x-7*s,y+3*s)),10*s,over); rr(d,b((x+7*s,y-75*s,x+42*s,y+3*s)),10*s,over)
        d.ellipse(b((x-52*s,y-14*s,x+0*s,y+16*s)),fill=(255,255,255),outline=(40,40,60),width=max(2,int(3*s)))
        d.ellipse(b((x+0*s,y-14*s,x+52*s,y+16*s)),fill=(255,255,255),outline=(40,40,60),width=max(2,int(3*s)))
        rr(d,b((x-65*s,y-245*s,x+65*s,y-65*s)),35*s,over,(75,45,125),max(2,int(4*s)))
        rr(d,b((x-48*s,y-235*s,x+48*s,y-185*s)),15*s,shirt)
        # ears and head
        d.polygon([b((x-75*s,y-290*s)),b((x-82*s,y-420*s)),b((x-15*s,y-330*s))],fill=fur,outline=(120,50,25))
        d.polygon([b((x+75*s,y-290*s)),b((x+82*s,y-420*s)),b((x+15*s,y-330*s))],fill=fur,outline=(120,50,25))
        d.ellipse(b((x-88*s,y-360*s,x+88*s,y-190*s)),fill=fur,outline=(120,50,25),width=max(2,int(4*s)))
        d.ellipse(b((x-62*s,y-290*s,x+62*s,y-205*s)),fill=cream)
        d.ellipse(b((x-48*s,y-315*s,x-25*s,y-282*s)),fill=(255,255,255)); d.ellipse(b((x+25*s,y-315*s,x+48*s,y-282*s)),fill=(255,255,255))
        d.ellipse(b((x-39*s,y-307*s,x-29*s,y-288*s)),fill=(35,35,45)); d.ellipse(b((x+29*s,y-307*s,x+39*s,y-288*s)),fill=(35,35,45))
        d.ellipse(b((x-12*s,y-270*s,x+12*s,y-254*s)),fill=(55,35,35))
        if mood=="surprised": d.ellipse(b((x-13*s,y-245*s,x+13*s,y-210*s)),fill=(90,35,35))
        else: d.arc(b((x-27*s,y-255*s,x+27*s,y-215*s)),5,175,fill=(90,35,35),width=max(2,int(4*s)))
        # arms
        d.line([b((x-55*s,y-215*s)),b((x-92*s,y-(150+left_lift)*s))],fill=fur,width=max(12,int(24*s)))
        d.line([b((x+55*s,y-215*s)),b((x+92*s,y-(150+right_lift)*s))],fill=fur,width=max(12,int(24*s)))
    else:
        fur=(130,207,151); inner=(255,177,190); shirt=(255,204,40); shorts=(45,112,195)
        rr(d,b((x-40*s,y-75*s,x-7*s,y+2*s)),10*s,shorts); rr(d,b((x+7*s,y-75*s,x+40*s,y+2*s)),10*s,shorts)
        d.ellipse(b((x-52*s,y-12*s,x+0*s,y+17*s)),fill=(255,255,255),outline=(35,70,80),width=max(2,int(3*s)))
        d.ellipse(b((x+0*s,y-12*s,x+52*s,y+17*s)),fill=(255,255,255),outline=(35,70,80),width=max(2,int(3*s)))
        rr(d,b((x-65*s,y-245*s,x+65*s,y-65*s)),38*s,shirt,(145,100,25),max(2,int(4*s)))
        d.polygon([b((x,y-218*s)),b((x-22*s,y-185*s)),b((x-10*s,y-185*s)),b((x-28*s,y-160*s)),b((x+2*s,y-190*s)),b((x-10*s,y-190*s))],fill=(255,255,255))
        d.line([b((x-55*s,y-215*s)),b((x-92*s,y-(150+left_lift)*s))],fill=fur,width=max(12,int(24*s)))
        d.line([b((x+55*s,y-215*s)),b((x+92*s,y-(150+right_lift)*s))],fill=fur,width=max(12,int(24*s)))
        d.ellipse(b((x-85*s,y-460*s,x-25*s,y-250*s)),fill=fur,outline=(55,115,75),width=max(2,int(4*s)))
        d.ellipse(b((x+25*s,y-460*s,x+85*s,y-250*s)),fill=fur,outline=(55,115,75),width=max(2,int(4*s)))
        d.ellipse(b((x-70*s,y-435*s,x-40*s,y-285*s)),fill=inner); d.ellipse(b((x+40*s,y-435*s,x+70*s,y-285*s)),fill=inner)
        d.ellipse(b((x-88*s,y-355*s,x+88*s,y-190*s)),fill=fur,outline=(55,115,75),width=max(2,int(4*s)))
        d.ellipse(b((x-48*s,y-285*s,x+48*s,y-215*s)),fill=(238,245,220))
        d.ellipse(b((x-48*s,y-315*s,x-25*s,y-282*s)),fill=(255,255,255)); d.ellipse(b((x+25*s,y-315*s,x+48*s,y-282*s)),fill=(255,255,255))
        d.ellipse(b((x-39*s,y-307*s,x-29*s,y-288*s)),fill=(35,35,45)); d.ellipse(b((x+29*s,y-307*s,x+39*s,y-288*s)),fill=(35,35,45))
        d.ellipse(b((x-10*s,y-270*s,x+10*s,y-254*s)),fill=(245,120,140))
        if mood=="surprised": d.ellipse(b((x-12*s,y-245*s,x+12*s,y-210*s)),fill=(90,35,35))
        else: d.arc(b((x-25*s,y-255*s,x+25*s,y-215*s)),5,175,fill=(90,35,35),width=max(2,int(4*s)))

def draw_scene(path, story, scene, i, total, dialogue_line=None, line_index=0):
    base=BG[(i-1)%len(BG)]
    img=Image.new("RGB",(W,H),base); d=ImageDraw.Draw(img)
    # Layered sunny landscape with a little variation from scene to scene.
    d.ellipse((-180,370,520,920),fill=(105,205,120)); d.ellipse((380,340,1100,900),fill=(82,190,116))
    d.rectangle((0,530,W,H),fill=(255,220,145))
    d.ellipse((1010,45,1170,205),fill=(255,230,80))
    for cx,cy in [(130,110),(360,80),(760,135),(1080,270)]:
        d.ellipse((cx-65,cy-28,cx+65,cy+28),fill=(255,255,255))
        d.ellipse((cx-35,cy-52,cx+35,cy+30),fill=(255,255,255))
    for x in range(35,1240,115):
        d.line((x,560,x,610),fill=(55,145,65),width=5)
        d.ellipse((x-12,548,x+2,562),fill=(255,90,125)); d.ellipse((x+2,548,x+16,562),fill=(255,190,60))
    title=str(scene.get("location","मज़ेदार जगह"))
    rr(d,(38,30,1242,105),22,(255,255,255),(255,255,255),2)
    d.text((65,48),title[:42],font=get_font(30,True),fill=(55,65,120))
    d.text((1110,48),f"{i}/{total}",font=get_font(24,True),fill=(55,65,120))

    desc=str(scene.get("visual_description",""))
    lines=scene.get("dialogue",[])
    current=dialogue_line or next((a for a in lines if str(a.get("text","")).strip()), {})
    speaker=normalise_speaker(current.get("speaker","Narrator"))
    spoken=str(current.get("text","")).strip()
    mood="surprised" if any(k in desc for k in ["अचानक","चौंक","डर","गिर","हैरान"]) else ("sad" if any(k in desc for k in ["उदास","रो","दुखी"]) else "happy")
    names=["Golu","Chiku","Mili"]
    positions={"Golu":(260,590),"Chiku":(640,590),"Mili":(1010,590)}
    if i%3==2:
        positions={"Golu":(230,590),"Chiku":(650,590),"Mili":(1040,590)}
    elif i%3==0:
        positions={"Golu":(300,590),"Chiku":(680,590),"Mili":(1030,590)}
    for idx,name in enumerate(names):
        x,y=positions[name]
        active=(name==speaker)
        scale=1.10 if active else 0.78
        if active:
            d.ellipse((x-150,y-465,x+150,y+22),fill=(255,245,190))
            for sx,sy in [(x-125,y-380),(x+125,y-330),(x+105,y-455)]:
                d.line((sx-10,sy,sx+10,sy),fill=(255,170,45),width=5)
                d.line((sx,sy-10,sx,sy+10),fill=(255,170,45),width=5)
        character(d,name,x,y,scale,mood if active else "happy",(i+line_index+idx)%4)

    # Each spoken line gets its own matching speaker label and visual focus.
    if spoken:
        shown=spoken[:68] + ("…" if len(spoken)>68 else "")
        bubble_colour={"Golu":(0,145,170),"Chiku":(115,75,185),"Mili":(65,155,100)}.get(speaker,(70,90,145))
        rr(d,(95,125,1185,235),28,(255,255,255),bubble_colour,5)
        rr(d,(112,139,310,181),16,bubble_colour)
        label={"Golu":"गोलू","Chiku":"चिकू","Mili":"मिली","Narrator":"कथावाचक"}.get(speaker,speaker)
        d.text((132,145),label,font=get_font(22,True),fill=(255,255,255))
        d.text((130,188),shown,font=get_font(25,True),fill=(45,55,95))
    rr(d,(70,625,1210,700),22,(255,255,255),(255,160,50),3)
    cap=desc[:95] + ("…" if len(desc)>95 else "")
    d.text((95,642),cap,font=get_font(22,True),fill=(55,65,100))
    img.save(path)

async def speak_line(text,path,voice):
    # Edge TTS can close cloud-runner connections intermittently. Retry with
    # backoff, then try the other supported Hindi voice before failing closed.
    candidates = [voice]
    for fallback in ("hi-IN-MadhurNeural", "hi-IN-SwaraNeural"):
        if fallback not in candidates:
            candidates.append(fallback)
    last_error = None
    for candidate in candidates:
        for attempt, delay in enumerate((2, 5, 10, 20), 1):
            try:
                await edge_tts.Communicate(text, candidate, rate="-8%").save(str(path))
                if path.exists() and path.stat().st_size > 1000:
                    return
                raise RuntimeError("Hindi TTS returned an empty or incomplete audio file")
            except Exception as exc:
                last_error = exc
                if attempt < 4:
                    print(f"Hindi TTS temporary failure for {candidate}; retry {attempt}/4 in {delay}s: {exc}", flush=True)
                    await asyncio.sleep(delay)
    raise RuntimeError(f"Hindi TTS failed after retries and fallback voices: {last_error}")

def run(cmd):
    subprocess.run(cmd,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--story",required=True); ap.add_argument("--output",required=True); a=ap.parse_args()
    story=json.loads(Path(a.story).read_text(encoding="utf-8")); scenes=story.get("scenes",[])
    if not scenes: raise SystemExit("No scenes in story.")
    out=Path(a.output); out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        td=Path(tmp); clips=[]
        for i,scene in enumerate(scenes,1):
            dialogue=scene.get("dialogue",[])
            rendered_lines=0
            for j,line in enumerate(dialogue):
                spoken=str(line.get("text","")).strip()
                if not spoken: continue
                speaker=normalise_speaker(line.get("speaker","Narrator"))
                voice=VOICES.get(speaker,"hi-IN-MadhurNeural")
                image=td/f"scene_{i:02d}_line_{j:02d}.png"
                draw_scene(image,story,scene,i,len(scenes),dialogue_line=line,line_index=j)
                audio=td/f"scene_{i:02d}_line_{j:02d}.mp3"
                asyncio.run(speak_line(spoken,audio,voice))
                clip=td/f"scene_{i:02d}_line_{j:02d}.mp4"
                # Slow, gently drifting camera; the active character changes with every line.
                vf="scale=1408:792,zoompan=z='1.018+0.020*sin(on/95)':x='iw/2-(iw/zoom/2)+22*sin(on/130)':y='ih/2-(ih/zoom/2)+16*cos(on/115)':d=1:s=1280x720:fps=24,format=yuv420p"
                run(["ffmpeg","-y","-loop","1","-i",str(image),"-i",str(audio),"-vf",vf,"-c:v","libx264","-preset","veryfast","-tune","stillimage","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",str(clip)])
                clips.append(clip); rendered_lines+=1
            if not rendered_lines:
                raise SystemExit(f"Scene {i} has no dialogue.")
            print(f"Rendered scene {i}/{len(scenes)} with {rendered_lines} speaker-focused shots",flush=True)
        concat=td/"concat.txt"\n        concat.write_text("".join(f"file '{p.as_posix()}'" + chr(10) for p in clips),encoding="utf-8")
        run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(concat),"-c","copy","-movflags","+faststart",str(out)])
    print(f"VIDEO_CREATED={out}"); print(f"SCENES_RENDERED={len(scenes)}"); print(f"SPEAKER_SHOTS={len(clips)}")

if __name__=="__main__": main()
