"""Capture and verify real native emulator frames with isolated flash and ports."""
import bz2
from datetime import datetime, timezone
import json
from pathlib import Path
import socket
import subprocess
import time
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
SDK=Path.home()/'Library/Application Support/Pebble SDK/SDKs/4.33.1'
OUT=ROOT/'.tmp/native'
PACKAGE=json.loads((ROOT/'watchface/package.json').read_text())
UUID=PACKAGE['pebble']['uuid']
WEATHER=PACKAGE['pebble']['displayName']=='After Hours'

def run(command):
 result=subprocess.run(command,capture_output=True,text=True,timeout=100)
 with (OUT/'commands.log').open('a') as log:log.write(result.stdout+result.stderr)
 if result.returncode:raise RuntimeError('Native command failed; see '+str(OUT/'commands.log'))
 return result.stdout

def port():
 with socket.socket() as sock:
  sock.bind(('127.0.0.1',0))
  return sock.getsockname()[1]

def capture_platform(platform,size):
 firmware=SDK/'sdk-core/pebble'/platform/'qemu'
 flash=OUT/f'{platform}-flash.bin'
 with bz2.open(firmware/'qemu_spi_flash.bin.bz2','rb') as source:flash.write_bytes(source.read())
 serial,console,monitor=port(),port(),port()
 command=[str(SDK/'toolchain/bin/qemu-pebble'),'-rtc','base=localtime','-serial','null',
  '-serial',f'tcp::{serial},server=on,wait=off','-serial',f'tcp::{console},server=on,wait=off',
  '-monitor',f'tcp::{monitor},server=on,wait=off','-kernel',str(firmware/'qemu_micro_flash.bin'),
  '-machine',f'pebble-{platform}','-cpu','cortex-m33','-drive',f'if=mtd,format=raw,file={flash}',
  '-audio','driver=none,id=audio0','-display','none']
 base=['--qemu',f'localhost:{serial}','--platform',platform]
 def send(values):
  run(['pebble','send-app-message',*base,'--app-uuid',UUID,'--int',*[f'{key}={value}' for key,value in values.items()]])
  time.sleep(.25)
 def screenshot(name):
  path=OUT/f'{platform}-{name}.png'
  run(['pebble','screenshot',*base,'--no-open','--no-correction',str(path)])
  with Image.open(path) as shot:
   assert shot.size==size
   return shot.convert('RGB')
 with (OUT/f'{platform}-qemu.log').open('wb') as log:
  process=subprocess.Popen(command,stdout=log,stderr=subprocess.STDOUT)
  try:
   deadline=time.monotonic()+30
   while True:
    if process.poll() is not None:raise RuntimeError('QEMU exited')
    try:
     with socket.create_connection(('127.0.0.1',serial),timeout=.2):break
    except OSError:
     if time.monotonic()>deadline:raise TimeoutError('QEMU serial unavailable')
     time.sleep(.2)
   install=['pebble','install',*base,str(ROOT/'.tmp/fixture.pbw')]
   run(install)
   time.sleep(2)
   now=int(datetime(2026,11,19,22,8,tzinfo=timezone.utc).timestamp())
   send({10000:1,10001:0,10002:0,10003:0,11000:22,11001:8,11002:now,11022:1})
   send({10005:now-60,10006:3})
   proof=screenshot('proof')
   assert proof.getpixel((size[0]//2-3,20))==(255,0,255)
   assert proof.getpixel((size[0]//2+3,20))==(0,255,0)
   send({11022:0})
   sample=screenshot('main')
   assert len(set(sample.get_flattened_data()))>12
   send({10000:2,11000:23,11001:59})
   screenshot('24h')
   for palette in range(4):
    send({10002:palette})
    screenshot(f'palette-{palette}')
   for date in range(4):
    send({10001:date})
    screenshot(f'date-{date}')
   if WEATHER:
    send({10001:0,10002:0,10000:1})
    for name,hour in (('day',10),('dusk',18),('night',22)):
     send({11000:hour,10003:0})
     send({10005:now,10006:0})
     screenshot(name)
    send({10005:now,10006:3})
    screenshot('rain')
    send({11002:now+5401})
    screenshot('stale')
   send({10000:2,10001:0,10002:2,11000:23,11001:59})
   before=screenshot('saved')
   run(install)
   time.sleep(1)
   send({11000:23,11001:59})
   after=screenshot('restored')
   assert before.tobytes()==after.tobytes(),(platform,'persistence changed pixels')
   return {'platform':platform,'native_size':size,'fixture_markers':True,'settings_persist':True}
  finally:
   process.terminate()
   process.wait(timeout=12)

def main():
 OUT.mkdir(exist_ok=True)
 checks=[]
 for platform,size in (('emery',(200,228)),('gabbro',(260,260))):
  checks.append(capture_platform(platform,size))
  print(checks[-1],flush=True)
 (OUT/'verification.json').write_text(json.dumps(checks,indent=2)+'\n')
if __name__=='__main__':main()
