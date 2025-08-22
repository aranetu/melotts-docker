from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
import os
import logging

from .models import (
    SynthesizeRequest, 
    SynthesizeResponse, 
    AccentsResponse, 
    HealthResponse
)
from .tts_service import tts_service

# ログ設定
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# FastAPIアプリケーション初期化
app = FastAPI(
    title="MeloTTS English Accent API",
    description="英語の複数アクセントに対応したテキスト音声変換API",
    version="1.0.0"
)

# CORS設定
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def cleanup_temp_file(file_path: str):
    """一時ファイルを削除する関数"""
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
            logger.info(f"一時ファイル削除: {file_path}")
    except Exception as e:
        logger.warning(f"一時ファイル削除に失敗: {e}")

@app.get("/", response_model=dict)
async def root():
    """APIルート"""
    return {
        "message": "MeloTTS English Accent API",
        "version": "1.0.0",
        "description": "英語の複数アクセントに対応したテキスト音声変換API"
    }

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """ヘルスチェック"""
    try:
        # TTSサービスの状態確認
        accents = tts_service.get_available_accents()
        return HealthResponse(
            status="healthy",
            message=f"API is running. {len(accents['accents'])} accents available."
        )
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=500, detail="Service unhealthy")

@app.get("/accents", response_model=AccentsResponse)
async def get_accents():
    """利用可能な英語アクセント一覧を取得"""
    try:
        accents_data = tts_service.get_available_accents()
        return AccentsResponse(**accents_data)
    except Exception as e:
        logger.error(f"Failed to get accents: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve accents")

@app.post("/synthesize")
async def synthesize_speech(
    request: SynthesizeRequest,
    background_tasks: BackgroundTasks
):
    """テキストを指定されたアクセントで音声に変換して直接返却"""
    try:
        logger.info(f"Synthesizing: '{request.text[:50]}...' with accent: {request.accent}")
        
        # 音声合成実行
        result = tts_service.synthesize(
            text=request.text,
            accent=request.accent,
            speed=request.speed
        )
        
        # バックグラウンドで一時ファイル削除と古いファイルクリーンアップ
        background_tasks.add_task(cleanup_temp_file, result["file_path"])
        background_tasks.add_task(tts_service.cleanup_old_files)
        
        # 音声ファイルを直接返却
        return FileResponse(
            path=result["file_path"],
            media_type="audio/wav",
            filename=result["filename"],
            headers={
                "X-Accent-Used": result["accent_used"],
                "X-Message": "Synthesis completed successfully"
            }
        )
        
    except Exception as e:
        logger.error(f"Synthesis failed: {e}")
        raise HTTPException(status_code=500, detail=f"音声合成に失敗しました: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000) 