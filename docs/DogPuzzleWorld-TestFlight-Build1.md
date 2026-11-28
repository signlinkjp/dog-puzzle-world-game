# DOG PUZZLE WORLD · TestFlight（Build 1 → Build 3）

確認日　2026-11-28

## 固定したソース

- v0.3.0コミット　`2e31dad360e4bdeaae18d9c8e645506cffa58011`
- v0.3.0復元ZIPのSHA-256　`8c1ebe60af9542633862885b70b56e5b1ff75cdf346bc92f5b09667c329afc25`
- [v0.3.0の復元ZIP](https://chatgpt.com/library?file_id=libfile_8ebe3694d92081919411818c0c9c62bc&account_id=personal)
- [v0.3.0のストア原稿](https://chatgpt.com/library?file_id=libfile_bdb33d88d2f88191a84e2bd0fbebeea2&account_id=personal)には日英説明文、サブタイトル、キーワード、審査メモ、年齢区分回答資料、プライバシーとサポートの下書き、画面構成案があります。公開ビルドの収録数は15犬種・79犬ステージ・純ペントミノ7盤面です。v0.4.0の翻訳完成、新犬種、パーク機能はBuild 1の説明に含めません。
- [1024×1024の不透明アイコン](https://chatgpt.com/library?file_id=libfile_87523e614aac8191bca7b5a8c0cc5055&account_id=personal)

## 静的監査の結果

| 項目 | 確認結果 |
|---|---|
| ソース | v0.3.0の作業ツリーに変更なし。Nodeテストで86盤面、正規化、保存と復元を確認 |
| Web資産 | distとXcodeバンドル内の同梱資産がSHA-256で一致 |
| iOS設定 | Info.plistは解析済み。縦画面、iPhone、安全領域、最低iOS 17。本番識別子 `jp.signlink.DogPuzzleWorld`、Team `TGBNH8WJV6`、自動署名、Version 1.0.0 / Build 1に確定 |
| アイコン・起動 | 1024×1024 RGB PNG、Storyboard XMLの静的検証に合格。シミュレーターでのレンダリングは未実施 |
| 依存ライブラリ | Apple標準のUIKit、WebKit、AVFAudio、UniformTypeIdentifiersのみ。外部SDK・パッケージの同梱はなく、第三者ライブラリのライセンス表記対象は静的確認の範囲で0件 |
| ブリッジ | 同梱スキームへの限定、主フレームからのメッセージ受信、進捗の保存先、サイズ上限付きJSON取り込み、ユーザー操作によるファイル共有を静的確認 |
| プライバシー | Privacy Manifestは追跡なし・収集なし。ソースを確認した範囲でアプリが直接利用するRequired Reason APIの対象は見当たらず、理由配列は空。ArchiveのPrivacy Reportと、実行時通信の確認後にApp Store Connect申告を確定 |
| macOS | 利用中の実行環境はLinuxでXcodeなし。別の使用可能なmacOS実行環境は確認できませんでした。GitHub検索では `signlinkjp` に名称一致する専用リポジトリが見つかりませんでした |
| ビルド | v0.3.0の手動・署名なしワークフローと `scripts/ios-preflight.sh` を使用可能。Linuxでは静的検証後にXcode未検出で終了。正式ビルド、Archive、iPhone実機検証、署名、Apple送信、配布は未実施 |

AppleのApp Store Connectアップロード最低条件はXcode 26以降・iOS 26 SDK以降。候補は正式版Xcode 27.2とiOS 27.2 SDK（macOS Tahoe 26.6以降）。実際のランナーで `xcodebuild -version`、`xcrun --sdk iphoneos --show-sdk-version` を照合します。GitHub Actionsの無料枠残量、超過停止、予算は未確認です。

参照資料  
https://developer.apple.com/news/upcoming-requirements/  
https://developer.apple.com/xcode/system-requirements/  
https://developer.apple.com/documentation/bundleresources/describing-use-of-required-reason-api

## 照合と承認

確定した表示名、Bundle ID、SKU、数値のApple ID、Developer Team ID、Version、Build 1の未使用状況を受領して照合します。AppleのAPIキー、証明書秘密鍵、パスワードをチャットへ貼る必要はありません。署名経路は専用Bundle IDとTeamに属する証明書・Provisioning Profile、Secretsの利用可否、予算を確認したうえで決定します。

1. macOSで固定ソースの署名なしシミュレータービルドとArchiveを検証。App Store用の候補画像はこのビルドの対象iPhoneシミュレーターから撮り直します。
2. Appleの登録情報とビルド履歴を照合し、確定設定だけを固定ソースから分岐した配布候補に反映。変更範囲とコミットを提示します。
3. 実行枠・費用・対象を確認した計画に対して、正式ビルド・署名・アップロード・TestFlight配布の1回承認を求めます。
4. 承認された1回を実行し、App Store Connectで処理後のビルド番号を確認。実機検証へ進みます。
5. App Store正式審査の提出は別途承認です。サポートとプライバシーの公開URLは登録先確定後に用意します。

## iPhone実機テスト

| 番号 | 操作と合格の目安 |
|---|---|
| 1–3 | TestFlightからインストール。初回起動を確認し、別途機内モードでもホームと盤面が開く |
| 4–8 | 柴犬EASYを開き、ドラッグ、90°回転・両反転、吸着、ピンチと拡大中の配置ができる |
| 9–14 | MASTERを開きトレイを操作。クリア演出、図鑑登録、毛色、わんこパーク、純ペントミノの解答保存を確認 |
| 15–19 | 地図の地域表示、言語、文字サイズ、触覚オン・オフ、音の中断・復帰を確認。Build 1の言語範囲はv0.3.0に準拠 |
| 20–22 | 盤面を途中で保存して強制終了し、復元される。Web版JSONを取り込み、VoiceOverで主要操作を読み上げる |
| 23 | 連続プレイで目立つ発熱・入力遅延・フレーム低下がないか、機種とプレイ時間を記録 |

不具合は機種、OS、Version / Build、操作手順、期待結果と実際の結果、再現頻度、画面の記録を残して切り分けます。

## v0.5.0での本番設定の反映（2026-11-28）

- 固定したソースをv0.5.0（ZIP `DogPuzzleWorld-v0.5.0-caf7d881779c4e11bf72b5f568ee974c.zip`）へ更新し、iOSプロジェクトを本番設定に切り替えました。
- Bundle ID `jp.signlink.DogPuzzleWorld`、Development Team `TGBNH8WJV6`、`CODE_SIGN_STYLE = Automatic`、Version 1.0.0 / Build 1。検証用の `local.preview.dogpuzzleworld` と `CODE_SIGNING_ALLOWED = NO` は削除しました（署名なし確認は `scripts/ios-preflight.sh` がコマンドラインで指定します）。
- 収録内容はv0.5.0です（犬19種・犬ステージ153・純ペントミノ16盤面）。`docs/STORE-DRAFTS.md` はv0.3.0時点の15犬種で書かれているため、App Store提出前に説明文の数字をv0.5.0へ合わせる必要があります。
- TestFlight配信は `docs/ios-testflight.yml` を `.github/workflows/ios-testflight.yml` に貼り付けて実行します。

## Build 2（2026-11-28）— 修正 No.001-allocation の反映

- `DogPuzzleWorld-No001-allocation` の分割改訂をv0.5.0へ統合しました。犬153ステージのうち121ステージのピース分割を差し替え、犬種の代表→追加毛色の順に割り当て直しています。犬の描画、盤面マスク、ステージID、純ペントミノ16盤面は変更していません。
- 同一解答7ペア・同一ピース構成8ペア・類似度0.60以上の25ペアをすべて0にし、旧形式（改訂0）と初回No.001（改訂1）の途中盤面はそれぞれの分割で再開できます。詳細は `docs/fix-001.md`、`docs/fix-001-allocation.md`、`docs/fix-001-audit.json`、`docs/fix-001-allocation.csv`。
- `CURRENT_PROJECT_VERSION` を 1 → 2（Debug / Release 両方）へ更新。Bundle ID `jp.signlink.DogPuzzleWorld`、Team `TGBNH8WJV6`、`CODE_SIGN_STYLE = Automatic`、`MARKETING_VERSION = 1.0.0`、`ITSAppUsesNonExemptEncryption = false` は維持しています。
- `dist/` と `ios/DogPuzzleWorld/Web/` はSHA-256で一致。`node test.cjs`（169盤面・改訂0/1/2の復元・割り当て監査）、`node scripts/locale-audit.cjs --strict`、`python3 scripts/check-delivery.py` が合格しています。
- 配信ワークフローはビルド番号を `project.pbxproj` から読むため、ワークフロー側の数値変更はありません（`confirm_bundle_id` は `jp.signlink.DogPuzzleWorld`、`upload_to_testflight` は true）。
- iPhone実機での分割・ヒント・旧盤面再開の確認は未実施です。

## Build 3（2026-11-29）— 修正 No.001 最終仕上げの反映

- `DogPuzzleWorld-No001-final` の仕上げを統合しました。4ピースのおすわり6盤面で既存43候補を再評価し、チワワのおすわり（`2-0`、改訂0→1）と柴犬のおすわり・胡麻（`0-0-sesame`、改訂2→3）の2盤面の分割を差し替えました。他4盤面は据え置きです。
- 4ピース全体の最大類似度は0.513→0.409、異なる犬種間は0.349→0.319。隣接2ピースの置き合わせの最大一致度は0.167→0.000（輪郭なしで比較）。犬の描画、盤面マスク、ステージID、純ペントミノ16盤面は変更していません。
- 改訂前の分割（`0-0-sesame` の改訂2）の途中盤面も再開できるよう `archivedPartitions` に分割を保存し、`game.js` の復元処理がその分割を開きます。旧形式（改訂0）・初回No.001（改訂1）の途中盤面も引き続き再開できます。
- `CURRENT_PROJECT_VERSION` を 2 → 3（Debug / Release 両方）へ更新。Bundle ID `jp.signlink.DogPuzzleWorld`、Team `TGBNH8WJV6`、`CODE_SIGN_STYLE = Automatic`、`MARKETING_VERSION = 1.0.0`、`ITSAppUsesNonExemptEncryption = false` は維持しています。
- `dist/` と `ios/DogPuzzleWorld/Web/` はSHA-256で一致。`node test.cjs`（169盤面・改訂0/1/2/3の復元・割り当て監査）、`node scripts/locale-audit.cjs --strict`、`python3 scripts/check-delivery.py`、`bash scripts/ios-preflight.sh`（macOS以外ではテストとチェックのみ）が合格しています。
- 配信ワークフローはビルド番号を `project.pbxproj` から読むため、ワークフロー側の数値変更はありません。iPhone実機での確認は未実施です。
