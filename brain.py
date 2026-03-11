import os
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def generate_script(topic):
    """
    Takes a topic and generates a highly engaging, structured short-form video script.
    Uses requests for clean REST API calls.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or api_key == "your_gemini_api_key_here":
        return f"Error: GEMINI_API_KEY not set. Please update the .env file with your key."
        
    # The correct Gemini generateContent endpoint
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    
    prompt = f"""
    You are an expert short-form video scriptwriter (TikTok/Reels/Shorts).
    Create a highly engaging script about this topic: "{topic}"
    
    The script MUST follow this structure:
    1. HOOK: First 3 seconds. Must grab attention immediately.
    2. BODY: 3-4 bullet points of fast-paced, valuable information.
    3. CTA: A strong call-to-action (e.g., Follow, Like, Share).
    
    IMPORTANT RULES:
    - Write the script in English.
    - DO NOT include stage directions like [Upbeat music playing] or [Camera zoom]. 
    - The output must ONLY contain the spoken words, because this text will be fed directly into a Text-To-Speech engine.
    - Write naturally, like a person talking directly to the viewer.
    """
    
    data = {
        "contents": [{
            "parts": [{"text": prompt}]
        }]
    }
    
    headers = {'Content-Type': 'application/json'}
    
    try:
        response = requests.post(url, json=data, headers=headers)
        
        if response.status_code == 200:
            response_data = response.json()
            return response_data['candidates'][0]['content']['parts'][0]['text'].strip()
        else:
            return f"API Error {response.status_code}: {response.text}"
            
    except Exception as e:
        return f"Error generating script: {str(e)}"

if __name__ == "__main__":
    # Test the function directly
    test_topic = "3 công cụ AI miễn phí tốt nhất năm 2024"
    print(f"Generating script for topic: {test_topic}...\n")
    script = generate_script(test_topic)
    print(script)
