# DOG PUZZLE WORLD · ストアとTestFlight用の下書き

## 表示情報

- App Store名候補　DOG PUZZLE WORLD
- 日本語サブタイトル候補　パズルで集める世界の犬
- English subtitle candidate　Build a World of Dogs
- 日本語キーワード候補　犬,パズル,図鑑,知育,ペントミノ,柴犬,コレクション,クイズ
- English keywords candidate　dog,puzzle,breeds,pentomino,shiba,collection,offline,quiz
- カテゴリ候補　ゲーム／パズル
- 年齢区分質問の回答資料　実装内容に暴力、性的内容、賭博、ユーザー投稿、チャット、広告、購入はありません。犬図鑑の出典リンクは、利用者のタップで外部Safariへ移動する設計です。無制限のアプリ内Web閲覧機能はありません。実際のApp Store Connectの質問に従って回答し、年齢区分の最終値はAppleの判定を確認してください。Kidsカテゴリの指定は保留です。

## 日本語の説明文

ピースを回して、ひっくり返して、犬の全身を組み立てよう。柴犬、ラブラドール、パグなど、15犬種のパズルが待っています。

完成した犬は図鑑に加わります。世界地図から次に遊ぶ犬を見つけたり、集めた犬にわんこパークで会ったりできます。犬の特徴や仕事を学べるクイズや、12種類のピースで解く純ペントミノにも挑戦できます。

通常のパズルに制限時間はありません。ゲーム内のアカウント登録、広告、アプリ内課金はありません。iOS版のオフライン動作を配布前に確認してから掲載します。

## English description

Rotate and flip the pieces to build a dog from ears to tail. Meet 15 breeds, including the Shiba Inu, Labrador Retriever, and Pug.

Complete puzzles to fill your Dog Book, find breeds on the World Map, and visit your dogs in My Dog Park. Learn about dogs in quizzes, or take on pentomino puzzles with twelve distinct pieces.

Standard puzzles have no time limits. The game has no account registration, ads, or in-app purchases. Verify offline play in the signed iOS build before making it a store claim.

## App Store画像案

1. ホームと柴犬　「パズルで犬に会おう」
2. 組み立て中　「回して、返して、全身を完成」
3. パグまたはハスキーのクリア　「完成すると図鑑に登録」
4. 世界地図と図鑑　「世界の犬を見つけよう」
5. パークまたは純ペントミノ　「集めた犬と遊ぶ」「12ピースの数学パズル」

同梱画像はブラウザ版の構図確認用です。ストア提出用は、検証済みiOSビルドから対象デバイスのスクリーンショットを撮り直します。

## English review notes — draft

No sign-in is required. Tap “Play Shiba Inu” on the home screen. The first play offers a short interactive tutorial which can be skipped. To complete a board, drag pieces or select a piece and tap a board cell. Use “Hint” to see a valid placement. Open Dog Book and My Dog Park after completing the puzzle. The app bundles its game files. Save import and export are available in Settings and require a user-selected file or share destination. Breed-reference links open Safari when tapped.

## TestFlight テスター向けテスト内容

初回機内モード起動、片手のドラッグ、ピンチ拡大、触覚設定、VoiceOver、文字サイズ、Dog Bookの登録、わんこパーク、純ペントミノ、バックグラウンド、強制終了後復元、WebのJSONをiOSへ取り込む手順をテストしてください。対象のiOSとiPhone機種を添えて、再現手順を記録してください。

## プライバシーポリシー案

DOG PUZZLE WORLDは、ゲーム進捗と設定を端末内に保持します。ゲーム内のアカウント登録、広告、解析SDK、追跡、位置情報・カメラ・マイクへのアクセスは使用しません。ゲームの進捗は利用者が共有または書き出しを選択した場合に、その指定先に渡ります。犬図鑑の外部情報をタップするとSafariが開き、参照先のポリシーが適用されます。利用者はアプリの削除によってアプリ内のデータを削除できます。書き出したファイルは、書き出し先で管理できます。

アプリのソースに第三者SDKはありません。Apple提供のUIKit、WebKit、AVFAudio、UniformTypeIdentifiersを使用します。静的確認ではアプリから直接呼び出すRequired Reason APIの対象カテゴリを認めなかったため、Privacy Manifestの該当配列を空で準備しています。正式なアーカイブのPrivacy Reportと実通信を照合してから、App Store Connectの収集に関する申告を確定します。配信プレビューのアクセス認証は、このiOSアプリのデータ処理に含めません。

## サポートページ案

タイトル　DOG PUZZLE WORLD サポート  
掲載項目　遊び方、オフラインでの遊び方、セーブ移行、問い合わせ先、プライバシーポリシーへのリンク  
問い合わせ時に伝える内容　アプリのバージョン、機種、iOSのバージョン、再現手順  
公開URL・連絡先　T-maks側で確定後に登録。現時点でストアのサポートURLとプライバシーURLは未発行。

Apple公式資料  
https://developer.apple.com/news/upcoming-requirements/  
https://developer.apple.com/xcode/system-requirements/  
https://developer.apple.com/documentation/bundleresources/describing-use-of-required-reason-api
