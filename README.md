# 創作職業辞典 — Creative Occupation Atlas

ひとつの職業から、ひとつの物語が始まる。基本職業と世界を選ぶと、キャラクターの職業が見つかる無料のWebツールと、その職業辞書。

- 公開ページ：<https://nyuriwossan.github.io/creative-occupation-atlas/>
- 登録もAPIキーもいらない。外部へは何も送らない。お気に入りは、使っている端末のブラウザに保存する。
- 辞書 v1.0.0：基本職業233、職業3,925、大分類27、世界観15

## 使いかた
1. 職業を選ぶ（検索・分類・おまかせ）
2. 世界を選ぶ
3. 一覧から選ぶか、ガチャを引く（1・3・5件）

## 職業名の確認状況
「名称確認済み」は公的分類に同じ名称があるという印で、66件。仕事内容まで確かめたものではない。ほかの実在・歴史・伝承の職業は「原典未確認」と表示している。

## 開発
追加の部品なしで動く。`index.html` を配信すればよい（ファイルを直接開くと辞書を読めない）。

| 場所 | 中身 |
|---|---|
| `index.html` `src/` `styles/` | 画面。`core.js` が検索・絞り込み・抽選、`app.js` が表示 |
| `data/` | 配布する辞書。`app.json` は画面用の軽い版 |
| `source/` | 辞書の原稿 |
| `docs/` | データ形式、統合と分類の規則、画面の仕様 |
| `audit/` | 調査資料の監査と統合の一覧 |

```
python3 tools/build.py          # 原稿 → data/
python3 tools/build_app.py      # data/ → data/app.json
python3 tools/validate.py       # 辞書の検査
python3 tools/build_audit.py    # audit/ の一覧（04〜06）を作り直す
python3 tools/check_ids.py      # 前の版とIDを比べる
node --test tests/core.test.cjs # 検索・絞り込み・抽選の試験
# 公開後は tests/check.html を開くと、その端末での読み込み・ID・版・操作をまとめて確かめられる
python3 tests/e2e.py            # 画面の操作試験（playwright が必要）
```

## 辞書だけを使う
`data/` は画面から独立している。使いかたは [docs/REUSE.md](docs/REUSE.md)、項目の意味は [docs/SCHEMA.md](docs/SCHEMA.md)、変更履歴は [docs/CHANGELOG_DICTIONARY.md](docs/CHANGELOG_DICTIONARY.md)。

## 利用条件と免責
見つけた職業名と説明は、自分の創作に自由に使える。プログラムと辞書データの扱いは、条件が違う。

- プログラム・免責：[LICENSE.md](LICENSE.md)
- 職業辞書：[data/LICENSE.md](data/LICENSE.md)

## 出典
「[日本標準職業分類](https://www.soumu.go.jp/toukei_toukatsu/index/seido/shokgyou/kou_h21.htm)」（総務省）の分類項目名をもとに、本辞典が加工して、名称の確認状況を作成（[公共データ利用規約 第1.0版](https://www.digital.go.jp/resources/open_data/public_data_license_v1.0)準拠）。職業名と説明は、AI（Manus・Copilot・Grok）による調査資料を、Claudeが編集・補完したもの。
