# LLM Web/API Application

AI LLMをWebとAPIで提供するアプリケーション

## 技術スタック

- **Backend**: Python + FastAPI
- **Frontend**: Next.js (React + TypeScript)
- **LLM Middleware**: Ollama
- **Authentication**: OAuth 2.0 (Google)
- **Database**: PostgreSQL + Redis
- **Container**: Docker + Docker Compose

## 起動方法

### 1. 環境変数設定
```bash
cp .env.example .env
# .envファイルを編集してGoogle OAuth設定等を追加
```

### 2. アプリケーション起動
```bash
# バックグラウンドで起動
docker compose up -d

# ログを確認しながら起動
docker compose up

# 特定のサービスのみ起動
docker compose up backend frontend
```

### 3. データベースマイグレーション
```bash
# 初回起動時またはDBスキーマ更新時に実行（必須）
docker compose exec backend alembic upgrade head
```

### 4. 初期セットアップ
```bash
# Ollamaに軽量モデルをダウンロード
docker compose exec ollama ollama pull phi3:mini

# 利用可能なモデルを確認
docker compose exec ollama ollama list
```

## モデル管理

### 新しいモデルの追加

#### 開発環境用モデル（CPU最適化）
```bash
# 軽量モデル（テスト用）
docker compose exec ollama ollama pull gemma2:2b
docker compose exec ollama ollama pull llama3.2:1b

# 現在のデフォルト
docker compose exec ollama ollama pull phi3:mini
```

#### 本番環境用モデル（GPU最適化）
```bash
# 本番リリース前に必須
docker compose exec ollama ollama pull gpt-oss

# その他の高性能モデル
docker compose exec ollama ollama pull llama3.1:8b
docker compose exec ollama ollama pull qwen2.5:7b
```

### モデル切り替え方法

1. **モデルをダウンロード**:
   ```bash
   docker compose exec ollama ollama pull gemma2:2b
   ```

2. **.envファイルを編集**:
   ```bash
   # 変更前
   DEFAULT_MODEL=phi3:mini
   
   # 変更後
   DEFAULT_MODEL=gemma2:2b
   ```

3. **バックエンドを再起動**:
   ```bash
   docker compose restart backend
   ```

4. **動作確認**:
   - フロントエンドでチャットして応答の違いを確認
   - ログで使用モデルを確認: `docker compose logs backend`

## 停止方法

```bash
# 全サービス停止
docker compose down

# データも含めて完全削除
docker compose down -v

# 特定のサービスのみ停止
docker compose stop backend
```

## アクセスURL

### Web UI
- **メインアプリ**: http://localhost:4000
- **管理画面**: http://localhost:4000/admin

### API エンドポイント
- **ベースURL**: http://localhost:9000
- **チャット**: `POST /api/v1/chat`
- **補完**: `POST /api/v1/completion`
- **認証**: `GET /auth/login`
- **API ドキュメント**: http://localhost:9000/docs

### 開発用
- **Ollama API**: http://localhost:11435
- **PostgreSQL**: localhost:5432
- **Redis**: localhost:6379

## API使用例

### チャット API
```bash
curl -X POST "http://localhost:9000/api/v1/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "こんにちは！",
    "model": "phi3:mini"
  }'
```

### 認証付きリクエスト
```bash
curl -X POST "http://localhost:9000/api/v1/chat" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -d '{
    "message": "こんにちは！"
  }'
```

## Google OAuth設定

1. [Google Cloud Console](https://console.cloud.google.com/)でプロジェクトを作成
2. OAuth 2.0 クライアントIDを作成
3. 承認済みリダイレクトURIに `http://localhost:9000/auth/callback` を追加
4. `.env`ファイルにクライアントIDとシークレットを設定

## 本番環境での設定

### 前提条件

#### 1. Dockerのインストール
```bash
# Dockerインストール
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh

# ユーザーをdockerグループに追加
usermod -aG docker $USER
newgrp docker

# 確認
docker --version
docker compose version
```

#### 2. Dockerデーモンの起動
```bash
service docker start
service docker status
```

#### 3. NVIDIA Container Toolkitのセットアップ（GPU環境のみ）

```bash
# インストール確認
nvidia-ctk --version

# インストールされていない場合
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
curl -fsSL https://nvidia.github.io/libnvidia-container/gpgkey | \
  sudo gpg --dearmor -o /usr/share/keyrings/nvidia-container-toolkit-keyring.gpg
curl -s -L https://nvidia.github.io/libnvidia-container/$distribution/libnvidia-container.list | \
  sed 's#deb https://#deb [signed-by=/usr/share/keyrings/nvidia-container-toolkit-keyring.gpg] https://#g' | \
  sudo tee /etc/apt/sources.list.d/nvidia-container-toolkit.list

apt-get update
apt-get install -y nvidia-container-toolkit

# Dockerデーモンを設定
nvidia-ctk runtime configure --runtime=docker
systemctl restart docker

# 動作確認
docker run --rm --gpus all nvidia/cuda:12.2.0-base-ubuntu22.04 nvidia-smi
```

### GPU環境での起動

```bash
# 環境変数設定（.env）
DEFAULT_MODEL=gpt-oss
MAX_COMPLETION_TOKENS=2000

# GPU版で起動（冪等性を保証）
docker compose --profile gpu down --remove-orphans && docker compose --profile gpu up -d

# モデルのダウンロード
docker compose exec ollama-gpu ollama pull gpt-oss

# 動作確認
docker compose exec ollama-gpu nvidia-smi
docker compose exec ollama-gpu ollama list
```

## 開発環境での設定

### CPU環境での起動

```bash
# 環境変数設定（.env）
DEFAULT_MODEL=phi3:mini
MAX_COMPLETION_TOKENS=1000

# CPU版で起動（冪等性を保証）
docker compose --profile cpu down --remove-orphans && docker compose --profile cpu up -d

# モデルのダウンロード
docker compose exec ollama ollama pull phi3:mini
```

## 開発

### バックエンド開発
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### フロントエンド開発
```bash
cd frontend
npm install
npm run dev
```

## セキュリティ機能

- プロンプトインジェクション防止
- レート制限
- 入力サニタイゼーション
- JWT認証
- CORS設定

## トラブルシューティング

### Ollamaモデルが見つからない場合
```bash
docker compose exec ollama ollama pull phi3:mini
```

### データベース接続エラー
```bash
docker compose restart db
docker compose logs db
```

### 認証エラー
- Google OAuth設定を確認
- リダイレクトURIが正しく設定されているか確認
