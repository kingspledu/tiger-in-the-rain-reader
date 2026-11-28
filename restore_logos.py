"""Non-generative logo removal. Back up originals, then repair only the marked ROI.

Text-only logos use a shared glyph mask and OpenCV interpolation. Badges use
local interpolation with panel borders extended from intact adjacent pixels.
Original PDF files are never changed. Run: python restore_logos.py
"""
from pathlib import Path
import json
import shutil
import cv2
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).parent
BACKUP = ROOT / 'tmp' / 'original-images'
FILES = sorted((ROOT / 'docs/images').glob('*/*.webp'))
BADGES = {0,4,20,24,30,38,41,42,43,44,47,49,50,52,67,68,70,72,76,77,78,79,85,94,110,111,112,118,124,131,132,134}

def original(path):
    backup = BACKUP / path.parent.name / path.name
    backup.parent.mkdir(parents=True, exist_ok=True)
    if not backup.exists():
        shutil.copy2(path, backup)
    return np.array(Image.open(backup).convert('RGB'))

def copy_patch(image, index):
    x,y=1885,1105
    result=image.copy()
    mask=np.zeros(image.shape[:2],np.uint8);mask[y:,x:]=255
    panels={0,30,67,68,70,72,76,77,78,79,85,110,111,112,118,134}
    if index in panels:
        gray=cv2.cvtColor(image,cv2.COLOR_RGB2GRAY)
        def runs(values):
            points=np.flatnonzero(values);groups=np.split(points,np.where(np.diff(points)>1)[0]+1)
            return [g for g in groups if 2<=len(g)<=15]
        hr=runs(np.median(gray[y:,x-8:x-2],axis=1)<105)
        vr=runs(np.median(gray[y-10:y-2,x:],axis=0)<105)
        horizontal=max(hr,key=len)+y if hr else None
        vertical=max(vr,key=lambda g:g[-1])+x if vr else None
        if horizontal is not None:
            # Include antialiasing and the adjacent background as guide pixels.
            lo=max(y,int(horizontal[0])-2);hi=min(1152,int(horizontal[-1])+3)
            end=int(vertical[-1])+1 if vertical is not None else 2064
            stripe=np.median(image[lo:hi,x-10:x-3],axis=1).astype(np.uint8)
            result[lo:hi,x:end]=stripe[:,None,:];mask[lo:hi,x:end]=0
        if vertical is not None:
            lo=max(x,int(vertical[0])-2);hi=min(2064,int(vertical[-1])+3)
            end=int(horizontal[-1])+1 if horizontal is not None else 1152
            stripe=np.median(image[y-10:y-3,lo:hi],axis=0).astype(np.uint8)
            result[y:end,lo:hi]=stripe[None,:,:];mask[y:end,lo:hi]=0
    # Interpolation is limited to the covered region; no model or new imagery.
    result[1020:,1764:]=cv2.inpaint(result[1020:,1764:],mask[1020:,1764:],4,cv2.INPAINT_TELEA)
    # Individually checked panel corners. Copy their intact horizontal/vertical
    # profiles rather than allowing a dark border to bleed into the margin.
    corners={0:(2034,2047,1128,1141),30:(2016,2027,1115,1128),
      67:(1970,1982,1123,1135),68:(1947,1957,1129,1139),
      70:(2025,2035,1118,1129),72:(2023,2034,1121,1132),
      76:(2016,2026,1124,1135),77:(2017,2027,1124,1135),
      78:(2017,2027,1124,1135),79:(2017,2027,1124,1135),
      85:(2022,2035,1115,1127),110:(2022,2037,1119,1133),
      111:(2022,2037,1120,1133),112:(1912,1925,1133,1145),
      118:(2035,2047,1117,1129)}
    if index in corners:
        vx0,vx1,hy0,hy1=corners[index]
        # Smooth background continuation inside the panel, bounded by its
        # original top/left colors, avoids shadows from the removed overlay.
        top=image[y-1,x:vx0].astype(np.float32)
        left=np.median(image[y:hy0,x-6:x],axis=1).astype(np.float32)
        anchor=np.median(image[y-1,x-6:x],axis=0).astype(np.float32)
        result[y:hy0,x:vx0]=np.clip(top[None,:,:]+left[:,None,:]-anchor,0,255).astype(np.uint8)
        profile=np.median(image[hy0:,1868:1878],axis=1).astype(np.uint8)
        result[hy0:,x:]=profile[:,None,:]
        profile=np.median(image[1092:1100,vx0:],axis=0).astype(np.uint8)
        result[y:hy0,vx0:]=profile[None,:,:]
        # Keep the exterior corner as paper and join the two existing strokes.
        result[hy0:hy1,vx1:]=np.median(image[1092:1100,vx1:],axis=0).astype(np.uint8)[None,:,:]
    if index == 134:
        result[y:,x:]=np.median(image[y:,1830:1840],axis=1).astype(np.uint8)[:,None,:]
    return result, {'kind':'local interpolation with border guides','region':[x,y,2064-x,1152-y]}

def main():
    reference = original(FILES[10])
    # The repeated logo has identical glyph placement, including its icon.
    glyph = (cv2.cvtColor(reference,cv2.COLOR_RGB2GRAY)[1117:1144,1897:2056] < 245).astype(np.uint8)*255
    glyph = cv2.dilate(glyph,np.ones((3,3),np.uint8))
    records=[]
    sheet=Image.new('RGB',(1800,((len(FILES)+5)//6)*125),'#eeeeee'); draw=ImageDraw.Draw(sheet)
    for index,path in enumerate(FILES):
        image=original(path)
        if index in BADGES:
            fixed,record=copy_patch(image,index)
        else:
            # Work on a small ROI to keep interpolation local and inexpensive.
            fixed=image.copy(); roi=image[1108:1152,1888:2064].copy()
            mask=np.zeros(roi.shape[:2],np.uint8);mask[9:36,9:168]=glyph
            roi=cv2.inpaint(roi,mask,3,cv2.INPAINT_TELEA)
            fixed[1108:1152,1888:2064]=roi
            record={'kind':'glyph interpolation'}
        Image.fromarray(fixed).save(path,format='WEBP',lossless=True,method=0)
        record.update(index=index,file=str(path.relative_to(ROOT)));records.append(record)
        x=index%6*300;y=index//6*125
        sheet.paste(Image.fromarray(fixed).crop((1764,1052,2064,1152)),(x,y+23))
        draw.text((x+4,y+4),f'{index:03} {path.parent.name}/{path.stem}',fill='black')
        print(index,path.parent.name,path.stem,flush=True)
    sheet.save(ROOT/'tmp/all-after.jpg',quality=95)
    (ROOT/'tmp/restoration-log.json').write_text(json.dumps(records,indent=2),encoding='utf-8')

if __name__ == '__main__': main()
