import requests
import os

def download_bgm(output_filename="bgm.mp3"):
    """
    Downloads a royalty-free lofi background music track.
    Using an open creative-commons source for testing.
    """
    print("🎵 Đang tải nhạc nền Lofi (Background Music)...")
    url = "https://cdn.pixabay.com/audio/2022/05/27/audio_1808fbf07a.mp3" # Free Lofi Study beat from Pixabay
    
    try:
        if not os.path.exists(output_filename):
            response = requests.get(url, stream=True)
            if response.status_code == 200:
                with open(output_filename, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=1024):
                        if chunk:
                            f.write(chunk)
                return f"Success! BGM downloaded to {output_filename}"
            else:
                return f"Error downloading BGM: Status {response.status_code}"
        else:
             return f"BGM '{output_filename}' already exists. Skipping download."
    except Exception as e:
        return f"Error downloading BGM: {str(e)}"

if __name__ == "__main__":
    print(download_bgm())
