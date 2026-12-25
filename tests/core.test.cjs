const test = require('node:test'), assert = require('node:assert'), fs = require('fs'), path = require('path');
const C = require('../src/core.js'), D = C.load(JSON.parse(fs.readFileSync(path.join(__dirname, '../data/app.json'), 'utf8')));
const fam = (n) => D.fam.findIndex((f) => f.n === n), g = (n) => D.genres.indexOf(n), nm = (l) => l.map((i) => D.occ[i].n);
test('条件に合う職業だけが候補になる（全ファミリー×全世界観）', () => {
  for (const f of D.fam) for (let x = 0; x < D.genres.length; x++) { const all = C.pool(D, { base: f.ix, g: x }), own = C.pool(D, { base: f.ix, g: x, own: true }); assert.equal(new Set(all).size, all.length); for (const i of all) { assert(D.occ[i].b.includes(f.ix)); assert(D.occ[i].m.includes(x) || D.occ[i].f.includes(x)); } for (const i of own) { assert(all.includes(i)); assert(D.occ[i].m.includes(x)); } }
});
test('名称確認済み・実在性・文化圏でしぼれる', () => {
  const ok = C.pool(D, { base: 'all', g: null, chk: 'ok' }); assert.equal(ok.length, 66); assert(ok.every((i) => D.occ[i].kn));
  const no = C.pool(D, { base: 'all', g: null, chk: 'no' }); assert(no.every((i) => D.occ[i].r !== 3)); assert.equal(ok.length + no.length + D.occ.filter((o) => o.k === 3).length, D.occ.length);
  assert(C.pool(D, { base: 'all', g: null, real: [1, 2] }).every((i) => [1, 2].includes(D.occ[i].r))); assert(C.pool(D, { base: 'all', g: null, cul: 2 }).every((i) => D.occ[i].c === 2));
});
test('抽選は重複せず、足りなければ全部、直前の結果は候補が足りるときだけ外す', () => {
  for (let t = 0; t < 300; t++) { const r = C.draw([1, 2, 3, 4, 5, 6, 7], 3); assert.equal(new Set(r).size, 3); assert(!C.draw([1, 2, 3, 4, 5, 6, 7], 3, r).some((x) => r.includes(x))); }
  assert.deepEqual(C.draw([1, 2], 5).sort(), [1, 2]); assert.deepEqual(C.draw([1], 1, [1]), [1]); assert.deepEqual(C.draw([], 3), []); assert.equal(C.draw([4, 4, 4], 3).length, 1);
});
test('抽選は均等（初回・引き直しの連続とも）', () => {
  const chi = (c, n, k) => c.reduce((s, x) => s + (x - n / k) ** 2 / (n / k), 0), K = 24, N = 120000, a = Array(K).fill(0), b = Array(K).fill(0), l = [...Array(K).keys()]; let last = [];
  for (let i = 0; i < N; i++) { a[C.draw(l, 1)[0]]++; last = C.draw(l, 1, last); b[last[0]]++; } assert(chi(a, N, K) < 60, 'χ²=' + chi(a, N, K)); assert(chi(b, N, K) < 60, 'χ²=' + chi(b, N, K));
});
test('検索：よみ・別名・カタカナ・複数のことば', () => {
  assert(C.searchFam(D, 'いしゃ').slice(0, 3).map((i) => D.fam[i].n).includes('医師')); assert(C.searchFam(D, 'おまわりさん').map((i) => D.fam[i].n).includes('警察官')); assert.equal(D.fam[C.searchFam(D, 'ナース')[0]].n, '看護師'); assert.equal(D.fam[C.searchFam(D, '先生')[0]].n, '教師'); assert.equal(D.fam[C.searchFam(D, 'きし')[0]].n, '騎士');
  assert.equal(nm(C.searchOcc(D, 'ぐんい'))[0], '軍医'); assert.equal(nm(C.searchOcc(D, '装蹄師'))[0], '蹄鉄師'); assert(nm(C.searchOcc(D, '宇宙 医')).includes('宇宙船船医')); assert.deepEqual(C.searchOcc(D, '　 '), []); assert.deepEqual(C.searchOcc(D, 'ぬるぽがっ'), []);
});
test('全職業の検索でも、基本職業の別名・よみで、その職業が先頭に出る', () => {
  for (const [q, n] of [['いしゃ', '医師'], ['医者', '医師'], ['ナース', '看護師'], ['おまわりさん', '警察官'], ['先生', '教師']]) assert(nm(C.searchOcc(D, q)).slice(0, 5).includes(n), q + '→' + nm(C.searchOcc(D, q)).slice(0, 5));
  assert.equal(nm(C.searchOcc(D, '騎士'))[0], '騎士'); assert(nm(C.searchOcc(D, '宇宙 医者')).includes('宇宙船船医')); assert.deepEqual(C.searchOcc(D, 'zzz'), []);
});
test('指示書の例：医師の派生と、医療事務員の扱い', () => {
  const m = nm(D.fam[fam('医師')].m); for (const x of '医師 勤務医 開業医 町医者 軍医 宮廷医 外科医 船医 巡回医 闇医者 王宮侍医 宇宙船船医'.split(' ')) assert(m.includes(x), x); assert(!m.includes('医療事務員')); assert(nm(D.fam[fam('軍人')].m).includes('軍医'));
});
test('コピー用の文章に区分が入る', () => { const t = (n) => C.text(D, D.occ.findIndex((o) => o.n === n)); assert(t('医師').includes('名称確認済み')); assert(t('町医者').includes('原典未確認')); assert(t('魔法治療師').includes('架空') && !t('魔法治療師').includes('原典')); });
