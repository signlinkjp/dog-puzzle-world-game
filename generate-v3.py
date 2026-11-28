"""Verify new layouts, re-render gallery art, and preserve each v0.2.0 board."""
import json, random
from pathlib import Path
from generate import art, profiles, patterns, partition
import generate
source = Path('v020-stages.js').read_text().strip().removeprefix('window.STAGES=').removesuffix(';')
previous=json.loads(source)
new_profiles=[
 ('#d3a450','#ffda91','#986b35','flop',1.65,1.18,'long','lab'),
 ('#423d46','#f6eee8','#282634','point',1.38,1.03,'plume','collie'),
 ('#cdad75','#f3dac3','#4e3c39','flop',.51,.74,'curl','pug'),
]
old_art=art
def artwork(dog,pose_id,coat,scale=13):
    p=(*profiles,*new_profiles)[dog]
    palettes={'black':['#463b42','#fff2db','#b17b53'],'sesame':['#ad714c','#ffe9cf','#58413e'],
              'cream':['#efdab1','#fff8e8','#ad8d6c'],'chocolate':['#755143','#c3997d','#48312c']}
    if coat in palettes:p=(*palettes[coat],*p[3:])
    w,h,palette,points=old_art(p,pose_id,scale,1)
    image=[['.']*w for _ in range(h)]
    for x,y,ink in points:image[y][x]=ink
    return dict(image=[''.join(r) for r in image],imagePalette=palette)
def make_stage(dog,pose_id,scale,coat='classic'):
    p=(*profiles,*new_profiles)[dog]
    if coat=='chocolate':p=('#755143','#c3997d','#48312c',*p[3:])
    want=[(4,6),(7,12),(13,24),(25,40),(41,78)][pose_id]
    for _ in range(16):
        w,h,palette,pixels=old_art(p,pose_id,scale)
        parts=partition({(x,y) for x,y,_ in pixels},dog*32+pose_id+(coat!='classic')*399)
        if want[0]<=len(parts)<=want[1]:break
        scale*=1.10 if len(parts)<want[0] else .90
    assert want[0]<=len(parts)<=want[1]
    random.Random(dog*117+pose_id).shuffle(parts)
    return dict(id=f'{dog}-{pose_id}'+('' if coat=='classic' else '-'+coat),dog=dog,pose=pose_id,w=w,h=h,
                palette=palette,pixels=pixels,solution=[[k,sorted(g)] for k,g in parts],coat=coat,**artwork(dog,pose_id,coat))

def pure(mask,limit=12000):
    cells=sorted(mask)
    ordinals={cell:i for i,cell in enumerate(cells)}
    options=[[] for _ in range(72)]
    for i,(label,variants) in enumerate(patterns.items()):
        for form in sorted(variants):
            for a,b in cells:
                points=[(a+x,b+y) for x,y in form]
                if all(c in ordinals for c in points):
                    columns=[ordinals[c] for c in points]+[60+i]
                    bits=sum(1<<c for c in columns)
                    row=(bits,label,points)
                    for c in columns:options[c].append(row)
    def solve(remain):
        nonlocal limit
        if not remain:return []
        limit-=1
        if limit<0:return None
        best=None
        bits=remain
        while bits:
            bit=bits&-bits;bits-=bit
            rows=[row for row in options[bit.bit_length()-1] if row[0]&remain==row[0]]
            if not rows:return None
            if best is None or len(rows)<len(best):best=rows
            if len(best)==1:break
        for mask,label,pts in best:
            result=solve(remain^mask)
            if result is not None:return [[label,pts]]+result
        return None
    return solve((1<<72)-1)
def dog_shapes():
    results=[]
    checked=set()
    for dog,pose_id in [(6,1),(5,1),(0,0),(8,3),(12,1),(14,0),(7,0),(1,0)]:
        p=(*profiles,*new_profiles)[dog]
        for i in range(125,185):
            w,h,palette,points=old_art(p,pose_id,i/100)
            mask=frozenset((x,y) for x,y,_ in points)
            if mask in checked or not 59<=len(mask)<=61:continue
            checked.add(mask)
            variants=[mask]
            if len(mask)==59:
                variants=[mask|{c} for c in sorted({(x+dx,y+dy) for x,y in mask for dx,dy in [(0,1),(1,0),(-1,0),(0,-1)]}-mask) if sum((c[0]+a,c[1]+b) in mask for a,b in [(0,1),(1,0),(-1,0),(0,-1)])>=2]
            if len(mask)==61:
                variants=[mask-{c} for c in sorted(mask) if sum((c[0]+a,c[1]+b) in mask for a,b in [(0,1),(1,0),(-1,0),(0,-1)])<=2]
            for shape in variants:
                mx,my=map(min,zip(*shape))
                shape={(x-mx,y-my) for x,y in shape}
                solution=pure(shape,1500)
                if solution is None:continue
                grid_w=max(x for x,y in shape)+1;grid_h=max(y for x,y in shape)+1
                result=dict(id=f'pent-dog-{dog}',dog=dog,pose=pose_id,w=grid_w,h=grid_h,
                 challenge='DOG 60',dogChallenge=True,coat='classic',palette=['#6558a6'],
                 pixels=[[x,y,'0'*16] for x,y in sorted(shape)],solution=solution,**artwork(dog,pose_id,'classic'))
                results.append(result)
                print('Verified dog challenge',dog,grid_w,grid_h,flush=True)
                break
            if results and results[-1]['dog']==dog:break
        if len(results)==3:break
    assert len(results)>=2,results
    return results
if __name__=='__main__':
    for stage in previous:
        if not stage.get('challenge'):
            stage.update(artwork(stage['dog'],stage['pose'],stage['coat']))
    additional=[make_stage(dog,pose_id,scale) for dog in range(12,15) for pose_id,scale in enumerate([.78,1.05,1.61,2.15,2.57])]
    additional.append(make_stage(12,1,1.05,'chocolate'))
    additional.extend(dog_shapes())
    Path('dist/stages.js').write_text('window.STAGES='+json.dumps(previous+additional,separators=(',',':'))+';\n')
    print('Generated',len(previous)+len(additional),'verified boards')
