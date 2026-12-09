"""Prepare lossless native GIF previews and stills for both store galleries."""
from pathlib import Path
import hashlib
import json
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
NATIVE=ROOT/'.tmp/native'
OUT=ROOT/'media/store'
LEVELS=(0,85,170,255)
COLORS=[(r,g,b) for r in LEVELS for g in LEVELS for b in LEVELS]
TABLE=[v for rgb in COLORS for v in rgb]+[0]*(768-192)
PALETTE=Image.new('P',(1,1));PALETTE.putpalette(TABLE)

def gif_frame(path,platform):
 with Image.open(path) as source:
  frame=source.convert('RGB').quantize(palette=PALETTE,dither=Image.Dither.NONE)
 if platform=='gabbro':
  pixels=frame.load();size=frame.width
  for y in range(size):
   for x in range(size):
    if (2*x-size+1)**2+(2*y-size+1)**2>size*size and pixels[x,y]==0:
     pixels[x,y]=64
 return frame

def main():
 OUT.mkdir(exist_ok=True)
 name=json.loads((ROOT/'watchface/package.json').read_text())['pebble']['displayName']
 records=[]
 for platform in ('emery','gabbro'):
  keys=(['day','dusk','night','rain'] if name=='After Hours' else ['main'])+['palette-'+str(i) for i in range(4)]
  frames=[gif_frame(NATIVE/f'{platform}-{key}.png',platform) for key in keys]
  target=OUT/f'{platform}_01_scenes-colors.gif'
  frames[0].save(target,save_all=True,append_images=frames[1:],duration=1100,loop=0,disposal=2,transparency=64,optimize=False)
  with Image.open(target) as result:
   assert result.n_frames==len(frames)
   assert result.info['loop']==0
  stills=['day','dusk','night','rain'] if name=='After Hours' else ['main','24h','palette-2','palette-3']
  for index,key in enumerate(stills,2):
   path=OUT/f'{platform}_{index:02d}_{key}.gif'
   frame=gif_frame(NATIVE/f'{platform}-{key}.png',platform)
   frame.save(path,transparency=64,optimize=False)
   with Image.open(path) as actual,Image.open(NATIVE/f'{platform}-{key}.png') as expected:
    assert actual.convert('RGB').tobytes()==expected.convert('RGB').tobytes()
  for path in sorted(OUT.glob(platform+'_*')):
   with Image.open(path) as image:
    records.append({'name':path.name,'size':image.size,'frames':image.n_frames,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
 for size,label in ((80,'small'),(144,'large')):
  with Image.open(NATIVE/'gabbro-main.png') as source:
   source.convert('RGB').resize((size,size),Image.Resampling.NEAREST).save(OUT/f'icon-{label}.png')
 (OUT/'manifest.json').write_text(json.dumps(records,indent=2)+'\n')
 print(name, 'prepared 10 native media assets')
if __name__=='__main__':main()
