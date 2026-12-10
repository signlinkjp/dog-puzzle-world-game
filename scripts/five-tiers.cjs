'use strict';
/* PENTO DOGS 5段階（1.0.2 / Build 14）
 *
 * 犬100種それぞれを5段階（EASY / NORMAL / HARD / EXPERT / MASTER）に揃え、
 * 1面のピース数を最大15に抑える。ピースは連結したポリオミノで、盤面の
 * マスを過不足なく覆う（exact cover）。生成した解はそのまま解答になる。
 *
 *   段階    ピース数   盤面
 *   EASY      4      ポーズ0（おすわり）
 *   NORMAL    7      ポーズ1（立ち）
 *   HARD     10      ポーズ2（伏せ）
 *   EXPERT   12      ポーズ3（無い犬はポーズ1を2倍に拡大）
 *   MASTER   15      ポーズ4（無い犬はポーズ2を2倍に拡大）
 *
 * 既存のセーブ（途中の盤面）を壊さないため、変更前の解は
 * archivedPartitions[旧revision] に残し、revision を 4 に上げる。
 */
const fs = require('node:fs');
const vm = require('node:vm');

const TARGETS = [4, 7, 10, 12, 15];
const MAX_PIECES = 15;
const MIN_PIECE = 3;
const MAX_PIECE = 30;
const REVISION = 4;
const LABELS = 'ABCDEFGHIJKLMNO'.split('');

const K = (x, y) => x + ',' + y;
const xy = k => k.split(',').map(Number);
const DIRS = [[1, 0], [-1, 0], [0, 1], [0, -1]];

function rng(seed) {
  let s = seed >>> 0;
  return () => {
    s = (Math.imul(s, 1664525) + 1013904223) >>> 0;
    return s / 4294967296;
  };
}
function seedOf(text) {
  let s = 2166136261;
  for (const ch of text) s = Math.imul(s ^ ch.charCodeAt(0), 16777619) >>> 0;
  return s;
}
function normalize(cells) {
  const mx = Math.min(...cells.map(c => c[0]));
  const my = Math.min(...cells.map(c => c[1]));
  return cells.map(([x, y]) => [x - mx, y - my]).sort((a, b) => a[0] - b[0] || a[1] - b[1]);
}

/* シルエットを count 個の連結ピースへ切り分ける（PENTO BIRDS と同じ方式）。
 * 残りを分断しない場所から剥がし、細い首や脚はローブとして一緒に取る。 */
function splitBoard(mask, count, rand) {
  const adj = new Map();
  for (const k of mask) {
    const [x, y] = xy(k);
    adj.set(k, DIRS.map(([a, b]) => K(x + a, y + b)).filter(nb => mask.has(nb)));
  }
  const reach = (set, from) => {
    const seen = new Set([from]);
    const stack = [from];
    while (stack.length) {
      const k = stack.pop();
      for (const nb of adj.get(k)) if (set.has(nb) && !seen.has(nb)) { seen.add(nb); stack.push(nb); }
    }
    return seen;
  };
  const whole = set => !set.size || reach(set, set.values().next().value).size === set.size;
  const lobes = set => {
    const out = [];
    const seen = new Set();
    for (const c of set) {
      if (seen.has(c)) continue;
      const comp = reach(set, c);
      for (const k of comp) seen.add(k);
      out.push(comp);
    }
    return out;
  };
  const degree = set => {
    const d = new Map();
    for (const k of set) {
      let c = 0;
      for (const nb of adj.get(k)) if (set.has(nb)) c++;
      d.set(k, c);
    }
    return d;
  };
  const lobesTaken = k => {
    rest.delete(k);
    const parts = lobes(rest);
    const keep = parts.reduce((a, b) => (a.size > b.size ? a : b));
    const take = new Set();
    for (const c of parts) if (c !== keep) for (const x of c) take.add(x);
    rest.add(k);
    return { k, take };
  };
  const rest = new Set(mask);
  const parts = [];
  for (let left = count; left > 1 && rest.size; left--) {
    const target = Math.max(2, Math.round(rest.size / left));
    const deg = degree(rest);
    let group = null;
    const order = [...rest].sort((a, b) => deg.get(a) - deg.get(b) || (rand() < .5 ? -1 : 1));
    for (const k of order.slice(0, 48)) {
      rest.delete(k);
      if (whole(rest)) { group = new Set([k]); break; }
      rest.add(k);
    }
    if (!group) {
      let pick = null;
      for (const k of order.slice(0, 24)) {
        const p = lobesTaken(k);
        if (!pick || p.take.size < pick.take.size) pick = p;
      }
      group = new Set([pick.k]);
      rest.delete(pick.k);
      for (const k of pick.take) { group.add(k); rest.delete(k); }
    }
    while (group.size < target) {
      const fringe = [...new Set([...group].flatMap(k => adj.get(k)))].filter(k => rest.has(k));
      if (!fringe.length) break;
      const scored = fringe.map(k => {
        let same = 0, out = 0;
        for (const nb of adj.get(k)) {
          if (group.has(nb)) same++;
          else if (rest.has(nb)) out++;
        }
        return { k, same, out, r: rand() };
      }).sort((a, b) => b.same - a.same || a.out - b.out || a.r - b.r);
      let added = false;
      for (const { k } of scored) {
        let d = 0;
        for (const nb of adj.get(k)) if (rest.has(nb)) d++;
        rest.delete(k);
        if (d <= 1 || whole(rest)) { group.add(k); added = true; break; }
        rest.add(k);
      }
      if (added) continue;
      let pick = null;
      for (const { k } of scored) {
        const p = lobesTaken(k);
        if (!pick || p.take.size < pick.take.size) pick = p;
      }
      if (!pick) break;
      group.add(pick.k); rest.delete(pick.k);
      for (const k of pick.take) { group.add(k); rest.delete(k); }
    }
    parts.push([...group]);
  }
  if (rest.size) parts.push([...rest]);
  return parts;
}

function toSolution(parts) {
  // 既存データと同じ「絶対座標の点列」で返す。
  return parts.map(cells => cells.map(xy).sort((a, b) => a[0] - b[0] || a[1] - b[1]));
}

function solveBoard(stage, id) {
  const cells = stage.pixels.map(([x, y]) => K(x, y));
  const mask = new Set(cells);
  const difficulty = stage.difficulty ?? stage.pose;
  let target = TARGETS[Math.min(4, difficulty)];
  // 面積が足りない盤面はピース数を落とす（1ピース3マス以上を守る）。
  while (target > 3 && mask.size / target < MIN_PIECE) target--;
  let best = null, bestTarget = target;
  for (let tryTarget = target; tryTarget >= Math.max(3, target - 4); tryTarget--) {
    const rand = rng(seedOf(id + ':' + tryTarget));
    let found = null;
    for (let attempt = 0; attempt < 12; attempt++) {
      const parts = splitBoard(mask, tryTarget, rand);
      const sizes = parts.map(p => p.length);
      if (parts.length === tryTarget && sizes.every(n => n >= MIN_PIECE && n <= MAX_PIECE)) {
        found = { solution: toSolution(parts), target: tryTarget, sizes };
        break;
      }
      if (!best || Math.abs(parts.length - target) < Math.abs(best.length - target)) { best = parts; bestTarget = tryTarget; }
    }
    if (found) return found;
  }
  return { solution: toSolution(best), target: bestTarget, sizes: best.map(p => p.length), fallback: true };
}

// ---- exact cover / connectivity check -------------------------------------
function checkSolution(stage, solution) {
  const mask = new Set(stage.pixels.map(([x, y]) => K(x, y)));
  const used = new Set();
  for (const [label, points] of solution) {
    const abs = points; // absolute coordinates
    const set = new Set(abs.map(([x, y]) => K(x, y)));
    if (set.size !== abs.length) return 'overlapping piece';
    for (const k of set) {
      if (!mask.has(k)) return 'piece outside mask';
      if (used.has(k)) return 'cell used twice';
      used.add(k);
    }
    // connectivity
    const start = [...set][0];
    const seen = new Set([start]);
    const stack = [start];
    while (stack.length) {
      const [x, y] = xy(stack.pop());
      for (const [a, b] of DIRS) {
        const n = K(x + a, y + b);
        if (set.has(n) && !seen.has(n)) { seen.add(n); stack.push(n); }
      }
    }
    if (seen.size !== set.size) return 'disconnected piece';
  }
  if (used.size !== mask.size) return 'mask not covered';
  return null;
}

function scaleStage(base, factor) {
  const pixels = [];
  for (const [x, y, ink] of base.pixels) {
    for (let i = 0; i < factor; i++) for (let j = 0; j < factor; j++) pixels.push([x * factor + i, y * factor + j, ink]);
  }
  return { ...base, w: base.w * factor, h: base.h * factor, pixels };
}

module.exports = { TARGETS, MAX_PIECES, MIN_PIECE, MAX_PIECE, REVISION, solveBoard, checkSolution, scaleStage, LABELS, K };
