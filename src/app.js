// 画面。状態 S を変えて描き直す。戻る操作は履歴（history）に任せる
(function () {
  const C = window.COA, $ = (s) => document.querySelector(s), esc = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const POP = ['doctor', 'teacher', 'police', 'knight', 'soldier', 'merchant', 'cook', 'butler', 'mage', 'adventurer', 'detective', 'noble', 'miko', 'ninja', 'writer'];
  const CUL = ['', '日本', '中国', '西洋', 'そのほか'], RN = ['実在', '歴史', '伝承', '架空'], PAGE = 60, KEY = 'coa.v1';
  let D, S, dlg = null, mem = { fav: [] }, saveOk = true, soft = null;
  const fresh = () => ({ step: 1, base: null, g: null, own: false, real: [], chk: '', cul: 0, n: 3, drawn: [], pick: null, lim: PAGE, adv: false });
  try { const r = JSON.parse(localStorage.getItem(KEY)); if (r && Array.isArray(r.fav)) mem = r; } catch (e) { /* 壊れた保存は使わない */ }
  try { localStorage.setItem(KEY + '.t', '1'); localStorage.removeItem(KEY + '.t'); } catch (e) { saveOk = false; }
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(mem)); } catch (e) { saveOk = false; } };
  // 履歴。使えない環境では自前の積み重ねで代える
  const gkey = (i) => D.gid[i].replace('_', ''), hash = () => S.base === null ? '#start' : '#' + [S.base === 'all' ? 'all' : D.fam[S.base].i, S.g === null ? 'any' : gkey(S.g), S.step].join('-');
  const snap = () => JSON.parse(JSON.stringify({ S, dlg }));
  const put = (rep) => { if (soft) { if (!rep) soft.push(snap()); return; } try { history[rep ? 'replaceState' : 'pushState'](snap(), '', hash()); } catch (e) { soft = [snap()]; } };
  const back = () => { if (soft) { soft.pop(); restore(soft[soft.length - 1]); } else history.back(); };
  function restore(x) { if (!x) return; const st = S && S.step !== x.S.step; S = x.S; dlg = x.dlg; draw(); show(); if (st) scrollTo(0, 0); }
  function go(p) { Object.assign(S, p); dlg = null; put(); draw(); show(); scrollTo(0, 0); const h = $('#main h2'); if (h) h.focus({ preventScroll: true }); }
  function set(p) { Object.assign(S, p); put(true); draw(); }
  const pool = (o) => C.pool(D, Object.assign({}, S, o)), extra = () => S.own || S.real.length || S.chk || S.cul;
  const bname = () => S.base === null ? '' : S.base === 'all' ? 'すべての職業' : D.fam[S.base].n;
  const tagR = (o) => `<span class="t r${o.r}">${RN[o.r]}</span>`;
  const tagK = (o) => o.k === 0 ? '<span class="k ok"><span class="ck" aria-hidden="true"></span>名称確認済み</span>' : o.k === 3 ? '' : '<span class="k no">原典未確認</span>';
  const isF = (i) => mem.fav.includes(D.occ[i].i);
  const mark = (i) => `<button type="button" class="mark" data-a="fav" data-i="${i}" aria-pressed="${isF(i)}" aria-label="${esc(D.occ[i].n)}をお気に入りに登録"><svg viewBox="0 0 22 26" aria-hidden="true"><path d="M4 2h14v21l-7-5.5L4 23z"/></svg></button>`;
  const row = (i) => { const o = D.occ[i]; return `<li><button type="button" class="row" data-a="open" data-i="${i}"><b>${esc(o.n)}</b><span class="tg">${tagR(o)}${tagK(o)}</span></button>${mark(i)}</li>`; };
  const chip = (a, v, on, t) => `<button type="button" class="c" data-a="${a}" data-v="${v}" aria-pressed="${on}">${t}</button>`;
  const famBtn = (i) => chip('base', i, S.base === i, esc(D.fam[i].n));

  function tabs() {
    const has = S.base !== null, t = (n, k, v) => `<li><button type="button" data-a="step" data-v="${n}" ${S.step === n ? 'aria-current="step"' : ''} ${n > 1 && !has ? 'disabled' : ''}><small>${n} ${k}</small><b>${esc(v)}</b></button></li>`;
    $('#tabs').innerHTML = `<ol>${t(1, '職業', has ? bname() : 'えらぶ')}${t(2, '世界', S.g !== null ? D.genres[S.g] : S.step === 3 ? 'すべて' : 'えらぶ')}${t(3, '派生', has ? pool().length + '件' : 'ひく')}</ol>`;
    $('#favbtn').textContent = 'お気に入り' + (mem.fav.length ? ' ' + mem.fav.length : '');
  }
  const about = () => '<div class="about"><button type="button" class="link" data-a="about">この辞典の見かたと出典</button></div>';
  function s1() {
    const p = S.pick === null ? '' : `<div class="card" id="picked"><div class="yo">${esc(D.fam[S.pick].y)}</div><span class="nm">${esc(D.fam[S.pick].n)}</span><p>${esc(D.fam[S.pick].d)}</p></div>`;
    return `<h2 tabindex="-1">どんな職業から始める？</h2>${p}<label class="f" for="q">職業をさがす（よみ・別名でも）</label><input id="q" type="search" autocomplete="off" enterkeyhint="search" placeholder="例：いしゃ、先生、ナース"><div id="hits"></div>
<div id="browse"><h3>よく使われそうな職業</h3><div class="grid">${POP.map((x) => famBtn(D.fid.get(x))).join('')}</div>
<h3>分類からさがす</h3>${D.cats.map((c, k) => `<details class="fold"><summary>${esc(c)}</summary><div class="chips">${D.fam.filter((f) => f.c.includes(k)).map((f) => famBtn(f.ix)).join('')}</div></details>`).join('')}
<button type="button" class="btn wide" style="margin-top:18px" data-a="base" data-v="all">職業を決めずに、世界から選ぶ</button></div>${about()}`;
  }
  function hits(t) {
    const el = $('#hits'), b = $('#browse'); if (!el) return; b.hidden = !!t.trim(); if (!t.trim()) { el.innerHTML = ''; return; }
    const f = C.searchFam(D, t), o = C.searchOcc(D, t);
    el.innerHTML = `<h3>基本職業 ${f.length}件</h3>${f.length ? `<div class="chips">${f.slice(0, 24).map(famBtn).join('')}</div>` : '<p class="note">見つからなかった。ことばを短くするか、下の検索結果を見てね。</p>'}
<button type="button" class="btn wide" style="margin-top:16px" data-a="search" data-q="${esc(t)}">全職業の検索結果を見る（${o.length}件）</button>`;
  }
  function s2() {
    const b = (g, n) => { const c = pool({ g }).length; return `<button type="button" class="c" data-a="genre" data-v="${g === null ? '' : g}" aria-pressed="${S.g === g}" ${c ? '' : 'disabled'}><span>${esc(n)}</span><span class="n">${c}</span></button>`; };
    return `<h2 tabindex="-1">${S.base === 'all' ? 'どんな世界の職業？' : `どんな世界の${esc(bname())}？`}</h2><p class="note">数字は、選べる職業の数。${extra() ? '詳しい条件でしぼった数を出しています。' : ''}</p><div class="grid two">${b(null, 'すべて')}${D.genres.map((n, i) => b(i, n)).join('')}</div>${about()}`;
  }
  function filters() {
    const own = S.g === null ? '' : `<button type="button" class="sw" role="switch" aria-checked="${S.own}" data-a="own"><span><b>この世界ならではの職業だけ</b><span>${esc(D.genres[S.g])}が本来の舞台の職業にしぼる（${pool({ own: true }).length}件）</span></span><i aria-hidden="true"></i></button>`;
    const n = (o) => ` <span class="n">${pool(o).length}</span>`, act = [S.real.length, S.chk, S.cul].filter(Boolean).length;
    return `${own}<details class="fold" id="adv" ${S.adv ? 'open' : ''}><summary>詳しい条件${act ? `（${act}つ使用中）` : ''}</summary><div>
<fieldset><legend>原典の確認</legend><div class="chips">${chip('chk', '', S.chk === '', '指定なし')}${chip('chk', 'ok', S.chk === 'ok', '名称確認済みだけ' + n({ chk: 'ok' }))}${chip('chk', 'no', S.chk === 'no', '原典未確認だけ' + n({ chk: 'no' }))}</div></fieldset>
<fieldset><legend>実在するか（いくつでも）</legend><div class="chips">${C.REAL.map((x, i) => chip('real', i, S.real.includes(i), x + n({ real: [i] }))).join('')}</div></fieldset>
<fieldset><legend>文化圏</legend><div class="chips">${chip('cul', 0, !S.cul, '指定なし')}${[1, 2, 3, 4].map((x) => chip('cul', x, S.cul === x, CUL[x] + n({ cul: x }))).join('')}</div></fieldset></div></details>`;
  }
  function s3() {
    const P = pool(), dr = S.drawn.length ? `<section aria-label="引いた職業" id="drawn"><h2 tabindex="-1">引いた職業</h2>${S.drawn.map((i) => { const o = D.occ[i]; return `<article class="card"><button type="button" class="open" data-a="open" data-i="${i}"><span class="yo">${esc(o.y)}</span><span class="nm">${esc(o.n)}</span></button>${o.d ? `<p>${esc(o.d)}</p>` : ''}<div class="foot"><span class="tg">${tagR(o)}${tagK(o)}</span>${mark(i)}</div></article>`; }).join('')}
${P.length < S.n && S.drawn.length === P.length ? `<p class="note">この条件の職業は${S.drawn.length}件なので、全部出しました。</p>` : ''}<div class="pair"><button type="button" class="btn" data-a="copyN">職業名をコピー</button><button type="button" class="btn" data-a="copyD">説明つきでコピー</button></div></section>` : '';
    const m = S.g === null ? P : P.filter((i) => D.occ[i].m.includes(S.g)), f = S.g === null ? [] : P.filter((i) => !D.occ[i].m.includes(S.g));
    let left = S.lim; const sec = (t, l) => { if (!l.length || left <= 0) return ''; const x = l.slice(0, left); left -= x.length; return `${t ? `<h3>${t}（${l.length}件）</h3>` : ''}<ul class="list">${x.map(row).join('')}</ul>`; };
    const list = P.length ? sec(S.g === null ? '' : esc(D.genres[S.g]) + 'ならではの職業', m) + sec('この世界にも置ける職業', f) + (P.length > S.lim ? `<button type="button" class="btn wide" style="margin-top:14px" data-a="more">続きを見る（あと${P.length - S.lim}件）</button>` : '')
      : `<div class="card"><p style="margin:0">この条件に合う職業はありません。</p></div>${extra() ? '<button type="button" class="btn wide" data-a="unfilter">しぼり込みを外す</button>' : ''}`;
    return `${dr}<div class="head"><h2 ${dr ? '' : 'tabindex="-1"'}>一覧から選ぶ</h2><span class="cnt">${P.length}件</span></div>${filters()}<div style="margin-top:12px">${list}</div><button type="button" class="btn wide" style="margin-top:24px" data-a="clear">条件をすべてクリア</button>${about()}`;
  }
  function dock() {
    const P = S.step === 3 ? pool().length : 0;
    $('#dock').innerHTML = '<div>' + (S.step === 1 ? (S.pick === null ? '<button type="button" class="btn p" data-a="rbase">おまかせで職業を選ぶ</button>' : `<button type="button" class="btn" data-a="rbase">引き直す</button><button type="button" class="btn p" data-a="base" data-v="${S.pick}">この職業で進む</button>`)
      : S.step === 2 ? `<button type="button" class="btn p" data-a="genre" data-v="">世界をしぼらず進む</button>`
        : `<div class="num" role="group" aria-label="引く数">${[1, 3, 5].map((n) => `<button type="button" data-a="num" data-v="${n}" aria-pressed="${S.n === n}" aria-label="${n}件引く">${n}</button>`).join('')}</div><button type="button" class="btn p" data-a="draw" ${P ? '' : 'disabled style="opacity:.55"'}>${S.drawn.length ? '同じ条件で引き直す' : 'ガチャを引く'}</button>`) + '</div>';
  }
  function draw() { tabs(); const q = $('#q'), v = S.step === 1 && q ? q.value : ''; $('#main').innerHTML = `<div class="w">${[s1, s2, s3][S.step - 1]()}</div>`; if (v) { $('#q').value = v; hits(v); } dock(); }

  // 重ねて開く紙面
  const dh = (t) => `<div class="dh"><h2 tabindex="-1">${t}</h2><button type="button" class="btn" data-a="close">閉じる</button></div>`;
  function detail(i) {
    const o = D.occ[i], G = (l) => l.map((x) => D.genres[x]).join('、'), d = (k, v) => v && v.length ? `<div><dt>${k}</dt><dd>${esc(Array.isArray(v) ? v.join('、') : v)}</dd></div>` : '';
    const rel = (o.l || []).map((x) => ['o', x]).concat(o.b.flatMap((b) => D.fam[b].l)).filter((x, k, a) => !(x[0] === 'o' && x[1] === i) && a.findIndex((y) => y[0] === x[0] && y[1] === x[1]) === k).slice(0, 8);
    const src = o.k === 0 ? `「${esc(o.kn)}」の名称を、日本標準職業分類（総務省）で確認。仕事内容は原典と照合していません。` : o.k === 1 ? '調査資料にある職業。原典とは照合していません。' : o.k === 2 ? '編集時に補った職業。原典とは照合していません。' : '創作用に考えられた職業です。';
    return `${dh('職業の説明')}<div class="db"><div class="yo">${esc(o.y)}${o.e ? '　' + esc(o.e) : ''}</div><p class="nm big">${esc(o.n)}</p><div class="tg" style="margin-top:10px">${tagR(o)}${tagK(o)}<span class="k">${esc(D.types[o.t])}</span></div>
<p class="lead">${o.d ? esc(o.d) : 'この職業には説明を付けていません。'}</p><div class="pair" style="margin:16px 0 0"><button type="button" class="btn" data-a="copy1" data-i="${i}">職業名をコピー</button><button type="button" class="btn" data-a="copy1d" data-i="${i}">説明つきでコピー</button></div>
<button type="button" class="btn wide" style="margin-top:8px" data-a="fav" data-i="${i}" data-t="1" aria-pressed="${isF(i)}">${isF(i) ? 'お気に入りから外す' : 'お気に入りに登録'}</button>
<dl>${d('実在性', C.REAL[o.r])}${d('本来の舞台', G(o.m))}${d('置ける世界', G(o.f))}${d('時代・地域', o.z)}${d('文化圏', CUL[o.c || 0])}${d('技能・知識', o.s)}${d('活動場所', o.p)}${d('所属', o.o)}${d('立場', o.w)}${d('別名', o.a)}${d('物語での使い方', o.u)}<div><dt>確認の状況</dt><dd>${src}${o.sr ? `説明の参考：<a href="${esc(o.sr[1])}" target="_blank" rel="noopener">${esc(o.sr[0])}</a>` : ''}</dd></div></dl>
<h3>派生元の基本職業</h3><div class="chips">${o.b.map((b) => `<button type="button" class="c" data-a="base" data-v="${b}">${esc(D.fam[b].n)}</button>`).join('')}</div>
${rel.length ? `<h3>関連する職業</h3><div class="chips">${rel.map(([t, x]) => t === 'o' ? `<button type="button" class="c" data-a="open" data-i="${x}">${esc(D.occ[x].n)}</button>` : `<button type="button" class="c" data-a="base" data-v="${x}">${esc(D.fam[x].n)}の仲間</button>`).join('')}</div>` : ''}</div>`;
  }
  function favs() {
    const l = mem.fav.map((x) => D.oid.get(x)).filter((x) => x !== undefined);
    return `${dh('お気に入り')}<div class="db"><p class="note">${saveOk ? 'この端末のブラウザに保存しています。閲覧データを消すと、いっしょに消えます。' : 'このブラウザでは保存できません。ページを閉じると消えます。'}</p>${l.length ? `<ul class="list">${l.map(row).join('')}</ul><div class="pair" style="margin-top:16px"><button type="button" class="btn" data-a="copyF">職業名をコピー</button><button type="button" class="btn" data-a="copyFD">説明つきでコピー</button></div>` : '<div class="card"><p style="margin:0">まだ登録がありません。職業の右にある、しおりの印を押すと入ります。</p></div>'}</div>`;
  }
  const srch = (q) => `${dh('全職業を検索')}<div class="db"><label class="f" for="sq" style="margin-top:0">職業名・よみ・別名・仕事内容</label><input id="sq" type="search" autocomplete="off" enterkeyhint="search" value="${esc(q)}" placeholder="例：護衛、薬、しょうにん"><div id="sr"></div></div>`;
  function results(t, lim) {
    const el = $('#sr'); if (!el) return; if (!t.trim()) { el.innerHTML = '<p class="note" style="margin-top:14px">空白で区切ると、すべてのことばに合う職業を探します。</p>'; return; }
    const r = C.searchOcc(D, t); el.innerHTML = r.length ? `<h3>${r.length}件</h3><ul class="list">${r.slice(0, lim).map(row).join('')}</ul>${r.length > lim ? `<button type="button" class="btn wide" style="margin-top:14px" data-a="smore" data-v="${lim + PAGE}">続きを見る（あと${r.length - lim}件）</button>` : ''}` : '<div class="card" style="margin-top:14px"><p style="margin:0">見つかりませんでした。漢字をひらがなにするか、ことばを短くしてみてください。</p></div>';
  }
  function guide() {
    const c = [0, 0, 0, 0]; D.occ.forEach((o) => c[o.k]++); const s = (r, t) => `<div><dt><span class="t r${r}">${RN[r]}</span></dt><dd>${t}</dd></div>`;
    return `${dh('この辞典の見かたと出典')}<div class="db"><h3 style="margin-top:0">実在するか</h3><dl style="margin-top:0">${s(0, '今も営まれている仕事や立場')}${s(1, '過去にあった仕事や立場')}${s(2, '神話や伝承に登場する役')}${s(3, '創作用に考えられた職業')}</dl>
<h3>原典の確認</h3><dl><div><dt><span class="k ok"><span class="ck" aria-hidden="true"></span>名称確認済み</span></dt><dd>公的な分類に同じ名称がある（${c[0]}件）。仕事内容まで確かめた印ではありません。</dd></div><div><dt><span class="k no">原典未確認</span></dt><dd>原典と照合していない（${(c[1] + c[2]).toLocaleString()}件）。史実や現在の制度を調べる資料には使わないでください。</dd></div></dl>
<h3>世界の見かた</h3><p>「ならではの職業」は、その世界が本来の舞台になる職業。「置ける職業」は、名前も仕事もそのまま使えそうな職業です。どちらも創作向けの判断で、史実の主張ではありません。</p>
<h3>ガチャ</h3><p>条件に合う職業を、すべて同じ確率で、重複なしに引きます。引き直すときは、候補が足りるかぎり直前の結果を外します。</p>
<h3>出典</h3><p>名称の確認：<a href="https://www.soumu.go.jp/toukei_toukatsu/index/seido/shokgyou/kou_h21.htm" target="_blank" rel="noopener">日本標準職業分類（総務省）</a>の分類項目名をもとに、本辞典が加工して作成。職業名と説明は、AIによる調査資料を編集・補完したものです。説明を付けていない職業もあります。</p>
<h3>利用条件</h3><p>見つけた職業名と説明は、自分の創作に自由に使えます。有償・無償を問わず、クレジットもいりません。プログラムの再公開や、辞書データの再配布・組み込みは、事前に相談してください。<br><a href="https://github.com/nyuriwossan/creative-occupation-atlas/blob/main/LICENSE.md" target="_blank" rel="noopener">プログラムの条件と免責</a>／<a href="https://github.com/nyuriwossan/creative-occupation-atlas/blob/main/data/LICENSE.md" target="_blank" rel="noopener">辞書の条件</a></p>
<h3>ご注意</h3><p>創作のための辞典で、内容の正しさは保証しません。過去の身分や、今では不適切とされうる立場も、資料として収録しています。架空の職業名が既存の作品と重なるかどうかは確認していません。</p><p>お気に入りは、この端末のブラウザに保存します。ホーム画面のアイコンから開くと、別に保存されることがあります。</p>
<p class="note">辞書 v${esc(D.v)}。基本職業${D.fam.length}、職業${D.occ.length.toLocaleString()}件。</p></div>`;
  }
  function show() {
    const el = $('#dlg'); if (!dlg) { if (el.open) el.close(); el.innerHTML = ''; return; }
    el.className = dlg.t === 'search' ? 'full' : ''; el.innerHTML = dlg.t === 'open' ? detail(dlg.i) : dlg.t === 'favs' ? favs() : dlg.t === 'search' ? srch(dlg.q || '') : guide();
    if (!el.open) el.showModal(); el.scrollTop = 0; if (dlg.t === 'search') { results(dlg.q || '', dlg.lim || PAGE); if (!dlg.q) $('#sq').focus(); } else el.querySelector('h2').focus({ preventScroll: true });
  }
  const pop = (x) => { dlg = x; put(); show(); };
  const toast = $('#toast'); let tm; const say = (t) => { const e = toast; // 参照を持ち続ける（紙面を描き直すとDOMから外れるため）
    (dlg ? $('#dlg') : document.body).appendChild(e); e.textContent = t; e.classList.add('on'); clearTimeout(tm); tm = setTimeout(() => e.classList.remove('on'), 1600); };
  async function copy(t, n) {
    let ok = false; try { await navigator.clipboard.writeText(t); ok = true; } catch (e) { const a = document.createElement('textarea'); a.value = t; a.style.cssText = 'position:fixed;top:0;opacity:0'; (dlg ? $('#dlg') : document.body).appendChild(a); a.select(); try { ok = document.execCommand('copy'); } catch (_) { ok = false; } a.remove(); }
    say(ok ? n + 'をコピーしました' : 'コピーできませんでした');
  }
  const names = (l) => l.map((i) => D.occ[i].n).join('\n'), texts = (l) => l.map((i) => C.text(D, i)).join('\n\n'), favIx = () => mem.fav.map((x) => D.oid.get(x)).filter((x) => x !== undefined);
  const A = {
    step: (b) => { const n = +b.dataset.v; if (n !== S.step) go({ step: n }); },
    base: (b) => { const v = b.dataset.v; const base = v === 'all' ? 'all' : +v; const same = base === S.base; go(Object.assign({ base, step: 2, pick: null, drawn: [], lim: PAGE }, same ? {} : { g: null, own: false, real: [], chk: '', cul: 0 })); },
    rbase: () => { const x = C.draw(D.fam.map((f) => f.ix), 1, S.pick === null ? [] : [S.pick])[0]; $('#q').value = ''; set({ pick: x }); scrollTo(0, 0); },
    genre: (b) => { const v = b.dataset.v; go({ g: v === '' ? null : +v, own: v === '' ? false : S.own, step: 3, drawn: [], lim: PAGE }); },
    own: () => { set({ own: !S.own, drawn: [], lim: PAGE }); $('.sw').focus(); },
    chk: (b) => set({ chk: b.dataset.v, drawn: [], lim: PAGE }), cul: (b) => set({ cul: +b.dataset.v, drawn: [], lim: PAGE }),
    real: (b) => { const v = +b.dataset.v; set({ real: S.real.includes(v) ? S.real.filter((x) => x !== v) : S.real.concat(v), drawn: [], lim: PAGE }); },
    unfilter: () => set({ own: false, real: [], chk: '', cul: 0, lim: PAGE }), clear: () => go(fresh()),
    num: (b) => set({ n: +b.dataset.v }), more: () => set({ lim: S.lim + PAGE }),
    draw: () => { const r = C.draw(pool(), S.n, S.drawn); set({ drawn: r }); scrollTo(0, 0); $('#main h2').focus({ preventScroll: true }); },
    open: (b) => pop({ t: 'open', i: +b.dataset.i }), favs: () => pop({ t: 'favs' }), about: () => pop({ t: 'about' }), search: (b) => pop({ t: 'search', q: b.dataset.q || '' }), close: back,
    smore: (b) => { dlg.lim = +b.dataset.v; put(true); results($('#sq').value, dlg.lim); },
    fav: (b) => { const i = +b.dataset.i, id = D.occ[i].i, on = !mem.fav.includes(id); mem.fav = on ? mem.fav.concat(id) : mem.fav.filter((x) => x !== id); save(); tabs(); document.querySelectorAll(`[data-a=fav][data-i="${i}"]`).forEach((e) => { e.setAttribute('aria-pressed', on); if (e.dataset.t) e.textContent = on ? 'お気に入りから外す' : 'お気に入りに登録'; }); say(on ? 'お気に入りに入れました' : 'お気に入りから外しました'); },
    copyN: () => copy(names(S.drawn), S.drawn.length + '件の職業名'), copyD: () => copy(texts(S.drawn), S.drawn.length + '件の説明'), copyF: () => copy(names(favIx()), '職業名'), copyFD: () => copy(texts(favIx()), '説明'),
    copy1: (b) => copy(names([+b.dataset.i]), '職業名'), copy1d: (b) => copy(texts([+b.dataset.i]), '説明')
  };
  document.addEventListener('click', (e) => { const b = e.target.closest('[data-a]'); if (b && !b.disabled && A[b.dataset.a]) A[b.dataset.a](b); else if (e.target === $('#dlg')) back(); });
  document.addEventListener('input', (e) => { if (e.target.id === 'q') { if (S.pick !== null && e.target.value.trim()) { S.pick = null; put(true); const c = $('#picked'); if (c) c.remove(); dock(); } hits(e.target.value); } if (e.target.id === 'sq') { dlg.q = e.target.value; dlg.lim = PAGE; put(true); results(dlg.q, PAGE); } });
  document.addEventListener('keydown', (e) => { if (e.key === 'Enter' && !e.isComposing && (e.target.id === 'q' || e.target.id === 'sq')) e.target.blur(); });
  document.addEventListener('toggle', (e) => { if (e.target.id === 'adv') { S.adv = e.target.open; put(true); } }, true);
  $('#dlg').addEventListener('cancel', (e) => { e.preventDefault(); back(); });
  addEventListener('popstate', (e) => { if (e.state && e.state.S) restore(e.state); });
  function start(d) {
    D = C.load(d); S = fresh(); const st = history.state, h = location.hash.slice(1).split('-');
    if (st && st.S && (st.S.base === null || st.S.base === 'all' || D.fam[st.S.base])) { S = Object.assign(fresh(), st.S); dlg = st.dlg; }
    else if (h[0] === 'all' || D.fid.has(h[0])) { S.base = h[0] === 'all' ? 'all' : D.fid.get(h[0]); const g = D.gid.findIndex((x, i) => gkey(i) === h[1]); S.g = g < 0 ? null : g; S.step = h[2] === '1' ? 1 : h[2] === '3' ? 3 : 2; }
    put(true); draw(); show();
  }
  const fail = () => { $('#main').innerHTML = '<div class="w"><div class="card"><p style="margin:0">辞典を読み込めませんでした。通信を確かめて、もう一度開いてください。</p></div><button type="button" class="btn wide" id="again">もう一度読み込む</button></div>'; $('#again').onclick = boot; };
  const boot = () => window.COA_DATA ? start(window.COA_DATA) : fetch($('#dict').href).then((r) => { if (!r.ok) throw 0; return r.json(); }).then(start).catch((e) => { console.error(e); fail(); });
  boot();
})();
