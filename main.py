import os
from brain import generate_script
from voice import text_to_speech
from visuals import generate_visuals
from subtitles import generate_subtitles
from composer import compose_video
from music import download_bgm
from dotenv import load_dotenv

# Ensure environment is loaded
load_dotenv()

def run_pipeline(topic):
    """
    The main orchestrator for Phase 1.
    1. Gets user topic
    2. Calls brain.py to write the script
    3. Calls voice.py to convert the script to audio
    """
    print(f"\n🚀 STARTING CONTENT AUTOMATION PIPELINE")
    print(f"Topic: {topic}")
    print("-" * 50)
    
    # 1. Check API Keys first
    gemini_key = os.getenv("GEMINI_API_KEY")
    if not gemini_key or gemini_key == "your_gemini_api_key_here":
        print("❌ FAILED: Please put your Gemini API Key in the .env file!")
        return

    # 2. Phase: AI Script Writer
    print("\n🧠 1. Brain activated - Writing script (Gemini)...")
    script = generate_script(topic)
    
    if script.startswith("Error"):
        print(f"❌ Script Generation Failed:\n{script}")
        return
        
    print("\n✅ Script Generated Successfully!")
    print("=" * 40)
    print(script)
    print("=" * 40)
    
    # 2.5 Phase: Background Music (Lofi)
    print("\n🎵 1.5 Fetching Background Music...")
    bgm_result = download_bgm()
    print(f"✅ {bgm_result}")
    
    # 3. Phase: AI Voice Generator
    print("\n🎙️ 2. Vocal cords activated - Generating audio (gTTS)...")
    audio_output = "final_audio.mp3"
    result = text_to_speech(script, audio_output)
    
    # Check if voice generation succeeded
    if not "Success" in result:
        print(f"❌ Voice Generation Failed:\n{result}")
        return
    print(f"✅ {result}")

    # 4. Phase: Visuals (Script Segmentation & Multi-scene B-Rolls)
    print("\n🎨 3. Eyes activated - Segmenting script and Fetching B-rolls (Pexels AI)...")
    
    # Segment script first
    from segmenter import segment_script_into_scenes
    scenes = segment_script_into_scenes(script)
    print(f"Băm kịch bản thành {len(scenes)} cảnh (scenes).")
    
    # Fetch a video for each scene
    video_broll_paths = generate_visuals(scenes, output_dir=".")
    
    if len(video_broll_paths) == 0:
        print(f"❌ Video Fetching Failed. No videos downloaded.")
        print("💡 Did you add your PEXELS_API_KEY to the .env file?")
        return
    print(f"✅ Tải thành công {len(video_broll_paths)} video B-roll.")

    # 5. Phase: Subtitles (Groq Whisper)
    print("\n📝 4. Ears activated - Transcribing audio to ASS Karaoke Subtitles (Groq Whisper)...")
    subtitle_output = "subtitles.ass"
    subtitle_result = generate_subtitles(audio_output, subtitle_output)
    
    if not "Success" in subtitle_result:
        print(f"❌ Subtitle Generation Failed:\n{subtitle_result}")
        print("💡 Did you add your GROQ_API_KEY to the .env file?")
        return
    print(f"✅ {subtitle_result}")

    # 6. Phase: Video Composition
    print("\n🎬 5. Hands activated - Stitching video & burning subtitles (FFmpeg)...")
    video_output = "final_video.mp4"
    # Pass the list of video paths instead of a single string
    video_result = compose_video(audio_output, video_broll_paths, subtitle_output, script, video_output)

    print(f"\n{video_result}")
    if "complete" in video_result:
        print("\n🎉 PHASE 2 PIPELINE COMPLETED SUCCESSFULLY! 🎉")
        print(f"Check the `{video_output}` file in your folder.")
    else:
         print(f"❌ Video Composition Failed.")

if __name__ == "__main__":
    print("Welcome to your AI Content Creator!")
    user_topic = input("Enter a topic for your short video: ")
    if user_topic.strip():
        run_pipeline(user_topic)
    else:
        print("You must enter a topic to continue.")
