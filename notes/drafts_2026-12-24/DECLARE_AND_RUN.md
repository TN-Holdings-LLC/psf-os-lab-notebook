# 悪魔の晩（量子ビット 90 の相乗りと 3 つ目のジョブ）：宣言して流すまで（家）

職場の Claude の下書き（2026-12-24、家の引き継ぎ 12-24 の仕事 1）。作者は The Architect。時刻は CET で書きます。家は、この順に「流すだけ」にしてあります。

## 0. 職場で確かめたこと（研究ノート e051317a の上、枝 work-2026-12-24）

- 規則 6：
  - 悪魔（`prereg/drafts-2026-12-22g/demon_q90_night.md`）は 17 行で、PASS 10、FAIL 0、SKIPPED 7。
  - 判定（`prereg/drafts-2026-12-22l/verdict_accuracy.md`）は 9 行で、PASS 5、FAIL 0、SKIPPED 4。
- 空回し（`notes/drafts_2026-12-23/run_demon_q90_vt.sh`、DECL 061539c3、12-21 の記録）：
  - check はすべて PASS（読み出し、量子ビット 90 の 19 回路、悪魔の 8 回路、双子、本体）。
  - 「B, A, C = 2 3 4: SAME AS THE DECLARATION'S」と出て、送る前に止まりました。研究ノートは元の枝に戻りました。
- 秒（式）：読み出し 4.8 秒 ＋ つないだジョブ 31.7 秒 ＋ 3 つ目 19.8 秒 ＝ 56.3 秒（psf-os の見積もり 59.2 秒）。fez の余裕（1 ジョブ 2 秒）を入れて約 62 秒です。
- 置き場所の規則を、いちばん新しい機械の記録（12-23、見つける晩の取得）でも流しました。12-21 と同じく 472・414・226・190 で、B、A、C = 2、3、4 でした。
- `reproduce.py` の項目の下書き 4 つ（`reproduce_entries.py.txt`）を、作り物の記録（結果ではありません）で試し、4 of 4 SAME でした。

## 1. 宣言するファイル（3 つ、1 つのコミットで）

下書きをそのまま写します。下書きのファイルは残します。

| 宣言の名前（案） | 写すもと | sha256（頭 16 字） |
|---|---|---|
| `prereg/demon_q90_night_<日付>.md` | `prereg/drafts-2026-12-22g/demon_q90_night.md` | c2808a00a3ea62c6 |
| `prereg/verdict_accuracy_<日付>.md` | `prereg/drafts-2026-12-22l/verdict_accuracy.md` | a7aec2f84e789a05 |
| `prereg/check_cost_<日付>.md` | `prereg/drafts-2026-12-22l/check_cost.md` | 259f1e08d2b8b3e4 |

- `<日付>` は流す日（CET）です。
- 本文の中で互いを指している所は、下書きの道のり（`prereg/drafts-…`）のままです。下書きは残すので、指す先はなくなりません。
- 道具の記録に残る下書きの名前も、そのままです（こだまの晩と同じ）。
- 実行スクリプト `notes/drafts_2026-12-23/run_demon_q90_vt.sh`（5fa46e9458b728b6）は変えずに使います。

## 2. VPN ON：取り込み、宣言、プッシュ

```
cd <研究ノート>
git fetch origin
git fetch <ZIP を広げた所>/<持ち帰りの研究ノートのバンドル> work-2026-12-24:wk/work1224
git checkout main
git merge --ff-only wk/work1224
D=<日付>
cp prereg/drafts-2026-12-22g/demon_q90_night.md prereg/demon_q90_night_$D.md
cp prereg/drafts-2026-12-22l/verdict_accuracy.md prereg/verdict_accuracy_$D.md
cp prereg/drafts-2026-12-22l/check_cost.md prereg/check_cost_$D.md
sha256sum prereg/demon_q90_night_$D.md prereg/verdict_accuracy_$D.md prereg/check_cost_$D.md     # 上の表と同じか
git add prereg/demon_q90_night_$D.md prereg/verdict_accuracy_$D.md prereg/check_cost_$D.md
git commit -m "Declare the demon night with the qubit-90 part and the verdict batch; check cost (declared)"
git push origin main
```

- 宣言のコミットの番号（`git rev-parse --short=8 HEAD`）が `<宣言のコミット>` です。
- 規則 6 と空回しを、宣言のコミットでもう一度流すときは、家の Claude が行います（いつもどおり）。

## 3. VPN OFF：本番

**見つける晩で直したこと**を入れてあります。
- **psf-verify の場所を渡す**：`PSFVERIFY=<psf-verify 0.1.x の場所>`。12-23 は、これを渡さずに 1 回止まりました（`psf_verify.assent` が読めない）。
- **041 の環境で流す**：`source ~/psf_zero_wsl_env_041/bin/activate`。12-23 は、別の環境（qiskit 2.5.2）で 1 回止まりました。

```
cp <研究ノート>/notes/drafts_2026-12-23/run_demon_q90_vt.sh ~/run_demon_q90_vt.sh     # 研究ノートの外にコピーしてから流す
source ~/psf_zero_wsl_env_041/bin/activate
python -c "import qiskit; print(qiskit.__version__)"                                  # 2.6.x であること
NB=<研究ノート> PSFOS=<psf-os 0.4.1> PSFVERIFY=<psf-verify 0.1.x> OUT_ROOT=/home/psf/nights \
  DECL=<宣言のコミット> NIGHT_MACHINE=home bash ~/run_demon_q90_vt.sh 2>&1 | tee ~/demon_q90_vt_run_log.txt
```

- 送る前に 3 回止まります（読み出し、つないだジョブ、3 つ目のジョブ）。build の行を読んで Enter を押します。
- 止まったときの名前の付け替えは、`notes/drafts_2026-12-23/今夜の手順_悪魔の晩と3つ目のジョブ.md` の「止まったとき」のとおりです。
  - 1 回目・2 回目の止まり：名前を付け替えて流し直します。
  - 3 つ目のジョブの止まり：流し直しません。その晩は数えません。
- 終わると「DONE: /home/psf/nights/demon_q90_vt_night_<日付>」と出ます。

## 4. VPN はどちらでもよい：コピー

```
cp -r /home/psf/nights/demon_q90_vt_night_<日付> <PC のフォルダ>/
cp -r /home/psf/nights/demon_q90_vt_night_<日付>_stop* <PC のフォルダ>/ 2>/dev/null
cp ~/demon_q90_vt_run_log.txt <PC のフォルダ>/demon_q90_vt_night_<日付>/run_log.txt
```

## 5. 記録（VPN ON で GitHub に出す）

- 記録のフォルダ：`results/demon-q90-vt-night-<日付>/`。
- `reproduce.py` の項目：`notes/drafts_2026-12-24/reproduce_entries.py.txt` の `<D>` と `<DECL>` を埋めて、`RESULTS` に足します。
- 二人目の手：
  - 悪魔の晩の分は `notes/drafts_2026-12-22g/VSクロードへの指示_悪魔の晩_二人目の手.md`。
  - 3 つ目のジョブの分は `notes/drafts_2026-12-22n/VSクロードへの指示_3つ目のジョブ_二人目の手.md`。
