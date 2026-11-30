# No.021 残項目 — たたんだピーストレイの横スワイプ / Build 10

基点: `signlinkjp/dog-puzzle-world-game` の `main`（Build 9 / No.021 の仕上げ済み。作業開始時の `main` は `43b2555`、その親が Build 9 の `5bed1b5`）。Version 1.0.0 / Build 10（`CURRENT_PROJECT_VERSION = 10`）。No.021 の成果物 `DogPuzzleWorld-No.021-restore`（`docs/no021/report.md`）から**折りたたみトレイの横スワイプだけ**を取り込み、Build 9 の他の仕様は変更していません。

## 直したこと

- **原因**: ピースはドラッグ精度のため `touch-action:none` で、触れた瞬間にポインタを取得して選択・ドラッグを始めていた。そのため、たたんだトレイ（横に溢れている帯）でピースの上から始めた横スワイプが、スクロールにならず選択とドラッグに化けていた。
- **挙動**: たたんだ状態・タッチ・横に溢れているときだけ、タイル上の移動を7pxまで待ち、`|dx| > 1.2 × |dy|` ならトレイの `scrollLeft` を指に追従させ、それ以外（縦・斜め）は従来どおりドラッグを開始。スワイプは選択も配置も起こさず、タップは従来どおり選択。空白からのスワイプはネイティブの横スクロールのまま。
- **両立**: たたんだトレイは `overflow-x:auto` / `overflow-y:hidden`、展開時は Build 9 の縦スクロール（`overflow-y:auto`・`-webkit-overflow-scrolling:touch`・`touch-action:pan-y`・右40px/下52pxの余白・▲▼）をそのまま維持し、縦横が競合しないようにしました。
- キャッシュ世代を `fix022`（`pento-dogs-fix022`）へ更新し、`scripts/sync-ios.py` で `ios/DogPuzzleWorld/Web/` と同期済み。`docs/ios-testflight.yml` のガード（表示名 PENTO DOGS・`CURRENT_PROJECT_VERSION` を pbxproj から読む・`node test.cjs` と `tests/*.cjs` と locale-audit と check-delivery と `grep PENTO DOGS dist/index.html`）に抵触しないことを確認。`.github/workflows/` は編集していません。

## 検証したこと

- `node test.cjs`: PASS（412盤面・改訂0/1/2/3・旧セーブ復元）。
- `node --test tests/*.cjs`: 6/6 PASS。`tests/pento-dogs-contract.cjs` に折り返しトレイの CSS 軸・7px・`|dx| > 1.2|dy|`・スクロール中の選択抑止・縦判定でのドラッグ移行・`CURRENT_PROJECT_VERSION = 10` の固定を追加。
- `node scripts/locale-audit.cjs --strict`: 711キー・12言語、不足0（新規文言なし）。
- `python3 tests/no015-assets.py`: 412定義 / 100代表写真 / 200 WebP / 243アイコン、重複0、dist 14.5MB 級を維持。
- `python3 scripts/sync-ios.py && python3 scripts/check-delivery.py`: PASS（Webバイト一致・PENTO DOGS・1024 RGB アイコン・Build 10）。
- `python3 tests/tray-scroll-browser.py`（新規・Chromium 実タッチ）: たたんだトレイで、ピース上の縦移動はドラッグ継続（ゴースト・スクロールなし・未配置）、横スワイプは右へ/左へスクロールして選択・配置を起こさない、連続スワイプで最後のピースへ到達してタップで選択、7px未満はタップ扱い、展開時は右余白の縦スワイプと ▲▼ で下スクロールし横オフセットは0。すべて PASS。
- `python3 tests/no021-browser.py`: 写真クイズ・結果シェア・展開トレイに加え、たたんだトレイの横スワイプ（選択・配置なし）を追加して PASS。
- `python3 tests/no021-webkit.py`（WebKit/WPE）: 展開トレイの縦スクロール・▲▼・デスクトップのホイール（横/縦）・写真クイズ・シェア・たたんだトレイの横スクロール軸、PointerEvent でのスワイプ（176px スクロール・選択/配置なし）・縦移動のドラッグ継続を PASS。なお、この環境の WPE ビルドは Playwright の scroll-into-view 付きクリックで落ちるため、クリックは DOM の `click()` に置き換えています（ゲーム側の不具合ではありません）。
- `python3 tests/no015-browser.py`（576画面・オフライン200枚）、`tests/release-browser.py`（468画面・Pro購入/復元）、`tests/no019-browser.py`（576画面）、`tests/no019-inline.py`、`tests/no020-book-browser.py` も PASS（ドラッグ・配置・Pro境界に影響なし）。

## 未検証

iPhone実機（TestFlight）での指の感触・慣性の有無・iOSの共有シート、StoreKit の実購入/復元、正式署名ビルド、Apple への送信は未実施。スワイプには慣性アニメーションを足していません（指に追従して止まるだけ）。
