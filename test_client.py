#!/usr/bin/env python3
"""
MeloTTS English Accent API テストクライアント
"""

import requests
import json
import time
import os

# API設定
API_BASE_URL = "http://localhost:8000"

def test_health():
    """ヘルスチェックテスト"""
    print("🏥 ヘルスチェック...")
    response = requests.get(f"{API_BASE_URL}/health")
    print(f"ステータス: {response.status_code}")
    print(f"レスポンス: {response.json()}")
    print()

def test_accents():
    """アクセント一覧取得テスト"""
    print("🎭 アクセント一覧取得...")
    response = requests.get(f"{API_BASE_URL}/accents")
    print(f"ステータス: {response.status_code}")
    accents = response.json()
    print(f"対応アクセント数: {len(accents['accents'])}")
    for accent in accents['accents']:
        print(f"  - {accent['code']}: {accent['name']}")
    print()

def test_synthesize(text, accent="EN-Default", speed=1.0, save_to_file=True, output_dir="./downloads"):
    """音声合成テスト"""
    print(f"🎤 音声合成テスト - アクセント: {accent}")
    print(f"テキスト: \"{text}\"")
    
    payload = {
        "text": text,
        "accent": accent,
        "speed": speed
    }
    
    start_time = time.time()
    response = requests.post(f"{API_BASE_URL}/synthesize", json=payload)
    end_time = time.time()
    
    print(f"ステータス: {response.status_code}")
    print(f"処理時間: {end_time - start_time:.2f}秒")
    
    if response.status_code == 200:
        # ヘッダーからファイル名とアクセント情報を取得
        filename = response.headers.get('content-disposition', 'audio.wav')
        if 'filename=' in filename:
            filename = filename.split('filename=')[1].strip('"')
        else:
            filename = f"tts_{accent}_{int(time.time())}.wav"
        
        accent_used = response.headers.get('X-Accent-Used', accent)
        print(f"使用アクセント: {accent_used}")
        print(f"ファイル名: {filename}")
        
        # ファイル保存
        if save_to_file:
            os.makedirs(output_dir, exist_ok=True)
            output_path = os.path.join(output_dir, filename)
            with open(output_path, "wb") as f:
                f.write(response.content)
            print(f"保存完了: {output_path}")
            return output_path
        else:
            return filename
    else:
        print(f"エラー: {response.text}")
        return None

def test_all_accents():
    """全アクセントテスト"""
    print("🌍 全アクセントテスト")
    
    # アクセント一覧取得
    response = requests.get(f"{API_BASE_URL}/accents")
    accents = response.json()['accents']
    
    test_text = "Hello! This is a demonstration of different English accents. How do I sound to you?"
    
    for accent in accents:
        print(f"\n--- {accent['name']} ({accent['code']}) ---")
        test_synthesize(test_text, accent['code'])
        time.sleep(1)  # API負荷軽減

def test_files_list():
    """ファイル一覧テスト"""
    print("📋 生成済みファイル一覧...")
    response = requests.get(f"{API_BASE_URL}/files")
    
    if response.status_code == 200:
        files_data = response.json()
        print(f"ファイル数: {files_data['count']}")
        for file_info in files_data['files'][:5]:  # 最新5件表示
            print(f"  - {file_info['filename']} ({file_info['size']} bytes)")
    else:
        print(f"エラー: {response.status_code}")
    print()

def main():
    """メインテスト実行"""
    print("🚀 MeloTTS English Accent API テスト開始\n")
    
    try:
        # 基本テスト
        test_health()
        test_accents()
        
        # 音声合成テスト
        sample_texts = [
            "Hello world! This is a simple test.",
            "Good morning! How are you doing today?",
            "The quick brown fox jumps over the lazy dog.",
        ]
        
        for i, text in enumerate(sample_texts, 1):
            print(f"--- テスト {i} ---")
            test_synthesize(text, "EN-US")
            print()
        
        # 速度テスト
        print("--- 速度バリエーションテスト ---")
        speeds = [0.8, 1.0, 1.3]
        for speed in speeds:
            print(f"Speed: {speed}")
            test_synthesize("This is a speed variation test.", "EN-BR", speed)
            print()
        
        # ファイル一覧
        test_files_list()
        
        print("✅ 全テスト完了!")
        
        # 全アクセントテストは任意
        choice = input("全アクセントテストを実行しますか？ (y/N): ")
        if choice.lower() == 'y':
            test_all_accents()
    
    except requests.exceptions.ConnectionError:
        print("❌ APIサーバーに接続できません。")
        print("docker-compose up でサーバーが起動しているか確認してください。")
    except Exception as e:
        print(f"❌ エラーが発生しました: {e}")

if __name__ == "__main__":
    main() 