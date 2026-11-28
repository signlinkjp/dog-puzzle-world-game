# DOG PUZZLE WORLD v0.5.0

`python3 -m http.server 8000 --directory dist` を実行し、`http://localhost:8000/` を開きます。v0.5.0のWebゲームと同梱資産を含む復元用ソースです。iOSプロジェクトは本番設定（`jp.signlink.DogPuzzleWorld` / Team `TGBNH8WJV6` / Version 1.0.0 / Build 1 / 自動署名）に切り替え済みで、TestFlight配信用ワークフローは `docs/ios-testflight.yml` にあります（`.github/workflows/` へはGitHub画面で貼り付け）。

## 追加内容

- 19犬種・10ポーズ・犬種別毛色27件。マルチーズとジャーマン・シェパード・ドッグを追加し、毛並み、耳、体格、毛色の描画を分けました。10犬種が10ポーズ対応です。
- 犬153ステージ、純ペントミノ16盤面（長方形4、犬型12）。追加問題を含む169盤面すべての有効解を確認。v0.4.0の121盤面のデータと共通エンジンを維持。
- わんこパークにお気に入りのみ表示、同時に走る動作、獲得済みポーズの鑑賞、達成報酬の遊具・フェンスを追加。命名、毛色、装飾配置の保存を維持。
- 図鑑の獲得情報を使い、クイズを入門と上級に分離。問題の説明から犬図鑑へ戻れます。
- 12言語について、抽出監査388キーの登録がすべて揃っています。ネイティブ話者の校閲は未実施です。

別URLへ進捗を移す場合は前の版の設定からJSONを書き出し、新URLの設定で読み込みます。キャッシュ済みのWebゲームはオフラインでもプレイできます。現行のドラッグ、吸着、回転、反転、ピンチの方式は維持しました。

## 再生成と自動検証

```sh
python3 generate-v5.py
node test.cjs
node scripts/locale-audit.cjs --strict
python3 scripts/sync-ios.py
python3 scripts/check-delivery.py
```

`python3 scripts/prepare-project.py` でXcodeプロジェクトを作り直しても、識別子・Team・署名方式は本番設定（`jp.signlink.DogPuzzleWorld` / `TGBNH8WJV6` / 自動署名）のまま出力されます。ビルド番号を上げるときは `project.pbxproj` の `CURRENT_PROJECT_VERSION`（Debug / Release 両方）を直します。

ブラウザQA用フィクスチャは `tests/mobile.html` です。開発用環境にのみ一時コピーして使用します。v0.5.0ではブラウザを使った全言語の折り返しの再検証とiPhone実機での検証は未実施です。

未達または未実装は30犬種、全犬種10ポーズ、毛色60件、犬300ステージ、自律的な犬同士の交流、撮影機能です。v0.5.0の新機能をBuild 1の説明文・資料へ混在させていません。
