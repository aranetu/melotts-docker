FROM python:3.10-slim

WORKDIR /app

# システムの依存関係をインストール
RUN apt-get update && apt-get install -y \
    build-essential \
    libsndfile1 \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Pythonの依存関係をコピーしてインストール
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# MeloTTSをインストール
RUN pip install --no-cache-dir git+https://github.com/myshell-ai/MeloTTS.git

# 必要なモデルファイルをダウンロード
RUN python -m unidic download

# NLTKリソースをダウンロード
RUN python -c "import nltk; nltk.download('averaged_perceptron_tagger_eng')"

# アプリケーションコードをコピー
COPY app/ ./app/

# 出力ディレクトリを作成
RUN mkdir -p /app/output

# MeloTTSの初期化（モデルダウンロード）
RUN python -c "from melo.api import TTS; tts = TTS(language='EN', device='cpu'); print('Models downloaded successfully')"

EXPOSE 8000

CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"] 