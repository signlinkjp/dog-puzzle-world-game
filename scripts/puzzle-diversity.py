"""Retile existing dog masks deterministically without changing their artwork or tier."""
from collections import Counter, defaultdict
from functools import lru_cache
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from generate import normal, patterns, variants

NEIGHBORS = ((1, 0), (-1, 0), (0, 1), (0, -1))
TRANSFORMS = tuple(itertools.product((False, True), (-1, 1), (-1, 1)))
PENTOMINO = {form: label for label, forms in patterns.items() for form in forms}
THRESHOLD = .60


def load(path):
    return json.loads(path.read_text().strip().removeprefix('window.STAGES=').removesuffix(';'))


def original_parts(stage):
    return tuple(frozenset(map(tuple, cells)) for _, cells in stage['solution'])


def point(x, y, transform):
    swap, dx, dy = transform
    return (y * dx, x * dy) if swap else (x * dx, y * dy)


def layout(parts):
    """Canonicalize the complete set of boundaries, ignoring color, labels and order."""
    masks = []
    for transform in TRANSFORMS:
        transformed = [[point(x, y, transform) for x, y in piece] for piece in parts]
        dx = min(x for piece in transformed for x, _ in piece)
        dy = min(y for piece in transformed for _, y in piece)
        masks.append(tuple(sorted(tuple(sorted((x-dx, y-dy) for x, y in piece)) for piece in transformed)))
    return min(masks)


@lru_cache(maxsize=256)
def shape(normalized):
    return min(variants(normalized))


def adjacency(parts):
    owner = {cell: i for i, piece in enumerate(parts) for cell in piece}
    edges = Counter()
    for (x, y), i in owner.items():
        for neighbor in ((x+1, y), (x, y+1)):
            j = owner.get(neighbor, i)
            if i != j:
                edges[min(i, j), max(i, j)] += 1
    return edges


def features(parts):
    areas = tuple(map(len, parts))
    contacts = adjacency(parts)
    degrees = Counter(i for edge in contacts for i in edge)
    return (
        Counter(shape(normal(piece)) for piece in parts),
        Counter(areas),
        Counter(tuple(sorted(((areas[i], degrees[i]), (areas[j], degrees[j])))) + (n,)
                for (i, j), n in contacts.items()),
    )


def jaccard(a, b):
    total = sum(max(n, b.get(k, 0)) for k, n in a.items()) + sum(n for k, n in b.items() if k not in a)
    return sum(min(n, b.get(k, 0)) for k, n in a.items()) / total if total else 1


def similarity(a, b):
    return sum(w * jaccard(x, y) for w, x, y in zip((.55, .15, .30), a, b))


def inventory(feature):
    return frozenset(feature[0].items())


def stats(stages):
    dogs = [s for s in stages if not s.get('challenge')]
    rows = [(s, original_parts(s)) for s in dogs]
    geometries = defaultdict(list)
    signatures = defaultdict(list)
    scores = []
    for s, parts in rows:
        feature = features(parts)
        geometries[layout(parts)].append(s['id'])
        signatures[inventory(feature)].append(s['id'])
        scores.append((s, len(parts), feature))
    near = Counter()
    comparisons = Counter()
    for (a, n, af), (b, m, bf) in itertools.combinations(scores, 2):
        groups = ['all']
        groups.append('sameBreed' if a['dog'] == b['dog'] else 'differentBreed')
        groups.append('sameCount' if n == m else 'differentCount')
        if n == m and n in (4, 5, 6, 10):
            groups.append(f'{n}Pieces')
        if a['dog'] == b['dog'] and a['pose'] != b['pose']:
            groups.append('sameBreedDifferentPose')
        if a['dog'] == b['dog'] and a['coat'] != b['coat']:
            groups.append('sameBreedDifferentCoat')
        if a.get('difficulty', a['pose']) == b.get('difficulty', b['pose']):
            groups.append('sameDifficulty')
        if a['pose'] in (0, 1) and b['pose'] in (0, 1) and a['coat'] == b['coat'] == 'classic':
            groups.append('dailyPool')
        comparisons.update(groups)
        if similarity(af, bf) >= THRESHOLD:
            near.update(groups)
    duplicates = lambda sets: sorted([sorted(group) for group in sets.values() if len(group) > 1])
    exact, inventories = duplicates(geometries), duplicates(signatures)
    return dict(layoutGroups=exact, layoutPairs=sum(len(g)*(len(g)-1)//2 for g in exact),
                inventoryGroups=inventories, inventoryPairs=sum(len(g)*(len(g)-1)//2 for g in inventories),
                similar={k: dict(pairs=near[k], compared=n) for k,n in comparisons.items()})


def connected(points):
    seen = {next(iter(points))}
    frontier = list(seen)
    for x, y in frontier:
        for dx, dy in NEIGHBORS:
            p = x+dx, y+dy
            if p in points and p not in seen:
                frontier.append(p)
                seen.add(p)
    return len(seen) == len(points)


@lru_cache(maxsize=6000)
def cuts(cells, minimum):
    """All legal connected bipartitions of the union of two neighboring pieces."""
    whole = frozenset(cells)
    results = []
    for size in range(max(minimum, len(cells)-5), min(5, len(cells)-minimum)+1):
        for rest in itertools.combinations(cells[1:], size-1):
            first = frozenset((cells[0], *rest))
            second = whole-first
            if connected(first) and connected(second):
                results.append((first,second))
    return tuple(results)


def small_count(parts):
    return sum(len(p) == 1 for p in parts)


def candidates(original, seed):
    rng = random.Random(seed)
    current = original
    seen = {frozenset(original)}
    attempts = 160 if len(original) <= 12 else 76
    for i in range(attempts):
        if i % 13 == 0:
            current = original
        contacts = sorted(adjacency(current))
        for a, b in rng.sample(contacts, min(9, len(contacts))):
            union = tuple(sorted(current[a] | current[b]))
            minimum = min(2, len(current[a]), len(current[b]))
            replacements = [p for p in cuts(union, minimum) if frozenset(p) != frozenset((current[a], current[b]))]
            if not replacements:
                continue
            first, second = rng.choice(replacements)
            revised = list(current)
            revised[a], revised[b] = first, second
            revised = tuple(revised)
            if small_count(revised) > small_count(original):
                continue
            # Limit the change to supplemental-piece workload, including when starting with a pure tiling.
            old_pent = sum(len(p) == 5 for p in original)
            new_pent = sum(len(p) == 5 for p in revised)
            if abs(old_pent-new_pent) > max(1, len(original)//12):
                continue
            current = revised
            if frozenset(current) not in seen:
                seen.add(frozenset(current))
                yield current
            break


def seed_for(stage_id):
    return int.from_bytes(hashlib.sha256(('No.001/diversity/'+stage_id).encode()).digest()[:8], 'big')


def pattern_id(canonical):
    return hashlib.sha256(json.dumps(canonical, separators=(',', ':')).encode()).hexdigest()[:12]


def priority(a, b, count_a, count_b):
    if count_a == count_b and a['pose'] == b['pose']:
        return 0 if a['dog'] != b['dog'] else 1
    if count_a == count_b and a['dog'] != b['dog']:
        return 2
    if a['coat'] == b['coat'] == 'classic' and a['pose'] in (0, 1) and b['pose'] in (0, 1):
        return 3
    return 4


def placements(parts):
    """Compare how touching pieces fit without using the whole dog's outline."""
    return Counter(layout((parts[i], parts[j])) for i, j in adjacency(parts))


def refine_four_piece(selected, pools, catalog):
    """Use the verified minimum-change allocation, only if it still improves the catalog."""
    preferred = {'2-0': 'a20f6361e8cf', '0-0-sesame': 'd20d3674a498'}
    updated = dict(selected)
    for sid, pattern in preferred.items():
        entry = next((entry for entry in pools.get(sid, []) if pattern_id(entry[1]) == pattern), None)
        if not entry:
            return {}
        updated[sid] = entry
    ids = [sid for sid, entry in selected.items() if len(entry[0]) == 4]
    pairs = list(itertools.combinations(ids, 2))

    def maxima(state):
        contact = {sid: placements(state[sid][0]) for sid in ids}
        cross = [(a, b) for a, b in pairs if catalog[a]['dog'] != catalog[b]['dog']]
        return (
            max(similarity(state[a][2], state[b][2]) for a, b in pairs),
            max(similarity(state[a][2], state[b][2]) for a, b in cross),
            max(jaccard(contact[a], contact[b]) for a, b in pairs),
            max(jaccard(contact[a], contact[b]) for a, b in cross),
        )

    for sid in preferred:
        _, canonical, feature = updated[sid]
        for other, (_, other_layout, other_feature) in updated.items():
            if other != sid and (canonical == other_layout or inventory(feature) == inventory(other_feature)
                                 or similarity(feature, other_feature) >= THRESHOLD):
                return {}
    before, after = maxima(selected), maxima(updated)
    return {sid: updated[sid] for sid in preferred if updated[sid][1] != selected[sid][1]} if (
        after[0] < before[0] and all(a <= b for a, b in zip(after, before))) else {}


def revise(source, previous, locked=None):
    locked = locked or {}
    stages = [dict(s) for s in source]
    catalog = {s['id']: s for s in stages if not s.get('challenge')}
    originals = {sid: original_parts(s) for sid, s in catalog.items()}
    pools = {}
    groups = defaultdict(lambda: defaultdict(list))
    for sid, stage in catalog.items():
        base = originals[sid]
        prior = previous.get(sid)
        group = groups[len(base), stage['pose']]
        group[stage['dog']].append(sid)
        options = [original_parts(prior), base] if prior else [base]
        distinct = {}
        for parts in itertools.chain(options, candidates(base, seed_for(sid))):
            canonical = layout(parts)
            if canonical not in distinct:
                distinct[canonical] = (parts, canonical, features(parts))
        pools[sid] = list(distinct.values())

    group_order = sorted(groups, key=lambda key: (key[0] not in (4, 5, 6, 10), key))
    first_wave = []
    second_wave = []
    for group in group_order:
        for dog, ids in sorted(groups[group].items()):
            main, *others = sorted(ids, key=lambda sid: (catalog[sid]['coat'] != 'classic', sid))
            first_wave.append(main)
            second_wave.extend(others)
    order_key = lambda sid: (len(originals[sid]) not in (4, 5, 6, 10), len(pools[sid]), sid)
    first_wave.sort(key=order_key)
    second_wave.sort(key=order_key)
    selected = {sid: (parts, layout(parts), features(parts))
                for sid in locked if sid in catalog for parts in [original_parts(locked[sid])] }

    def rank(entry, peers):
        parts, canonical, feature = entry
        signatures = inventory(feature)
        exact = [0]*5
        matching = [0]*5
        near = [0]*5
        soft = [0.0]*5
        for level, (other_parts, other_layout, other_feature) in peers:
            if canonical == other_layout:
                exact[level] += 1
            if signatures == inventory(other_feature):
                matching[level] += 1
            if .75 <= len(other_parts)/len(parts) <= 1.34:
                value = similarity(feature, other_feature)
                near[level] += value >= THRESHOLD
                soft[level] += max(0, value-.43)**2
        return (*exact, *matching, *near, *soft)

    def peers_for(sid):
        return [(priority(catalog[sid], catalog[other], len(originals[sid]), len(entry[0])), entry)
                for other, entry in selected.items() if other != sid]

    for sid in first_wave + second_wave:
        if sid in locked:
            continue
        peers = peers_for(sid)
        selected[sid] = min(pools[sid], key=lambda entry: rank(entry, peers))
    # Revisit the representative stages with the full catalog visible. Only accept improvements.
    for sid in first_wave:
        if sid in locked:
            continue
        peers = peers_for(sid)
        current = selected[sid]
        alternative = min(pools[sid], key=lambda entry: rank(entry, peers))
        if rank(alternative, peers) < rank(current, peers):
            selected[sid] = alternative

    refined = {} if locked else refine_four_piece(selected, pools, catalog)
    for sid, stage in catalog.items():
        if sid in locked:
            stage.update(locked[sid])
            continue
        base = originals[sid]
        parts, canonical, _ = selected[sid]
        prior = previous.get(sid)
        if prior and canonical == layout(original_parts(prior)):
            stage.update(prior)
        elif canonical != layout(base) or prior:
            apply_partition(stage, parts, 2 if prior else 1)
            if prior:
                stage['previousPartition'] = {k: prior[k] for k in ('solution', 'initialOrientations')}
        if sid in refined:
            old_revision = stage.get('revision', 0)
            if old_revision >= 2:
                stage['archivedPartitions'] = {
                    str(old_revision): {k: stage[k] for k in ('solution', 'initialOrientations')}
                }
            elif old_revision == 1:
                stage['previousPartition'] = {k: stage[k] for k in ('solution', 'initialOrientations')}
            apply_partition(stage, refined[sid][0], old_revision + 1)
    selected.update(refined)
    allocation = []
    for count, pose in group_order:
        dogs = groups[count, pose]
        ids = [sid for variants in dogs.values() for sid in variants]
        rows = []
        for sid in sorted(ids, key=lambda sid: (sid not in first_wave, catalog[sid]['dog'], sid)):
            stage = catalog[sid]
            original = originals[sid]
            parts, canonical, _ = selected[sid]
            rows.append(dict(stage=sid, dog=stage['dog'], coat=stage['coat'], priority='A' if sid in first_wave else 'B',
                             candidates=len(pools[sid]), pattern=pattern_id(canonical),
                             v050Pattern=pattern_id(layout(original)),
                             priorPattern=pattern_id(layout(original_parts(previous[sid]))) if sid in previous else pattern_id(layout(original)),
                             shapes=[sorted(normal(piece)) for piece in parts]))
        allocation.append(dict(pieces=count, pose=pose, breeds=len(dogs),
                               candidates=len({entry[1] for sid in ids for entry in pools[sid]}), assignments=rows))
    return stages, allocation


def apply_partition(stage, parts, revision):
    sid = stage['id']
    mask = {tuple(cell[:2]) for cell in stage['pixels']}
    assert set().union(*parts) == mask and sum(map(len, parts)) == len(mask)
    assert len(parts) == len(stage['solution']) and all(0 < len(p) <= 5 and connected(p) for p in parts)
    rng = random.Random(seed_for(sid))
    pieces = list(parts)
    rng.shuffle(pieces)
    stage.setdefault('legacySolution', stage['solution'])
    stage['revision'] = revision
    stage['solution'] = [[PENTOMINO.get(normal(p), '+'), sorted(p)] for p in pieces]
    assert all(label != '+' or len(cells) < 5 for label, cells in stage['solution'])
    tier = stage.get('difficulty', stage['pose'])
    # Keep the easiest boards manageable; later tiers can start with more mirrored pieces.
    angles = [rng.randrange(4)+(4 if tier and rng.random() < (.22+.09*tier) else 0)
              for _ in pieces]
    if tier == 0:
        angles = [0]*len(pieces)
        movable = [i for i,p in enumerate(pieces) if len(variants(normal(p))) > 1]
        rng.shuffle(movable)
        for i in movable[:min(rng.choice((1, 2)), len(movable))]:
            base_shape = normal(pieces[i])
            choices = [o for o in (1,2,3) if normalized_turn(base_shape, o) != base_shape]
            angles[i] = rng.choice(choices)
    stage['initialOrientations'] = angles


def normalized_turn(cells, orientation):
    for _ in range(orientation):
        cells = [(y, -x) for x,y in cells]
    return normal(cells)


def generate_catalog(before):
    history = json.loads((ROOT/'no001-first-partitions.json').read_text())
    previous = {s['id']: {**s, **history[s['id']]} for s in before if s['id'] in history}
    base_ids = {s['id'] for s in load(ROOT/'v050-stages.js')}
    if any(s['id'] not in base_ids for s in before):
        # Keep issued layouts and their saves when incrementally extending the catalog.
        issued = {s['id']: s for s in load(ROOT/'dist/stages.js') if not s.get('challenge')}
        locked = {s['id']: issued[s['id']] for s in before if s['id'] in issued
                  and s['pixels'] == issued[s['id']]['pixels']
                  and s['solution'] == issued[s['id']].get('legacySolution', issued[s['id']]['solution'])}
        return revise(before, previous, locked)
    return revise(before, previous)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--audit-only', action='store_true')
    parser.add_argument('--report', type=Path)
    parser.add_argument('--source', type=Path, default=ROOT/'v050-stages.js')
    args = parser.parse_args()
    before = load(args.source)
    history = json.loads((ROOT/'no001-first-partitions.json').read_text())
    previous = {s['id']: {**s, **history[s['id']]} for s in before if s['id'] in history}
    prior = [previous.get(s['id'], s) for s in before]
    after, allocation = (before, []) if args.audit_only else generate_catalog(before)
    if not args.audit_only:
        data = 'window.STAGES='+json.dumps(after, separators=(',', ':'))+';\n'
        (ROOT/'dist/stages.js').write_text(data)
    audit = {'before': stats(before), 'previousNo001': stats(prior), 'after': stats(after),
             'changed': [r['stage'] for g in allocation for r in g['assignments'] if r['pattern'] != r['priorPattern']],
             'groups': allocation}
    if args.report:
        args.report.write_text(json.dumps(audit, indent=2)+'\n')
    for name in ('before', 'previousNo001', 'after'):
        s = audit[name]
        print(name, {k:s[k] for k in ('layoutPairs','inventoryPairs')}, s['similar'])
    print('Revised', len(audit['changed']), 'dog stages')


if __name__ == '__main__':
    main()
