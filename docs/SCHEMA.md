# データ形式（辞書 v1.0.0・形式の版 1）

配布データは `data/`、原稿は `source/`。原稿を直して `python3 tools/build.py` で作り直し、`python3 tools/validate.py` で検査する。

## occupations.json（職業。1件1行）

| 項目 | 必須 | 内容 |
|---|---|---|
| id | ○ | `oc00001` の形。公開後は変えない・使い回さない（`source/ids.json` で固定） |
| name / reading | ○ | 職業名／ひらがなの読み |
| en / aliases | | 英語名／別名・異表記（検索に使う） |
| type | ○ | 職業・専門分野・役職・社会的役割・身分・働き方・所属形態 |
| reality | ○ | modern 現代実在／historical 歴史的実在／myth 神話・伝承／fiction 架空 |
| genres.main | ○ | その職業の本来の舞台になる世界観 |
| genres.fit | | 名前も仕事もそのまま置ける、ほかの世界観 |
| culture | | japan / china / west / other |
| families | ○ | 派生元の職業ファミリー（複数可）。先頭が主な所属 |
| categories | ○ | 大分類（所属ファミリーから自動で決まる） |
| desc / descBy | | 仕事内容／誰の文か（survey:調査元、editorial:統合時の補完）。空文字は「説明を付けていない」の意味 |
| descRef | | 説明の内容を確かめた資料（title, url）。職業全体の照合ではないので、check は上げない |
| era, skills, places, org, position, story | | 任意。定型文だったものは採用していない |
| related | | 関連職業のID。派生とは別 |
| check | ○ | official-name 公的分類で名称を確認／survey 調査結果のみ／editorial 補完・原典未確認／fiction 架空 |
| from | ○ | 統合元の記録（調査元と元のID） |

## families.json（職業ファミリー＝STEP 1の基本職業）

`members` が派生職業、`related` が関連（職業ID、または `family:` で始まるファミリーID）。`counts` は世界観ごとの件数。

## そのほか

`categories.json` 大分類27、`genres.json` 世界観15、`sources.json` 出典、`ledger.json` 統合台帳（調査記録3,562件の行き先、除外理由、実在性の変更）。

## ほかの工房から使うとき

`occupations.json` を読み、IDで参照する。職業名だけを写す場合も、版番号（`meta.json`）を控える。各工房は複製を持ち、本辞典の更新で動作が変わらないようにする。

### 版とIDの約束

- 辞書は画面から独立している。`data/` だけを持ち出して使える。画面の色や操作を変えても、辞書の版は変わらない。
- 職業ID（`oc00001`）とファミリーID（`doctor`）は、公開後に変えない・使い回さない・消さない。やめる職業は `source/ids.json` にIDを残す。`python3 tools/check_ids.py` が、前の版と比べて確かめる。
- 版は `meta.json` の `version`。説明や区分の修正で末尾、職業の追加で中央を上げる。項目の意味や名前を変えるときは `schemaVersion` を上げる。
- `check`（確認状況）・`descBy`（誰の文か）・`from`（統合元）は、写した先でも残す。確認状況は、原典と照合したときだけ上げる。
