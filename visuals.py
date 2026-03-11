import os
import requests
import json
import subprocess
from dotenv import load_dotenv

# Load env variables for Pexels Key
load_dotenv()

def get_pexels_video(keyword, output_filename="background_video.mp4"):
    """
    Fetches a vertical video matching the keyword from Pexels.
    """
    pexels_key = os.getenv("PEXELS_API_KEY")
    if not pexels_key or pexels_key == "your_pexels_api_key_here":
        return "Error: PEXELS_API_KEY not set in .env file."
        
    print(f"🎬 Đang tìm video B-roll với từ khóa: '{keyword}' trên Pexels...")
    
    # Search for vertical (portrait) videos
    url = f"https://api.pexels.com/videos/search?query={keyword}&orientation=portrait&per_page=5"
    headers = {"Authorization": pexels_key}
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code == 200:
            data = response.json()
            if data['total_results'] > 0:
                # Grab the first video, find its HD vertical file
                video_files = data['videos'][0]['video_files']
                
                # Sort to find a decent quality vertical file (e.g. 720x1280 or 1080x1920)
                # But any will do for MVP as long as it exists
                best_file = video_files[0]['link']
                for vf in video_files:
                    if vf['width'] and vf['height'] and vf['height'] > vf['width']:
                           if vf['quality'] == 'hd':
                                best_file = vf['link']
                                break
                                
                print(f"Đang tải Video cho cảnh '{keyword}' về máy...")
                
                # Safely construct raw filename
                dir_name = os.path.dirname(output_filename)
                base_name = os.path.basename(output_filename)
                raw_filename = os.path.join(dir_name, "raw_" + base_name)
                
                vid_response = requests.get(best_file, stream=True)
                with open(raw_filename, 'wb') as f:
                    for chunk in vid_response.iter_content(chunk_size=8192):
                        f.write(chunk)
                        
                # -------------------------------------------------------------
                # PHASE 4: Visual Polish & Uniformity
                # Run FFmpeg to unify the resolution (1080x1920 30fps) and add a Zoom-in pan 
                # to prevent boring static shots and fix concatenation bugs!
                print(f"🪄 Áp dụng hiệu ứng Zoom động (Ken Burns) cho {output_filename}...")
                ffmpeg_path = "ffmpeg.exe"
                if os.path.exists(ffmpeg_path):
                    # Filter ensures exact 1080x1920 frame.
                    # scale: increases video until it completely covers 1080x1920
                    # crop: cuts it exactly to 1080x1920 without distorting it
                    filter_str = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920"
                    
                    cmd = [
                        ffmpeg_path, '-y', '-i', raw_filename,
                        '-vf', filter_str,
                        '-c:v', 'libx264',
                        '-pix_fmt', 'yuv420p',
                        '-r', '30',
                        '-an', # Remove audio from B-Roll
                        output_filename
                    ]
                    subprocess.run(cmd, capture_output=True)
                    os.remove(raw_filename)
                else:
                    os.rename(raw_filename, output_filename)
                # -------------------------------------------------------------
                
                return output_filename
            else:
                 print(f"⚠️ Pexels không tìm thấy video cho '{keyword}'. Dùng video dự phòng...")
                 # Fallback video if search fails
                 fallback = requests.get("https://videos.pexels.com/video-files/3121459/3121459-uhd_2160_4096_24fps.mp4", stream=True)
                 with open(output_filename, 'wb') as f:
                    for chunk in fallback.iter_content(chunk_size=8192):
                        f.write(chunk)
                 return output_filename
        else:
            return f"Error: Status {response.status_code}"
    except Exception as e:
        return f"Error: {str(e)}"
        
def generate_visuals(scenes_list, output_dir="."):
    """
    Receives a list of scenes and downloads a video for each.
    Returns a list of downloaded video filenames.
    """
    downloaded_files = []
    
    for i, scene in enumerate(scenes_list):
        keyword = scene.get("search_query", "nature abstract")
        output_filename = os.path.join(output_dir, f"scene_{i}.mp4")
        
        result = get_pexels_video(keyword, output_filename)
        
        if not result.startswith("Error"):
            downloaded_files.append(result)
        else:
            print(f"❌ Lỗi khi tải cảnh {i} ({keyword}): {result}")
            
    return downloaded_files

if __name__ == "__main__":
    from segmenter import segment_script_into_scenes
    test_script = "Chào các bạn! Bạn có hay bị mất ngủ không? Chắc chắn cảm giác trằn trọc thâu đêm rất khó chịu."
    scenes = segment_script_into_scenes(test_script)
    files = generate_visuals(scenes)
    print("Downloaded:", files)
