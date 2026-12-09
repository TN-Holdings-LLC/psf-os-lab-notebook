# kingston の辺の健康診断（2026-12-09）の二人目の手：報告

- **読んだもの**：`edges_kingston/runs/*.json`（edges、measured、k、group）、`edges_kingston/job/manifest.json`、`edges_kingston/job/raw_counts.json` だけです。
- **使っていないもの**：`gpu/edge_scan.py`、`tools/avoid_edges.py`。家の `score.json` と `avoid_edges.json` は、最後に比べるときにだけ読みました。
- **流した版**：Windows の Python 3.12.10（標準のライブラリだけ）。
- 校正の数は読んでいません。研究ノートと宣言は変えていません。GitHub と IBM にはつないでいません。
- **置いたもの**（このフォルダ）
  - `edge_second_hand.py`：12-07 の fez のときと同じコード（先頭の説明の 1 行だけ直しました）。出力は `edge_second_hand.json` と `edge_out.txt`。
  - `avoid_second_hand.py`：避ける辺の一覧。出力は `avoid_second_hand.json`。
  - `SHA256SUMS`。

## 1. 167 辺の照らし合わせ：167 / 167 一致

- 15 回路（5 組 × k = 0、4、16）、撃ちはどれも 4 000 です。
- 167 辺すべてで、d、SE、言葉、k = 16 の平均、NEGATIVE AT K が `score.json` と一致しました（丸めの桁まで）。違った辺は 0 です。
- **FALLS WITH CZ**：148 辺。**NEGATIVE AT K**：1 辺（37-45）。家と同じです。

## 2. 避ける辺の一覧：家と同じ 44 辺

| 規則 | 私の数 | 家の数 |
|---|---|---|
| (a) NEGATIVE AT K | 1（37-45） | 1 |
| (b) d の上位 4 分の 1（167 × 0.25 → 42 辺） | 42 | 42 |
| (c) k = 0 の ⟨Z⟩ の平均が 0.5 未満の量子ビットに触れる | 2（量子ビット 79：0.291、0.233） | 2 |
| 合わせて | **44 辺** | 44 辺 |

- 辺の顔ぶれも、辺ごとの理由（a、b、c）も、家の `avoid_edges.json` と同じです（違い 0）。
- **(b) の境目**：42 番目の 23-24 は d = 0.1815、43 番目の 107-108 は d = 0.1787 です。境目に同じ d の辺はないので、「同じ d は辺の番号の小さい順」の規則は、今回は結果に効いていません。
- k = 0 で 0.5 を下回るのは 79 だけです。fez の 12-07 で見えた 57・82 のような量子ビットは、kingston にはありませんでした。

## 気づき（言葉なし）

- 宣言の読みは両端の平均なので、片方だけが大きく落ちる辺は、平均が 0 より上に残って、NEGATIVE AT K になりません。たとえば 47-57 では、47 が k = 16 で −0.28 まで落ちていますが、57 は 0.66 で、平均は正のままです。両端の値は `edge_second_hand.json` の `z_ends` にあります。
- `edge_second_hand.py` が出す「ES_1」と「q57_q82」の欄は、12-07 の fez のための欄で、kingston には意味がありません（量子ビットの番号が同じでも、別の装置の別の量子ビットです）。参考までに、kingston の 102-103 は FALLS WITH CZ ですが、NEGATIVE AT K ではありません。
