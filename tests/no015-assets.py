"""Decode every shipped raster, compare checksums, and flag similar full portraits."""
from pathlib import Path
import hashlib,json,itertools
from PIL import Image
import numpy as np
root=Path(__file__).resolve().parents[1]
dist=root/'dist'
read=lambda f:json.loads((dist/f).read_text().split('=',1)[1].strip().rstrip(';'))
manifest=read('portraits.js')
stages=read('stages.js')
data={}
pixels={}
hashes={}
for f in dist.iterdir():
    if f.suffix.lower() not in {'.png','.webp','.jpg','.jpeg'}:continue
    with Image.open(f) as im:
        im.load()
        data[f.name]=hashlib.sha256(f.read_bytes()).hexdigest()
        if '-full.webp' in f.name:
            pixels[f.name]=hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()
            a=np.asarray(im.convert('L').resize((9,8),Image.Resampling.LANCZOS))
            hashes[f.name]=int.from_bytes(np.packbits(a[:,1:]>a[:,:-1]).tobytes(),'big')
for key,p in manifest.items():
    for size in ('full','thumb'):assert data[p[size]]==p[size+'Sha256'],key
assert {f for f in data if f.endswith('.webp')}=={p[k] for p in manifest.values() for k in ('full','thumb')}
same=[(a,b) for a,b in itertools.combinations(pixels,2) if pixels[a]==pixels[b]]
near=[(a,b) for a,b in itertools.combinations(hashes,2) if (hashes[a]^hashes[b]).bit_count()<=4]
new=[s for s in stages if not s.get('challenge') and s['dog']>=19]
art={s['id']:hashlib.sha256(json.dumps([s.get('art'),s['imagePalette']]).encode()).hexdigest() for s in new}
assert len(set(art.values()))==243
cover={p['dog'] for p in manifest.values() if p['pose']==1}
active=[s for s in stages if s.get('challenge') or s['pose']<5]
result=dict(definitions=len(stages),active=len(active),representatives=len(cover),photoCount=len(manifest),webpCount=len(manifest)*2,decodedRasters=len(data),proIcons=len(art),duplicatePhotos=same,similarPhotoPairs=near,webPayloadBytes=sum(p.stat().st_size for p in dist.rglob('*') if p.is_file()),fullWebpBytes=sum((dist/f).stat().st_size for f in pixels),thumbWebpBytes=sum((dist/p['thumb']).stat().st_size for p in manifest.values()),peakFullImageRgbaBytes=1024*1024*4)
(root/'docs/no015/assets.json').write_text(json.dumps(result,indent=2))
print({k:v if not isinstance(v,list) else len(v) for k,v in result.items()})
assert len(cover)==100 and not same and len(manifest)==100
assert sum(1 for p in manifest.values() if p['pose']==1 and p['coat']=='classic')==100
