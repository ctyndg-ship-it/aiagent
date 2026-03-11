import os
import requests
import json
from dotenv import load_dotenv

# Load env variables for Groq Key
load_dotenv()

def format_timestamp_ass(seconds):
    """
    Formats seconds into ASS timestamp format H:MM:SS.cs
    """
    hours = int(seconds / 3600)
    minutes = int((seconds % 3600) / 60)
    seconds_remainder = seconds % 60
    return f"{hours}:{minutes:02d}:{seconds_remainder:05.2f}"

def create_ass_header():
    return """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Impact,80,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,6,3,2,10,10,250,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

def generate_subtitles(audio_path, output_ass="subtitles.ass"):
    """
    Uses Groq API (Whisper large-v3) to transcribe audio.
    Requests verbose_json with word timestamps and converts it to an ASS subtitle file for karaoke effect.
    """
    print(f"Bắt đầu nghe và tạo phụ đề (Groq Whisper) từ {audio_path}...")
    
    if not os.path.exists(audio_path):
        return f"Error: Audio file '{audio_path}' not found."
        
    groq_key = os.getenv("GROQ_API_KEY")
    if not groq_key or groq_key == "your_groq_api_key_here":
        return "Error: GROQ_API_KEY not set in .env file."
        
    url = "https://api.groq.com/openai/v1/audio/transcriptions"
    
    headers = {
        "Authorization": f"Bearer {groq_key}",
    }
    
    # Send the audio file to Groq and ask for SRT format response
    with open(audio_path, "rb") as audio_file:
        files = {
            "file": (os.path.basename(audio_path), audio_file, "audio/mpeg")
        }
        data = {
            "model": "whisper-large-v3-turbo",
            "response_format": "verbose_json",
            "language": "en", # Hint language for better accuracy
            "timestamp_granularities[]": "word"
        }
        
        try:
            response = requests.post(url, headers=headers, files=files, data=data)
            
            if response.status_code == 200:
                result = response.json()
                
                # Write the ASS file
                with open(output_ass, "w", encoding="utf-8") as f:
                    f.write(create_ass_header())
                    
                    # Group words into logical lines (approx 5-7 words per line for Shorts)
                    words = result.get("words", [])
                    if not words and "segments" in result:
                        # Fallback if the API returns words inside segments instead of top-level
                        for seg in result["segments"]:
                            if "words" in seg:
                                words.extend(seg["words"])
                                
                    if not words:
                        return "Error: No word-level timestamps returned by the API."
                    
                    current_line = []
                    for i, word_data in enumerate(words):
                        current_line.append(word_data)
                        
                        # Break line after 5 words or if there is a long pause (> 0.5s)
                        next_word_start = words[i+1]["start"] if i + 1 < len(words) else 0
                        pause = next_word_start - word_data["end"] if next_word_start else 0
                        
                        if len(current_line) >= 5 or pause > 0.5 or i == len(words) - 1:
                            # Generate a Dialogue line for EACH word in this chunk to create the highlight
                            line_start = format_timestamp_ass(current_line[0]["start"])
                            line_end = format_timestamp_ass(current_line[-1]["end"])
                            
                            for active_idx in range(len(current_line)):
                                active_word = current_line[active_idx]
                                active_start = format_timestamp_ass(active_word["start"])
                                active_end = format_timestamp_ass(active_word["end"])
                                
                                # Construct the text with the active word colored yellow (&H0000FFFF&)
                                parts = []
                                for j, w in enumerate(current_line):
                                    text = w["word"].strip()
                                    if j == active_idx:
                                        parts.append(f"{{\\c&H0000FFFF&}}{text}{{\\r}}")
                                    else:
                                        parts.append(text)
                                        
                                full_text = " ".join(parts)
                                # Write the specific frame where this word is highlighted
                                f.write(f"Dialogue: 0,{active_start},{active_end},Default,,0,0,0,,{full_text}\n")
                                
                            current_line = []
                            
                return f"Success! Subtitles saved to {output_ass}"
            else:
                 return f"Groq API Error: Status {response.status_code} - {response.text}"
                 
        except Exception as e:
            return f"Subtitle Generation Error: {str(e)}"

if __name__ == "__main__":
    result = generate_subtitles("final_audio.mp3")
    print(result)
