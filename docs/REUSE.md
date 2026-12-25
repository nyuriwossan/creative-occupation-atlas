# 職業辞書の再利用

`data/` だけで完結している。画面のコードはいらない。条件は [data/LICENSE.md](../data/LICENSE.md)。

## 取り出す
| 使いたいこと | ファイル |
|---|---|
| 職業を引く・抽選する | `occupations.json`（1件1行のJSON配列、3,925件） |
| 基本職業から派生をたどる | `families.json`（`members` が派生職業のID） |
| 世界観・大分類の名前 | `genres.json`、`categories.json` |
| 版を控える | `meta.json` |
| 出典・調査記録 | `sources.json`、`ledger.json` |

`app.json` は、この画面のために項目名を縮めた版。ほかの道具では使わない（予告なく形を変える）。

v1.0.0 に固定するときは、コミット [`d62fc78`](https://github.com/nyuriwossan/creative-occupation-atlas/tree/d62fc7813e202e8d4867bee808e3edc62d494f84/data) の `data/` を写す。更新するときは、`meta.json` の版を確かめて写し直し、`CHANGELOG_DICTIONARY.md` で変更を確かめる。

## 守ってほしいこと
- 参照はIDで行う。職業ID（`oc00001`）とファミリーID（`doctor`）は変えない・使い回さない・消さない。
- `check` を必ず一緒に扱う。`survey` と `editorial` は「原典未確認」、`official-name` は「名称だけ確認済み」。
- `desc` が空の職業がある。推測で埋めたものを辞書の説明として扱わない。
- 修正は、この辞典の `source/` を直して作り直す。写した先で独自に直さない。

## 選びかたの例（医師 × ファンタジーから3件）

```python
import json, random
load = lambda n: json.load(open(f'data/{n}.json', encoding='utf-8'))
occ = {o['id']: o for o in load('occupations')}
fam = {f['id']: f for f in load('families')}
own_only = False  # True なら、その世界が本来の舞台の職業だけ

pool = [occ[i] for i in fam['doctor']['members']
        if 'fantasy' in occ[i]['genres']['main']
        or (not own_only and 'fantasy' in occ[i]['genres']['fit'])]
for o in random.SystemRandom().sample(pool, min(3, len(pool))):
    print(o['id'], o['name'], o['reality'], o['check'], o['desc'] or '（説明なし）')
```

全職業から引くときは `occ.values()` を使う。ファミリーごとの一覧をつなぐと、複数のファミリーに属する職業の確率が上がる。
