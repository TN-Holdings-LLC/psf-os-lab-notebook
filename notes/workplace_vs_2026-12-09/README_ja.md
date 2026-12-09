# 職場VS の返し（2026-12-09）

## その33（`vs_33/`）：夜の雛形と REPRODUCE.md 4 節を、読む人の手で

- SHA256SUMS で 6 ファイルとも合いました。名前・パスの検索は 0 件、改行は LF です。どの走りも `DRY_FETCH_IN` つきで、IBM には何も届いていません。VS の環境は Windows の Git Bash、Python 3.11.9、qiskit 2.5.2、qiskit-aer 0.18.4 です。
- **4 節の例のとおりでは通らなかった**：雛形がノートを 4d660f04 に動かしてから fetch_in を写すので、ノートの中の `results/edge-scan-2026-12-07/fetch_in`（4d660f04 にはまだない）が消え、`cp: cannot stat` で止まりました。`STOP:` の行は出ず、ノートは 4d660f04 のまま、空の夜のフォルダが残りました。職場の乾いた走りは fetch_in を別のチェックアウトから渡していたので、この道を通っていませんでした。
  - 直したこと（`tools/run_declared_night.sh`）：記録の fetch_in はノートを動かす前に写す。どの終わり方でもノートを元の枝（かコミット）に戻す。止まる行のない失敗には「a line above failed … nothing was sent」を出す。同じ日の 2 回目は `NAME_<日付>_2` に書く。NB・PSFOS・OUT_ROOT は相対でも絶対に直してから使う。
  - 職場での確かめ（直した雛形、qiskit 2.5.2）：4 節のとおり（fetch_in はノートの中、相対パス）で DRY RUN まで通り、queue・build・check と 15 本の qpy は記録とバイトまで同じ、ノートは元の枝に戻りました。待ちが上限を超えるとき、build が失敗するときも、理由を出して止まり、ノートは戻りました。
- **fetch_in をノートの外から渡した走り**（VS）：DRY RUN まで通り、15 本の qpy と job/circuits.qpy はバイトまで同じでした。queue・build・check は Windows の Python が CRLF で書くため、CR を除くと同じでした。
- **止まるところ 3 つ**（汚れ、psf-os が a45c54a、NB なし）：どれもノートを動かす前に理由つきで止まりました。
- **装置ごと版と元の差**：予測・読み・道具・手順のコマンド行は 1 文字も変わっていません。「同じ晩に両方」を前提にした文は残っていませんでした。
- **VS の気づきから入れたもの**：4 節に、ノートが元に戻ること、Windows の改行の違いと `Scripts\activate`、記録の qiskit-aer は 0.17.2（0.18.0・0.18.4 でも回路は同じ、ほかの晩は確かめていない）、score の後の行（`edge_repeat.py`、`avoid_edges.py`）は雛形の外で手で流すこと。装置ごと版の手順の前置きにも最後のことを 1 文。

## その34（`vs_34/`）：直した雛形を、4 節の例のとおりに Windows で

- SHA256SUMS で 4 ファイルとも合いました。名前・パスの検索は 0 件、改行は LF です。どの走りも `DRY_FETCH_IN` つきで、IBM には何も届いていません。
- **4 節の例のとおり**（fetch_in はノートの中）：DRY RUN まで通り、ノートは `work-2026-12-09` に戻って clean でした。同じ日の 2 回目は `edge_scan_2026-12-09_2` に書かれました。2 回とも queue・build・check は CR を除いて記録と同じ、15 本の qpy と job/circuits.qpy はバイトまで同じでした。
- **`MAX_PENDING=0`**：待ちの行で止まり（exit 1）、ノートは元の枝に戻って clean でした。止まった走りのフォルダ（`_3`、fetch_in と queue.txt）は残りました。
- **VS の読み直しから入れたもの**：4 節の activate に Git Bash の書き方、止まった走りのフォルダが番号を一つ使うこと、`notebook back at` はノートが動いた後の終わり方だけで出ること、score の後の行は「その行を書いた宣言のコミット」で流すこと（`edge_repeat.py`・`avoid_edges.py` は 4d660f04 にはない）。雛形の送信後の失敗の言い方を「after the send was started: see … for whether a job was made」に（`SENT=1` は submit の前に立つため）。
