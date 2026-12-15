# VS クロードへの指示（下書き）：家の WSL に psf-os 0.4.1 と qiskit 2.6.x の環境を新しく作る

職場クロードの下書き（2026-12-16、家の指示 12-16 の 2）。家のクロードが直してから VS クロードに渡す。

## 決めごと

- **今の環境（`psf_zero_wsl_env_fresh`、qiskit 2.5.2、psf-os 0.3.3）は消さない、変えない。** 0.3.3 の晩を流し直すときに使う。新しい環境は別の名前にする（案：`psf_zero_wsl_env_041`）。
- IBM の鍵（トークン）は見ない、書かない、表示しない。保存済みのアカウントが新しい環境から使えるかを、名前だけで確かめる。
- GitHub は VPN ON のときだけ。IBM は VPN OFF のときだけ。この手順の中で IBM にジョブは送らない。
- 作業の記録（打ったコマンドと出力）を `notes/env_041_<日付>.txt` に残す。ユーザー名やローカルのパスは書かない（`~` に置き換える）。

## 1. 新しい仮想環境を作る

```
python3 --version          # 家の WSL の Python（今の環境は 3.12）。同じ 3.12 で作る
python3 -m venv ~/psf_zero_wsl_env_041
source ~/psf_zero_wsl_env_041/bin/activate
python -m pip install --upgrade pip
```

## 2. 版を固定して入れる

職場が 12-15 に全部の記録を採点し直した環境（114 / 114 SAME）の版に合わせる。

| パッケージ | 版 | 備考 |
|---|---|---|
| qiskit | 2.6.2 | 宣言の版は「2.6.x」。2.6.2 に固定する |
| qiskit-aer | 0.18.4 | 検査とシミュレーションだけ |
| numpy | 2.5.5 | 職場の 0.4.1 の環境の版（家の 0.3.3 の環境は 2.5.3） |
| scipy | 1.18.1 | |
| rustworkx | 0.18.1 | qiskit が入れるもの。固定は任意 |
| qiskit-ibm-runtime | まず 0.49.0、入らなければ 0.52.1 | 下の注 |

```
pip install "qiskit==2.6.2" "qiskit-aer==0.18.4" "numpy==2.5.5" "scipy==1.18.1" "qiskit-ibm-runtime==0.49.0"
```

**qiskit-ibm-runtime の注：** 晩に使ってきたのは 0.49.0。qiskit 2.6.2 と一緒に入るかどうかは、職場では確かめていない（推測）。pip が依存で断ったら 0.52.1 にする（職場の 0.4.1 の環境に入っていた版。ただし職場はこの版でジョブを送ったことがない）。どちらにしたかを記録に書き、家のクロードに知らせる。

## 3. psf-os 0.4.1 と psf-verify 0.1.0 を置く

どちらか一方で置く。

- **GitHub から（VPN ON）：**
  - `git clone https://github.com/TN-Holdings-LLC/psf-os ~/psf-os-041`
  - `git -C ~/psf-os-041 checkout e617126`（リリースの 5343b0f でもよい。差は .zenodo.json・CHANGELOG・CITATION だけ）
  - psf-verify も同じように clone して、v0.1.0 のタグに固定する。
- **職場の zip から：** `psf-os_0.4.1_e617126.zip` を展開する（12-15 の荷物に入っていたもの）。psf-verify は GitHub から。

使い方は、晩のスクリプトと同じく **PYTHONPATH の先頭に置く**。`pip install -e` は使わない（職場では pip の記録の版と、実際に読み込まれる版が食い違ったことがある）。

```
export PYTHONPATH=~/psf-os-041:~/psf-verify-010:<研究ノートのクローン>
```

## 4. 確かめる

```
python -c "import qiskit, numpy; print('qiskit', qiskit.__version__, 'numpy', numpy.__version__)"
python -c "import psf_os; assert psf_os.__version__ == '0.4.1', psf_os.__version__; print('psf-os', psf_os.__version__, psf_os.__file__)"
python -c "import psf_verify, psf_verify.assent; print('psf-verify', psf_verify.__version__)"
git -C ~/psf-os-041 rev-parse --short=7 HEAD        # e617126 か 5343b0f
```

研究ノートのクローン（VPN ON で pull したもの）で、採点し直しを数件流す。全部 SAME になること。

```
cd <研究ノートのクローン>
python reproduce.py --psf-os ~/psf-os-041 avoid-pays-2026-12-14-pre avoid-pays-2026-12-14-list avoid-pays-2026-12-14 edge-repeat-F-2026-12-12 size-night-2026-12-11
```

余裕があれば、全部（`python reproduce.py --psf-os ~/psf-os-041 --gate-hash`、職場で約 9 分）。114 of 114 SAME、ゲートは 4 of 4 SAME のはず。

壁の晩の空回し（何も送らない）。職場の下書き `notes/drafts_2026-12-16/run_wall_A.sh`（または `_B.sh`）をノートの外に写してから流す。

```
NB=<研究ノートのクローン> PSFOS=~/psf-os-041 PSFVERIFY=~/psf-verify-010 OUT_ROOT=~/nights_dry DECL=<下書きのコミット> \
DRY_FETCH_IN=<研究ノートのクローン>/results/avoid-pays-2026-12-14/fetch_in bash ~/run_wall_A.sh
```

最後の行が「DRY RUN: stopped before sending.」、答えの sha256 が 754ec343… で始まること。

## 5. IBM の保存済みアカウントが使えるかを確かめる（鍵は見ない）

VPN OFF にしてから流す。

```
python -c "from qiskit_ibm_runtime import QiskitRuntimeService as S; print(list(S.saved_accounts().keys()))"
```

保存済みのアカウントの**名前だけ**が出ればよい（`.keys()` で名前だけを出す。`saved_accounts()` をそのまま print するとトークンまで出るので、しない）。出力にトークンが含まれる形になっていたら、その行は記録に残さず、家のクロードに知らせる。

続けて、装置の一覧が取れるかを確かめる。キューを読むだけで、ジョブは送らない。

```
python -c "from qiskit_ibm_runtime import QiskitRuntimeService as S; s=S(); print([b.name for b in s.backends()][:5])"
```

ここで断られたら（アカウントの保存先が環境ごとに違う、など）、直そうとせず、エラーの最後の 1 行だけを家のクロードに知らせる。

## 6. 返すもの

- `notes/env_041_<日付>.txt`：入れた版（`pip list` の qiskit・qiskit-aer・qiskit-ibm-runtime・numpy・scipy）、psf-os と psf-verify のコミット、4 の結果（SAME の数）、5 の結果（使えた・使えなかった）。
- 古い環境に手を入れていないこと（`source ~/psf_zero_wsl_env_fresh/bin/activate` して `python -c "import qiskit; print(qiskit.__version__)"` が 2.5.2 のまま）。
