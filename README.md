# Coordinate Insight

写真に写っているコーディネートをGeminiで分析し、上半身・下半身・靴・アクセサリー・バッグの特徴を抽出するFlaskアプリです。任意で、抽出結果を基に各アイテムの商品イメージも生成します。

## 主な機能

- JPEG / PNG / WebP画像のアップロード
- Geminiによるファッションアイテムの構造化抽出
- アイテムごとの説明表示
- Nano Bananaによる商品イメージ生成
- 画像生成を無効化した低コスト分析モード
- 10MB制限、画像形式検証、APIキーの環境変数管理

## 構成

```text
.
├─ app.py                    # Flaskのルーティングと入力検証
├─ fashion_service.py        # Gemini API処理
├─ style_generator.py        # CLI版
├─ templates/index.html      # 実動版画面
├─ static/                   # 実動版CSS・JavaScript
├─ docs/                     # GitHub Pages用の紹介デモ
├─ tests/test_app.py         # Flaskエンドポイントのテスト
├─ .github/workflows/test.yml # push / PR時の自動テスト
├─ .env.example              # 環境変数の例
├─ requirements.txt
└─ render.yaml               # Renderデプロイ設定
```

## 重要: APIキーについて

APIキーをPythonやHTMLへ直接記述しないでください。過去にコードへ記載したキーは、リポジトリを公開していなくても無効化・再発行してください。

1. Google AI Studioで旧キーを削除または無効化
2. 新しいキーを作成
3. `.env` またはデプロイ先の環境変数へ設定

`.env` は `.gitignore` に含まれているためGitHubへ送信されません。

## ローカル実行

### 1. 仮想環境を作成

```powershell
conda create -n coordinate-insight python=3.13 -y
conda activate coordinate-insight
```

### 2. パッケージをインストール

```powershell
pip install -r requirements.txt
```

### 3. 環境変数ファイルを作成

```powershell
Copy-Item .env.example .env
```

`.env` の `GEMINI_API_KEY` を新しいAPIキーへ置き換えます。

### 4. 起動

```powershell
python app.py
```

ブラウザで `http://127.0.0.1:5000` を開きます。

## CLI実行

```powershell
python style_generator.py path\to\photo.jpg
```

分析のみ行う場合:

```powershell
python style_generator.py path\to\photo.jpg --analysis-only
```

結果は既定で `outputs/` に保存されます。入力画像は削除しません。

## テスト

```powershell
python -m unittest discover -s tests -v
```

## GitHubへ公開

```powershell
git init
git add .
git commit -m "Prepare fashion analysis app for public release"
git branch -M main
git remote add origin https://github.com/<ユーザー名>/<リポジトリ名>.git
git push -u origin main
```

コミット前に、次のコマンドでAPIキーが残っていないか確認してください。

```powershell
git grep -n "AIza"
```

何も表示されなければ、少なくとも一般的なGoogle APIキー形式は残っていません。

## GitHub Pages

GitHub PagesはPython / Flaskを実行できないため、`docs/` にはAPIを呼び出さない紹介用デモを用意しています。

GitHubリポジトリの **Settings → Pages** で次を設定します。

- Source: `Deploy from a branch`
- Branch: `main`
- Folder: `/docs`

このページは作品紹介用です。実際のAI分析はローカル環境またはRender等のPython対応サービスで動かします。

## Renderへ実動版を公開

1. GitHubリポジトリをRenderへ接続
2. BlueprintまたはWeb Serviceとして作成
3. Environmentに `GEMINI_API_KEY` を登録
4. デプロイ

`render.yaml` にビルドコマンド、起動コマンド、ヘルスチェックを定義しています。

## 技術上の注意

- 画像生成は分析のみよりAPIコストと待ち時間が増えます。
- 利用可能なモデルや料金は変更されるため、環境変数でモデル名を差し替えられるようにしています。
- 公開サービスとして運用する場合は、認証、利用回数制限、監視、プライバシーポリシーを追加してください。
