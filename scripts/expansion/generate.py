"""Generate pixel art masks and solve their piece partitions before shipping."""
import json, math, random
from pathlib import Path

SHAPES = dict(F=['.##','##.','.#.'], I=['#####'], L=['#...','####'],
 N=['##..','.###'], P=['##','##','#.'], T=['###','.#.','.#.'],
 U=['#.#','###'], V=['#..','#..','###'], W=['#..','##.','.##'],
 X=['.#.','###','.#.'], Y=['.#..','####'], Z=['##.','.#.','.##'])
def normal(cells):
    x,y=map(min,zip(*cells))
    return tuple(sorted((a-x,b-y) for a,b in cells))
def variants(cells):
    return {normal([(a*x,b*y) if not swap else (a*y,b*x) for x,y in cells])
            for swap in [0,1] for a in [-1,1] for b in [-1,1]}
patterns={k:variants([(x,y) for y,row in enumerate(rows) for x,c in enumerate(row) if c=='#']) for k,rows in SHAPES.items()}
def partition(mask, seed):
    rng=random.Random(seed)
    options={p:[] for p in mask}
    for name, forms in patterns.items():
        for form in sorted(forms):
            for x,y in sorted(mask):
                group=frozenset((x+a,y+b) for a,b in form)
                if group<=mask:
                    for p in group:
                        options[p].append((name,group))
    for rows in options.values(): rng.shuffle(rows)
    budget=60
    def find(left, allowance):
        nonlocal budget
        if not left: return []
        if budget<=0 or len(left)%5>allowance: return None
        budget-=1
        p=min(sorted(left),key=lambda p:sum(g<=left for _,g in options[p]))
        for name,g in options[p]:
            if g<=left:
                result=find(left-g,allowance)
                if result is not None: return [(name,g)]+result
        if allowance:
            result=find(left-{p},allowance-1)
            if result is not None: return [('+',frozenset([p]))]+result
    result=find(mask,len(mask)%5+5) if len(mask)<65 else None
    if result is None:
        result=[]
        left=set(mask)
        while left:
            p=min(sorted(left),key=lambda p:sum(g<=left for _,g in options[p]))
            match=next(((k,g) for k,g in options[p] if g<=left),None)
            name,group=match or ('+',frozenset([p]))
            left-=group
            result.append((name,group))
    # Consolidate touching supplemental cells up to four per piece.
    pieces=[(k,g) for k,g in result if k!='+']
    extras=set().union(*(g for k,g in result if k=='+'))
    while extras:
        group={min(extras)}
        extras-=group
        while len(group)<4:
            neighbors={(x+a,y+b) for x,y in group for a,b in [(1,0),(-1,0),(0,1),(0,-1)]}&extras
            if not neighbors: break
            group.add(min(neighbors))
            extras-=group
        pieces.append(('+',group))
    assert set().union(*(g for _,g in pieces))==mask
    assert sum(len(g) for _,g in pieces)==len(mask)
    assert all(normal(g) in patterns[k] for k,g in pieces if k!='+')
    return pieces

# Coat palette, ear type, leg length, body length, tail type and facial pattern.
profiles=[
 ('#d47934','#ffe7bc','#a74c23','point',1.1,1,'curl','fox'),
 ('#d99857','#fff0d8','#9d553c','point',1.35,1.10,'curl','fox'),
 ('#b97c52','#ffe3ba','#805149','huge',1,.77,'up','fox'),
 ('#b87651','#ecb991','#78493f','flop',1.35,.87,'pom','poodle'),
 ('#e99a41','#fff0bc','#b4632e','point',.72,.83,'plume','fluff'),
 ('#56332d','#d98f5d','#34232b','long',.48,1.39,'long','tan'),
 ('#d89642','#fff3de','#a56137','huge',.48,1.21,'stub','fox'),
 ('#bda688','#f6e6d3','#66524d','bat',.7,.83,'stub','mask'),
 ('#657b99','#f2f6ff','#374962','point',1.4,1.08,'plume','husky'),
 ('#d9a252','#ffdf9f','#ad783f','flop',1.4,1.12,'plume','plain'),
 ('#f1f0ec','#ffffff','#343541','flop',1.55,1.07,'long','spots'),
 ('#be7846','#faf0df','#443333','long',1.02,1.02,'up','beagle')]
def art(profile,pose,scale,detail=4):
    coat,cream,dark,ear,leg,long,tail,face=profile
    layers=[]
    def ell(x,y,rx,ry,c):
        layers.append((lambda a,b: ((a-x)/rx)**2+((b-y)/ry)**2<=1,c))
    def poly(points,c):
        def contains(x,y):
            inside=False
            for (a,b),(u,v) in zip(points,points[1:]+points[:1]):
                if (b>y)!=(v>y) and x<(u-a)*(y-b)/(v-b)+a: inside=not inside
            return inside
        layers.append((contains,c))
    def limb(ax,ay,bx,by,w,c):
        dx,dy=bx-ax,by-ay
        d=math.hypot(dx,dy)
        ox,oy=-dy/d*w,dx/d*w
        poly([(ax+ox,ay+oy),(bx+ox,by+oy),(bx-ox,by-oy),(ax-ox,ay-oy)],c)
        ell(bx,by,w*1.22,w,c)
    sit=pose==0
    lie=pose==2
    hx,hy=(4.8,3.7) if sit else (4.35,6.1) if lie else (4.4,4.5)
    bx=7.1 if sit else 8.1
    by=7.0 if sit else 7.65 if lie else 6.4
    bw=(2.1 if sit else 2.95)*long
    bh=2.1 if sit else 1.25 if lie else 1.58
    if pose==5: hx,hy,bx,by,bw,bh=4.5,7.55,7.3,7.55,2.55*long,1.35
    if pose==6: hx,hy,bx,by=4.8,3.8,8.45,5.25
    if pose==7: hx,hy,bx,by,bh=3.96,7.3,8.25,6.6,1.35
    if pose==8: hx,hy,bx,by=7.2,4.1,7.8,6.45
    if pose==9: hx,hy,bx,by,bw,bh=3.8,6.25,8.65,6.45,3.35*long,1.05
    if face=='papillon': hx-=.21;hy+=.12
    if face=='maltese': hx-=.33;hy+=.19;bh+=.21
    if face=='shepherd': hx-=.25;hy-=.31;bw*=1.09
    end=bx+bw*.82
    if face=='pug': hx+=.25;hy+=.12
    if face=='collie': bh*=.85
    if tail in ['curl','plume','pom']:
        limb(end,by,end+1.3,by-1.35,.64 if tail!='pom' else .30,dark)
        ell(end+1.05,by-1.52,1.16 if tail!='pom' else .77,.91,coat)
        ell(end+.61,by-1.56,.46,.44,cream)
        if tail=='curl': ell(end+1.05,by-1.73,.24,.25,dark)
    elif tail!='stub':
        limb(end,by,end+1.55,by-(1.66 if tail=='up' else .54),.35,coat)
        ell(end+1.56,by-(1.70 if tail=='up' else .54),.42,.39,cream if face=='beagle' else coat)
    else: ell(end+.72,by-.1,.65,.51,coat)
    front=bx-bw*.68
    rear=bx+bw*.67
    floor=by+bh*.6+leg*1.5
    if pose==5:
        ell(bx-.76,by+.85,bw*.82,.61,cream)
        ell(bx+bw*.87,by+.39,.79,.69,coat)
    elif pose==6:
        for x,d in [(front,-1),(rear,1)]:
            limb(x,by,x+d*.87,by+1.75,.54,dark)
            limb(x+d*.87,by+1.75,x+d*1.74,by+1.41,.43,cream)
    elif pose in [7,9]:
        limb(front,by,front-2.32,by+2.43,.48,cream)
        limb(rear,by,rear+.2,by+2.33,.53,coat)
    elif lie:
        limb(front,by+.5,front-2.05,by+.94,.50,cream)
        limb(rear,by+.5,rear+.76,by+.93,.51,coat)
    else:
        offsets=[0,0] if pose not in [3,4] else [1.1,-.8] if pose==3 else [-1.9,1.95]
        limb(front+.42,by,front-offsets[0]*.67+.58,floor-.38,.40,dark)
        if not sit: limb(rear+.35,by,rear-offsets[1]*.7+.48,floor-.33,.43,dark)
        limb(rear,by,rear+offsets[1]-.05,floor,.67 if sit else .52,coat)
        limb(front,by,front+offsets[0]-.2,floor+.1,.54,cream if face in ['fox','husky','beagle'] else coat)
    ell(bx,by,bw,bh,coat)
    ell(bx-.28,by+bh*.46,bw*.86,bh*.50,cream if face in ['fox','husky','beagle','fluff'] else coat)
    if face=='maltese':
        for offset in [-1.95,-1.16,-.38,.40,1.15,1.87]:
            ell(bx+offset,by+.55,.57,1.16,coat)
            ell(bx+offset-.16,by+.49,.13,.83,cream)
        ell(hx+.62,hy+.62,.78,1.58,coat)
        ell(hx-.8,hy+.45,.54,1.07,cream)
    if face=='shepherd':
        poly([(bx-bw*.86,by-.71),(bx-bw*.39,by-bh*.83),(bx+bw*.68,by-.78),
              (bx+bw*.88,by-.21),(bx+bw*.34,by+.36),(bx-bw*.46,by+.44)],dark)
        poly([(hx-1.01,hy-.40),(hx-.40,hy-.50),(hx+.43,hy+.38),(hx-1.52,hy+.76)],dark)
    if face=='collie':
        ell(bx-1.34,by+.48,bw*.54,bh*.66,cream)
        poly([(bx-2,by),(bx-1.1,by+.43),(bx-1.46,by+1.63),(bx-2.45,by+.76)],cream)
        ell(end+1.35,by-1.81,.68,.54,cream)
    if face=='lab':
        ell(bx+.19,by-.54,bw*.75,bh*.36,'#c9974b')
    if face=='beagle': ell(bx+.22,by-.39,bw*.85,bh*.58,dark)
    if face=='husky': ell(bx+.19,by-.47,bw*.89,bh*.60,dark)
    if face in ['fluff','samoyed']:
        for dx,dy in [(-1,-.65),(0,-.9),(1,-.6),(1,.4),(0,.7),(-1,.45)]:
            ell(bx+dx,by+dy,1.19,.9,coat)
    if face=='spots':
        for dx,dy in [(-1.65,.3),(-.9,-.67),(-.15,.77),(.55,-.24),(1.42,.31),(2,-.61)]:
            ell(bx+dx,by+dy,.31,.27,dark)
    head=1.59 if ear in ['huge','bat','long'] else 1.68
    ell(hx+.46,hy+1.37,1.41,1.42,cream if face in ['fox','husky','fluff','beagle'] else coat)
    if ear=='butterfly':
        for sign in [-1,1]:
            poly([(hx+sign*.27,hy-.22),(hx+sign*.97,hy-2.16),(hx+sign*1.86,hy-2.36),(hx+sign*2.04,hy-1.42),(hx+sign*1.45,hy-.55)],dark)
            poly([(hx+sign*.74,hy-.47),(hx+sign*1.44,hy-1.92),(hx+sign*1.73,hy-1.48),(hx+sign*1.12,hy-.67)],'#e9a7a0')
        ell(hx+1.45,hy+1.37,.87,.97,cream)
    elif ear in ['point','huge','bat']:
        h=2.18 if ear in ['huge','bat'] else 1.66
        for dx in [-.94,.96]:
            if ear=='bat': ell(hx+dx,hy-h*.79,.64,1.10,dark)
            else: poly([(hx+dx-.70,hy-.57),(hx+dx-.34,hy-h-1.02),(hx+dx+.65,hy-.66)],dark)
            poly([(hx+dx-.35,hy-.72),(hx+dx-.25,hy-h-.52),(hx+dx+.37,hy-.70)],'#e9a7a0')
    else: ell(hx-.83,hy-.40,.70,1.03,dark)
    ell(hx,hy,head,1.44,coat)
    if face=='maltese':
        ell(hx+1.13,hy+.68,.53,1.10,cream)
        ell(hx+.22,hy+.88,.54,.69,coat)
        ell(hx-1.34,hy+.70,.55,.60,coat)
    if face=='papillon':
        ell(hx-.15,hy+.56,1.7,.79,cream)
        ell(hx+.37,hy-.37,1.09,.92,dark)
        ell(hx-.82,hy-.16,.57,.64,dark)
        ell(hx-.29,hy+.02,.24,1.16,cream)
    if face=='samoyed':
        for dx,dy in [(-.19,1.09),(.49,1.38),(1.12,1.13)]:
            ell(hx+dx,hy+dy,.85,.91,cream)
        ell(end+1.05,by-1.55,1.28,.82,cream)
    if face=='poodle':
        for dx,dy in [(-1,-.75),(-.5,-1.15),(.22,-1.23),(.84,-.85),(.17,-.72)]:
            ell(hx+dx,hy+dy,.67,.57,cream)
    short=ear=='bat' or face=='pug'
    ell(hx-(.97 if short else 1.13),hy+.53,.96 if short else 1.32,.70,
        dark if face in ['mask','pug','shepherd'] else cream)
    if face in ['fox','husky','fluff','beagle']:
        ell(hx+.1,hy+.80,1.21,.72,cream)
    if face=='collie':
        poly([(hx-.39,hy-1.18),(hx-.1,hy-1.23),(hx-.31,hy+.37),(hx-.92,hy+.84),(hx-.83,hy+.44)],cream)
    if face=='pug':
        ell(hx-.73,hy-.05,.71,.53,dark)
        ell(hx-.53,hy-.86,.45,.063,dark)
        ell(hx-.69,hy-.62,.31,.057,dark)
    if face=='husky':
        ell(hx-.45,hy-.28,.66,.49,cream)
        ell(hx+.58,hy-.20,.48,.41,cream)
    if ear in ['long','flop']:
        ell(hx+.97,hy+.41,.68,1.23 if ear=='long' else .90,dark)
        ell(hx+1.0,hy+.49,.39,.80 if ear=='long' else .59,coat if face=='poodle' else dark)
    ell(hx-1.94 if not short else hx-1.39,hy+.37,.34,.26,'#282139')
    ell(hx-.61,hy-.23,.29,.30,'#282139')
    if face=='husky': ell(hx-.63,hy-.23,.20,.21,'#469eb7')
    ell(hx-.70,hy-.34,.085,.085,'#ffffff')
    ell(hx-1.42,hy+.82,.28,.115,'#984b4b')
    if face in ['fox','fluff']: ell(hx-.24,hy+.53,.29,.18,'#efa392')
    # The high-resolution illustration adds separate fur, eye and muzzle details.
    if detail==1:
        ell(hx-1.91 if not short else hx-1.38,hy+.29,.13,.067,'#a98488')
        ell(hx-.59,hy-.17,.20,.21,'#302235')
        if face=='husky': ell(hx-.61,hy-.17,.146,.16,'#52acc9')
        ell(hx-.68,hy-.27,.084,.093,'#fff7ea')
        ell(hx-.53,hy-.10,.041,.04,'#fff7ea')
        ell(hx-1.35,hy+.89,.20,.05,'#6c423c')
        if face in ['fox','fluff','husky','collie']:
            for j in range(3):
                poly([(hx-.03+j*.18,hy+.65),(hx+.19+j*.18,hy+.78),(hx+.01+j*.18,hy+.92)],cream)
        if face=='lab':
            ell(hx+1.02,hy+.29,.39,.65,'#a8733d')
        if face=='pug':
            ell(hx-.99,hy+.70,.36,.14,'#a67466')
        if face in ['fox','husky','fluff']:
            ell(hx-1.11,hy-.64,.39,.13,cream)
            ell(hx+.33,hy+.50,.35,.10,cream)
        if face=='poodle':
            for dx,dy in [(-.88,-1),(-.40,-1.32),(.30,-1.38),(.88,-1.02)]:
                ell(hx+dx,hy+dy,.24,.15,'#fff0d9')
            for dx,dy in [(-1.29,.26),(-.69,.64),(.29,.49),(1.15,.56)]:
                ell(bx+dx,by+dy,.35,.21,cream)
        if face=='spots':
            for dx,dy in [(-1.8,-.33),(-1.42,.79),(-.65,-.31),(.46,.81),(1.9,-.17),(1.58,.93)]:
                ell(bx+dx,by+dy,.15,.17,dark)
        if face=='fluff':
            for a in range(6):
                poly([(hx+.22+a*.24,hy+.63),(hx+.47+a*.24,hy+.80),(hx+.29+a*.23,hy+1.29)],cream)
        if tail in ['curl','plume']:
            ell(end+1.34,by-1.87,.40,.13,cream)
        if ear=='long': ell(hx+1.25,hy+.42,.17,.70,coat)
        if ear=='bat': ell(hx-.52,hy-1.5,.23,.43,'#e9a7a0')
        if face=='plain' and tail=='plume':
            for dx,dy in [(0,0),(.39,-.2),(.71,-.45)]:
                ell(end+dx+.73,by+dy-.96,.37,.24,cream)
    if pose==5:
        ell(hx-.74,hy-.25,.40,.20,cream)
        poly([(hx-1.04,hy-.25),(hx-.55,hy-.19),(hx-.30,hy-.32),(hx-.52,hy-.06),(hx-.95,hy-.16)],'#392e34')
    if pose==8:
        ell(hx+1.08,hy+.58,1.42,.75,cream)
        ell(hx+2.23,hy+.43,.31,.24,'#282139')
        ell(hx+.60,hy-.21,.28,.26,'#282139')
        ell(hx+.53,hy-.29,.078,.076,'#fff7ea')
        ell(hx-1.61,hy+.38,.94,.56,coat)
        ell(hx-.61,hy-.23,.39,.38,coat)
    def ink(x,y):
        return next((color for check,color in reversed(layers) if check(x,y)),None)
    w,h=math.ceil(16*scale),math.ceil(12*scale)
    mask={(x,y) for y in range(h) for x in range(w) if ink((x+.5)/scale,(y+.5)/scale)}
    # Keep the dog in one 4-connected silhouette even at small sizes.
    queue=[min(mask)]; connected=set(queue)
    for x,y in queue:
        for p in [(x+1,y),(x-1,y),(x,y+1),(x,y-1)]:
            if p in mask and p not in connected: connected.add(p); queue.append(p)
    # A sampled ear tip may be isolated. Retain the largest connected component.
    if len(connected)<len(mask)/2:
        mask-=connected
        queue=[min(mask,key=lambda p:(p[0]-hx*scale)**2+(p[1]-hy*scale)**2)]
        connected=set(queue)
        for x,y in queue:
            for p in [(x+1,y),(x-1,y),(x,y+1),(x,y-1)]:
                if p in mask and p not in connected: connected.add(p);queue.append(p)
    minx,miny=map(min,zip(*connected))
    maxx,maxy=map(max,zip(*connected))
    palette=list(dict.fromkeys(color for _,color in layers))
    pixels=[]
    for x,y in sorted(connected):
        base=ink((x+.5)/scale,(y+.5)/scale)
        colors=[ink((x+(a+.5)/detail)/scale,(y+(b+.5)/detail)/scale) or base for b in range(detail) for a in range(detail)]
        pixels.append([x-minx,y-miny,''.join('0123456789abcdefghijklmnopqrstuvwxyz'[palette.index(c)] for c in colors)])
    return maxx-minx+1,maxy-miny+1,palette,pixels

def generate():
    stages=[]
    for dog,profile in enumerate(profiles):
        for pose,scale in enumerate([.77,1.07,1.70,2.26,2.56]):
            target=[(4,6),(7,12),(13,24),(25,40),(41,71)][pose]
            for trial in range(15):
                w,h,palette,pixels=art(profile,pose,scale)
                mask={(x,y) for x,y,_ in pixels}
                parts=partition(mask,dog*19+pose)
                if target[0]<=len(parts)<=target[1]: break
                scale*=1.09 if len(parts)<target[0] else .91
            assert target[0]<=len(parts)<=target[1],(dog,pose,len(parts))
            aw,ah,ap,apixels=art(profile,pose,4.2,1)
            image=[['.']*aw for _ in range(ah)]
            for x,y,color in apixels: image[y][x]=color
            rng=random.Random(dog*111+pose)
            rng.shuffle(parts)
            stages.append(dict(id=f'{dog}-{pose}',dog=dog,pose=pose,w=w,h=h,palette=palette,pixels=pixels,
                 solution=[[k,sorted(g)] for k,g in parts], image=[''.join(row) for row in image], imagePalette=ap))
    Path('dist/stages.js').write_text('window.STAGES='+json.dumps(stages,separators=(',',':'))+';\n')
    print(f'{len(stages)} verified partitions; '+', '.join(str((min(a),max(a))) for p in range(5) if (a:=[len(s['solution']) for s in stages if s['pose']==p])))
    print('Pentomino types used:', sorted({k for s in stages for k,_ in s['solution'] if k!='+'}))
if __name__=='__main__': generate()
