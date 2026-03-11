import os
import subprocess

def compose_video(audio_path, video_paths, subtitle_path, script_text, output_filename="final_video.mp4"):
    """
    Stitches multiple background videos sequentially, loops them if necessary, 
    maps the voice audio, and burns subtitles into a final mp4 using FFmpeg.
    """
    print(f"🎬 Bắt đầu nối {len(video_paths)} Video và lắp ráp (FFmpeg)... Quá trình này rất nhanh.")
    
    if not os.path.exists(audio_path):
        return f"Error: Audio file '{audio_path}' not found."
    if not video_paths or len(video_paths) == 0:
        return f"Error: No video paths provided."
        
    ffmpeg_path = "ffmpeg.exe"
    if not os.path.exists(ffmpeg_path):
         return f"Error: '{ffmpeg_path}' not found in the current folder. Please download it first."

    try:
        # Step 1: Create a concat file for FFmpeg to stitch multiple videos together first
        concat_file = "concat_list.txt"
        with open(concat_file, "w", encoding="utf-8") as f:
            for vp in video_paths:
                # FFmpeg requires forward slashes in concat files, even on Windows
                vp_clean = vp.replace('\\', '/')
                f.write(f"file '{vp_clean}'\n")
                
        # FFmpeg subtitle filter requires path escaping for Windows (e.g. C:\... -> C\\:\...)
        # A simpler way is to ensure we just pass the relative filename if it's in the same dir.
        safe_subtitle_path = os.path.basename(subtitle_path)
        
        # Construct FFmpeg command
        # -stream_loop -1: loops the concatenated input video infinitely
        # -f concat -safe 0 -i concat_list.txt: reads the list of videos
        # -i audio: input audio
        # Check if BGM exists
        bgm_path = "bgm.mp3"
        has_bgm = os.path.exists(bgm_path)
        
        if has_bgm:
            # -filter_complex allow us to independently adjust volume:
            # [1:a] (audio track) volume=1.0
            # [2:a] (bgm track) volume=0.1
            # Then amix them together
            command = [
                ffmpeg_path,
                '-y', 
                '-stream_loop', '-1', 
                '-f', 'concat',
                '-safe', '0',
                '-i', concat_file, 
                '-i', audio_path,
                '-stream_loop', '-1', # Loop BGM if it's shorter than video
                '-i', bgm_path,
                '-filter_complex', '[1:a]volume=1.0[a1];[2:a]volume=0.1[a2];[a1][a2]amix=inputs=2:duration=first[aout]',
                '-map', '0:v',
                '-map', '[aout]',
                '-c:v', 'libx264',
                '-c:a', 'aac',
                '-b:a', '192k',
                '-pix_fmt', 'yuv420p',
                '-vf', f"ass={safe_subtitle_path}",
                '-shortest',
                output_filename
            ]
        else:
            command = [
                ffmpeg_path,
                '-y', 
                '-stream_loop', '-1', 
                '-f', 'concat',
                '-safe', '0',
                '-i', concat_file, 
                '-i', audio_path,
                '-c:v', 'libx264',
                '-c:a', 'aac',
                '-b:a', '192k',
                '-pix_fmt', 'yuv420p',
                '-vf', f"ass={safe_subtitle_path}",
                '-shortest',
                output_filename
            ]
        
        # Run FFmpeg process silently
        print("Đang chạy FFmpeg Renderer...")
        result = subprocess.run(command, capture_output=True, text=True)
        
        if result.returncode == 0:
             return f"Video rendering complete! Saved to {output_filename}"
        else:
             return f"FFmpeg Error:\n{result.stderr}"
        
    except Exception as e:
        return f"Video Composition Error: {str(e)}"

if __name__ == "__main__":
    pass
