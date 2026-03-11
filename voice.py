import os
import subprocess
import requests
import base64
import re

def chunk_text(text, max_len=250):
    """Splits text into chunks at reasonable punctuation without exceeding max_len."""
    text = text.replace('\n', ' ')
    sentences = re.split(r'(?<=[.!?]) +', text)
    chunks = []
    curr = ""
    for s in sentences:
        if len(curr) + len(s) < max_len:
            curr += s + " "
        else:
            if curr:
                chunks.append(curr.strip())
            curr = s + " "
    if curr:
        chunks.append(curr.strip())
    return chunks

def get_tiktok_tts(text, voice="en_us_001"):
    url = "https://tiktok-tts.weilnet.workers.dev/api/generation"
    try:
        res = requests.post(url, json={"text": text, "voice": voice}, timeout=15)
        if res.status_code == 200:
            return res.json().get('data')
    except:
        pass
    return None

def text_to_speech(script_text, output_filename="output_audio.mp3"):
    """
    Takes a generated script and converts it into a high-quality audio file using TikTok TTS.
    Chunks the text to bypass length limits, generates parts, and concatenates them with FFmpeg.
    """
    print("🎙️ Bắt đầu tổng hợp giọng nói: Tiếng Anh US (TikTok TTS)")
    
    chunks = chunk_text(script_text)
    temp_files = []
    
    for i, chunk in enumerate(chunks):
        if not chunk.strip(): continue
        b64_audio = get_tiktok_tts(chunk)
        if b64_audio:
            part_name = f"tts_part_{i}.mp3"
            with open(part_name, "wb") as f:
                f.write(base64.b64decode(b64_audio))
            temp_files.append(part_name)
        else:
            return f"Error: Failed to generate audio for chunk {i}."
            
    if not temp_files:
        return "Error: No audio was generated."
        
    try:
        # Create concat file
        concat_list = "tts_concat.txt"
        with open(concat_list, "w", encoding="utf-8") as f:
            for tf in temp_files:
                f.write(f"file '{tf}'\n")
                
        # Concatenate using FFmpeg and speed up slightly for better retention
        ffmpeg_path = "ffmpeg.exe"
        if os.path.exists(ffmpeg_path):
            temp_out = "temp_" + output_filename
            subprocess.run([
                ffmpeg_path, '-y', '-f', 'concat', '-safe', '0', '-i', concat_list,
                '-c', 'copy', temp_out
            ], capture_output=True)
            
            # Speed up the voice by 1.1x
            subprocess.run([
                ffmpeg_path, '-y', '-i', temp_out, 
                '-filter:a', 'atempo=1.1', 
                output_filename
            ], capture_output=True)
            
            os.remove(temp_out)
        else:
            return "Error: ffmpeg.exe not found to assemble chunks."
            
        # Cleanup temp parts
        os.remove(concat_list)
        for tf in temp_files:
            if os.path.exists(tf): os.remove(tf)
            
        return f"Success! Audio saved to {output_filename}"
    except Exception as e:
        return f"TTS Error: {str(e)}"

if __name__ == "__main__":
    # Test function
    sample_text = "Xin chào các bạn, tôi là người máy AI Google, tôi đang đọc nội dung cho bạn bằng giọng tiếng Việt."
    print("Đang tạo file âm thanh...")
    result = text_to_speech(sample_text, "test_voice.mp3")
    print(result)
