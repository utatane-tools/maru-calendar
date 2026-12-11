import json, urllib.request, urllib.parse, time, pathlib, io, re
from PIL import Image, ImageOps
out=pathlib.Path('games/art')
manifest=json.loads((out/'credits.json').read_text())
subjects=[
('clownfish','Amphiprion ocellaris'),('blue tang','Paracanthurus hepatus'),('yellow tang','Zebrasoma flavescens'),('lionfish','Pterois volitans'),('whale shark','Rhincodon typus'),('great white shark','Carcharodon carcharias'),('manta ray','Mobula birostris'),('seahorse','Hippocampus reidi'),('green sea turtle','Chelonia mydas'),('humpback whale','Megaptera novaeangliae'),('bottlenose dolphin','Tursiops truncatus'),('octopus','Octopus vulgaris'),('moon jellyfish','Aurelia aurita'),('cuttlefish','Sepia officinalis'),('starfish','Protoreaster nodosus'),('lobster','Homarus americanus'),('sea urchin','Diadema setosum'),('moray eel','Gymnothorax javanicus')]
def get(url):
 for attempt in range(5):
  try:
   with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'MemoriaOfflineArt/2.0 (https://github.com/utatane-tools/maru-calendar)'}),timeout=45) as r:return r.read()
  except Exception:
   if attempt==4:raise
   time.sleep(5*(attempt+1))
new=[]; images=[];used=set()
for i,(name,species) in enumerate(subjects):
 params=dict(action='query',generator='search',gsrsearch='"'+species+'" filetype:bitmap',gsrnamespace=6,gsrlimit=50,prop='imageinfo',iiprop='url|extmetadata',iiurlwidth=800,format='json')
 data=json.loads(get('https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(params)))
 candidates=[]
 for p in data.get('query',{}).get('pages',{}).values():
  title=p['title'];info=p.get('imageinfo',[{}])[0];m=info.get('extmetadata',{});lic=m.get('LicenseShortName',{}).get('value','')
  if species.lower() not in title.lower().replace('_',' ') or title in used or not lic.startswith(('CC BY','CC0','Public domain','PDM')) or 'NC' in lic or 'ND' in lic or not info.get('thumburl'):continue
  if re.search(r'skeleton|skull|museum|map|stamp|diagram|dissection|fossil|logo|distribution|drawing|illustration|market|dead|cooked',title,re.I):continue
  candidates.append((p,info,m,lic))
 for p,info,m,lic in sorted(candidates,key=lambda c:c[0].get('index',99)):
  try:
   im=ImageOps.exif_transpose(Image.open(io.BytesIO(get(info['thumburl'])))).convert('RGB')
   if min(im.size)<180:continue
   # Preserve the complete image without stretching or clipping the animal.
   bg=ImageOps.fit(im,(300,420)).filter(__import__('PIL.ImageFilter',fromlist=['GaussianBlur']).GaussianBlur(24))
   from PIL import ImageEnhance
   bg=ImageEnhance.Brightness(bg).enhance(.55)
   fg=ImageOps.contain(im,(300,420))
   bg.paste(fg,((300-fg.width)//2,(420-fg.height)//2))
   buf=io.BytesIO();bg.save(buf,'WEBP',quality=88)
  except Exception:continue
  filename=f'3-{i}.webp';images.append((filename,buf.getvalue()));used.add(p['title'])
  new.append(dict(file=filename,subject=name,source=info['descriptionurl'],license=lic,author=m.get('Artist',{}).get('value','')))
  print(name,p['title'],flush=True);break
 else:raise RuntimeError('No verified species-title image: '+species)
 time.sleep(1)
assert len(images)==18
for filename,data in images:(out/filename).write_bytes(data)
byfile={x['file']:x for x in new}
manifest=[byfile.get(x['file'],x) for x in manifest]
assert len(manifest)==198
(out/'credits.json').write_text(json.dumps(manifest,ensure_ascii=False))
