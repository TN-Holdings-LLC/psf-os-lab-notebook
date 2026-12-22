# 見つける晩：採点し直しの確かめ（家で、記録をコミットした直後）

職場の Claude の下書き（2026-12-22e、家の指示 12-22e の仕事 1）。作者は The Architect です。

こだまの晩で家がしたのと同じく、記録の得点のファイルを、宣言の得点の行でもう一度作り、1 バイトも変わらないことを確かめます。

職場では、作った数（`sim_detect.py`、結果ではない）を入れた試しの記録で、下の 1〜3 を流しました。その場で作り直した 112 のファイルは、すべて同じバイト列でした。違ったのは、試しの記録に初めからなかった `score_pre.txt` だけです。

## 1. 記録をコミットした後、その場で作り直して git で比べる（VPN はどちらでもよい）

記録を研究ノートにコミットした後、記録の中で得点の行をそのまま流し直します。`git status` に何も出なければ、すべてのファイルが同じバイト列です。

```
cd <研究ノート>
source ~/psf_zero_wsl_env_041/bin/activate
export OPENBLAS_CORETYPE=Haswell
R=results/detect-night-2026-12-22
python gpu/readout_pre.py score $R/pre > $R/score_pre.txt
python gpu/detect_night.py score $R/detect > /dev/null        # arm_C/ と arm_P/ を作り直し、腕ごとの得点と detect/score.json・score.txt を書く
python tools/beside_shares.py $R/pre/readout.json $R/detect/job/manifest.json > $R/beside.txt
python tools/compare_detect_plan.py $R/detect prereg/drafts-2026-12-22/detect_night_expected.json > $R/plan_vs_expected.txt
git status --porcelain $R                                     # 何も出なければ、すべて同じ
git diff --stat $R                                            # 出たときは、どのファイルが変わったか
```

- 一番上の `score.txt` は、実行スクリプトが、採点の画面の出力を写したものです。上では作り直していません（`> /dev/null`）。比べたいときは、`python gpu/detect_night.py score $R/detect > /tmp/score_out.txt` として `cmp $R/score.txt /tmp/score_out.txt` で比べます。
- `score_pre.txt` も同じく、画面の出力の写しです。
- `avoid.json`（腕ごと）は、その場で作り直すときだけ同じになります。ファイルの中に、研究ノートからのフォルダの場所が書かれるためです。

## 2. reproduce.py の項目（記録をコミットし、項目を足した後）

`notes/drafts_2026-12-22e/reproduce_entries.py.txt` の 6 項目を、`reproduce.py` の `RESULTS` に足します（`<DECL>` は宣言のコミットの番号）。

```
python reproduce.py detect-night-2026-12-22-pre detect-night-2026-12-22 detect-night-2026-12-22-armC-scan detect-night-2026-12-22-armP-scan detect-night-2026-12-22-armC-readout detect-night-2026-12-22-armP-readout
```

6 of 6 SAME になるはずです。職場では、作った数の試しの記録で 6 of 6 SAME でした。

## 3. ファイルごとの比べ（PC のフォルダと記録）

こだまの晩の `step0` と同じく、その晩の PC のフォルダと研究ノートの記録を比べます。

```
diff -rq <PC のフォルダ>/detect_night_2026-12-22 results/detect-night-2026-12-22
```

記録の側だけにあるのは、README.md と run_log.txt と second_hand/ と stopped_*/ のはずです。

`.qpy` を gzip で縮めて記録に入れる場合は、`gzip -n` を使い、縮める前の sha256 を宣言の 3b 節の一覧と比べてから縮めます。
