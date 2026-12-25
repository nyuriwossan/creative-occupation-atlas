// 辞書の検索・絞り込み・抽選。画面に依存しない（tests/ から直接試験する）
(function (root) {
  const norm = (s) => String(s || '').normalize('NFKC').toLowerCase().replace(/[ァ-ヶ]/g, (c) => String.fromCharCode(c.charCodeAt(0) - 96)).replace(/[・･\-‐（）()]/g, '');
  function load(D) {
    D.occ.forEach((o, i) => { o.ix = i; o.kN = norm(o.n); o.kY = norm(o.y); o.kA = (o.a || []).concat(o.h || []).map(norm); o.kE = norm(o.e); o.kD = norm([o.d, (o.s || []).join(' '), o.p].join(' ')); });
    D.fam.forEach((f, i) => { f.ix = i; f.kN = norm(f.n); f.kY = norm(f.y); f.kA = f.a.concat(f.h || []).map(norm); });
    D.oid = new Map(D.occ.map((o, i) => [o.i, i])); D.fid = new Map(D.fam.map((f, i) => [f.i, i]));
    D.occ.forEach((o) => { o.kF = o.b.map((b) => D.fam[b].kN).join(' '); });
    return D;
  }
  // 条件 q: {base: ファミリー番号|'all', g: 世界観番号|null, own: ならではだけ, real: [実在性], chk: 'ok'|'no'|'', cul: 番号|0}
  function pool(D, q) {
    if (q.base === null || q.base === undefined) return [];
    const src = q.base === 'all' ? D.occ.map((_, i) => i) : D.fam[q.base].m;
    return src.filter((i) => {
      const o = D.occ[i];
      if (q.g !== null && q.g !== undefined && !(o.m.includes(q.g) || (!q.own && o.f.includes(q.g)))) return false;
      if (q.real && q.real.length && !q.real.includes(o.r)) return false;
      if (q.chk === 'ok' && o.k !== 0) return false;
      if (q.chk === 'no' && !(o.k === 1 || o.k === 2)) return false;
      if (q.cul && (o.c || 0) !== q.cul) return false;
      return true;
    });
  }
  function rnd(n) { // 0〜n-1 を偏りなく
    const c = root.crypto; if (!c || !c.getRandomValues) return Math.floor(Math.random() * n);
    const lim = Math.floor(4294967296 / n) * n, b = new Uint32Array(1); do c.getRandomValues(b); while (b[0] >= lim); return b[0] % n;
  }
  // 同じ確率で、重複なしに n 件引く。直前の結果 last は、ほかの候補が足りるときだけ外す
  function draw(list, n, last, r) {
    r = r || rnd; let a = [...new Set(list)]; const ex = new Set(last || []), rest = a.filter((x) => !ex.has(x)); if (rest.length >= n) a = rest;
    const k = Math.min(n, a.length); for (let i = 0; i < k; i++) { const j = i + r(a.length - i);[a[i], a[j]] = [a[j], a[i]]; } return a.slice(0, k);
  }
  const words = (t) => String(t).trim().split(/[\s　]+/).map(norm).filter(Boolean);
  function rank(ns, w) { let b = 9; for (const x of ns) { if (!x) continue; if (x === w) return 0; if (x.startsWith(w)) b = Math.min(b, 1); else if (x.includes(w)) b = Math.min(b, 2); } return b; }
  function searchFam(D, t) {
    const ws = words(t); if (!ws.length) return [];
    return D.fam.map((f) => [Math.max(...ws.map((w) => rank([f.kN, f.kY, ...f.kA], w))), f.ix]).filter((x) => x[0] < 9).sort((a, b) => a[0] - b[0] || a[1] - b[1]).map((x) => x[1]);
  }
  function searchOcc(D, t) {
    const ws = words(t); if (!ws.length) return []; const out = [];
    // 「医者」「おまわりさん」のように、基本職業の別名とぴったり合うことばは、その派生も拾う
    const fx = ws.map((w) => new Set(D.fam.filter((f) => rank([f.kN, f.kY, ...f.kA], w) === 0).map((f) => f.ix)));
    for (const o of D.occ) {
      let s = 0;
      for (let j = 0; j < ws.length; j++) {
        const w = ws[j], hit = o.b.filter((b) => fx[j].has(b)); let k = rank([o.kN, o.kY, ...o.kA, o.kE], w);
        if (hit.some((b) => D.fam[b].kN === o.kN)) k = 0; // 基本職業そのもの
        else if (k === 2 && /[^ぁ-ゖー]/.test(w) && o.kN.includes(w)) k = 1.4; // 名前に含む（かなだけの一致は偶然が多いので除く）
        else if (hit.length) k = Math.min(k, k === 2 ? 1.5 : 1.6);
        else if (k > 2) k = o.kF.includes(w) ? 3 : o.kD.includes(w) ? 4 : 9;
        s = Math.max(s, k); if (s > 8) break;
      }
      if (s < 9) out.push([s, o.kN.length, o.ix]);
    }
    return out.sort((a, b) => a[0] - b[0] || a[1] - b[1] || a[2] - b[2]).map((x) => x[2]);
  }
  const REAL = ['現代実在', '歴史的実在', '神話・伝承', '架空'], CHECK = ['名称確認済み', '原典未確認', '原典未確認', '架空（創作用）'];
  function text(D, i) {
    const o = D.occ[i], g = (l) => l.map((x) => D.genres[x]).join('、'), L = [`${o.n}（${o.y}）`, `区分：${[REAL[o.r], D.types[o.t]].concat(o.k === 3 ? [] : [CHECK[o.k]]).join('／')}`];
    const add = (k, v) => { if (v && v.length) L.push(`${k}：${Array.isArray(v) ? v.join('、') : v}`); };
    add('仕事内容', o.d); add('本来の舞台', g(o.m)); add('ほかに置ける世界', g(o.f)); add('時代・地域', o.z); add('技能・知識', o.s); add('活動場所', o.p); add('所属', o.o); add('立場', o.w); add('別名', o.a); add('物語での使い方', o.u); return L.join('\n');
  }
  const api = { norm, load, pool, draw, rnd, searchFam, searchOcc, text, REAL, CHECK };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; root.COA = api;
})(typeof globalThis !== 'undefined' ? globalThis : this);
