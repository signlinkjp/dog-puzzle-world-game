"""Append verified v0.4 boards while keeping the complete v0.3 stage data."""
from pathlib import Path
import importlib.util, json, random
from generate import art, profiles, partition
spec=importlib.util.spec_from_file_location('v3',Path('generate-v3.py'))
v3=importlib.util.module_from_spec(spec);spec.loader.exec_module(v3)
previous=json.loads(Path('v030-stages.js').read_text().strip().removeprefix('window.STAGES=').removesuffix(';'))
dogs=[*profiles,*v3.new_profiles,
    ('#eee8dc','#fffdf1','#a79ca6','point',1.51,1.12,'plume','samoyed'),
    ('#e8d5bf','#fff6e8','#986041','butterfly',.85,.80,'plume','papillon')]
coats={
    (15,'cream'):('#e5cdac','#fff1ce','#ac8c6f'),
    (16,'white-black'):('#efe6dc','#fff8ed','#4b3b4b'),
}
def illustration(profile,pose,scale=16):
    w,h,palette,points=art(profile,pose,scale,1)
    image=[['.']*w for _ in range(h)]
    for x,y,ink in points:image[y][x]=ink
    return dict(image=[''.join(row) for row in image],imagePalette=palette)

def stage(dog,pose,difficulty,start,coat='classic'):
    p=dogs[dog]
    if (dog,coat) in coats:p=(*coats[dog,coat],*p[3:])
    scale=start
    hi=[6,12,24,40,79][difficulty]
    lo=[4,7,13,25,41][difficulty]
    for i in range(22):
        w,h,palette,pixels=art(p,pose,scale)
        parts=partition({(x,y) for x,y,_ in pixels},dog*13+pose+int(coat!='classic')*401)
        if lo<=len(parts)<=hi:break
        scale*=1.06 if len(parts)<lo else .94
    assert lo<=len(parts)<=hi,(dog,pose,len(parts))
    random.Random(dog*73+pose).shuffle(parts)
    return dict(id=f'{dog}-{pose}'+('' if coat=='classic' else '-'+coat),
                dog=dog,pose=pose,difficulty=difficulty,w=w,h=h,palette=palette,pixels=pixels,
                solution=[[k,sorted(g)] for k,g in parts],coat=coat,**illustration(p,pose))

def pure_dogs():
    added=[]
    for dog,pose in [(15,1),(16,0),(12,1),(13,1),(8,3),(14,0),(3,1),(10,1),(9,1),(11,1)]:
        seen=set()
        for raw in range(100,200):
            _,_,_,pixels=art(dogs[dog],pose,raw/100)
            mask=frozenset((x,y) for x,y,_ in pixels)
            if not 59<=len(mask)<=61 or mask in seen:continue
            seen.add(mask)
            neighbors=lambda p:[(p[0]+a,p[1]+b) for a,b in [(1,0),(-1,0),(0,-1),(0,1)]]
            if len(mask)==59:
                variants=[mask|{p} for p in sorted({n for c in mask for n in neighbors(c)}-mask) if sum(n in mask for n in neighbors(p))>=2]
            elif len(mask)==61:
                variants=[mask-{p} for p in sorted(mask) if sum(n in mask for n in neighbors(p))<=2]
            else:variants=[mask]
            candidate=None
            for variant in variants:
                xx,yy=map(min,zip(*variant))
                normalized={(x-xx,y-yy) for x,y in variant}
                answer=v3.pure(normalized,2500)
                if answer is None:continue
                candidate=dict(id=f'pent-dog-{dog}',dog=dog,pose=pose,w=1+max(x for x,y in normalized),
                    h=1+max(y for x,y in normalized),challenge='DOG 60',dogChallenge=True,coat='classic',
                    palette=['#6558a6'],pixels=[[x,y,'0'*16] for x,y in sorted(normalized)],solution=answer,
                    **illustration(dogs[dog],pose))
                break
            if candidate:
                added.append(candidate);print('Verified',candidate['id'],flush=True);break
        if len(added)==3:break
    assert len(added)==3
    return added

if __name__=='__main__':
    stages=[stage(dog,pose,pose,scale) for dog in [15,16] for pose,scale in enumerate([.78,1.05,1.61,2.15,2.57])]
    stages.extend(stage(dog,pose,1 if pose in [5,8] else 2,1.16 if pose in [5,8] else 1.53) for dog in [0,6,15,16] for pose in range(5,10))
    stages.extend(stage(dog,1,1,1.03,coat) for dog,coat in coats)
    stages.extend(pure_dogs())
    Path('dist/stages.js').write_text('window.STAGES='+json.dumps(previous+stages,separators=(',',':'))+';\n')
    print('Verified',len(previous)+len(stages),'boards')
