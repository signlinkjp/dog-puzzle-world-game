"""Keep the v0.4 data unchanged and append solved stages."""
import importlib.util, json, runpy
from pathlib import Path
from generate import art
spec=importlib.util.spec_from_file_location('v4',Path('generate-v4.py'))
v4=importlib.util.module_from_spec(spec);spec.loader.exec_module(v4)
previous=json.loads(Path('v040-stages.js').read_text().strip()[len('window.STAGES='):-1])
v4.dogs.extend([
 ('#ede6dc','#fffaf0','#a09184','flop',.66,.82,'plume','maltese'),
 ('#b98853','#e7b982','#423735','huge',1.75,1.18,'long','shepherd')
])
v4.coats.update({
 (18,'solid-black'):('#413738','#655657','#29252e'),
 (18,'sable-gray'):('#958578','#c6b09c','#433a40')
})
def dog_Puzzles():
    for i in [17,18]:
        for pose,scale in enumerate([.74,1.04,1.56,2.10,2.62]):
            yield v4.stage(i,pose,pose,scale)
    for i in [5,8,12,13,17,18]:
        for pose in range(5,10):
            rank=1 if pose in [5,8] else 2
            yield v4.stage(i,pose,rank,1.16 if rank==1 else 1.48)
    for coat in ['solid-black','sable-gray']:
        yield v4.stage(18,1,1,1.08,coat)
def pent_dogs():
    used={s['dog'] for s in previous if s.get('dogChallenge')}
    total=0
    for dog in [17,18,9,10,11,2,3,4,7,12,15,16,1]:
        if dog in used:continue
        seen=set()
        for pose in [1,0,3]:
            found=None
            for size in range(104,191):
                w,h,palette,pixels=art(v4.dogs[dog],pose,size/100)
                mask=frozenset((x,y) for x,y,_ in pixels)
                if mask in seen or not 59<=len(mask)<=61:continue
                seen.add(mask)
                def neighbors(point):
                    x,y=point
                    return [(x+1,y),(x-1,y),(x,y+1),(x,y-1)]
                candidates=[mask]
                if len(mask)==59:
                    border={n for m in mask for n in neighbors(m)}-mask
                    candidates=[mask|{p} for p in sorted(border) if sum(n in mask for n in neighbors(p))>=2]
                if len(mask)==61:
                    candidates=[mask-{p} for p in sorted(mask) if sum(n in mask for n in neighbors(p))<=2]
                found=None
                for candidate in candidates:
                    x0,y0=map(min,zip(*candidate))
                    cells={(x-x0,y-y0) for x,y in candidate}
                    answer=v4.v3.pure(cells,2700)
                    if answer:
                        found=dict(id=f'pent-dog-{dog}',dog=dog,pose=pose,w=1+max(x for x,y in cells),
                          h=1+max(y for x,y in cells),dogChallenge=True,challenge='DOG 60',coat='classic',
                          palette=['#6558a6'],pixels=[[x,y,'0'*16] for x,y in sorted(cells)],solution=answer,
                          **v4.illustration(v4.dogs[dog],pose))
                        break
                if found:
                    yield found
                    total+=1
                    print('Verified',found['id'],flush=True)
                    break
            if found:break
        if total==6:return
if __name__=='__main__':
    stages=previous+list(dog_Puzzles())+list(pent_dogs())
    stages, _ = runpy.run_path('scripts/puzzle-diversity.py')['generate_catalog'](stages)
    Path('dist/stages.js').write_text('window.STAGES='+json.dumps(stages,separators=(',',':'))+';\n')
    print('Verified',len(stages),'boards')
