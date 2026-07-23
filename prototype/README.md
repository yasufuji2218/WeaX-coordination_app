# WeaX prototype source

このディレクトリは、原本 `coordhinateApp.zip` から確認した Expo / React Native と Flask の構成意図を、安全に参照できる形で残したものです。

## 構成

```text
prototype/
├─ frontend/   # Expo Router / React Native / TypeScript
└─ backend/    # Flask API
```

フロントエンドにはホーム、撮影、分析結果、クローゼット、シーン選択、コーディネート提案、相談UIの参考コードがあります。バックエンドには画像検証、衣類情報、提案、天気、AI連携を分離した参考実装があります。

## 公開時の扱い

- APIキーの実値は含めていません
- フロントエンドの接続先は `EXPO_PUBLIC_API_BASE_URL` から参照します
- Gemini と OpenWeatherMap のキーはバックエンドの環境変数名だけを残しています
- 実行時CSVとアップロード画像は Git 管理対象外です
- 原本に含まれていた依存ディレクトリ、キャッシュ、固定IP、重複ファイルは取り込んでいません

このコードは設計資料として公開しています。今回のポートフォリオ整理では依存関係の導入、Expo起動、Flask起動、外部API接続、結合確認を行っていません。
