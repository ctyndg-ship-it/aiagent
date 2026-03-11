import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()

def segment_script_into_scenes(script_text):
    """
    Uses Gemini to break a script into logical visual scenes.
    Returns a list of dictionaries: [{"text": "...", "search_query": "..."}, ...]
    """
    api_key = os.getenv("GEMINI_API_KEY")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    
    prompt = f"""
    You are an expert video director. I will give you a short video script in English.
    Break it down into 3 to 5 logical visual scenes.
    For each scene, provide:
    1. The exact 'text' from the script that belongs to this scene.
    2. A highly descriptive 1-2 word English 'search_query' that perfectly visually represents this text (e.g. 'insomnia man', 'coffee mug', 'happy doctor').
    
    Respond STRICTLY in valid JSON format like this:
    [
      {{"text": "Welcome to my channel today...", "search_query": "welcome intro"}},
      {{"text": "Are you struggling with insomnia?...", "search_query": "insomnia awake"}},
       ...
    ]
    
    Script:
    "{script_text}"
    """
    
    data = {"contents": [{"parts": [{"text": prompt}]}]}
    headers = {'Content-Type': 'application/json'}
    
    print("🧠 Đang phân tích kịch bản để băm thành nhiều cảnh (scenes)...")
    try:
        response = requests.post(url, json=data, headers=headers)
        if response.status_code == 200:
            content = response.json()['candidates'][0]['content']['parts'][0]['text']
            # Clean up potential markdown formatting from Gemini
            content = content.replace("```json", "").replace("```", "").strip()
            scenes = json.loads(content)
            return scenes
    except Exception as e:
        print(f"Error segmenting script: {e}")
        pass
    
    # Fallback to a single scene if API fails
    return [{"text": script_text, "search_query": "abstract background"}]

if __name__ == "__main__":
    test_script = "Chào các bạn! Bạn có hay bị mất ngủ không? Chắc chắn cảm giác trằn trọc thâu đêm rất khó chịu. Hôm nay mình sẽ chỉ bạn 3 cách massage huyệt đạo giúp ngủ ngon ngay lập tức nhé."
    scenes = segment_script_into_scenes(test_script)
    print(json.dumps(scenes, indent=2, ensure_ascii=False))
