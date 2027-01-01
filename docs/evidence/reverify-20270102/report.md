# RIPO × Inc 実測ベースライン再検証レポート（2027-01-02）

- **Issue**: `KOTOBA-1140`（親: `KOTOBA-340`, Kotoba Labs）
- **Bot Item**: `1841` / **Handan Scope**: `codex:KOTOBA-1140`
- **Repository**: `com-junkawasaki/ripo`（branch `rd/ripo-reverify-kotoba-1140`, base `3f7ce77`）
- **構造化証跡**: [`receipt.json`](./receipt.json)

本検証は `git archive HEAD` で展開した隔離スクラッチ領域（`/Volumes/Extreme SSD/261201-development/scratch/ripo-reverify-run`）と外部 Python 3.12.11 仮想環境（`/Volumes/Extreme SSD/261201-development/scratch/ripo-venv`）上で実行した。既存のコミット済み `results/*` は一切上書きしていない。

## 1. 実行環境と制約

- **OS / CPU**: `macOS-26.4-arm64-arm-64bit` (`arm64`)
- **Python**: `3.12.11`（`/opt/homebrew/bin/python3.12`）。システムの `python3` は `3.15.0` のため未使用。
- **Node / uv**: `node v26.0.0` / `uv 0.9.30`
- **依存関係**: `requirements.txt` の直接ピン（`numpy==2.3.5`, `scipy==1.17.0`, `matplotlib==3.10.8`, `rdflib==7.6.0`, `pyshacl==0.40.2`, `owlrl==7.6.2`）は全てバイナリ wheel で一致インストール。推移依存のみ `requirements.lock.txt` と微差あり（`fonttools` `4.68.0→4.69.1`, `packaging` `26.3→26.4`, `prettytable` `3.18.0→3.19.0`, `pyparsing` `3.3.3→3.3.4`, `python-dateutil` `3.0.0→4.0.0`, `wcwidth` `0.9.4→0.9.7`, `six` `1.17.0→不要`）。
- **ホスト負荷 caveat**: 実行中の `21mbp` の load average は約 `133.76–268.54` であり、wall-clock 時間（`import_all=13.49s`, `unittest=349.856s`, `compare_methods.py` の `cost.median_ms` 等）は高負荷下の実測値でクリーンベンチマークではない。

## 2. テスト・スクリプト実行結果

| ステップ | 終了コード | wall-clock (s) | 結果要約 |
|---|---:|---:|---|
| `unittest discover -v` (Pass 1) | 1* | 349.856 | 161件中 159 passed / 2 errors（*再計算前に `results/comparison/holdout.json` をスクラッチから削除していたため `test_comparison` の 2 件が `FileNotFoundError`） |
| `engine.py` | 0 | 11.686 | 内部計算 4.881s / 6シナリオ / 242最適化 / `input_sha256` 一致 |
| `build.py` | 0 | 72.536 | `contour_patterns=3`, `jsonld_records=710`, `viewer_bytes=193729` |
| `scripts/validate_rdf.py` | 0 | 95.567 | `hypothesis_triples=3380`, `shacl_conforms=true`, `negative_controls=3`, `lineage_sameAs=false`, `transition_query_delta="1.0"` |
| `node test_viewer.cjs` | 0 | 7.457 | `ui_states_checked=720`, widths `[320, 736]`（DOM shim のみ） |
| `ripo.py fixture` / `extract` | 0 / 0 | 3.522 / 1.463 | `replacement-profile.json` バイト一致 |
| `market.py` | 0 | 22.084 | `result.json`・`comparison.png` バイト一致 |
| `compare_methods.py development` | 0 | 121.573 | `cost` 以外の全 4,569 数値 `max_abs_diff = 0.0` |
| `compare_methods.py holdout` | 0 | 544.920 | `cost` 以外の全 4,572 数値 `max_abs_diff = 0.0` |
| `unittest test_comparison -v` (Pass 2) | 1* | 6.040 | 12件中 11 passed / 1 fail（*`test_document_matches_the_stored_results [cost]` の wall-clock ms 差のみ。peak memory `100/100/965 KiB` と全比較表は完全一致） |
| `causal_models.py development` | 0 | 204.097 | バイト完全一致（875 数値 `max_abs_diff = 0.0`） |
| `causal_models.py holdout` | 0 | 356.603 | バイト完全一致（895 数値 `max_abs_diff = 0.0`） |

`unittest` 161件内訳: `test_causal_models` 16, `test_comparison` 12, `test_core_models` 18, `test_engine` 16, `test_inc_models` 22, `test_live_analysis` 2, `test_live_pilot` 7, `test_market` 14, `test_physics_models` 9, `test_profile` 10, `test_protocol` 15, `test_semantics` 20。

## 3. ベースライン再現性差分（コミット済み `results/*` との比較）

| ファイル | バイト一致 | 比較数値数 | `max_abs_diff` | 除外キー |
|---|---|---:|---:|---|
| `results/experiment.json` | No | 7,948 | `0.0` | `seconds` (223箇所) |
| `results/replacement-profile.json` | **Yes** | 109 | `0.0` | — |
| `results/awai-market/result.json` | **Yes** | 1,142 | `0.0` | — |
| `results/comparison/development.json` | No | 4,569 | `0.0` | `cost` (1箇所) |
| `results/comparison/holdout.json` | No | 4,572 | `0.0` | `cost` (1箇所) |
| `results/causal/development.json` | **Yes** | 875 | `0.0` | — |
| `results/causal/holdout.json` | **Yes** | 895 | `0.0` | — |
| `results/hypotheses.jsonld` | **Yes** | 733 | `0.0` | — |
| `results/viewer-data.json` | No | 12,642 | `0.0` | `seconds` (223箇所) |
| `results/runtime.json` | **Yes** | 0 | `0.0` | — |
| `interventions.png` / `lineage-cases.png` / `temporal-contours-3d.png` / `awai-market/comparison.png` | **Yes** (全4件) | — | — | — |

非タイミング数値のドリフトは **完全ゼロ (`max_abs_diff = 0.0`)**。`experiment.json` の `input_sha256` も `cfac8beca429db51cd52d8a2d1c83be8db858b8821beec709b428169562d39f6` で一致した。

## 4. 主要実測結果

### 4.1 抽出手法比較（holdout: 100 seeds, 57条件）

単一ウィンドウ（`missing=0`, `background=0`, `window=1`）の Adjusted Rand Index（および `no_structure` の偽陽性率）:

| シナリオ | Markov (`tau=1`) | Modularity | Block model (SBM) | One group (制御) |
|---|---:|---:|---:|---:|
| `stable` | 0.96 | 1.00 | 0.98 | 0.00 |
| `replacement` | 0.95 | 1.00 | 0.98 | 0.00 |
| `copy` | 0.95 | 1.00 | 0.98 | 0.00 |
| `split_merge` | 0.96 | 0.96 | 0.87 | 0.00 |
| `common_cause` | 0.00 | 0.06 | 0.95 | 1.00 |
| `open_system` | -0.02 | -0.10 | 0.06 | 0.00 |
| `bipartite_roles` | -0.19 | -0.18 | 0.99 | 0.00 |
| `brief_contact` | 0.90 | 0.98 | 0.92 | 0.00 |
| `no_structure` | 0.00 | 0.02 | 0.98 | 1.00 |

- **ノイズ偽陽性率 (`no_structure` での複数グループ報告率)**: 単一ウィンドウで Markov `tau=1` **74.38%**, Modularity **98.12%**, SBM **1.63%**。6ウィンドウ合算では Markov `0%`（ただし全ノード分離側へ倒れる）, Modularity `1%`, SBM `0%`。
- **失敗ケース**: `open_system` では全手法が生成構造を復元できない（Modularity の 6ウィンドウ合算判定でも `98%` が誤って `candidate`）。`bipartite_roles` では Markov/Modularity が負の ARI を示し SBM (`0.99`) のみ役割構造を検出。
- **計算コスト（8ノード / 4,140分割, 50回中央値）**: Markov `0.896 ms`（ベース `0.435 ms`, `100 KiB`）, Modularity `0.836 ms`（ベース `0.346 ms`, `100 KiB`）, SBM `1.626 ms`（ベース `1.665 ms`, `965 KiB`）。

### 4.2 因果的自己維持介入モデル（holdout: 8システム × 100 studies/cell）

`unresolved` 率（カッコ内は正答数 / 100）:

| システム (`truth`) | `reps=10, noise=0.01` | `reps=10, noise=0.03` | `reps=40, noise=0.01` | `reps=40, noise=0.03` |
|---|---:|---:|---:|---:|
| `common_cause` (`supplied_from_outside`) | 99.0% (0) | 100.0% (0) | 83.0% (17) | 84.0% (16) |
| `confounded_mutual` (`mutual`) | 100.0% (0) | 100.0% (0) | 54.0% (46) | 100.0% (0) |
| `mutual` (`mutual`) | 0.0% (100) | 100.0% (0) | 0.0% (100) | 62.0% (38) |
| `one_way` (`one_way`) | 0.0% (100) | 98.0% (2) | 0.0% (100) | 4.0% (96) |
| `open_mutual` (`mutual_and_supplied`) | 0.0% (100) | 9.0% (91) | 0.0% (100) | 0.0% (100) |
| `resident` (`resident`) | 25.0% (75) | 100.0% (0) | 0.0% (100) | 85.0% (15) |
| `starved_mutual` (`not_held`) | 0.0% (100) | 0.0% (100) | 0.0% (100) | 0.0% (100) |
| `supplied` (`supplied_from_outside`) | 0.0% (100) | 98.0% (2) | 0.0% (100) | 3.0% (97) |

旧トイ介入モデル（`engine.py`）の解析均衡値も再確認: `baseline=1.0`, `cut_internal=2/11 (0.181818...)`, `cut_external=0.0`（介入量不均衡のため自律性ランキングではない）。

### 4.3 Inc 有限構造エンコーディング（`inc_models.py`, 参照 rev `1bb368dc...`）

- **`replacement.json` ラウンドトリップ**: `decode(encode(x)) == x`（`broken_laws=[]`, carrier=72要素）。
- **双模倣 (bisimilarity) と同一性の乖離**: 12個の group 要素すべてが **1クラス**、48個の obs 要素すべてが **1クラス** に潰れる。
- **系譜 (resonance) の商空間への降下失敗**: 非 unit モード 10件に対し、合同性失敗位置は **`[1, 2, 3]` 全3位置**（`respects=False`）。最小合同飽和 `saturate()` をかけると失敗は `[]` になるが非 unit モードが **1,728件** に爆発（全グループが全グループの後継になる）。
- **その他検証**: `twins` 単位置故障 3ケース（pos1/2/3）・`C3` 既定 resonance 64構造中合同 6件（双子なし判定と **64/64** 一致）・`B3` 3ノード群と4ノード群は非計数双模倣 `True` / 計数 `False`・`R2` split は2モードで `glue` 選択なし / merge は `('group', 2, 0)` を選択。

### 4.4 物理境界数値モデル（`physics_models.py`）

| 項目 | 実測値 |
|---|---|
| `L1` Landauer 消去下限（300K, 1 bit / 0 bit / 0.9:0.1） | `2.870979e-21 J` / `0.0 J` / `1.346476e-21 J` |
| `L2` フィードバック上限比（1 nat / 1 bit） | `1.442695`（単位混同で +44.3% 過大評価） |
| `D1` データ処理不等式（`chain(0.1, 0.2)`） | `I(S;Y)=0.368064` > `I(S;Z)=0.120090` nats |
| `D2` 直接漏洩（`leak()`） | `I(S;Y)=0.0`, `I(S;Z)=0.693147` nats |
| `D3` 有限標本 plug-in バイアス（真値 0） | `n=50`: `0.097671–0.311694` / `n=20000`: max `0.000843` nats |
| `D4` 共通ドリフト（`shared_drift()`） | `I(R1;R2)=0.693147`, `I(B;R1,R2)=0.0` nats |
| `F1` Fisher 長と過剰仕事（`tau=1ms` / `10ms`） | `L=0.480382`, `W=9.570340e-25 J`, 比 `10.000000`, `W/bound=1.001268` |
| `F2` 低速駆動比（`dur=1s / 10s`） | `10.000000` |

### 4.5 RDF/SHACL・Viewer・Market

- **RDF/SHACL** (`validate_rdf.py`): `hypothesis_triples=3380`, `hypothesis_records=710`, `shacl_conforms=true`, 負の対照 3/3 検出, `lineage_sameAs=false`, `transition_query_delta="1.0"`。
- **Viewer** (`test_viewer.cjs`): 720状態チェック通過（`widths=[320, 736]`）。
- **Market** (`market.py`): `directory_once=37`, `fresh_once=37`, `fresh_fifo=89`, `optimized=167`, `ripo_hard_boundary=167`（合成値ポイント。実ジョブ改善・提供可能容量は `null`）。

## 5. 主張しない範囲（Non-Claims）

- 実データ・生体・意識の妥当性、および BFO / CCO / Inc との論理的等価性。
- Inc の Lean 証明実行（未実行。Python 有限再実装のみ）。
- ブラウザ上の視覚・ピクセル QA（`test_viewer.cjs` は DOM shim）。
- OWL DL 一貫性（`validate_rdf.py` は `inference='none'` の有界 RDF/SHACL のみ）。
- `21mbp` 高負荷時の wall-clock 値による性能優劣比較。
