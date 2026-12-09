"""Convert original scene artwork into native Pebble display resources."""
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
def main():
 source=Image.open(ROOT/'assets/source/scene.png').convert('RGB')
 for platform,size in (('emery',(200,228)),('gabbro',(260,260)),('chalk',(180, 180)),('basalt',(144, 168))):
  native=source.resize(size,Image.Resampling.NEAREST)
  native.putdata([tuple(round(c/85)*85 for c in pixel) for pixel in native.get_flattened_data()])
  native.save(ROOT/f'watchface/resources/images/scene~{platform}.png')
if __name__=='__main__':main()
