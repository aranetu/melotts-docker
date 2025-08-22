import os
import uuid
import tempfile
import re
from typing import Dict, Optional, List
from melo.api import TTS
import torch
from pydub import AudioSegment

class MeloTTSService:
    """MeloTTSを使った音声合成サービス"""
    
    def __init__(self):
        self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        self.tts_en = TTS(language='EN', device=self.device)
        # 一時ディレクトリを使用
        self.output_dir = tempfile.gettempdir()
        
        # 対応アクセント情報
        self.accent_info = {
            "EN-US": {
                "name": "American English",
                "description": "Standard American English accent"
            },
            "EN-BR": {
                "name": "British English", 
                "description": "Standard British English accent"
            },
            "EN-AU": {
                "name": "Australian English",
                "description": "Standard Australian English accent"
            },
            "EN_INDIA": {
                "name": "Indian English",
                "description": "Indian English accent"
            },
            "EN-Default": {
                "name": "Default English",
                "description": "Default English accent"
            }
        }
    
    def get_available_accents(self) -> Dict:
        """利用可能なアクセント一覧を取得"""
        accents = []
        for code, info in self.accent_info.items():
            accents.append({
                "code": code,
                "name": info["name"],
                "description": info["description"]
            })
        return {"accents": accents}
    
    def split_sentences(self, text: str) -> List[str]:
        """テキストを文単位で分割"""
        # ピリオド、感嘆符、疑問符で分割
        sentences = re.split(r'(?<=[.!?])\s+', text)
        # 空の要素を除去
        return [s.strip() for s in sentences if s.strip()]
    
    def synthesize(self, text: str, accent: str = "EN-Default", speed: float = 1.0) -> Dict:
        """テキストを音声に変換（文単位で生成して結合）"""
        try:
            # テキストを文単位で分割
            sentences = self.split_sentences(text)
            
            if not sentences:
                raise ValueError("No valid sentences found in the text")
            
            # 一意のファイル名を生成
            final_filename = f"tts_{accent}_{uuid.uuid4().hex[:8]}.wav"
            final_output_path = os.path.join(self.output_dir, final_filename)
            
            # MeloTTSの実際のAPIに基づく修正
            speaker_ids = self.tts_en.hps.data.spk2id
            
            # 各文を個別に音声合成
            temp_files = []
            combined_audio = AudioSegment.empty()
            
            for i, sentence in enumerate(sentences):
                # 一時ファイル名を生成
                temp_filename = f"temp_{i}_{uuid.uuid4().hex[:8]}.wav"
                temp_path = os.path.join(self.output_dir, temp_filename)
                temp_files.append(temp_path)
                
                # 音声合成実行
                self.tts_en.tts_to_file(
                    sentence, 
                    speaker_ids[accent], 
                    temp_path, 
                    speed=speed
                )
                
                # 音声を読み込んで結合
                audio_segment = AudioSegment.from_wav(temp_path)
                combined_audio += audio_segment
                
                # 最後の文以外は文間に無音を追加（400ms）
                if i < len(sentences) - 1:
                    silence = AudioSegment.silent(duration=400)
                    combined_audio += silence
            
            # 結合した音声を保存
            combined_audio.export(final_output_path, format="wav")
            
            # 一時ファイルを削除
            for temp_file in temp_files:
                try:
                    os.remove(temp_file)
                except:
                    pass
            
            return {
                "message": "音声合成が完了しました",
                "filename": final_filename,
                "file_path": final_output_path,
                "accent_used": accent,
                "sentences_processed": len(sentences)
            }
            
        except Exception as e:
            # エラー時に一時ファイルをクリーンアップ
            if 'temp_files' in locals():
                for temp_file in temp_files:
                    try:
                        os.remove(temp_file)
                    except:
                        pass
            raise Exception(f"音声合成エラー: {str(e)}")
    
    def cleanup_old_files(self, max_files: int = 100):
        """古い音声ファイルを削除してストレージを管理"""
        try:
            # 一時ディレクトリ内のTTSファイルのみを対象とする
            files = []
            for filename in os.listdir(self.output_dir):
                if filename.startswith('tts_') and filename.endswith('.wav'):
                    filepath = os.path.join(self.output_dir, filename)
                    files.append((filepath, os.path.getctime(filepath)))
            
            # ファイルを作成時間でソート（古い順）
            files.sort(key=lambda x: x[1])
            
            # 制限を超えた古いファイルを削除
            if len(files) > max_files:
                for filepath, _ in files[:len(files) - max_files]:
                    try:
                        os.remove(filepath)
                    except OSError:
                        pass  # ファイルが既に削除されている場合は無視
                    
        except Exception as e:
            print(f"ファイルクリーンアップエラー: {e}")

# グローバルインスタンス
tts_service = MeloTTSService() 