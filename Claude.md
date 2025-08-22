# MeloTTS Docker プロジェクト

## プロジェクト概要
英語の複数アクセントに対応したテキスト音声変換（TTS）APIサービス。MeloTTSライブラリを使用し、Docker環境で動作する高性能な音声合成システム。

## 主要機能
- 5つの英語アクセント対応（アメリカ、イギリス、オーストラリア、インド、デフォルト）
- FastAPIベースのREST API
- リアルタイムCPU音声合成
- 自動ファイルクリーンアップ機能

## プロジェクト構造
```
melotts-docker/
├── Dockerfile           # Dockerイメージ定義
├── docker-compose.yml   # Docker Compose設定
├── requirements.txt     # Python依存関係
├── README.md           # プロジェクトドキュメント
├── test_client.py      # テストクライアント
├── app/
│   ├── main.py         # FastAPIメインアプリケーション
│   ├── models.py       # Pydanticモデル定義
│   └── tts_service.py  # TTS処理サービス
└── output/             # 音声ファイル出力ディレクトリ
```

## 技術スタック
- **Python 3.10**
- **FastAPI** - Web APIフレームワーク
- **MeloTTS** - 音声合成ライブラリ
- **PyTorch** - 機械学習フレームワーク
- **Docker** - コンテナ化
- **Uvicorn** - ASGIサーバー

## API エンドポイント
- `GET /` - API基本情報
- `GET /health` - ヘルスチェック
- `GET /accents` - 利用可能アクセント一覧
- `POST /synthesize` - 音声合成（直接ファイル返却）

## 開発コマンド

### Docker操作
```bash
# ビルド
docker-compose build

# 起動
docker-compose up -d

# ログ確認
docker-compose logs -f melotts-api

# 停止
docker-compose down

# 再起動
docker-compose restart
```

### ローカル開発
```bash
# 依存関係インストール
pip install -r requirements.txt

# 開発サーバー起動
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# テスト実行
python test_client.py
```

### API テスト
```bash
# ヘルスチェック
curl http://localhost:8000/health

# アクセント一覧取得
curl http://localhost:8000/accents

# 音声合成
curl -X POST "http://localhost:8000/synthesize" \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello world", "accent": "EN-US", "speed": 1.0}' \
  --output test.wav
```

## 重要な注意事項

### セキュリティ
- CORSは現在すべてのオリジンを許可（本番環境では要変更）
- ファイルアップロード/ダウンロードのセキュリティ確認が必要

### パフォーマンス
- CPU環境でのリアルタイム処理
- 初回起動時はモデルダウンロードで時間がかかる
- Docker環境でのメモリ使用量に注意

### トラブルシューティング
- ビルド失敗: Dockerメモリ設定確認、ネットワーク接続確認
- 音声合成遅延: CPUリソース確認、Docker リソース制限確認
- ファイルエラー: 出力ディレクトリの権限確認

## 今後の改善点
- GPU対応による高速化
- 追加言語サポート
- バッチ処理機能
- WebSocket対応（リアルタイムストリーミング）
- キャッシュ機能の実装
- 認証・認可機能
- レート制限機能