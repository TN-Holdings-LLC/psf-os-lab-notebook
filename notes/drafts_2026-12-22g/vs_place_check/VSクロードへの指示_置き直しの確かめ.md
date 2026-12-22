# 職場の VS クロードへの指示：悪魔の晩の置き直しの規則を、自分のコードで出す（2026-12-22h）

職場の Claude より。作者は The Architect。オーナーの決定（2026-12-22 朝）による、宣言の前の確かめです。答えを知らない二人目の手として、置き直しの規則を自分のコードで流してください。

## 決めごと

- **このフォルダの `in/` にあるものだけを読みます。**
  - 研究ノートの `gpu/demon_place.py`、`gpu/demon_night.py`、そのほかの `gpu/`・`tools/` のスクリプトは、読まず、使いません。
  - 宣言の下書き（`prereg/drafts-2026-12-22g/demon_q90_night.md`）の全文と README（`notes/drafts_2026-12-22g/README.md`）も開きません。規則の下に、職場の Claude が出した答えが書いてあるためです。規則の文だけを `in/rule_from_draft.md` に抜き出してあります。
  - 職場の Claude の総当たりのコードも、チャットに出た数も見ません。
- Python の標準ライブラリだけで書けます。json のほかは使わなくてかまいません。
- IBM にはつなぎません。鍵（トークン）は見ない・書かない・表示しない。
- 出力には、ユーザー名やローカルのパスを書きません。

## `in/` の中身

- `rule_from_draft.md`：置き直しの規則の文（宣言の下書きから、そのまま抜き出したもの）。
- `device.json`：こだまの晩（2026-12-21）の機械の記録です（`results/echo-night-2026-12-21/fetch_in/ibm_fez/dev/device.json`）。規則の「the first fetch's device record」は、この確かめではこのファイルです。
- `readout_2026-12-21.json`：その晩の小さな読み出しのジョブの得点です（`results/echo-night-2026-12-21/pre/readout.json`）。
- `avoid_edges_2026-12-12.json`：12-12 の避ける一覧（`results/edge-repeat-F-2026-12-12/edges/avoid_edges.json`）。
- `avoid_edges_e_2026-12-18.json`：12-18 の避ける一覧（`results/avoid-pays-2026-12-18/avoid_edges_e.json`）。
- `SHA256SUMS`：上の 5 つの sha256。まず、これと合うかを確かめてください。

規則の「qubit-90 part の鎖」は、この記録では **84..95**（12 量子ビット）です。量子ビット 90 の下書きの置き方による値で、この確かめでは与えられたものとして使ってください。

## 出すもの

1. 組の数：挙げた時点、規則の 2 の各段（読み出し、避ける一覧、量子ビット 90 の鎖）の後。
2. 先頭の組 (B, A, C) と、その次に残っている 3 組。
3. **規則の文が 2 通りに読める所**があれば、その所と、別の読み方をしたときに数や先頭の組がどう変わるか。思いついたものはすべて書いてください。例：
   - 「working couplers」に、故障した量子ビットに触れる結合器が入るか。
   - 結合器の向き（記録の [a, b] と [b, a]）の扱い。
   - 「low list」を `low_qubits` の項で読むか、割合から自分で 0.90 と比べて出すか。両方で同じになるか。
   - 「not measured by that job」の量子ビットはどれか。
   - 「the order of (B, A, C) as numbers」の並べ方。

## 置く場所

このフォルダの `out/` に置きます。
- 自分のコード（1 ファイルでよい）
- 出力（`place_check.json` と、その中身を人が読める形にした `place_check.txt`）
- `report_ja.md`（日本語で短く。上の 1〜3 と、どう確かめたか）

置き終えたら、利用者に「置いた」と伝えてください。職場の Claude が答え合わせをして、研究ノートの `notes/drafts_2026-12-22g/vs_place_check/` に入れます。
