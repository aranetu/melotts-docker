# MeloTTS English Accent API

英語の複数アクセントに対応したテキスト音声変換APIです。MeloTTSを使用して高品質な音声合成を提供します。

## 特徴

- **5つの英語アクセント対応**
  - アメリカ英語 (EN-US)
  - イギリス英語 (EN-BR)  
  - オーストラリア英語 (EN-AU)
  - インド英語 (EN_INDIA)
  - デフォルト英語 (EN-Default)

- **REST API**: FastAPIベースの高性能API
- **Docker対応**: 簡単なデプロイメント
- **音声ファイル管理**: 自動クリーンアップ機能付き
- **CPUリアルタイム処理**: CPU環境でもリアルタイム音声合成

## 必要条件

- Docker & Docker Compose
- 8GB以上のRAM推奨（モデルロード用）
- ポート8000が利用可能

## クイックスタート

### 1. リポジトリをクローン
```bash
git clone <repository-url>
cd melotts-docker
```

### 2. Dockerでビルド・起動
```bash
# ビルド
docker-compose build

# 起動
docker-compose up -d
```

### 3. APIテスト
```bash
# ヘルスチェック
curl http://localhost:8000/health

# 音声合成（WAVファイル直接返却）
curl -X POST "http://localhost:8000/synthesize" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Hello, this is a demonstration of American English accent.",
    "accent": "EN-US",
    "speed": 1.0
  }' \
  --output test.wav
```

## API エンドポイント

### 基本情報
- **ベースURL**: `http://localhost:8000`
- **ドキュメント**: `http://localhost:8000/docs`

### エンドポイント一覧

#### `GET /`
APIの基本情報を取得

#### `GET /health`
ヘルスチェック

#### `GET /accents`
利用可能なアクセント一覧を取得

```json
{
  "accents": [
    {
      "code": "EN-US",
      "name": "American English",
      "description": "Standard American English accent"
    },
    ...
  ]
}
```

#### `POST /synthesize`
テキストを音声に変換（WAVファイルを直接返却）

**リクエスト例:**
```json
{
  "text": "Hello world! This is a test message.",
  "accent": "EN-BR",
  "speed": 1.2
}
```

**レスポンス:**
- Content-Type: audio/wav
- 音声データ（WAVファイル）が直接返却されます

## 使用例

### Python
```python
import requests

# 音声合成（WAVファイル直接取得）
response = requests.post("http://localhost:8000/synthesize", json={
    "text": "Good morning! How are you today?",
    "accent": "EN-AU",
    "speed": 1.0
})

# 音声ファイルを保存
with open("output.wav", "wb") as f:
    f.write(response.content)
```

### cURL
```bash
# 音声合成（WAVファイル直接保存）
curl -X POST "http://localhost:8000/synthesize" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Welcome to our text-to-speech service!",
    "accent": "EN_INDIA",
    "speed": 0.9
  }' \
  --output speech.wav
```

### JavaScript
```javascript
// 音声合成（WAVファイル直接取得）
const synthesizeText = async (text, accent = 'EN-Default', speed = 1.0) => {
  const response = await fetch('http://localhost:8000/synthesize', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ text, accent, speed })
  });
  
  // Blobとして音声データを取得
  const audioBlob = await response.blob();
  
  // 音声を再生
  const audioUrl = URL.createObjectURL(audioBlob);
  const audio = new Audio(audioUrl);
  audio.play();
  
  // ダウンロードリンクを作成
  const a = document.createElement('a');
  a.href = audioUrl;
  a.download = 'speech.wav';
  a.click();
};

// 使用例
synthesizeText('Hello from JavaScript!', 'EN-US');
```

## 対応アクセント詳細

| コード | 名前 | 説明 |
|--------|------|------|
| EN-US | American English | 標準的なアメリカ英語アクセント |
| EN-BR | British English | 標準的なイギリス英語アクセント |
| EN-AU | Australian English | 標準的なオーストラリア英語アクセント |
| EN_INDIA | Indian English | インド英語アクセント |
| EN-Default | Default English | デフォルト英語アクセント |

## 環境設定

### Docker Compose 設定
```yaml
environment:
  - PYTHONUNBUFFERED=1
volumes:
  - ./output:/app/output
ports:
  - "8000:8000"
```

### カスタマイズ可能項目
- **speed**: 音声速度 (0.1 - 2.0)
- **accent**: 英語アクセント選択
- **出力ディレクトリ**: Dockerボリューム設定で変更可能

## トラブルシューティング

### よくある問題

1. **ビルドが失敗する**
   - Dockerのメモリ設定を確認
   - インターネット接続を確認（モデルダウンロードが必要）

2. **音声合成が遅い**
   - CPUリソースを確認
   - Dockerのリソース制限を確認

3. **ファイルがダウンロードできない**
   - ファイル名が正確か確認
   - ファイルが生成されているか `/files` エンドポイントで確認

### ログ確認
```bash
docker-compose logs -f melotts-api
```

## 開発

### ローカル開発環境
```bash
# 依存関係インストール
pip install -r requirements.txt

# 開発サーバー起動
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### テストクライアント
```bash
# 付属のテストクライアントを実行
python test_client.py
```

## ライセンス

MIT License

## 謝辞

- [MeloTTS](https://github.com/myshell-ai/MeloTTS) - MyShell.ai による高品質な多言語音声合成ライブラリ
- FastAPI - 高性能なPython Web APIフレームワーク 