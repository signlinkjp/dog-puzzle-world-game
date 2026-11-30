# PENTO DOGS No.021 / Build 9 — 仕上げ記録

コミット: `51fe696`（main）

## 1. 名前と本番契約

| 項目 | 値 |
|---|---|
| 表示名（`CFBundleDisplayName`） | PENTO DOGS |
| UIタイトル（`index.html` / `manifest` / 起動オープニング / 共有） | PENTO DOGS |
| Bundle ID | `jp.signlink.DogPuzzleWorld`（変更なし） |
| Team | `TGBNH8WJV6`（変更なし） |
| Version / Build | `1.0.0 (9)` |
| IAP | `jp.signlink.DogPuzzleWorld.pro`（非消耗型） |

12言語（ja/en/zh-Hans/zh-Hant/ko/fr/de/es/it/pt/th/id）でブランド名は PENTO DOGS 共通。サブタイトルとストア説明に犬パズルの意味を残した（`docs/STORE-DRAFTS.md`）。

## 2. アイコン

- 元画像：`/workspace/downloads/dog-puzzle-icon-2.png`（1254×1254 RGB、コーギー×カラフルピース）
- iOS `AppIcon.png`：1024×1024、8bit、PNG color type 2（アルファなし）
- PWA：`icon-192.png`（192）、`icon-512.png`（512）
- ヘッダー／オープニング：`icon.svg`（192px PNGを埋め込んだ自己完結SVG）
- 起動画面 `LaunchMark.png`：240×240、角丸54px（緑背景に馴染むよう透過角丸）

## 3. 写真の軽量化（100犬種 × 1枚）

- 変更前：234写真 / 468 WebP / 15.22MB
- 変更後：**100写真 / 200 WebP / 6.16MB**（-134写真、-268ファイル、-**9.06MB**）
- 代表写真：各犬種のクラシック立ち姿（pose 1、key `{dog}-1`）。全100犬種に存在することを `portrait-release-gate.cjs` と `pento-dogs-contract.cjs` で固定。
- 図鑑一覧・図鑑詳細・クリア演出・クイズの写真は `portraitFor(stage)` が犬種単位で解決するため、ポーズや毛色が違うステージでも同じ代表写真が表示される（リンク切れゼロ。全画像のSHA-256は `portraits.js` に保持）。
- 対応表：`docs/no021/representative-photos.csv`（dog / breed / stage / full / thumb / bytes）
- `dist` 合計：22.41MB → **14.50MB**（アイコン増加分を含む。写真だけで9.06MB削減）
- 生成スクリプト：`node scripts/representative-portraits.cjs`

## 4. クイズの実写出題

- シルエット問題（variant 4）を廃止し、出題を10種類に整理（名前・原産国・国旗・毛色・特徴・仕事・耳・しっぽ・歴史・体格区分）。
- 全問で代表写真を表示。名前を当てる問題では alt を「犬の写真 / Photo of the dog」にして答えを隠す。
- 毛色問題は代表写真のクラシック毛色を正解に統一（以前は獲得ステージの毛色と写真が食い違う可能性があった）。
- 回答後は図鑑の豆知識と「図鑑で見る」を表示（既存の資料導線を維持）。

## 5. シェア

- ホーム：既存のシェアタイルを `shareText()` 経由に統一。
- クリア結果：`#celebrate` に「結果をシェア / Share result」を追加。文言は `PENTO DOGS` ＋「パズル完成」＋犬種・ポーズ・難易度。
- 経路：iOS `shareApp`（ネイティブ共有シート、1KB上限）→ Web `navigator.share` → クリップボード／手動コピーのダイアログ。AbortError は何もしない。
- 12言語のラベル（`Share result`, `Share`）を `locales.js` に追加。

## 6. 展開トレイの下スクロール

- `overflow-y:auto` / `overflow-x:hidden` / `-webkit-overflow-scrolling:touch` / `touch-action:pan-y` / `max-height:min(44dvh,280px)`。
- ピースは `touch-action:none` のまま（ドラッグ精度を維持）なので、右40px・下52pxの余白と ▲▼ ボタン（`Scroll piece list up/down`、12言語）で確実にスクロール。
- 320px幅・特大文字・全12言語でもトレイバーがはみ出さないよう `flex-wrap` を追加。
- 検証：Chromium（CDPタッチスワイプ）、WebKit（実スクロール・▲▼・ホイール）。

## 7. Pro境目の監査結果

| 区分 | 無料 | Pro | 合計 |
|---|---|---|---|
| 犬種 | 19 | 81 | 100 |
| 犬ステージ（現行カタログ） | 46 | 300 | 346 |
| 純ペントミノ | 4 | 12 | 16 |
| 現行盤面 合計 | **50** | **312** | 362 |
| 履歴盤面（復元用、不算入） | 20 | 30 | 50 |

- 無料犬種（0〜18）は5ポーズ。pose 0・1（EASY/NORMAL）と毛色違い8盤面が無料、pose 2〜4（HARD/EXPERT/MASTER）はPro。
- Pro犬種（19〜99）は3ポーズすべてPro（`proOnly` と一致）。
- 無料側にPro犬種・HARD以上・犬型ペントミノは0件。Pro側は「Pro犬種 or HARD以上 or 犬型ペントミノ」で全件説明可能。
- 履歴50盤面はセーブ復元専用で、無料/Proのどちらにも数えない（Pro画面の 50 / 362 と一致）。
- 監査の再実行：`node tests/pento-dogs-contract.cjs`

## 8. StoreKit 2 実装状態

`ios/DogPuzzleWorld/AppDelegate.swift` に実装済み。

- 商品ID `jp.signlink.DogPuzzleWorld.pro`、`.nonConsumable` のみ受理
- 権限根拠は `Transaction.currentEntitlements` の `.verified` かつ返金なしの取引のみ（セーブデータやJSフラグでは付与しない）
- `Transaction.updates` を購読し、購入完了・返金を反映
- 復元は `AppStore.sync()` → `currentEntitlements` 再評価
- 購入結果 `success` / `userCancelled` / `pending` / `error` をUIへ返す
- 起動時に `AppStore.sync()` を呼ばない
- Pro画面に「Proを購入（価格表示）」「購入情報を更新」「購入を復元」

TestFlight（Sandbox）で実際に購入・復元するには、App Store Connect の本アプリに同じ商品IDの非消耗型IAPを登録し、Build 9を配信してからPro画面で操作する。コード側の未実装はなし。実購入の確認はこのリポジトリ外の作業。

## 9. 納品メモ（リポジトリ外の作業）

- `.github/workflows/ios-testflight.yml` は GitHub 連携の権限（workflows 権限なし）で直接 push できないため、**Build 9 を発火する前に `docs/ios-testflight.yml` の内容を GitHub 画面で貼り替える**必要があります。貼り替え前のワークフローは表示名 `DOG PUZZLE WORLD` を検査するため、そのまま実行すると preflight で失敗します。
- App Store Connect に非消耗型IAP `jp.signlink.DogPuzzleWorld.pro` を登録してから、TestFlight で購入・復元を確認してください。
- アイコン原本：`/workspace/downloads/dog-puzzle-icon-2.png`。ストア用スクリーンショットは検証済みビルドから撮り直してください。

## 10. 検証結果

- `node test.cjs`：PASS（412盤面、改訂0/1/2/3、旧セーブ復元、代表写真の犬種解決）
- `node --test tests/*.cjs`：6/6 PASS（新規 `pento-dogs-contract.cjs` を含む）
- `node scripts/locale-audit.cjs --strict`：711キー・12言語、不足0
- `python3 tests/no015-assets.py`：200 WebP / 100写真 / 243アイコン
- `python3 scripts/sync-ios.py && python3 scripts/check-delivery.py`：PASS（表示名・1024 RGBアイコン・200 WebP・Build 9）
- `no015-browser.py`：576レイアウト、オフライン200枚デコード
- `release-browser.py`：468画面、Pro購入/復元ブリッジ、色判定
- `no019-browser.py` / `no019-inline.py`：576 / 144レイアウト
- `no020-book-browser.py`：図鑑100枚、未購入状態、72レイアウト
- `no021-browser.py`：写真クイズ4問、結果シェア（ネイティブ／フォールバック）、展開トレイのタッチスクロール
- `no021-webkit.py`：WebKitで展開トレイのスクロール、写真クイズ、シェアフォールバック
