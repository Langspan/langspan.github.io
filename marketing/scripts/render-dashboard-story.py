#!/usr/bin/env python3
"""Render the 21-second edited LangSpan dashboard evidence montage.

The source clips are separate real captures. Do not imply a continuous run.
No generated dashboard UI, simulated tool event, or inferred agent response.
"""
from __future__ import annotations

import argparse
import io
import math
import shutil
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

INK = '#f4f3ef'
SLATE = '#c9c8c2'
MUTED = '#a9a8a1'
CORAL = '#d87859'
GREEN = '#8fcca4'
PAPER = '#151513'
PANEL = '#211f1e'
BORDER = '#383630'
FPS = 24
DURATION = 21
SEGMENTS = [(0, 5.5), (5.5, 10.5), (10.5, 15), (15, 21)]
ASSETS = {
    'live': 'assets/product/dashboard-live-replay-dark.webm',
    'live_poster': 'assets/product/dashboard-live-replay-dark.webp',
    'held': 'assets/product/live-held-write.webp',
    'before': 'assets/product/dashboard-value-before-dark.webp',
    'after': 'assets/product/dashboard-value-after-dark.webp',
    'logo': 'assets/brand/langspan-lockup-dark.svg',
}


def command(*args: str) -> None:
    subprocess.run(args, check=True, stdout=subprocess.DEVNULL)


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    name = 'Inter-Bold.otf' if bold else 'Inter-Regular.otf'
    choices = [
        Path('/usr/share/fonts/opentype/inter') / name,
        Path('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if bold else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'),
    ]
    for path in choices:
        if path.is_file():
            return ImageFont.truetype(str(path), size)
    raise FileNotFoundError('Install fonts-dejavu-core to render the film')


def label(draw, x, y, text, size=20, color=INK, bold=False):
    draw.text((x, y), text, font=font(size, bold), fill=color, anchor='lt')


_fit_cache = {}
def fit(im: Image.Image, width: int, height: int, crop=None) -> Image.Image:
    key = (id(im), width, height, crop)
    cached = _fit_cache.get(key)
    if cached is not None and cached[0] is im:
        return cached[1]
    source = im.crop(crop) if crop else im
    ratio = min(width / source.width, height / source.height)
    result = source.resize((round(source.width * ratio), round(source.height * ratio)), Image.Resampling.LANCZOS)
    _fit_cache[key] = (im, result)
    return result


def photo(canvas: Image.Image, im: Image.Image, box, border=True, crop=None):
    x, y, w, h = box
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle((x, y, x+w, y+h), radius=16, fill=PANEL, outline=BORDER if border else PANEL, width=2)
    body = fit(im, w-12, h-12, crop)
    # The image is a real capture and is never altered internally; only scaled/cropped.
    canvas.paste(body, (x+(w-body.width)//2, y+(h-body.height)//2))


def logo(root: Path, width: int) -> Image.Image | None:
    try:
        import cairosvg
        svg = (root / ASSETS['logo']).read_bytes()
        png = cairosvg.svg2png(bytestring=svg, output_width=width)
        return Image.open(io.BytesIO(png)).convert('RGBA')
    except Exception:
        return None


def eased(p: float) -> float:
    p = max(0.0, min(1.0, p))
    return p*p*(3-2*p)


def clip_frame(root: Path, folder: Path) -> list[Path]:
    frames = folder / 'live'
    frames.mkdir(parents=True)
    try:
        command('ffmpeg','-hide_banner','-loglevel','error','-y',
                '-ss','10','-i',str(root / ASSETS['live']),
                '-t','5.5','-vf',f'fps={FPS}',str(frames / '%05d.png'))
    except subprocess.CalledProcessError:
        pass
    return sorted(frames.glob('*.png'))


def sources(root: Path) -> dict[str, Image.Image]:
    result = {}
    for key in ['live_poster','held','before','after']:
        path = root / ASSETS[key]
        if not path.exists():
            raise FileNotFoundError(f'Missing real capture: {path}')
        result[key] = Image.open(path).convert('RGB')
    return result


def scene(t):
    for i,(start,end) in enumerate(SEGMENTS):
        if start <= t < end:
            return i,start,end
    return 3,15,DURATION


def frame(root, t, w, h, mobile, captures, clips, brand):
    im = Image.new('RGB',(w,h),PAPER)
    d = ImageDraw.Draw(im)
    margin = 36 if mobile else 48
    # Header: official vector mark, then a plain editorial provenance label.
    if brand:
        b = fit(brand, 215 if mobile else 250, 62)
        im.paste(b,(margin,20 if mobile else 15),b)
    else:
        label(d,margin,30,'LangSpan',30,INK,True)
    prov = 'EDITED FROM SEPARATE REAL RUNS'
    if mobile: label(d,margin,88,prov,17,MUTED,True)
    else: label(d,w-400,40,prov,16,MUTED,True)

    i,start,end=scene(t)
    stages=['LIVE ACTIVITY','A HELD WRITE','A CHECKED RELEASE','BEFORE / AFTER RELEASE']
    titles=[
        'Agents work in parallel',
        'LangSpan catches a collision',
        'Changes make it to a release',
        'The release clears the queue'
    ]
    title_size = 33 if mobile else 38
    top=130 if mobile else 101
    label(d,margin,top,f'{i+1:02d}  /  {stages[i]}',18 if mobile else 17,CORAL,True)
    label(d,margin,top+31,titles[i],title_size,INK,True)
    panel=(margin,top+99,w-margin*2,h-(top+99)-(114 if mobile else 89))
    x,y,pw,ph=panel
    d.rounded_rectangle((x,y,x+pw,y+ph),radius=16,fill=PANEL,outline=BORDER,width=2)

    if i==0:
        idx=min(int((t-start)*FPS),len(clips)-1)
        shot=Image.open(clips[idx]).convert('RGB') if clips else captures['live_poster']
        if mobile:
            crop=(0,0,1050,min(shot.height,780))
        else:
            # Remove the empty lower half of the real Live capture.
            crop=(0,40,1600,560)
        photo(im,shot,(x+8,y+8,pw-16,ph-58),False,crop)
        label(d,x+20,y+ph-41,'Live dashboard  ·  10× source replay',17 if mobile else 19,SLATE)
    elif i==1:
        shot=captures['held']
        # Crop to the edit and held path; this is a different real run.
        crop=(480,205,1090,605) if mobile else (0,200,1280,600)
        photo(im,shot,(x+8,y+8,pw-16,ph-62),False,crop)
        label(d,x+20,y+ph-48,'2 Claude Code sessions  ·  separate real run',16 if mobile else 19,SLATE)
        label(d,x+20,y+ph-24,'A commit that included another session’s edit was held.',15 if mobile else 18,GREEN)
    elif i==2:
        # Editorial re-telling of one real PR, not a fabricated dashboard screen.
        # The three recorded outcomes appear in their actual delivery order:
        # CI checks pass, changes merge, then the release is published.
        d.rounded_rectangle((x+16,y+16,x+pw-16,y+ph-78),radius=12,fill='#252522',outline='#45443d')
        tiles=[('4 / 4','CI workflows passed'),('11','changes merged'),('v0.35.0','release published')]
        elapsed=t-start
        if mobile:
            cw=pw-54; ch=106; cx=x+27
            start_y=y+47
            for j,(metric,detail) in enumerate(tiles):
                yy=start_y+j*131
                shown=elapsed>=j*1.15
                bg='#312f29' if shown else '#242421'
                stroke='#749d80' if shown else '#45443f'
                d.rounded_rectangle((cx,yy,cx+cw,yy+ch),radius=10,fill=bg,outline=stroke,width=2)
                label(d,cx+18,yy+17,metric,31,GREEN if shown else MUTED,True)
                label(d,cx+210,yy+34,detail,19,INK if shown else MUTED)
                if j<2:
                    label(d,cx+cw//2-10,yy+110,'↓',19,GREEN if shown else MUTED,True)
        else:
            gap=23;cw=(pw-54-gap*2)//3;ch=185;cy=y+96
            for j,(metric,detail) in enumerate(tiles):
                xx=x+27+j*(cw+gap)
                shown=elapsed>=j*1.15
                bg='#312f29' if shown else '#242421'
                stroke='#749d80' if shown else '#45443f'
                d.rounded_rectangle((xx,cy,xx+cw,cy+ch),radius=12,fill=bg,outline=stroke,width=2)
                fs=46 if j<2 else 38
                label(d,xx+25,cy+37,metric,fs,GREEN if shown else MUTED,True)
                label(d,xx+25,cy+112,detail,20,INK if shown else MUTED)
                if j<2:
                    label(d,xx+cw+3,cy+69,'→',23,GREEN,True)
        label(d,x+20,y+ph-54,'Verified in PR #1034  ·  separate real release',17 if mobile else 19,SLATE)
        label(d,x+20,y+ph-29,'github.com/Langspan/LangSpan.dev/pull/1034',14 if mobile else 18,MUTED)
    else:
        after=t>=18
        shot=captures['after' if after else 'before']
        if mobile:
            # Focus on the authentic waiting/release rows, not a tiny full screenshot.
            # Frame the complete waiting/release column; never clip the adjacent card.
            crop=(0,355,752,940)
        else:
            crop=(0,375,1504,845)
        photo(im,shot,(x+8,y+8,pw-16,ph-82),False,crop)
        label(d,x+20,y+ph-69, 'AFTER  ·  v0.21.0' if after else 'BEFORE  ·  11 waiting',19 if mobile else 22,GREEN if after else CORAL,True)
        label(d,x+20,y+ph-36,'Two authentic release snapshots  ·  separate real run',16 if mobile else 19,SLATE)

    # Bottom text and progress: each segment names a distinct piece of evidence.
    bottom=h-88 if mobile else h-67
    label(d,margin,bottom,'A documented shipping path, not one continuous session.',16 if mobile else 18,MUTED)
    gap=7; total_w=w-2*margin; seg_w=(total_w-gap*3)/4
    for j,(aa,bb) in enumerate(SEGMENTS):
        xx=margin+j*(seg_w+gap)
        d.rounded_rectangle((xx,h-38,xx+seg_w,h-29),radius=4,fill='#383832')
        progress=1 if t>=bb else max(0,min(1,(t-aa)/(bb-aa)))
        if progress>0:
            d.rounded_rectangle((xx,h-38,xx+seg_w*progress,h-29),radius=4,fill=CORAL if j==1 else GREEN)

    # Cuts use a 180ms full-frame fade; no invented UI interpolation.
    edge=min(t-start,end-t)
    alpha=eased(edge/0.18)
    if alpha<1:
        shadow=Image.new('RGB',(w,h),PAPER)
        im=Image.blend(shadow,im,alpha)
    return im


def render(root: Path, dest: Path, mobile: bool):
    w,h=(720,900) if mobile else (1280,720)
    dest.mkdir(parents=True,exist_ok=True)
    caps=sources(root)
    brand=logo(root,215 if mobile else 250)
    with tempfile.TemporaryDirectory(prefix='langspan-dashboard-story-') as td:
        tmp=Path(td)
        clips=clip_frame(root,tmp)
        if len(clips)<50:
            raise RuntimeError('Source dashboard video did not decode at least 50 real frames')
        frames=tmp/'frames';frames.mkdir()
        for idx in range(FPS*DURATION):
            t=idx/FPS
            pic=frame(root,t,w,h,mobile,caps,clips,brand)
            pic.save(frames/f'{idx:05d}.png',compress_level=1)
        key='mobile' if mobile else 'desktop'
        prefix=dest/f'dashboard-story-{key}'
        # Static preview shows the real after-release snapshot and stays visible
        # without JavaScript or with reduced motion.
        Image.open(frames/f'{int(19*FPS):05d}.png').save(str(prefix)+'.webp',quality=86,method=6)
        common=['ffmpeg','-hide_banner','-loglevel','error','-y','-framerate',str(FPS),'-i',str(frames/'%05d.png')]
        command(*(common+['-c:v','libx264','-preset','veryfast','-crf','25','-pix_fmt','yuv420p','-movflags','+faststart','-an',str(prefix)+'.mp4']))
        command(*(common+['-c:v','libvpx-vp9','-deadline','realtime','-cpu-used','8','-b:v','0','-crf','38','-row-mt','1','-pix_fmt','yuv420p','-an',str(prefix)+'.webm']))
        for ext in ['mp4','webm']:
            media=str(prefix)+'.'+ext
            result=subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','default=noprint_wrappers=1:nokey=1',media],text=True).strip()
            if abs(float(result)-DURATION)>0.08:
                raise RuntimeError(f'Wrong duration of {media}: {result}')
            print(f'{media}: {Path(media).stat().st_size} bytes, {result} sec')


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[2])
    parser.add_argument('--output',type=Path,default=None)
    parser.add_argument('--mobile-only',action='store_true')
    args=parser.parse_args()
    root=args.root.resolve()
    out=(args.output or (root/'assets/product')).resolve()
    if not args.mobile_only: render(root,out,False)
    render(root,out,True)

if __name__=='__main__':
    main()