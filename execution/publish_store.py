"""Publish reviewed native media once and separately verify public gallery bytes.
Run with the installed Pebble tool Python environment for SDK authentication.
"""
import argparse
from contextlib import ExitStack
import hashlib
import json
from pathlib import Path
import sys
import time
import zipfile
import requests
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'execution'))
from publish_watchface_updates import account_mapping,fetch,listing,PublishCommand
ROOT=Path(__file__).resolve().parents[1]
STATE=ROOT/'.tmp/store'
API='https://appstore-api.repebble.com'

def sha(data):
 return hashlib.sha256(data).hexdigest()

def save(path,value):
 path.parent.mkdir(parents=True,exist_ok=True)
 temporary=path.with_suffix('.new')
 temporary.write_text(json.dumps(value,indent=2)+'\n')
 temporary.replace(path)

def validate():
 package=json.loads((ROOT/'watchface/package.json').read_text())
 report=json.loads((ROOT/'.tmp/production.json').read_text())
 pbw=Path(report['path'])
 assert not report['fixture'] and sha(pbw.read_bytes())==report['sha256']
 with zipfile.ZipFile(pbw) as bundle:
  app=json.loads(bundle.read('appinfo.json'))
  assert app['uuid']==package['pebble']['uuid'] and app['versionLabel']==package['version']
  assert app['targetPlatforms']==['emery','gabbro']
 report.update(uuid=app['uuid'],version=app['versionLabel'],name=package['pebble']['displayName'])
 assets=[]
 manifest=json.loads((ROOT/'media/store/manifest.json').read_text())
 for platform,size in (('emery',(200,228)),('gabbro',(260,260))):
  group=sorted((ROOT/'media/store').glob(platform+'_*'))
  assert len(group)==5 and group[0].name==platform+'_01_scenes-colors.gif'
  for path in group:
   expected=next(item for item in manifest if item['name']==path.name)
   assert sha(path.read_bytes())==expected['sha256']
   with Image.open(path) as image:
    assert image.size==size and image.n_frames==expected['frames']
    if path==group[0]:
     assert image.n_frames>=5 and image.info['loop']==0
    else:assert image.n_frames==1
  assets.extend(group)
 return pbw,report,assets

def publish():
 pbw,report,assets=validate()
 receipt=ROOT/'release/store-release.json'
 guard=STATE/'inflight.json'
 if receipt.exists():
  print('Existing receipt. Skipping POST.',flush=True)
  return
 if guard.exists():raise RuntimeError('Ambiguous previous write. Reconcile before another upload.')
 token,mapping=account_mapping()
 if PublishCommand._lookup_app_id_case_insensitive(mapping,report['uuid']):
  raise RuntimeError('UUID already belongs to a listing. Reconcile before another upload.')
 data={'name':report['name'],'type':'watchface','expectedUuid':report['uuid'],
       'version':report['version'],'description':(ROOT/'media/description.txt').read_text(),
       'source':'','visible':'true','isPublished':'true',
       'releaseNotes':(ROOT/'media/release-notes.txt').read_text()}
 save(guard,{'uuid':report['uuid'],'sha256':report['sha256'],'started_at':time.time()})
 with ExitStack() as stack:
  paths=[('pbwFile',pbw),('iconSmall',ROOT/'media/store/icon-small.png'),('iconLarge',ROOT/'media/store/icon-large.png')]
  paths.extend(('screenshots_'+path.name.split('_')[0],path) for path in assets)
  files=[(key,(path.name,stack.enter_context(path.open('rb')),'image/gif' if path.suffix=='.gif' else 'image/png' if path.suffix=='.png' else 'application/octet-stream')) for key,path in paths]
  try:
   response=requests.post(API+'/api/dashboard/apps',headers={'Authorization':'Bearer '+token},data=data,files=files,timeout=(15,300))
  except requests.RequestException:
   raise RuntimeError('Upload outcome ambiguous. Guard retained. Do not repeat POST.') from None
 if not response.ok:
  save(STATE/'error.json',{'status':response.status_code,'body':response.text[:1000]})
  raise RuntimeError('Upload failed. Inspect the guarded receipt before retrying.')
 payload=response.json()
 save(STATE/'response.json',payload)
 app_id=PublishCommand._extract_app_id(payload)
 if not app_id:raise RuntimeError('Successful response has no app ID. Reconcile the guard.')
 result={'app_id':app_id,'name':report['name'],'version':report['version'],'uuid':report['uuid'],
         'url':f'https://apps.repebble.com/{app_id}','sha256':report['sha256'],'public_verified':False,
         'screenshot_results':payload.get('screenshotResults',{})}
 save(receipt,result)
 guard.unlink()
 if result['screenshot_results'].get('failed'):raise RuntimeError('Media upload failed. Do not repeat release POST.')
 print(result['url'],flush=True)

def verify():
 pbw,report,assets=validate()
 receipt=ROOT/'release/store-release.json'
 result=json.loads(receipt.read_text())
 page=listing(result['app_id'])
 download=next(url for url in page['downloads'] if '/'+report['version']+'/' in url)
 assert sha(fetch(download))==report['sha256']
 galleries=json.loads((STATE/'ui-gallery.json').read_text())
 matched=[]
 for platform in ('emery','gabbro'):
  group=[path for path in assets if path.name.startswith(platform+'_')]
  urls=galleries[platform]
  assert len(urls)==len(group)==5
  for path,url in zip(group,urls,strict=True):
   if url.startswith('/'):url=API+url
   assert sha(fetch(url))==sha(path.read_bytes()),path.name
   matched.append({'filename':path.name,'url':url,'sha256':sha(path.read_bytes())})
 proof=dict(result,pbw_url=download,pbw_exact=True,gallery_order=galleries,matched_assets=matched,public_verified=True)
 save(ROOT/'release/public-proof.json',proof)
 result['public_verified']=True
 save(receipt,result)
 print('PUBLIC VERIFIED '+result['url'],flush=True)

if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('action',choices=['validate','publish','verify'])
 args=parser.parse_args()
 if args.action=='validate':validate();print('VALID')
 elif args.action=='publish':publish()
 else:verify()
