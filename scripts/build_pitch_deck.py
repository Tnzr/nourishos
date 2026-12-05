from pathlib import Path
import re
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.dml import MSO_LINE

ROOT=Path(__file__).resolve().parents[1]
MD=ROOT/'presentation/nourishos-pitch-deck.md'
OUT=ROOT/'presentation/NourishOS-Pitch-Deck.pptx'

C={
 'bg':RGBColor(247,245,237),'ink':RGBColor(23,53,43),'muted':RGBColor(94,109,101),
 'green':RGBColor(46,125,91),'light':RGBColor(221,238,227),'lime':RGBColor(168,194,86),
 'orange':RGBColor(230,154,60),'white':RGBColor(255,255,255),'dark':RGBColor(16,40,32),
 'blue':RGBColor(68,119,158)
}

def rgbhex(c): return c

def add_text(slide,x,y,w,h,text,size=18,color=None,bold=False,align=PP_ALIGN.LEFT):
    box=slide.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h))
    tf=box.text_frame; tf.clear(); tf.word_wrap=True; tf.margin_left=0; tf.margin_right=0
    p=tf.paragraphs[0]; p.text=text; p.alignment=align
    r=p.runs[0]; r.font.size=Pt(size); r.font.bold=bold; r.font.name='Aptos'
    r.font.color.rgb=color or C['ink']
    return box

def add_rect(slide,x,y,w,h,fill,line=None,radius=False):
    shape=slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE,Inches(x),Inches(y),Inches(w),Inches(h))
    shape.fill.solid(); shape.fill.fore_color.rgb=fill
    if line:
        shape.line.color.rgb=line; shape.line.width=Pt(1.5)
    else: shape.line.fill.background()
    return shape

def add_bullets(slide,x,y,w,h,bullets,size=18):
    box=slide.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h))
    tf=box.text_frame; tf.clear(); tf.word_wrap=True
    for i,b in enumerate(bullets):
        p=tf.paragraphs[0] if i==0 else tf.add_paragraph()
        p.text=b; p.level=0; p.space_after=Pt(9)
        p.font.size=Pt(size); p.font.name='Aptos'; p.font.color.rgb=C['ink']
    return box

def add_image(slide,path,x,y,w,h):
    path=str(path)
    if not Path(path).exists(): return None
    # preserve aspect within box
    from PIL import Image
    im=Image.open(path); ratio=im.width/im.height; bratio=w/h
    if ratio>bratio:
        ww=w; hh=w/ratio; xx=x; yy=y+(h-hh)/2
    else:
        hh=h; ww=h*ratio; yy=y; xx=x+(w-ww)/2
    return slide.shapes.add_picture(path,Inches(xx),Inches(yy),Inches(ww),Inches(hh))

def parse():
    text=MD.read_text(encoding='utf-8')
    chunks=re.split(r'^## Slide ',text,flags=re.M)[1:]
    slides=[]
    for ch in chunks:
        header=ch.splitlines()[0]
        title=re.sub(r'^\d+\s+—\s+','',header).strip()
        bullets=re.findall(r'^- (.+)$',ch,flags=re.M)[:5]
        m=re.search(r'\*\*Speaker notes:\*\*\s*(.*?)(?=\n\n\*\*Visual direction:|\n---|\Z)',ch,flags=re.S)
        notes=' '.join(m.group(1).split()) if m else ''
        slides.append({'title':title,'bullets':bullets,'notes':notes})
    return slides

slides_data=parse()
prs=Presentation(); prs.slide_width=Inches(13.333); prs.slide_height=Inches(7.5)
blank=prs.slide_layouts[6]
image_map={
1:'system-context.png',3:'data-pipeline.png',4:'system-context.png',5:'map_default_cdp.png',
6:'indicator-framework.png',7:'outreach_flyer_slide.png',8:'snowflake-lineage.png',9:'scoring-pipeline.png',
10:'implementation-roadmap.png',11:'implementation-roadmap.png',12:'system-context.png'
}

for idx,sd in enumerate(slides_data,1):
    s=prs.slides.add_slide(blank)
    s.background.fill.solid(); s.background.fill.fore_color.rgb=C['bg']
    # top rule and slide number
    add_rect(s,0.45,0.32,1.0,0.07,C['lime'])
    add_text(s,12.35,0.25,0.5,0.25,f'{idx:02d}',10,C['muted'],True,PP_ALIGN.RIGHT)
    if idx==1:
        add_text(s,0.65,0.9,7.2,1.25,'NourishOS',48,C['green'],True)
        add_text(s,0.68,1.95,7.0,0.75,'Food Sovereignty Intelligence Platform',26,C['ink'],True)
        add_text(s,0.7,2.72,6.8,0.6,'From fragmented food data to investable community plans.',19,C['muted'])
        add_rect(s,0.68,3.52,2.55,0.55,C['green'],radius=True)
        add_text(s,0.82,3.66,2.28,0.25,'Snowflake-ready AI',13,C['white'],True)
        add_image(s,ROOT/'assets/diagrams/system-context.png',6.65,1.0,6.1,5.4)
        add_text(s,0.7,6.82,7.5,0.25,'Hackathon prototype · Social Innovation / Impact · December 2026',11,C['muted'])
    else:
        add_text(s,0.55,0.65,8.0,0.65,sd['title'],29,C['ink'],True)
        # content layout
        has_img=idx in image_map
        bw=5.7 if has_img else (7.6 if idx==2 else 11.8)
        add_bullets(s,0.72,1.55,bw,4.8,sd['bullets'],17 if has_img else 19)
        if has_img:
            panel=add_rect(s,6.55,1.48,6.25,5.15,C['white'],C['light'],True)
            img=ROOT/'assets/diagrams'/image_map[idx]
            if not img.exists():
                img=ROOT/'assets/screenshots'/image_map[idx]
            add_image(s,img,6.75,1.68,5.85,4.65)
        elif idx==2:
            add_rect(s,8.7,1.7,3.7,3.7,C['green'],radius=True)
            add_text(s,9.0,2.05,3.1,0.7,'13.7%',44,C['white'],True,PP_ALIGN.CENTER)
            add_text(s,9.05,2.95,3.0,0.75,'of U.S. households were food insecure in 2024',18,C['white'],True,PP_ALIGN.CENTER)
            add_text(s,9.1,4.05,2.9,0.45,'USDA ERS',13,C['light'],False,PP_ALIGN.CENTER)
    # notes
    try:
        ns=s.notes_slide.notes_text_frame
        ns.text=sd['notes']
    except Exception:
        pass
    # footer
    add_text(s,0.55,7.08,5.8,0.2,'NourishOS · Food Sovereignty Intelligence Platform',9,C['muted'])

prs.save(OUT)
print(OUT)
