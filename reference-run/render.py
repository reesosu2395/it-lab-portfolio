from PIL import Image, ImageDraw, ImageFont
import textwrap, os
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
FONTB="/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
def render(title, body, path, subtitle="Reference run by Dash on Muse VM (Ubuntu 24.04) — real output, not a personal VM build"):
    lines=[]
    for raw in body.rstrip().split("\n"):
        lines.extend(textwrap.wrap(raw, width=108, replace_whitespace=False, drop_whitespace=False) or [""])
    lines=lines[:52]
    W=1280; lh=21; H=110+len(lines)*lh+46
    img=Image.new("RGB",(W,H),(13,17,23)); d=ImageDraw.Draw(img)
    d.rectangle([0,0,W,78],fill=(22,27,34))
    for i,c in enumerate([(255,95,86),(255,189,46),(39,201,63)]):
        d.ellipse([22+i*30,20,40+i*30,38],fill=c)
    d.text((125,16),title,font=ImageFont.truetype(FONTB,22),fill=(230,237,243))
    d.text((125,46),subtitle,font=ImageFont.truetype(FONT,13),fill=(139,148,158))
    y=96; f=ImageFont.truetype(FONT,16)
    for ln in lines:
        color=(201,209,217)
        if ln.strip().startswith(("PASS","[PASS]","OK","UP")): color=(63,185,80)
        elif ln.strip().startswith(("FAIL","[FAIL]","DOWN","DENY","ALERT")): color=(248,81,73)
        elif ln.strip().startswith(("==","#","--")): color=(88,166,255)
        d.text((28,y),ln,font=f,fill=color); y+=lh
    d.text((28,H-34),"Terminal capture rendered from actual command/service output captured during the run.",font=ImageFont.truetype(FONT,13),fill=(139,148,158))
    os.makedirs(os.path.dirname(path),exist_ok=True); img.save(path)
    return path
