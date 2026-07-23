# WeaX — Weather × Closet × DX

WeaX は、現在地の天気と手持ちの服を組み合わせて、着用シーンに合う
コーディネートを提案するポートフォリオ用デモです。

フロントエンドは Expo Router / React Native / TypeScript、バックエンドは
Flask で構成しています。Gemini と OpenWeather の秘密鍵はバックエンドだけが
参照し、モバイルアプリには含めません。

> このリポジトリはデモです。認証・課金・永続データベースは実装していません。
> ユーザー画面の情報は明示したサンプルであり、実在の人物情報ではありません。

## 主な機能

- 現在地の緯度・経度をバックエンドへ渡し、OpenWeather の現在天気を表示
- カメラで撮影した服を Gemini で分類
- 分析結果を実行時 CSV とアップロード領域へ登録
- シーンと気温に合うトップス・ボトムスをクローゼットから提案
- 衣類分析とコーディネート提案の両画面からスタイリング相談
- API キーが未設定でもサーバーが起動し、該当機能だけが説明付きで停止

## 画面の流れ

1. 「デモをはじめる」からホームへ移動
2. 位置情報を許可して現在の天気を表示
3. カメラで服を撮影し、バックエンドで画像を検証・分析
4. 分析結果を確認（分析完了時にクローゼットへ登録）
5. トップスとボトムスを登録後、シーンを選んでコーディネートを提案
6. 分析結果または提案画面からチャットで相談

## 構成

```text
.
├── frontend/                 # Expo Router / React Native / TypeScript
│   ├── app/                  # ファイルベースルーティング
│   ├── components/
│   ├── constants/
│   ├── src/config/api.ts     # API ベース URL の唯一の定義
│   └── src/services/api.ts
├── backend/                  # Flask API（単一プロセス・単一ポート）
│   ├── app.py
│   ├── services/
│   ├── data/                 # 実行時 CSV（Git 管理外）
│   ├── static/uploads/       # 実行時画像（Git 管理外）
│   └── tests/
├── docs/                     # GitHub Pages 用の静的な紹介ページ
├── scripts/                  # 初回セットアップを含む起動スクリプト
├── start-web.cmd             # Windows のワンクリック起動
├── package.json              # リポジトリ直下の起動入口
├── .github/workflows/ci.yml
└── render.yaml
```

## 最短で起動する

### Windows

リポジトリ直下の `start-web.cmd` をダブルクリックします。

```text
start-web.cmd
```

Node.js / npm がPCにない場合は、初回だけ公式の Node.js 22 LTS
ポータブル版を `.tools/` へダウンロードし、公式SHA-256チェックサムを確認します。
続けて依存関係と `frontend/.env` を自動準備し、ブラウザ版を起動します。
管理者権限やシステム全体へのNode.jsインストールは不要です。

2回目以降はダウンロードと依存関係のインストールを省略します。

### Node.js が導入済みの環境

リポジトリ直下で次の1コマンドを実行します。

```bash
npm start
```

初回は `frontend/node_modules` と `frontend/.env` を自動準備します。
Web UI の確認だけならバックエンドやAPIキーがなくても起動できます。
天気・衣類分析・チャットを実行する場合は、後述のバックエンドも起動します。

## 必要環境

- Windowsワンクリック起動: PowerShell 5.1以上
- 手動起動: Node.js 20.19以上とnpm 10以上
- Python 3.12
- Expo Go または Android / iOS エミュレーター
- Gemini API キー（衣類分析・チャットを使う場合）
- OpenWeather API キー（天気を使う場合）

## セットアップ

### 1. バックエンド

```bash
cd backend
python -m venv .venv
```

macOS / Linux:

```bash
source .venv/bin/activate
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

依存関係と環境変数を準備します。

```bash
python -m pip install -r requirements.txt
cp .env.example .env
```

Windows PowerShell では `Copy-Item .env.example .env` を使用してください。

`backend/.env`:

```dotenv
GEMINI_API_KEY=your_key
GEMINI_MODEL=gemini-2.5-flash
OPENWEATHER_API_KEY=your_key
PORT=5000
```

起動:

```bash
python app.py
```

確認:

```bash
curl http://127.0.0.1:5000/health
```

### 2. フロントエンド

通常はリポジトリ直下で以下を実行するだけです。

```bash
npm start
```

このコマンドは依存関係と `frontend/.env` がなければ自動作成し、
オフラインモードの Expo Web を起動します。

Expo Goで実機確認する場合は、`frontend/.env` のURLをPCのLANアドレスへ
変更してから次のコマンドを使います。

```dotenv
EXPO_PUBLIC_API_BASE_URL=http://192.168.1.10:5000
```

```bash
npm run start:mobile
```

- 実機: PC と同じ LAN に接続し、PC の LAN アドレスを指定
- Android Emulator: 環境に応じてホストへ到達できるアドレスを指定
- Web: 既定値 `http://127.0.0.1:5000` を利用

## API

| Method | Path | 用途 |
| --- | --- | --- |
| GET | `/health` | サーバーと任意機能の設定状態 |
| POST | `/api/analyze` | multipart 画像、または登録済み `filename` の分析結果 |
| GET | `/api/images` | 登録済み衣類一覧 |
| GET | `/api/images/<filename>` | 検証済み画像の取得 |
| POST | `/api/coordinate/suggest` | `scene` と任意の `temperature` から上下を提案 |
| GET | `/api/weather?lat=...&lon=...` | 現在地の天気 |
| POST | `/api/chat` | 分析・提案コンテキストでスタイリング相談 |

### 分析

```bash
curl -X POST http://127.0.0.1:5000/api/analyze \
  -F "image=@shirt.jpg"
```

### コーディネート提案

```bash
curl -X POST http://127.0.0.1:5000/api/coordinate/suggest \
  -H "Content-Type: application/json" \
  -d '{"scene":"カジュアル","temperature":22}'
```

## テストと静的チェック

バックエンド:

```bash
cd backend
pytest -q
```

テストでは Gemini / OpenWeather への実通信を行いません。

フロントエンド:

```bash
cd frontend
npm test
npm run lint
```

`npm test` は TypeScript の型チェックを実行します。GitHub Actions では
バックエンドとフロントエンドを別ジョブで検証します。

## セキュリティとデータの扱い

- API キーは `backend/.env` またはデプロイ先の秘密環境変数だけに設定
- フロントエンドが参照する公開環境変数は API ベース URL のみ
- JPEG / PNG / WebP だけを Pillow で実体検証
- 画像は 8 MB を上限とし、空ファイルを拒否
- 元ファイル名を保存せず、UUID ベースの名前に変換
- 画像取得時は許可形式と安全なファイル名を再検証し、パストラバーサルを拒否
- 内部例外の詳細を API レスポンスへ出さない
- `backend/data/*.csv`、`backend/static/uploads/*`、`.env`、`_import/` は
  Git 管理外

CSV とローカルアップロードはデモ向けです。複数インスタンスでの運用、
永続性、ユーザー分離が必要な場合は、オブジェクトストレージとデータベースへ
置き換えてください。

## Render

ルートの `render.yaml` は `backend/` を Root Directory とし、
次のコマンドで Flask を起動します。

```text
gunicorn app:app
```

Render の Environment に以下を登録してください。秘密値は
`render.yaml` に書きません。

- `GEMINI_API_KEY`
- `OPENWEATHER_API_KEY`
- 必要に応じて `GEMINI_MODEL`（既定値: `gemini-2.5-flash`）

デプロイ後、フロントエンドの `EXPO_PUBLIC_API_BASE_URL` を Render の
HTTPS URL に変更して Expo アプリを再ビルドします。

> Render の一時ファイルシステムでは CSV と画像が再デプロイ等で失われます。
> 現構成はポートフォリオデモ向けです。

## GitHub Pages

`docs/` はアプリ本体ではなく、構成と機能を説明する静的な紹介ページです。
GitHub Pages の Source を `main` ブランチの `/docs` に設定すると公開できます。

## 制約

- 本物のログイン機能はありません
- AI 分析には Gemini の利用枠・応答品質の影響があります
- 天気取得には位置情報の許可と OpenWeather の設定が必要です
- コーディネート提案には、条件に合うトップスとボトムスの登録が必要です
- ローカル CSV / 画像は単一インスタンスのデモ用途です

## ライセンス

公開前に、利用目的に合うライセンスをリポジトリへ追加してください。
