import os
import requests
import base64
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash-exp:generateContent?key={api_key}"

def test_audio():
    data = {
        "contents": [{"parts": [{"text": "Read the following text naturally: Hey guys, welcome back to my channel! Let's talk about 3 ways to lose weight."}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"]
        }
    }
    
    headers = {'Content-Type': 'application/json'}
    response = requests.post(url, json=data, headers=headers)
    
    if response.status_code == 200:
        parts = response.json()['candidates'][0]['content']['parts']
        for part in parts:
            if 'inlineData' in part and part['inlineData']['mimeType'].startswith('audio/'):
                audio_b64 = part['inlineData']['data']
                with open("test_gemini.mp3", "wb") as f:
                    f.write(base64.b64decode(audio_b64))
                print("Success! Audio saved.")
                return
        print("No audio returned.")
    else:
        print(f"Error {response.status_code}: {response.text}")

if __name__ == "__main__":
    test_audio()
