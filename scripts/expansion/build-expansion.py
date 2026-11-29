"""Build the 21-breed prototype without changing any existing stage. No photo claims."""
import json,random,sys,hashlib
from pathlib import Path
from generate import art,partition,patterns,normal
root=Path(__file__).resolve().parents[2]; dist=root/'dist'
rows=[r.split('|') for r in Path(__file__).with_name('breeds.tsv').read_text().splitlines()]
assert len(rows)==21
# Add a few specific schematic traits to the legacy drawing generator.
old=Path(__file__).with_name('generate.py').read_text()
old=old.replace("if face=='collie': bh*=.85", "if face=='collie': bh*=.85\n    if face=='whippet': bh*=.62; bw*=1.04\n    if face=='bernese': bh*=1.14")
old=old.replace("if face=='pug':\n        ell(hx-.73", "if face=='schnauzer':\n        ell(hx-1.16,hy+.9,1.05,.80,cream)\n        ell(hx-.75,hy-.62,.56,.20,cream)\n    if face=='terrier':\n        ell(hx+.7,hy-.25,.8,.96,dark)\n    if face=='bernese':\n        ell(hx-.32,hy+.35,.52,1.08,cream)\n        ell(hx-.76,hy-.65,.31,.22,dark)\n        ell(bx-bw*.56,by+.65,bw*.32,.91,cream)\n    if face=='pug':\n        ell(hx-.73")
old=old.replace("if face in ['fox','husky','beagle'] else coat)","if face in ['fox','husky','beagle','tan'] else coat)")
ns={'__name__':'expansion_art'};exec(compile(old,'expansion_art','exec'),ns);art=ns['art']
path=dist/'stages.js'; current=json.loads(path.read_text().strip().removeprefix('window.STAGES=').removesuffix(';'))
assert len(current)==169 and max(x['dog'] for x in current if not x.get('challenge'))==18
# Dedupe shape partitions modulo global rotations and flips against all existing boards for same pose and piece count.
def signature(sol):
    allpts=[p for _,cells in sol for p in cells]
    values=[]
    for swap in (0,1):
      for sx in (-1,1):
       for sy in (-1,1):
        def f(p):
         x,y=p;return (sx*(y if swap else x),sy*(x if swap else y))
        x0=min(f(p)[0] for p in allpts);y0=min(f(p)[1] for p in allpts)
        values.append(tuple(sorted(tuple(sorted((f(p)[0]-x0,f(p)[1]-y0) for p in cells)) for _,cells in sol)))
    return min(values)
used={}
for s in current:
 if not s.get('challenge'):used.setdefault((s['pose'],len(s['solution'])),set()).add(signature(s['solution']))
new=[]; extra=[]; groups=[]; coats=[]; regions={0:[],1:[],2:[],4:[],6:[]}
for dog,r in enumerate(rows,19):
 ja,en,cs,cja,cen,sja,sen,coja,coen,tja,ten,group,num,ear,tail,hair,coat,cream,dark,etype,leg,long,ttype,face=r
 codes=cs.split(','); flag=''.join(chr(127397+ord(c)) for c in ''.join(codes));group=int(group);ear=int(ear);tail=int(tail);hair=int(hair)
 # Descriptive facts are draft Japanese/English; additional translations are deliberately not claimed.
 extra.append(dict(name=[ja,en],flag=flag,country=[cja,cen],size=[sja,sen],coat=[coja,coen],trait=[tja,ten],history=[cja+'にゆかりのある犬種です。','A breed associated with '+cen+'.'],fact=[tja,ten],work=['伴侶犬','Companion dog'] if group==9 else ['犬種標準を参照','See breed standard'],source='https://www.fci.be/en/nomenclature/',standard=int(num),countries=codes,ear=ear,tail=tail,hair=hair,proOnly=True))
 groups.append(group);coats.append([coja,coen]);reg=0 if codes[0]=='CN' else 2 if codes[0] in ('US','CA') else 4 if codes[0]=='CD' else 6 if codes[0]=='AU' else 1;regions[reg].append(dog)
 profile=(coat,cream,dark,etype,float(leg),float(long),ttype,face)
 for pose,scale in enumerate((.78,1.07,1.56)):
  lo,hi=[(4,6),(7,12),(13,24)][pose]
  for trial in range(32):
   w,h,palette,pixels=art(profile,pose,scale)
   mask={(x,y) for x,y,_ in pixels}
   for salt in range(30):
    parts=partition(mask,dog*10007+pose*137+salt*7919)
    if not lo<=len(parts)<=hi:break
    sol=[[label,sorted(cells)] for label,cells in parts]; sig=signature(sol);key=(pose,len(sol))
    if sig not in used.setdefault(key,set()):break
   else:scale*=1.025;continue
   if lo<=len(parts)<=hi and sig not in used[key]:break
   scale*=1.065 if len(parts)<lo else .94
  else:raise RuntimeError((dog,pose,len(parts)))
  used[key].add(sig); random.Random(dog*901+pose).shuffle(sol)
  aw,ah,ap,pts=art(profile,pose,10,1); image=[['.']*aw for _ in range(ah)]
  for x,y,p in pts:image[y][x]=p
  new.append(dict(id=f'{dog}-{pose}',dog=dog,pose=pose,difficulty=pose,w=w,h=h,palette=palette,pixels=pixels,solution=sol,coat='classic',image=[''.join(row) for row in image],imagePalette=ap,expansionPreview=True))
 print(dog,en, [len(s['solution']) for s in new[-3:]],flush=True)
assert len(new)==63
path.write_text('window.STAGES='+json.dumps(current+new,ensure_ascii=False,separators=(',',':'))+';\n')
# Append only new records, preserving existing breed and coat order.
for b in extra:
 b['earIndex']=b.pop('ear');b['tailIndex']=b.pop('tail');b['hairIndex']=b.pop('hair')
with (dist/'breeds.js').open('a') as f:
 f.write('\n// No.014: Pro expansion preview. Portraits and locale review pending.\nfor(const b of '+json.dumps(extra,ensure_ascii=False,separators=(',',':'))+'){const {earIndex,tailIndex,hairIndex,...data}=b;window.BREEDS.push({...data,ears:earTypes[earIndex],tail:tailTypes[tailIndex],hair:coatTypes[hairIndex]});}\nbreedGroups.push(...'+json.dumps(groups)+');\n')
with (dist/'world.js').open('a') as f:f.write('\nclassicCoats.push(...'+json.dumps(coats,ensure_ascii=False)+');\n')
with (dist/'explore.js').open('a') as f:
 for i,ids in regions.items():f.write(f'\nregions[{i}][2].push(...{json.dumps(ids)});')
print('PASS',len(current),'+',len(new),'new boards')
