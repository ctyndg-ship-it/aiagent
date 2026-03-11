import requests
import base64

def test_tiktok():
    url = "https://tiktok-tts.weilnet.workers.dev/api/generation"
    data = {"text": "Hello this is a test of the TikTok voice.", "voice": "en_us_001"}
    try:
        response = requests.post(url, json=data)
        if response.status_code == 200:
            b64_data = response.json().get('data')
            if b64_data:
                with open('tiktok_test.mp3', 'wb') as f:
                    f.write(base64.b64decode(b64_data))
                print("Success!")
            else:
                print("No data in response")
        else:
            print(f"Failed: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_tiktok()
