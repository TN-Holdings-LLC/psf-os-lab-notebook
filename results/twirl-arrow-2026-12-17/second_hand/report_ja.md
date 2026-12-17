# ツワールの夜（2026-12-17、形 B）の二人目の手（家の VS）

自分のコード（`twirl_second_hand.py`）で計算し直した。記録の道具（twirl_arrow、arrow_night、readout_pre、hyp_common、newq_common、psf-os、psf-verify）は使っていない。qiskit は QPY を読むためだけに使い、回路は自分の状態ベクトルで流した。

記録の採点と README は、最後の `compare_with_record.py` で初めて開いた。チャットに貼られたという結果の数は、私のチャットには届いておらず、比べる前に結果の数は目にしていない。コミットの一行目にも数はなかった。

## 0. 取り込みと照合

- `~/vs_rus/nb041` を 0b9f860b にした（自分の複製）。`~/or_nb` には書いていない。
- PC の `twirl_arrow_2026-12-17/` と、研究ノートの `results/twirl-arrow-2026-12-17/` を比べた。
  - 共通の 302 ファイルはすべて同じ（.qpy.gz は展開して比べた）。
  - 研究ノートにだけあるのは `README.md`、`run_log.txt` で、指示どおり。

## 1. 送った回路の確かめ（128 本、自分の状態ベクトル）

- |0…0> から流した P(all 0)：最小 1.000000000000。
- CZ の数：全回路 88。
- twirled と plain の同じ働き：|0…0> と、乱数の積状態 3 つで比べた。重なり |⟨plain|twirled⟩| の最小は 1.000000000000（位相を除き同じ）。
- `paulis`（176 文字＝88 CZ × 2）：F と B で同じ（全 k、両方の場所）。
- ビットの順番：回路の測定が runs の `measured` と同じ（ビット j＝measured[j]、文字列の右端がビット 0）。

## 2. 実機の数（P(all 0)、500 撃ち、ブロック 16）

| 場所 | 腕 | D | SE | P_F の平均 | P_B の平均 |
|---|---|---|---|---|---|
| A | plain | −0.0876 | 0.0086 | 0.4158 | 0.5034 |
| A | twirled | +0.0055 | 0.0105 | 0.4064 | 0.4009 |
| B | plain | −0.2005 | 0.0073 | 0.3427 | 0.5433 |
| B | twirled | −0.0347 | 0.0123 | 0.3990 | 0.4338 |

| 場所 | twirled − plain | 差の SE | TW-1 | TW-2 |
|---|---|---|---|---|
| A | +0.0931 | 0.0136 | PLAIN D NEGATIVE | TWIRL SHRINKS D TO NEAR 0 |
| B | +0.1658 | 0.0143 | PLAIN D NEGATIVE | TWIRL SHRINKS D, NOT TO 0 |

16 個のブロックの値は `twirl_second_hand_out.txt` に置いた。

## 3. 小さい読み出しのジョブ（横に並べるだけ）

- 155 量子ビット。
- 鎖の中で 0.9 未満：
  - A：55 だけ（P(1|1) 0.835）
  - B：なし。いちばん低いのは 113 の 0.915。
- 0.9 未満の量子ビット（全体）：3、25、55、81、83、102、148、149、153。

## 4. 記録との比較（`compare_with_record.txt`）

- 差の最大：
  - D、SE、P_F、P_B、16 個のブロックの値、差：0
  - 差の SE：1.7×10⁻¹⁸
  - 読み出しの値（全 155 量子ビット、score.json の横の値も）：0
  - score.txt（4 桁）：0
- 言葉（score.json、score_exact.json、score.txt の TW-1 と TW-2）と、0.9 未満の一覧は、すべて記録と同じ。

**合わなかった点：なし。**

## 置いたもの

- `twirl_second_hand.py`、`compare_with_record.py`
- `twirl_second_hand.json`、`twirl_second_hand_out.txt`
- `compare_with_record.json`、`compare_with_record.txt`
- `SHA256SUMS`
