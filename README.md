# DOG PUZZLE WORLD v0.5.0

`python3 -m http.server 8000 --directory dist` を実行し、`http://localhost:8000/` を開きます。v0.5.0のWebゲームと同梱資産を含む復元用ソースです。iOSプロジェクトは本番設定（`jp.signlink.DogPuzzleWorld` / Team `TGBNH8WJV6` / Version 1.0.0 / Build 3 / 自動署名）で、TestFlight配信用ワークフローは `docs/ios-testflight.yml` にあります（`.github/workflows/` へはGitHub画面で貼り付け）。

## 追加内容

- 19犬種・10ポーズ・犬種別毛色27件。マルチーズとジャーマン・シェパード・ドッグを追加し、毛並み、耳、体格、毛色の描画を分けました。10犬種が10ポーズ対応です。
- 犬153ステージ、純ペントミノ16盤面（長方形4、犬型12）。追加問題を含む169盤面すべての有効解を確認。v0.4.0の121盤面のデータと共通エンジンを維持。
- わんこパークにお気に入りのみ表示、同時に走る動作、獲得済みポーズの鑑賞、達成報酬の遊具・フェンスを追加。命名、毛色、装飾配置の保存を維持。
- 図鑑の獲得情報を使い、クイズを入門と上級に分離。問題の説明から犬図鑑へ戻れます。
- 12言語について、抽出監査388キーの登録がすべて揃っています。ネイティブ話者の校閲は未実施です。

別URLへ進捗を移す場合は前の版の設定からJSONを書き出し、新URLの設定で読み込みます。キャッシュ済みのWebゲームはオフラインでもプレイできます。現行のドラッグ、吸着、回転、反転、ピンチの方式は維持しました。

## 修正 No.001（Build 2）— 分割の多様化と犬種への割り当て

`DogPuzzleWorld-No001-allocation` の成果を反映しました。詳細は `docs/fix-001.md`、`docs/fix-001-allocation.md`、`docs/fix-001-audit.json`、`docs/fix-001-allocation.csv` にあります。

- 犬153ステージの11,628ペアを比較し、121ステージの分割を改訂（改訂1が68、改訂2が53。v0.5.0の分割を残すのは32ステージ）。初回No.001から数えて101ステージが変更。
- 回転・反転・平行移動で同一の解答は7ペア→0ペア、形状の組み合わせが同一の解答は8ペア→0ペア、形状・面積・隣接関係の加重類似度0.60以上の組は25ペア→0ペア。日替わり候補38ステージ内の該当は3ペア→0ペア。
- 同じポーズ・ピース数で犬種の代表を先に割り当て、追加毛色をその後に割り当てました（全65グループ）。候補数と採用パターンは `docs/fix-001-allocation.md`、全153ステージの割り当ては `docs/fix-001-allocation.csv`。
- 犬の描画データ、盤面マスク、ステージID、純ペントミノ16盤面は変更していません。旧形式（改訂0）と初回No.001（改訂1）の途中盤面はそれぞれの分割で再開でき、復元できない盤面だけをそのステージでリセットします。クリア記録・図鑑・パーク・実績・設定は引き継ぎます。

## 修正 No.001 最終仕上げ（Build 3）— 4ピースのおすわりの再調整

`DogPuzzleWorld-No001-final` の仕上げを反映しました。詳細は `docs/fix-001.md` の「最終仕上げ」、`docs/fix-001-allocation.md`、`docs/fix-001-audit.json`、`docs/fix-001-allocation.csv` にあります。

- 4ピースのおすわり6盤面・既存43候補を再評価し、チワワのおすわり（`2-0`、改訂0→1）と柴犬のおすわり・胡麻（`0-0-sesame`、改訂2→3）の2盤面の分割を差し替えました。柴犬のおすわり（classic）を含む残り4盤面は据え置きです。
- 4ピース全体の最大類似度は0.513→0.409、異なる犬種間は0.349→0.319。隣接2ピースの置き合わせの最大一致度は0.167→0.000（輪郭を使わずに比較）。
- 改訂前の分割（`0-0-sesame` の改訂2）の途中盤面も再開できるよう、`archivedPartitions` に分割を保存し、`game.js` の復元処理がその分割を開くようにしました。復元できない途中盤面は対象ステージのみリセットします。
- 犬の描画データ、盤面マスク、ステージID、純ペントミノ16盤面、獲得・クリア記録・図鑑・パーク・実績・設定の引き継ぎは変更していません。
- `CURRENT_PROJECT_VERSION` を 2 → 3（Debug / Release 両方）へ更新。Bundle ID `jp.signlink.DogPuzzleWorld`、Team `TGBNH8WJV6`、`CODE_SIGN_STYLE = Automatic`、`MARKETING_VERSION = 1.0.0`、`ITSAppUsesNonExemptEncryption = false` は維持しています。
- `node test.cjs`（169盤面・改訂0/1/2/3の復元・割り当て監査）、`node scripts/locale-audit.cjs --strict`、`python3 scripts/check-delivery.py` が合格しています。iPhone実機での分割・ヒント・旧盤面再開の確認は未実施です。

## 再生成と自動検証

```sh
python3 generate-v5.py
python3 scripts/puzzle-diversity.py --report docs/fix-001-audit.json
node test.cjs
node scripts/locale-audit.cjs --strict
python3 scripts/sync-ios.py
python3 scripts/check-delivery.py
```

`v050-stages.js` は修正前のv0.5.0ステージ（互換テストの基準）、`no001-first-partitions.json` は初回No.001の分割（改訂2の比較元）です。`scripts/puzzle-diversity.py` はこの2つから `dist/stages.js` と監査JSONを決定的に再生成します。

`python3 scripts/prepare-project.py` でXcodeプロジェクトを作り直しても、識別子・Team・署名方式は本番設定（`jp.signlink.DogPuzzleWorld` / `TGBNH8WJV6` / 自動署名）のまま出力されます。ビルド番号を上げるときは `project.pbxproj` の `CURRENT_PROJECT_VERSION`（Debug / Release 両方）と `scripts/check-delivery.py` の期待値を直します。

ブラウザQA用フィクスチャは `tests/mobile.html` です。開発用環境にのみ一時コピーして使用します。v0.5.0ではブラウザを使った全言語の折り返しの再検証とiPhone実機での検証は未実施です。

未達または未実装は30犬種、全犬種10ポーズ、毛色60件、犬300ステージ、自律的な犬同士の交流、撮影機能です。v0.5.0の新機能をBuild 1の説明文・資料へ混在させていません。
