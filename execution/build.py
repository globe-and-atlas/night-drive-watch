"""Run host checks and produce an isolated fixture or clean production bundle."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import zipfile
ROOT=Path(__file__).resolve().parents[1]
def run(command,**kwargs):
 subprocess.run(command,check=True,**kwargs)
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--fixture',action='store_true');args=parser.parse_args()
 run(['cc','-std=c11','-Wall','-Wextra','-Werror','-I',str(ROOT/'watchface/src/c'),str(ROOT/'execution/test_model.c'),str(ROOT/'watchface/src/c/model.c'),'-o',str(ROOT/'.tmp/test_model')])
 run([str(ROOT/'.tmp/test_model')])
 run(['node',str(ROOT/'execution/test_settings.js')])
 run(['python3',str(ROOT/'execution/prepare_art.py')])
 env={k:v for k,v in os.environ.items() if k!='SCENE_FIXTURE'}
 env['SCENE_FIXTURE']='1' if args.fixture else '0'
 for command in (['pebble','clean'],['pebble','build']):run(command,cwd=ROOT/'watchface',env=env)
 package=json.loads((ROOT/'watchface/package.json').read_text())
 path=ROOT/'.tmp/fixture.pbw' if args.fixture else ROOT/'dist'/(package['pebble']['displayName'].replace(' ','-')+'-0.1.0.pbw')
 shutil.copy2(ROOT/'watchface/build/watchface.pbw',path)
 with zipfile.ZipFile(path) as bundle:
  info=json.loads(bundle.read('appinfo.json'))
  assert info['uuid']==package['pebble']['uuid']
  assert info['targetPlatforms']==package['pebble']['targetPlatforms']
  for target in package['pebble']['targetPlatforms']:
   assert bundle.read(target+'/pebble-app.bin')==(ROOT/f'watchface/build/{target}/pebble-app.bin').read_bytes()
 if not args.fixture:
  nm=Path.home()/'Library/Application Support/Pebble SDK/SDKs/current/toolchain/arm-none-eabi/bin/arm-none-eabi-nm'
  for target in package['pebble']['targetPlatforms']:
   result=subprocess.run([str(nm),str(ROOT/f'watchface/build/{target}/pebble-app.elf')],capture_output=True,text=True,check=True)
   symbols={line.split()[-1] for line in result.stdout.splitlines() if line.split()}
   assert not symbols.intersection({'fixture_hour','fixture_minute','fixture_now','proof'})
 report={'path':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'fixture':args.fixture}
 (ROOT/('.tmp/fixture.json' if args.fixture else '.tmp/production.json')).write_text(json.dumps(report,indent=2)+'\n')
 print(report)
if __name__=='__main__':main()
