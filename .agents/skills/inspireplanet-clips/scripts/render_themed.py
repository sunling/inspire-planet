#!/usr/bin/env python3
"""Render the light, episode-specific visual style without changing the edit plan."""
import json
import math
import random
from PIL import Image, ImageDraw, ImageFont
import render as core

# From the Inspire Planet website theme (main.css).
PALETTE = [
    ('暖米白', '#FFF9F0'), ('杏桃', '#FFA07A'), ('浅雾粉', '#FFE4E1'),
    ('浅薰衣草', '#E6E6FA'), ('浅雾蓝', '#E0FFFF'),
]
INK, MUTED, PAPER, ACCENT = '#333333', '#63483F', '#FFFEFA', '#B65335'
original_captions = core.write_captions


def assignments(plan):
    seed = plan['event']['year'] * 1000 + plan['event']['episode']
    palette = PALETTE.copy()
    random.Random(seed).shuffle(palette)
    return {c['slug']: palette[i % len(palette)] for i, c in enumerate(plan['clips'])}


def sticker(d, x, y, kind):
    warm, edge = '#FFB79A', '#884D3C'
    if kind == 0:
        d.rounded_rectangle((x+10,y+9,x+97,y+116),12,fill=PAPER,outline=edge,width=3)
        d.line((x+30,y+13,x+30,y+112),fill=warm,width=4)
        for i in (38,57,76):
            d.line((x+43,y+i,x+81,y+i),fill=edge,width=3)
    elif kind == 1:
        for i in range(8):
            a = i * math.pi/4
            d.line((x+57+math.cos(a)*40,y+58+math.sin(a)*40,
                    x+57+math.cos(a)*55,y+58+math.sin(a)*55),fill=edge,width=4)
        d.ellipse((x+27,y+28,x+87,y+88),fill='#F6D780',outline=edge,width=3)
    elif kind == 2:
        d.rounded_rectangle((x+4,y+24,x+108,y+86),20,fill=PAPER,outline=edge,width=3)
        d.line((x+35,y+85,x+30,y+98,x+52,y+86),fill=edge,width=4)
        for i in (37,56,75):
            d.ellipse((x+i-4,y+51,x+i+4,y+59),fill=edge)
    elif kind == 3:
        d.arc((x+12,y+26,x+101,y+100),5,175,fill=edge,width=4)
        d.arc((x+22,y+36,x+92,y+85),5,175,fill=edge,width=3)
        d.ellipse((x+51,y+18,x+67,y+34),fill=warm,outline=edge,width=2)
    else:
        d.line((x+23,y+103,x+88,y+29),fill=edge,width=4)
        d.ellipse((x+20,y+42,x+66,y+66),fill=PAPER,outline=edge,width=3)
        d.ellipse((x+53,y+22,x+104,y+45),fill=warm,outline=edge,width=3)


def make_template(plan, clip, fonts, work):
    _, bg = assignments(plan)[clip['slug']]
    im = Image.new('RGB',(1080,1920),bg)
    d = ImageDraw.Draw(im)
    def f(size, bold=False):
        return ImageFont.truetype(str(fonts[0] if bold else fonts[1]),size)
    d.rounded_rectangle((60,108,248,156),24,fill=PAPER,outline=ACCENT,width=2)
    d.text((154,132),'启发星球',font=f(26,True),fill=INK,anchor='mm')
    event = plan['event']
    d.text((1018,132),f'{event["year"]} / EP{event["episode"]}',font=f(26),fill=MUTED,anchor='rm')
    for i,line in enumerate(clip['title']):
        d.text((60,246+i*112),line,font=f(76,True),fill=INK)
    right = max(d.textbbox((60,246),t,font=f(76,True))[2] for t in clip['title'])
    if right <= 864:
        idx = next(i for i,c in enumerate(plan['clips']) if c['slug']==clip['slug'])
        sticker(d,895,250,idx%5)
    d.rounded_rectangle((60,490,136,499),4,fill=ACCENT)
    d.text((162,483),clip.get('label',''),font=f(30),fill=MUTED)
    x,y,w,h=clip['video_box']
    d.rounded_rectangle((x-7,y-7,x+w+7,y+h+7),8,fill=PAPER)
    d.text((60,1198),clip['speaker'],font=f(38,True),fill=INK)
    d.text((1018,1221),'会议原声',font=f(25),fill=MUTED,anchor='rs')
    d.line((60,1270,1020,1270),fill=ACCENT,width=1)
    d.rounded_rectangle((60,1315,1020,1472),20,fill=PAPER)
    offset=300-plan.get('style',{}).get('footer_bottom_margin',300)
    d.line((60,1510+offset,1020,1510+offset),fill=ACCENT,width=1)
    d.text((60,1532+offset),'真实的生活 · 具体的分享',font=f(27),fill=MUTED)
    d.text((60,1582+offset),plan['brand']['website'],font=f(34,True),fill=INK)
    d.text((1018,1619+offset),event['date'].replace('-','.'),font=f(23),fill=MUTED,anchor='rs')
    out=work/f'{clip["slug"]}-template.png'
    im.save(out)
    return out


def write_captions(clip,base,font_path):
    path=original_captions(clip,base,font_path)
    text=path.read_text(encoding='utf-8')
    old='&H00E9F2F6,&H00E9F2F6'
    if old not in text:
        raise RuntimeError('基础字幕样式改变，需重新核对浅色字幕配色')
    path.write_text(text.replace(old,'&H00333333,&H00333333'),encoding='utf-8')
    return path


if __name__=='__main__':
    core.make_template=make_template
    core.write_captions=write_captions
    core.main()
