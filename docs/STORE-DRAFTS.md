# PENTO DOGS · ストアとTestFlight用の下書き（Build 9 / No.021）

## 表示情報

- App Store名（12言語すべて共通のブランド名）　**PENTO DOGS**（各言語のローカライズ名も同じ表記）
- 日本語サブタイトル　**犬を組み立てるペントミノ図鑑**
- English subtitle　**Build dogs piece by piece**
- 日本語プロモテキスト　100犬種のリアルな写真と、12ピースのペントミノ。犬の形を組み立てて、世界の犬に出会うパズル図鑑。
- English promotional text　100 real breed photos and twelve pentomino pieces. Build each dog, then meet it in your encyclopedia.
- 日本語キーワード候補　犬,パズル,図鑑,知育,ペントミノ,柴犬,コレクション,クイズ,写真,オフライン
- English keywords candidate　dog,puzzle,breeds,pentomino,shiba,collection,offline,photo,quiz
- カテゴリ候補　ゲーム／パズル
- 年齢区分質問の回答資料　実装内容に暴力、性的内容、賭博、ユーザー投稿、チャット、広告はありません。買い切りのPro（非消耗型IAP）があります。犬図鑑の出典リンクは利用者のタップで外部Safariへ移動する設計で、無制限のアプリ内Web閲覧機能はありません。実際のApp Store Connectの質問に従って回答し、年齢区分の最終値はAppleの判定を確認してください。Kidsカテゴリの指定は保留です。

## 日本語の説明文

ピースを回して、ひっくり返して、犬の全身を組み立てよう。柴犬、ウェルシュ・コーギー、ラブラドール・レトリーバーなど、世界の犬100種を収録。完成した犬は、リアルな代表写真つきの図鑑に加わります。

世界地図から次の犬を探したり、集めた犬とわんこパークで遊んだり、犬の特徴や歴史を学ぶクイズに挑戦したり。12種類のピースで長方形や犬の形を埋める本格ペントミノもあります。

- 無料：19犬種・50盤面（EASY / NORMAL、長方形ペントミノ4種）
- Pro（買い切り）：全100犬種・312盤面（HARD〜MASTER、犬型ペントミノ12種）
- 写真100枚つき図鑑、クイズ、コレクション、実績、日替わりパズル
- 12言語対応、アカウント登録なし、広告・トラッキングなし

通常のパズルに制限時間はありません。進捗は端末内に保存されます。Proの購入と復元には通信が必要です。

## English description

Rotate and flip the pieces to build a dog from ears to tail. PENTO DOGS includes 100 breeds from around the world, and every completed dog joins a photo encyclopedia with a real portrait.

Find the next breed on the world map, visit collected dogs in My Dog Park, or learn about dogs in the quiz. For a pure pentomino challenge, fill rectangles and dog-shaped boards with twelve distinct pieces.

- Free: 19 breeds, 50 boards (EASY / NORMAL and four rectangle pentominoes)
- Pro (one-time purchase): all 100 breeds, 312 boards (HARD to MASTER and twelve dog-shaped pentominoes)
- 100-photo encyclopedia, quiz, collection, achievements and a daily puzzle
- 12 languages, no account, no ads and no tracking

Standard puzzles have no time limit. Progress stays on your device. Pro purchase and restore require a connection.

## App Store画像案

1. ホームとコーギー　「PENTO DOGS — パズルで犬に会おう」
2. 組み立て中　「回して、返して、全身を完成」
3. クリア結果の柴犬写真　「完成すると、図鑑に仲間入り」
4. 図鑑一覧（100犬種の代表写真）　「世界の犬100種を写真で図鑑に」
5. クイズ（リアル写真出題）　「この犬はだれ？ 写真で学ぶ犬クイズ」
6. 展開したピース一覧　「ピースが多くても、指でスクロール」

同梱画像はブラウザ版の構図確認用です。ストア提出用は、検証済みiOSビルドから対象デバイスのスクリーンショットを撮り直します。アプリアイコンはコーギー×カラフルピース（`downloads/dog-puzzle-icon-2.png` 由来）。

## English review notes — draft

No sign-in is required. Tap “Play Shiba Inu” on the home screen. The first play offers a short interactive tutorial which can be skipped. To complete a board, drag pieces or select a piece and tap a board cell. Use “Hint” to see a valid placement. The Share button on the home screen and on the result card opens the system share sheet. Open Dog Book and My Dog Park after completing the puzzle. The app bundles its game files. Save import and export are available in Settings and require a user-selected file or share destination. Breed-reference links open Safari when tapped. Pro is a single non-consumable in-app purchase (product ID `jp.signlink.DogPuzzleWorld.pro`); Restore purchases is on the Pro screen.

## TestFlight テスター向けテスト内容

- 初回機内モード起動、片手のドラッグ、ピンチ拡大、触覚設定、VoiceOver、文字サイズ（標準・大・特大）
- ピース一覧を広げた状態で、一覧の余白・▲▼ボタンの両方から下スクロールできること
- クリア結果で写真が表示され、「結果をシェア」から共有シートが開くこと（ホームのシェアも同様）
- クイズが写真つきで出題され、答えを隠す alt になっていること
- 犬図鑑100種の代表写真、図鑑詳細の全画面鑑賞
- Pro画面の「Proを購入」「購入を復元」（Sandboxアカウント）、再インストール後の復元、購入のキャンセル・保留表示
- わんこパーク、純ペントミノ、バックグラウンド、強制終了後復元、WebのJSONをiOSへ取り込む手順

対象のiOSとiPhone機種を添えて、再現手順を記録してください。

## プライバシーポリシー案

PENTO DOGSは、ゲーム進捗と設定を端末内に保持します。ゲーム内のアカウント登録、広告、解析SDK、追跡、位置情報・カメラ・マイクへのアクセスは使用しません。ゲームの進捗は利用者が共有または書き出しを選択した場合に、その指定先に渡ります。犬図鑑の外部情報をタップするとSafariが開き、参照先のポリシーが適用されます。利用者はアプリの削除によってアプリ内のデータを削除できます。書き出したファイルは、書き出し先で管理できます。

アプリのソースに第三者SDKはありません。Apple提供のUIKit、WebKit、AVFAudio、UniformTypeIdentifiers、StoreKitを使用します。Privacy Manifestのトラッキングは無効です。正式なアーカイブのPrivacy Reportと実通信を照合してから、App Store Connectの収集に関する申告を確定します。

## サポートページ案

タイトル　PENTO DOGS サポート
掲載項目　遊び方、オフラインでの遊び方、セーブ移行、Proの購入と復元、問い合わせ先、プライバシーポリシーへのリンク
問い合わせ時に伝える内容　アプリのバージョン、機種、iOSのバージョン、再現手順
公開URL・連絡先　`docs/release-support.html` / `docs/release-privacy.html`（T-maks側で公開先を確定）。問い合わせ `signlink.support@gmail.com`。

Apple公式資料
https://developer.apple.com/news/upcoming-requirements/
https://developer.apple.com/xcode/system-requirements/
https://developer.apple.com/documentation/bundleresources/describing-use-of-required-reason-api
