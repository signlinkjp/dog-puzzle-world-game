"""Build display art and supplementary stages without changing v0.1 puzzle data."""
import json
from pathlib import Path
from generate import art, profiles, patterns

root=Path('dist')
original=(root/'stages.js').read_text()
if not Path('base-stages.json').exists():
    Path('base-stages.json').write_text(original.strip().removeprefix('window.STAGES=').removesuffix(';'))
base=json.loads(Path('base-stages.json').read_text())

def image(profile,pose):
    w,h,palette,points=art(profile,pose,8.4,1)
    rows=[['.']*w for _ in range(h)]
    for x,y,ink in points: rows[y][x]=ink
    return {'image':[''.join(row) for row in rows],'imagePalette':palette}

def rectangle(w,h):
    rows={}
    covers={cell:set() for cell in range(w*h+12)}
    for i,(label,orientations) in enumerate(patterns.items()):
        for form in sorted(orientations):
            for oy in range(h-max(y for x,y in form)):
                for ox in range(w-max(x for x,y in form)):
                    coords=[(x+ox,y+oy) for x,y in form]
                    columns=[x+y*w for x,y in coords]+[w*h+i]
                    index=len(rows)
                    rows[index]=(label,coords,columns)
                    for col in columns:covers[col].add(index)
    def solve():
        if not covers:return []
        col=min(covers,key=lambda x:(len(covers[x]),x))
        for row in sorted(covers[col]):
            removed=[]
            for j in rows[row][2]:
                group=covers.pop(j)
                removed.append((j,group))
                for r in group:
                    for k in rows[r][2]:
                        if k in covers:covers[k].discard(r)
            result=solve()
            if result is not None:return [row]+result
            for j,group in reversed(removed):
                covers[j]=group
                for r in group:
                    for k in rows[r][2]:
                        if k in covers:covers[k].add(r)
        return None
    result=solve()
    assert result is not None
    return dict(id=f'pent-{h}x{w}',dog=None,pose=1,w=w,h=h,palette=['#6558a6'],pixels=[[x,y,'0000000000000000'] for y in range(h) for x in range(w)],solution=[[rows[r][0],rows[r][1]] for r in result],challenge=f'{h}×{w}')

for s in base:
    s.update(image(profiles[s['dog']],s['pose']))
    s['coat']='classic'
for name,colors in [('black',['#463b42','#fff2db','#b17b53']),('sesame',['#ad714c','#ffe9cf','#58413e']),('cream',['#efdab1','#fff8e8','#ad8d6c'])]:
    base_stage=base[0]
    s={**base_stage,'id':'0-0-'+name,'coat':name,'palette':base_stage['palette'][:]}
    for old,new in zip(profiles[0][:3],colors):
        s['palette']=[new if c==old else c for c in s['palette']]
    s.update(image((*colors,*profiles[0][3:]),0))
    base.append(s)
base.extend(rectangle(w,h) for w,h in [(10,6),(12,5),(15,4),(20,3)])
(root/'stages.js').write_text('window.STAGES='+json.dumps(base,ensure_ascii=False,separators=(',',':'))+';\n')
print(f'{len(base)} generated stages')
