# Coordinate Insight

アップロードした人物写真のコーディネートをGeminiで分析し、上半身・下半身・靴・アクセサリー・バッグの特徴を構造化して表示するFlaskアプリです。任意で、抽出した特徴を基に各アイテムの商品写真風イメージも生成します。

新しいコーディネート一式を自動提案するアプリではありません。既存の写真に写っているアイテムを分析するアプリです。

## 開発背景

ファッション画像から「何を着ているか」を文章と構造化データへ変換し、検索・記録・商品企画などへ展開できる小さな検証アプリとして制作しました。入力検証、APIキー管理、外部API障害時のエラー処理、CIまで含め、公開可能なWebアプリの基本構成を意識しています。

## 実装済み機能

- JPEG / PNG / WebP画像の選択、ドラッグ＆ドロップ、プレビュー
- 10MB、拡張子、MIMEタイプ、画像実体、解像度の検証
- Geminiによる5カテゴリのファッションアイテム分析
- 分析結果のカード表示とJSON表示
- 任意のアイテム画像生成（無効化可能）
- 処理中・成功・エラー状態の表示
- APIキー未設定時の安全な案内
- Flaskテストクライアントとモックによる自動テスト
- GitHub Pages向けの静的な紹介デモ

## GitHub Pages版とFlask版

| 項目 | GitHub Pages版 (`docs/`) | Flask実動版 |
|---|---|---|
| 用途 | UI・作品紹介用の静的デモ | 実際の画像分析 |
| Python / Flask | 不要 | 必要 |
| Gemini API通信 | なし | あり |
| 表示結果 | 固定サンプル | アップロード画像の分析結果 |
| APIキー | 不要・ブラウザへ埋め込まない | サーバー環境変数で管理 |

GitHub Pages版で画像を選択しても、端末内でプレビューするだけです。「固定サンプルを表示」ボタンは、入力画像と無関係なデモデータを表示します。

## 使用技術

- Python 3.13
- Flask / Gunicorn
- Google Gen AI SDK (`google-genai`)
- Pillow
- Vanilla JavaScript / HTML / CSS
- pytest
- GitHub Actions
- Render Blueprint

## ディレクトリ構成

```text
.
├─ app.py                       # Flaskのルーティング、入力制限、エラー応答
├─ fashion_service.py           # 画像検証、Gemini分析、画像生成
├─ style_generator.py           # CLI版
├─ templates/index.html         # Flask実動版の画面
├─ static/                      # Flask実動版のCSS・JavaScript
├─ docs/                        # GitHub Pages用の静的デモ
├─ tests/test_app.py            # エンドポイント・Geminiモックテスト
├─ .github/workflows/test.yml   # push / pull request時のCI
├─ .env.example                 # 環境変数の記入例
├─ requirements.txt             # 実行時依存
└─ render.yaml                  # Renderデプロイ設定
```

## Windowsでの環境構築

### Anacondaを使う場合

```powershell
conda create -n coordinate-insight python=3.13 -y
conda activate coordinate-insight
python -m pip install -r requirements.txt
```

### Python標準の仮想環境を使う場合

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## 環境変数

`.env.example` をコピーして、ローカル専用の `.env` を作成します。

```powershell
Copy-Item .env.example .env
```

`.env` の次の値を、Google AI Studioで作成したキーへ置き換えます。

```dotenv
GEMINI_API_KEY=your_api_key_here
```

必要な場合だけモデル名や既定の画像生成設定を変更します。

```dotenv
GEMINI_VISION_MODEL=gemini-2.5-flash
GEMINI_IMAGE_MODEL=gemini-3.1-flash-image
GENERATE_ITEM_IMAGES=true
FLASK_DEBUG=false
LOG_LEVEL=INFO
```

`.env` と `.env.*` はGitの追跡対象外です。APIキーをPython、HTML、JavaScript、`render.yaml`、GitHub Actionsへ直接記載しないでください。キーを誤って公開した場合は、履歴から消すだけでなく、Google AI Studioで直ちに無効化・再発行してください。

## Flask版の起動

```powershell
python app.py
```

ブラウザで `http://127.0.0.1:5000` を開きます。ヘルスチェックは `http://127.0.0.1:5000/health` です。

アップロード画像はアプリ内へ永続保存しませんが、分析時にはGemini APIへ送信されます。個人情報や第三者の写真を扱う場合は、利用条件と同意を確認してください。

## CLI版

```powershell
python style_generator.py path\to\photo.jpg
```

分析のみ行う場合:

```powershell
python style_generator.py path\to\photo.jpg --analysis-only
```

結果は既定で `outputs/` に保存されます。`outputs/` はGitの追跡対象外です。

## テスト

開発環境へpytestを追加し、テストを実行します。

```powershell
python -m pip install "pytest>=8,<10"
python -m compileall app.py fashion_service.py style_generator.py tests
python -m pytest -v
```

テストはGeminiクライアントをモックするため、APIキーとGemini APIへの実通信は不要です。

## GitHub Pagesの公開

1. リポジトリの **Settings → Pages** を開く
2. Sourceを **Deploy from a branch** に設定
3. 公開ブランチを `main`、フォルダを `/docs` に設定
4. 保存し、公開URLの生成を待つ

公開ページは紹介用デモです。実際のAI分析結果ではないことを画面内にも明記しています。

## Renderへのデプロイ

`render.yaml` には次を定義しています。

- Runtime: Python
- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn app:app`
- Health check: `/health`
- Python: 3.13.5

デプロイ手順:

1. RenderでこのGitHubリポジトリをBlueprintとして接続
2. `GEMINI_API_KEY` をRender管理画面で登録
3. 必要に応じてモデル名と `GENERATE_ITEM_IMAGES` を確認
4. デプロイ後にトップページと `/health` を確認

`GEMINI_API_KEY` は `sync: false` のため、実値はリポジトリへ保存されません。既存Blueprintへ後から追加した秘密値は、Render管理画面で手動登録してください。

## 料金とセキュリティ上の注意

- Gemini APIへの実通信は、契約・モデル・利用量に応じて料金が発生する可能性があります。
- アイテム画像生成は分析のみの場合より、待ち時間とAPI利用量が増えます。
- 不特定多数へ公開する場合は、認証、レート制限、監視、プライバシーポリシー、保存方針を追加してください。
- APIの内部例外や認証情報は利用者向けレスポンスへ返さない実装ですが、運用ログのアクセス権も適切に管理してください。

## 現在の制限事項

- 分析精度と生成結果は、入力画像と使用モデルに依存します。
- ブランドや素材を完全に判定できるものではありません。
- 背景が複雑、人物が小さい、複数人が写る画像では精度が下がる場合があります。
- 認証、ユーザー別履歴、レート制限、永続データベースは未実装です。
- GitHub Pages版では実際の分析を実行できません。

## 今後の改善候補

- レート制限と認証の追加
- プライバシーポリシーと利用規約の整備
- 分析対象人物の選択や複数人画像への対応
- アクセシビリティと実端末テストの拡充
- 分析結果のエクスポート、検索、履歴管理
- API利用量・失敗率の監視
