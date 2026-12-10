# PENTO DOGS — 現行 Build 14（1.0.2 5段階15ピース＋わんこパーク3D）

出荷対象は Version `1.0.2` / Build `14`（`CURRENT_PROJECT_VERSION = 14`）。Bundle ID `jp.signlink.DogPuzzleWorld`、Team `TGBNH8WJV6`、`CODE_SIGN_STYLE = Automatic`、`MARKETING_VERSION = 1.0.2`、`ITSAppUsesNonExemptEncryption = false` は本番設定のまま維持し、`AppIcon`・`Info.plist`・`PrivacyInfo.xcprivacy`・`LaunchScreen.storyboard` も本番版を使います。アプリ表示名・UIタイトル・共有文言・PWA名はすべて **PENTO DOGS**（12言語共通のブランド名、サブタイトルと説明で犬パズルの意味を補います）。

## 内容（No.014〜No.021 の積み上げ）

- 犬種100（無料19＋Pro 81）。犬ステージ定義558（現行カタログ508＝100犬種×5段階＋毛色違い8、履歴50）と純ペントミノ16で、盤面定義は合計574。現行カタログの内訳は **無料107盤面**（無料19犬種の5段階95＋毛色違い8＋純ペントミノ長方形4）と **Pro 417盤面**（Pro犬種81×5＋犬型ペントミノ12）。履歴50盤面はセーブ復元用に保持し、無料/Proのどちらにも数えません。
- **写真は100犬種 × 1枚（代表写真）だけ**。クラシック立ち姿（pose 1）を代表とし、WebPはフル1024px＋サムネイル320pxの計200ファイル。旧ポーズ別・毛色別の重複134枚（268ファイル・9.50MB）を削除し、図鑑一覧・図鑑詳細・クリア演出・クイズはすべて同じ代表写真を使います。対応表は `docs/no021/representative-photos.csv`。
- **クイズはリアル写真出題**。シルエット問題を廃止し、全問で犬種の代表写真を表示（正解が名前の問題では写真のaltを「犬の写真」にして答えを隠す）。出題は名前・原産国・国旗・毛色・特徴・仕事・耳・しっぽ・歴史・体格区分の10種類で、回答後に図鑑の豆知識と「図鑑で見る」を表示します。
- **シェア**：ホームのシェアタイルとクリア結果画面の「結果をシェア」。iOSは `shareApp`（ネイティブ共有シート）、Webは `navigator.share`、非対応環境はクリップボード／手動コピーのダイアログへフォールバック。文言は `PENTO DOGS`＋結果（犬種・ポーズ・難易度）で、12言語のUIラベルに対応。
- **ピース一覧の下スクロール**：展開時のトレイに `overflow-y:auto`・`-webkit-overflow-scrolling:touch`・`touch-action:pan-y`・`max-height` を指定し、右40px・下52pxのスクロール用余白と ▲▼ ボタンを追加。ピース自体は `touch-action:none` のままなのでドラッグ精度は変わりません。
- **たたんだトレイの横スワイプ**（Build 10 / No.021 の残項目）：たたんだ状態のトレイは `overflow-x:auto`・`overflow-y:hidden` の横スクロール帯にし、ピース上のタッチスワイプを7px待ってから判定（`|dx| > 1.2|dy|` なら横スクロール、それ以外は従来のドラッグ）。スワイプは選択も配置も起こさず、タップは従来どおり選択。展開時は縦スクロールのままなので、横と縦のスクロールが競合しません。
- Proは買い切り（`jp.signlink.DogPuzzleWorld.pro`）。権限はStoreKit 2の検証済み非消耗型取引だけを根拠にし、セーブデータからの付与はできません。起動時は同期せず、購入・復元・更新はPro画面から実行します。
- 起動オープニングは T-maks / 犬 / ロゴ（No.008）に柴犬の写真を重ねる形（No.017）。1ドキュメント1回・3.8秒・スキップ可、視差効果を減らす設定では静止。
- アイコンは No.021 のコーギー×カラフルピース（`downloads/dog-puzzle-icon-2.png`）から、iOS `AppIcon` 1024×1024 不透明RGB、PWA `icon-192.png` / `icon-512.png`、ヘッダー用 `icon.svg`（192px PNG埋め込み）、起動画面 `LaunchMark`（角丸240px）を生成。
- サムネイルは遅延読み込みで、読み込みに失敗したときだけ従来のイラストへ戻ります。キャッシュ世代は `fix023`（3Dパークの `three.min.js` / `park3d.js` を含む）。

## Pro境目の監査（Build 9）

| 区分 | 無料 | Pro | 合計 |
|---|---|---|---|
| 犬種 | 19（0〜18） | 81（`proOnly`） | 100 |
| 犬ステージ（現行） | 46 | 300 | 346 |
| 純ペントミノ | 4（長方形4種） | 12（犬型12種） | 16 |
| 現行盤面 合計 | **50** | **312** | 362 |
| 履歴盤面（復元用） | 20 | 30 | 50（無料/Proに不算入） |

無料犬種は5ポーズを持ち、EASY/NORMAL（pose 0・1と毛色違い）だけ無料、HARD以上（pose 2〜4）はPro。Pro犬種は3ポーズすべてPro。無料側にPro犬種・HARD以上・犬型ペントミノは1件も混ざらず、Pro側は「Pro犬種 or HARD以上 or 犬型ペントミノ」のいずれかで説明できます。この不変条件は `tests/pento-dogs-contract.cjs` で固定しています。

## 1.0.2 の5段階（Build 14）

全100犬種を **EASY 4 / NORMAL 7 / HARD 10 / EXPERT 12 / MASTER 15** ピースの5段階に揃えました（500面＋毛色違い8＋履歴50＋純ペンタ16）。ピースは盤面を過不足なく覆う連結ポリオミノで、解は生成した分割そのものです。**EXPERT（12ピース）をクリアすると、その犬がわんこパークに遊びに来ます**（1.0.1以前に獲得済みの犬はそのまま残ります）。生成は `scripts/build-five-tiers.cjs`、検証は `scripts/verify-five-tiers.cjs` と `tests/five-tiers-browser.py`。

容量は、犬のピクセル画を `dist/art.js` にRLEでまとめて必要時にだけ展開し（`stage.image` は遅延デコード）、iOS側に残っていた旧ポーズ写真268枚（9.5MB）を削除しました。表示は変えていません。

## 1.0.2 の3Dわんこパーク（Build 13）

下部ナビの「わんこパーク」を、2Dのタイル一覧から **Three.js の立体ドッグラン**へ置き換えました（PENTO BIRDS の島と同じ作り）。柵と門のある芝生、小道、池と水飲み場、ベンチの木陰、ドッグハウス、アジリティ、丘と林、遠景の山並みを一枚の地形として持ち、犬はアプリのピクセルモザイクをそのまま板ポリで立たせています（接地影・切り抜き影・輪郭つき）。最初の4匹はランで、残りは各エリアに1匹ずつ暮らし、おすわり／おさんぽ／走る／おひるねで動きます。タップで吹き出しとカード（代表写真・図鑑・獲得ポーズ）、エリアチップ6つでカメラが飛び、1本指で旋回・2本指で移動とズーム。従来の「犬を選ぶ」（出す/出さない・名前・お気に入り・毛色・獲得ポーズ）と装飾の配置はそのまま、パークでの動きも選べるようになりました。詳細は [docs/no023-3d-park.md](docs/no023-3d-park.md)。**公開中が `1.0.1` のため、次の TestFlight は `1.0.2`（Build 13）** です。

## 1.0.1 の一覧ページ化（Build 12）

遊ぶ・犬図鑑・コレクションの犬種一覧は、100犬種を1本のスクロールで並べず、**1ページ12枚（幅481px以上は24枚）**で表示し、`‹ 前へ / 1 / 9 / 次へ ›` とページ番号で切り替えます（PENTO CATS・PENTO VEHICLES と同じ）。図鑑の検索・大きさ・「獲得済みのみ」は全100犬種を対象に絞り込み、該当分を1ページで表示します。`tests/grid-pages-browser.py` が実機幅390pxで検証します。

## 1.0.1 のPENTO三段階（初級クリアで中級解放）

| 区分 | 無料 | 条件 | Pro |
|---|---|---|---|
| 犬種 | 19（0〜18） | 最初から | 62（38〜99）+ 図鑑全解放 |
| 初級 | 46盤面 | 最初から | — |
| 中級 | 38盤面（19〜37番のEASY / NORMAL） | **初級46盤面をすべてクリア** | 中級犬種のHARD以上はProのまま |
| 上級 | — | — | 無料犬種のHARD / EXPERT / MASTER、犬型ペントミノ |

初級を全クリアすると、Pro購入なしで中級（19〜37番の犬種のEASY / NORMAL）が開きます。HARD以上（上級）・38番以降の犬種・図鑑全解放・犬型ペントミノは従来どおりPro特典です。既存の無料盤面（50）は減らず、増えるだけです。`tests/pento-dogs-contract.cjs` がこの境界を固定しています。

## StoreKit 2（TestFlight購入テスト）

`ios/DogPuzzleWorld/AppDelegate.swift` に実装済みです。商品ID `jp.signlink.DogPuzzleWorld.pro`、非消耗型、`Transaction.currentEntitlements` の検証済み取引のみを権限根拠、`Transaction.updates` の監視、`AppStore.sync()` による復元、購入の `pending` / `cancelled` / `error` 表示、起動時同期なし。TestFlight（Sandbox）で購入・復元を試すには、App Store Connect の該当アプリに同じ商品IDの非消耗型IAPを登録し、Build 9を配信してから Pro 画面の「Proを購入」「購入を復元」を実行してください。コード側の追加作業はありません（Sandboxの実購入とAppleの商品登録はこのリポジトリ外の作業です）。

## 検証

```sh
node test.cjs                                   # 574盤面（5段階・最大15ピース）・改訂0/1/2/3・旧セーブ復元
node --test tests/*.cjs                          # 6件（guide-render / easy-neutral / portrait-offline / portrait-release-gate / release-gates / pento-dogs-contract）
node scripts/locale-audit.cjs --strict           # 733キー・12言語
python3 tests/no015-assets.py                    # 574定義 / 200 WebP / 100写真 / 405段階（243絵柄）
python3 scripts/sync-ios.py && python3 scripts/check-delivery.py
python3 tests/park3d-browser.py                 # 3Dパーク：往復・犬タップ・図鑑連動・12言語×3サイズ
python3 tests/no015-browser.py                   # 576画面・オフライン200枚
python3 tests/release-browser.py                 # 468画面・Pro購入/復元・色判定
python3 tests/five-tiers-browser.py               # 5段階（4/7/10/12/15）・EXPERTでパーク解放・3Dパーク
python3 tests/no019-browser.py                   # ヒント切替・576画面
python3 tests/no019-inline.py                    # 同じ検査のインライン版（模擬storage）
python3 tests/no020-book-browser.py              # 図鑑代表写真100枚・未購入状態・72レイアウト
python3 tests/no021-browser.py                   # 写真クイズ・結果シェア・展開/折りたたみトレイのタッチスクロール
python3 tests/tray-scroll-browser.py             # 折りたたみトレイの横スワイプとドラッグの切り分け
python3 tests/no021-webkit.py                    # WebKitで展開トレイのスクロール・折りたたみ横スワイプ・写真クイズ・シェア
```

ブラウザ系テストのChromiumは `CHROMIUM_PATH` で指定します。WebKitは依存ライブラリが揃うホストで `WEBKIT_PATH`（Playwright同梱の `minibrowser-wpe/MiniBrowser` ラッパー等）を指定して実行します。Chromium/WebKitの実画面による確認であり、iPhone実機・StoreKit実購入・実機オフライン起動の代用にはなりません。

## 注意：v0.5.0系の再生成スクリプト

`generate.py` / `generate-v3.py` / `generate-v4.py` / `generate-v5.py` / `expand.py` と `scripts/puzzle-diversity.py` は**v0.5.0（169盤面・19犬種）系**の再生成用です。現行の412盤面・100犬種データはNo.014以降の成果物なので、これらを実行すると `dist/stages.js` が169盤面に戻ります。実行しないでください。`v060-stages.js` は現行 `dist/stages.js` のスナップショット（次回修正の比較基準）です。

写真を代表1枚へ整理し直すときは `node scripts/representative-portraits.cjs` を使います（`dist/portraits.js` を100件に書き換え、未使用WebPを削除し、対応表を `docs/no021/` に出力）。

TestFlight配信用ワークフローの貼り付け用コピーは `docs/ios-testflight.yml` です（データガードの期待値は412盤面・100犬種、表示名は PENTO DOGS）。

## 旧版の記録（v0.5.0 / Build 3 時点）

`python3 -m http.server 8000 --directory dist` を実行し、`http://localhost:8000/` を開きます。v0.5.0のWebゲームと同梱資産を含む復元用ソースです。当時のiOSプロジェクトは本番設定（`jp.signlink.DogPuzzleWorld` / Team `TGBNH8WJV6` / Version 1.0.0 / Build 3 / 自動署名）で、TestFlight配信用ワークフローは `docs/ios-testflight.yml` にあります（`.github/workflows/` へはGitHub画面で貼り付け）。
