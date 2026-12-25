# 職業辞書の利用条件

「創作職業辞典 — Creative Occupation Atlas」の職業辞書（`data/` のJSONと、その原稿 `source/`、記録 `audit/`・`docs/`）の条件です。`data/` だけを持ち出すときは、このファイルも一緒に写してください。2026年12月25日版。

## できること
- 職業名と説明を、自分の創作に使う（作品の種類や、有償・無償は問わない。書きかえてよい。クレジット不要）
- 辞書データを複製・加工し、自分だけの道具や、自分のAI環境（スキルや知識ファイルなど）で使う
- 紹介や批評のために、一部を引用する

## 事前に相談が必要なこと
- 辞書データの全部、またはまとまった部分を、公開・再配布する
- 辞書データを、ほかの人が使うツール・スキル・データセットに組み込む
- 辞書データそのものを販売する

相談先：[GitHub の Issues](https://github.com/nyuriwossan/creative-occupation-atlas/issues)

## 組み込むときに残すもの
- 辞書の名前と版（`meta.json` の `version`）
- `id`、`reality`（実在性）、`check`（確認状況）、`descBy`（誰の文か）、`from`（統合元）
- 下の「出典」

「原典未確認」の職業を、確認済みとして見せないでください。

## 出典
- 名称の確認：[「日本標準職業分類」分類項目名（平成21年12月統計基準設定、総務省）](https://www.soumu.go.jp/toukei_toukatsu/index/seido/shokgyou/kou_h21.htm)をもとに、本辞典が加工して作成。総務省ホームページの内容は、特に記載のないかぎり[公共データ利用規約（第1.0版）](https://www.digital.go.jp/resources/open_data/public_data_license_v1.0)に準拠して利用できる。国が作成・保証したものではない。
- 職業名・説明：Manus・Copilot・Grok による調査結果を、Claude が統合・編集・補完したもの。AIの生成物を含む。
- 説明の一部（13件）は、公的資料や辞典で内容を確かめた。参照先は `occupations.json` の `descRef` にある。文章は写していない。

## 権利について
- 職業名そのものは一般の言葉で、独占を主張しない。
- AIの生成物を含むため、個々の説明文に著作権が生じるかどうかは確かではない。この条件は、辞書をまとまった形で扱うときのお願いを含む。

## 免責
正しさは保証しない。詳しくは [利用条件](https://github.com/nyuriwossan/creative-occupation-atlas/blob/main/LICENSE.md) の「免責」を参照。
