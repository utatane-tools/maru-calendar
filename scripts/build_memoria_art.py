import json, urllib.request, urllib.parse, time, base64, pathlib, io
from PIL import Image
sets = [
("植物図鑑","cherry blossom botanical illustration|rose botanical illustration|sunflower botanical illustration|cactus botanical illustration|bamboo botanical illustration|maple botanical illustration|lotus botanical illustration|wisteria botanical illustration|tulip botanical illustration|fern botanical illustration|orchid botanical illustration|lavender botanical illustration|hydrangea botanical illustration|daffodil botanical illustration|pine botanical illustration|ginkgo botanical illustration|poppy botanical illustration|magnolia botanical illustration"),
("野生動物","wolf|tiger|elephant|fox|deer|brown bear|giant panda|barn owl|giraffe|penguin|rabbit|lion|zebra|kangaroo|koala|rhinoceros|cheetah|squirrel"),
("海洋生物","bluefin tuna|clownfish|humpback whale|bottlenose dolphin|scallop shell|green sea turtle|salmon fish|sardine fish|yellow tang|blue tang fish|seahorse|manta ray|sea otter|lobster|hermit crab|starfish|abalone shell|flying fish"),
("宇宙","Saturn NASA|Earth blue marble NASA|Moon NASA|Jupiter NASA|Mars NASA|Neptune NASA|Uranus NASA|Mercury NASA|Venus NASA|Andromeda galaxy NASA|Orion nebula NASA|Crab nebula NASA|Pillars of Creation NASA|Sombrero galaxy NASA|Halley comet NASA|Pluto NASA|Io moon NASA|Europa moon NASA"),
("世界建築","Eiffel Tower|Great Pyramid Giza|Taj Mahal|Colosseum Rome|Big Ben London|Sydney Opera House|Himeji Castle|Sagrada Familia|Golden Gate Bridge|Leaning Tower Pisa|Parthenon Athens|Mont Saint Michel|Angkor Wat|Petra Treasury|Saint Basil Cathedral|Brandenburg Gate|Tower Bridge|Burj Khalifa"),
("鉱物標本","amethyst mineral|pyrite mineral|malachite mineral|quartz crystal|fluorite mineral|opal gemstone|amber fossil|diamond crystal|azurite mineral|hematite mineral|garnet mineral|calcite mineral|sulfur crystal|obsidian stone|labradorite mineral|turquoise mineral|galena mineral|aquamarine crystal"),
("料理","sushi platter|ramen bowl|gyoza dumplings|pizza margherita|hamburger|Japanese curry rice|tempura|spaghetti carbonara|croissant|pancakes|chocolate cake|tacos|fried rice|omelette|steak dinner|ice cream sundae|sandwich|paella"),
("名画","Monet Water Lilies painting|Van Gogh Starry Night painting|Vermeer Milkmaid|Vermeer Girl with Pearl Earring|Leonardo Mona Lisa|Klimt The Kiss painting|Munch The Scream painting|Turner Fighting Temeraire|Botticelli Birth of Venus|Monet Impression Sunrise|Cezanne Mont Sainte Victoire|Seurat Sunday Afternoon Grande Jatte|Renoir Luncheon Boating Party|Degas ballet painting|Rembrandt Night Watch|Goya umbrella painting|Constable Hay Wain|Delacroix Liberty Leading People"),
("幻想生物","medieval manuscript dragon|medieval manuscript unicorn|medieval manuscript griffin|medieval manuscript phoenix|medieval manuscript centaur|medieval manuscript mermaid|medieval manuscript basilisk|medieval manuscript pegasus|medieval manuscript lion|medieval manuscript elephant|medieval manuscript owl|medieval manuscript serpent|medieval manuscript stag|medieval manuscript bear|medieval manuscript fox|medieval manuscript eagle|medieval manuscript rabbit|medieval manuscript whale"),
("アンティーク","antique pocket watch|antique gramophone|antique fountain pen|antique terrestrial globe|antique brass key|antique oil lamp|antique typewriter|antique camera|antique compass|antique telescope|antique sewing machine|antique telephone|antique violin|antique bicycle|antique lantern|antique teapot|antique binoculars|antique hourglass"),
("浮世絵","Hiroshige ukiyo-e rain bridge|Hokusai red Fuji print|Hiroshige snow Kambara|Hokusai waterfall print|Hiroshige plum garden|Hokusai Kajikazawa print|Hiroshige Naruto whirlpools|Hokusai bridge print|Hiroshige moon print|Hokusai fishing print|Hiroshige fox fires print|Hokusai crane print|Hiroshige bamboo print|Hokusai peony print|Hiroshige cherry blossom print|Hokusai tiger print|Hiroshige mountain print|Hokusai carp print")]
def get(url):
 for attempt in range(5):
  try:
   with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'MemoriaOfflineArt/1.0 (https://github.com/utatane-tools/maru-calendar)'}),timeout=45) as r:return r.read()
  except Exception:
   if attempt==4:raise
   time.sleep(5*(attempt+1))
out=pathlib.Path('games/art');out.mkdir(exist_ok=True)
manifest=[];used=set()
for t,(name,queries) in enumerate(sets,1):
 for i,q in enumerate(queries.split('|')):
  target=out/f'{t}-{i}.webp'
  params=dict(action='query',generator='search',gsrsearch=q+' filetype:bitmap',gsrnamespace=6,gsrlimit=20,prop='imageinfo',iiprop='url|extmetadata',iiurlwidth=400,format='json')
  data=json.loads(get('https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(params)))
  for p in sorted(data.get('query',{}).get('pages',{}).values(),key=lambda p:p.get('index',99)):
   info=p.get('imageinfo',[{}])[0];m=info.get('extmetadata',{});license=m.get('LicenseShortName',{}).get('value','')
   if p['title'] in used or not license.startswith(('CC BY','CC0','Public domain','PDM')) or 'NC' in license or 'ND' in license or not info.get('thumburl'):continue
   try:
    im=Image.open(io.BytesIO(get(info['thumburl']))).convert('RGB');im.thumbnail((400,400));im.save(target,'WEBP',quality=85)
   except Exception:continue
   used.add(p['title']);manifest.append(dict(file=target.name,subject=q,source=info['descriptionurl'],license=license,author=m.get('Artist',{}).get('value','')));break
  else:raise RuntimeError('No image: '+q)
  print(t,i,q,flush=True);time.sleep(1)
(out/'credits.json').write_text(json.dumps(manifest,ensure_ascii=False))
assert len(manifest)==198
