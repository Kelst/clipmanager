'''
this ai agent will be able to take long videos and make short videos

enabling this ai agent to help you earn money while you learn to code

you get paid by most streamers to make clips of their streams

i have so much gold in my videos and things that can truly help people

if you want to learn how to code and get paid while you do it

you should just watch my videos and when you see something that you think is gold, you can make a clip out of it

and you can get paid by me for that

check out the #clips channel in discord for more info: https://discord.gg/XAw8US9aHT

examples of people crushing it with my videos:

https://www.youtube.com/@Algonomicstrades
https://www.youtube.com/@moondevonytsnips

they essentially get paid to watch my coding videos and make clips of the good parts

because i dont have time to make clips i can only stream as im building my algos

steps to your success as a moon dev clipper:
1. find good long videos on my channel: https://www.youtube.com/@moondevonyt/videos 
2. watch the video and find the parts that are good
3. make a clip out of it (5 mins-2hours in length)
4. upload the clip to your youtube channel (youtube only, no youtube shorts)
5. when you hit 10,000 views, get paid $69

Standard payout is $69 per 10,000 views but it increases based on your views per month..

10,000 views per month = $69 per 10,000 views
30,000 views per month = $89 per 10,000 views 
50,000 views per month = $100 per 10,000 views
100,000 views per month = $149 per 10,000 views

BONUS GROUP: once you hit 10,000 views per month, you get access to a private channel in discord with training on how to get more views

payments are via crypto on the 1st and 15th of every month, when you hit 10,000 views per month + just email the link, and your tracking of the views to moondevonyt@gmail.com

* if in the USA, you can only earn up to $500 per year but in the rest of the world, you can earn unlimited.

Where do you get the videos from?
1. this dropbox has a bunch of my videos that i will upload to daily: https://www.dropbox.com/scl/fo/d0rjdyus9q3pok5nbmo7b/AM9LOmUDv8KIjmH6ypTALx0?rlkey=klg4tinvneqyui46r6851liwa&st=0zxfym3w&dl=0
2. you have permission to download any of my youtube videos: https://www.youtube.com/@moondevonyt/videos

how do i clip the videos manually?
1. download capcut: https://www.capcut.com/
2. find the interesting parts of the video and make a 5 min - 2 hour clip of it
3. make an interesting thumbnail & title for the clip (you can use my thumbnails if needed, just google how to download)
4. post on youtube
5. when you hit 10,000 views email your link and stats to moondevonyt@gmail.com to get paid

how do i clip videos with this agent?
1. put in my long videos into this folder path src/data/videos/raw_clips
2. make sure to have this folder too src/data/videos/finished_vids this is the output folder
3. run the code and wait for them to output to the above folder
4. make a good thumbnail and title then upload to youtube
5. wait for 10,000 views and email the link and stats to moondevonyt@gmail.com to get paid

here is another training video, the only difference is that we only accept long youtube videos now. the below training is helpful though.

training video to learn how to clip videos: https://www.youtube.com/watch?v=nqWax0EPkcs

all of my videos you can use: https://www.dropbox.com/scl/fo/d0rjdyus9q3pok5nbmo7b/AM9LOmUDv8KIjmH6ypTALx0?rlkey=klg4tinvneqyui46r6851liwa&st=0zxfym3w&dl=0
- you can also download the videos from my channel: https://www.youtube.com/@moondevonyt/videos
'''

# Moon Dev's Video Splitter Agent🎬
import sys
from pathlib import Path
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()
import time
from termcolor import cprint
from tqdm import tqdm
import subprocess
import shutil
import random
from youtube_transcript_api import YouTubeTranscriptApi
import re
import model_factory
import yt_dlp
from elevenlabs import ElevenLabs
from moviepy import VideoFileClip, AudioFileClip, CompositeVideoClip
import subtitles_config
from animated_subtitles import add_animated_subtitles, add_intro_subtitles, add_hook_subtitle_overlay
from content_analyzer import ContentAnalyzer
from subtitle_translator import translate_transcript, save_translated_transcript

# Add project root to Python path for imports
project_root = str(Path(__file__).parent)
if project_root not in sys.path:
    sys.path.append(project_root)

# Constants for YouTube Shorts
MIN_CLIP_DURATION = 15   # 15 seconds (YouTube Shorts minimum)
MAX_CLIP_DURATION = 60   # 60 seconds (YouTube Shorts maximum)
MAX_SENTENCES = 5  # Maximum number of sentences in AI response

# Video format settings
SHORTS_MODE = True  # True = vertical 9:16 for Shorts, False = original format
TARGET_WIDTH = 1080  # Width for vertical video (9:16)
TARGET_HEIGHT = 1920  # Height for vertical video (9:16)

# Processing mode
PROCESS_YOUTUBE = True  # Set to True to enable YouTube transcripts + AI analysis + voice intros
# when False it will use the videos below in the input_dir folder without getting transcripts

# AI Clip Selection (NEW!)
USE_AI_CLIP_SELECTION = True  # True = AI finds best moments, False = random selection
MIN_VIRAL_SCORE = 36.0  # Minimum score (out of 60, including payoff_quality) for clips to be used

# Subtitles/Captions settings
# MOVED TO subtitles_config.py for better organization
# You can now configure subtitles in subtitles_config.py
# Including: position, colors, animation, presets (TikTok, YouTube Shorts, etc.)
ADD_SUBTITLES = subtitles_config.ENABLE_SUBTITLES  # Enable/disable subtitles from config
ENABLE_VOICE_INTRO = False  # Enable/disable AI voice intro (False = only subtitles, no voice)

# AI Settings (only used if PROCESS_YOUTUBE is True)
MODEL_TYPE = "claude"  # Using Anthropic Claude
MODEL_NAME = "claude-3-5-haiku-20241022"  # Claude 3.5 Haiku for transcript analysis

# Voice settings from focus agent
# Voice settings (ElevenLabs)
# Voice ID: 21m00Tcm4TlvDq8ikWAM = "Rachel" (default)
# Other popular voices: Adam, Antoni, Arnold, Bella, Domi, Elli, Josh, Sam
# See all voices at: https://elevenlabs.io/voice-library
VOICE_ID = "21m00Tcm4TlvDq8ikWAM"  # Rachel voice (female, American accent)

# Transcript analysis prompt (IMPROVED with proven viral formulas)
TRANSCRIPT_PROMPT = """You are a viral content expert specializing in short-form video hooks.

VIDEO TRANSCRIPT:
{transcript}

Your task: Create a compelling 2-sentence hook that will make viewers STOP SCROLLING.

Use one of these PROVEN formulas:

1. **Pattern Interrupt** (Question):
   "Did you know [shocking fact]? Here's what [experts/most people] get wrong..."

2. **Curiosity Gap**:
   "Wait till you see what happens at [X]. This changes everything about [topic]..."

3. **Social Proof**:
   "[Number] people are doing this wrong. I'm going to show you the right way..."

4. **Before/After Tease**:
   "I used to [struggle with X], but this one trick [result]. Watch till the end..."

5. **Controversial Take**:
   "Everyone says [common belief], but I'm here to tell you why that's completely wrong..."

6. **Time-Saving Promise**:
   "This [X-minute] video will save you hours of [problem]. You need to see this..."

RULES:
- Start with a STRONG pattern interrupt (question, shocking statement, or controversy)
- Create a curiosity gap - tease the value but don't give it all away
- Use power words: "secret", "shocking", "never", "always", "mistake", "truth"
- Keep it conversational and authentic (avoid corporate speak)
- NO emojis, NO quotes around your output, just plain text
- Make it platform-agnostic (works on TikTok, YouTube, Instagram)

Your 2-sentence hook:"""

# Constants for directories
BASE_DIR = Path("/Users/macuser/Documents/clipManager")
INPUT_DIR = BASE_DIR / "input"
OUTPUT_DIR = BASE_DIR / "output"
TEMP_DIR = BASE_DIR / "temp"
YOUTUBE_MATERIALS_DIR = BASE_DIR / "youtube_materials"

class ClipsAgent:
    def __init__(self):
        """Initialize the Clips Agent"""
        self._setup_directories()
        self._setup_ai()
        self._setup_voice()
        self._setup_content_analyzer()
        cprint("🎬 Moon Dev's Clips Agent initialized!", "green")
        
    def _setup_directories(self):
        """Ensure input and output directories exist"""
        INPUT_DIR.mkdir(parents=True, exist_ok=True)
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        TEMP_DIR.mkdir(parents=True, exist_ok=True)
        YOUTUBE_MATERIALS_DIR.mkdir(parents=True, exist_ok=True)
        cprint(f"📂 Input directory: {INPUT_DIR}", "cyan")
        cprint(f"📂 Output directory: {OUTPUT_DIR}", "cyan")
        cprint(f"📂 Temp directory: {TEMP_DIR}", "cyan")
        cprint(f"📂 YouTube materials directory: {YOUTUBE_MATERIALS_DIR}", "cyan")
    
    def _setup_ai(self):
        """Initialize AI model using factory"""
        if not PROCESS_YOUTUBE:
            cprint("🤖 AI initialization skipped - YouTube processing disabled", "yellow")
            return
            
        try:
            self.model = model_factory.get_model(MODEL_TYPE, MODEL_NAME)
            if not self.model:
                raise ValueError(f"Could not initialize {MODEL_TYPE} {MODEL_NAME} model!")
            cprint("🤖 AI Model initialized successfully!", "green")
        except Exception as e:
            cprint(f"❌ Error initializing AI model: {str(e)}", "red")
            raise

    def _setup_voice(self):
        """Initialize ElevenLabs client for voice generation"""
        try:
            elevenlabs_key = os.getenv("ELEVENLABS_API_KEY")
            if not elevenlabs_key:
                raise ValueError("🚨 ELEVENLABS_API_KEY not found in environment variables!")
            self.elevenlabs_client = ElevenLabs(api_key=elevenlabs_key)
            cprint("🗣️ ElevenLabs voice generation initialized!", "green")
        except Exception as e:
            cprint(f"❌ Error initializing voice: {str(e)}", "red")
            raise

    def _setup_content_analyzer(self):
        """Initialize ContentAnalyzer for AI-based clip selection"""
        if not USE_AI_CLIP_SELECTION or not PROCESS_YOUTUBE:
            cprint("🎯 AI clip selection disabled - using random selection", "yellow")
            self.content_analyzer = None
            return

        try:
            self.content_analyzer = ContentAnalyzer(model_type=MODEL_TYPE, model_name=MODEL_NAME)
            cprint("🎯 ContentAnalyzer initialized for viral moment detection!", "green")
        except Exception as e:
            cprint(f"⚠️ Error initializing ContentAnalyzer: {e}", "yellow")
            cprint("📌 Falling back to random clip selection", "yellow")
            self.content_analyzer = None

    def select_viral_moments(self, full_transcript_text: str, duration: float, max_clips: int = 5) -> list:
        """
        Select best moments from video using AI analysis

        Args:
            full_transcript_text: Full transcript as string
            duration: Video duration in seconds
            max_clips: Maximum number of clips to create

        Returns:
            List of clip boundaries with metadata
        """
        if not self.content_analyzer:
            cprint("⚠️ ContentAnalyzer not available, using random selection", "yellow")
            return self._get_random_clip_boundaries(duration, max_clips)

        cprint("\n🎯 Using AI to select viral moments...", "cyan")

        try:
            # Analyze content with AI
            moments = self.content_analyzer.analyze_viral_moments(
                transcript=full_transcript_text,
                duration=duration,
                max_clips=max_clips,
                content_type="mixed",  # Can be made configurable
                platform="all"  # Can be made configurable
            )

            if not moments:
                cprint("⚠️ No moments found, using random selection", "yellow")
                return self._get_random_clip_boundaries(duration, max_clips)

            # Convert AI moments to clip boundaries format
            clip_boundaries = []
            for moment in moments:
                # Validate scores
                score = moment.get('total_score', 0)
                if score < MIN_VIRAL_SCORE:
                    cprint(f"  ⏭️ Skipping low-score moment: {moment.get('title')} (score: {score})", "yellow")
                    continue

                start_time = moment.get('start_time', 0)
                end_time = moment.get('end_time', 0)

                # Validate duration
                clip_duration = end_time - start_time
                if clip_duration < MIN_CLIP_DURATION or clip_duration > MAX_CLIP_DURATION:
                    cprint(f"  ⏭️ Skipping invalid duration: {clip_duration}s", "yellow")
                    continue

                clip_boundaries.append({
                    'start_time': start_time,
                    'end_time': end_time,
                    'start_percent': start_time / duration,
                    'end_percent': end_time / duration,
                    # Extra metadata from AI
                    'title': moment.get('title', ''),
                    'description': moment.get('description', ''),
                    'hook_intro': moment.get('suggested_intro', ''),
                    'cta': moment.get('cta_suggestion', ''),
                    'score': score,
                    'hook_type': moment.get('hook_type', 'unknown')
                })

            if not clip_boundaries:
                cprint("⚠️ No valid moments after filtering, using random selection", "yellow")
                return self._get_random_clip_boundaries(duration, max_clips)

            cprint(f"✅ Selected {len(clip_boundaries)} viral moments!", "green")
            return clip_boundaries

        except Exception as e:
            cprint(f"❌ Error in AI clip selection: {e}", "red")
            cprint("📌 Falling back to random selection", "yellow")
            return self._get_random_clip_boundaries(duration, max_clips)

    def _get_random_clip_boundaries(self, duration: float, max_clips: int = 5) -> list:
        """
        Fallback method for random clip selection (original logic)

        Args:
            duration: Video duration in seconds
            max_clips: Maximum number of clips

        Returns:
            List of clip boundaries
        """
        clip_boundaries = []
        current_time = 0
        clips_created = 0

        while current_time < duration and clips_created < max_clips:
            clip_duration = self._get_random_clip_duration()
            end_time = min(current_time + clip_duration, duration)

            if end_time - current_time >= MIN_CLIP_DURATION:
                clip_boundaries.append({
                    'start_time': current_time,
                    'end_time': end_time,
                    'start_percent': current_time / duration,
                    'end_percent': end_time / duration,
                    'title': '',
                    'description': '',
                    'hook_intro': '',
                    'cta': '',
                    'score': 0,
                    'hook_type': 'random'
                })
                clips_created += 1

            current_time = end_time

        return clip_boundaries

    def _get_video_files(self):
        """Get list of video files from input directory"""
        video_extensions = ['.mp4', '.mov', '.avi', '.mkv']
        video_files = []
        for ext in video_extensions:
            video_files.extend(list(INPUT_DIR.glob(f'*{ext}')))
        return video_files

    def _get_video_duration(self, video_path):
        """Get video duration using ffprobe"""
        try:
            cmd = [
                'ffprobe', 
                '-v', 'error',
                '-show_entries', 'format=duration',
                '-of', 'default=noprint_wrappers=1:nokey=1',
                str(video_path)
            ]
            output = subprocess.check_output(cmd).decode().strip()
            return float(output)
        except Exception as e:
            cprint(f"❌ Error getting duration: {str(e)}", "red")
            return None

    def _split_video_ffmpeg(self, video_path, start_time, end_time, output_path):
        """Split video using ffmpeg directly, with optional crop for Shorts"""
        try:
            cmd = [
                'ffmpeg',
                '-i', str(video_path),
                '-ss', str(start_time),
                '-t', str(end_time - start_time),
            ]

            # Add vertical crop for YouTube Shorts (9:16)
            if SHORTS_MODE:
                # Crop and scale to 1080x1920 (9:16 vertical)
                # This crops to center and scales to target resolution
                cmd.extend([
                    '-vf', f'crop=ih*9/16:ih,scale={TARGET_WIDTH}:{TARGET_HEIGHT}',
                    '-c:v', 'libx264',
                    '-preset', 'fast',
                    '-crf', '23',
                    '-c:a', 'aac',
                    '-b:a', '128k',
                ])
            else:
                # Original format
                cmd.extend([
                    '-c:v', 'libx264',
                    '-c:a', 'aac',
                ])

            cmd.extend([
                '-y',  # Overwrite output file if it exists
                str(output_path)
            ])

            subprocess.run(cmd, check=True, capture_output=True)
            return True
        except subprocess.CalledProcessError as e:
            cprint(f"❌ FFmpeg error: {e.stderr.decode()}", "red")
            return False
        except Exception as e:
            cprint(f"❌ Error: {str(e)}", "red")
            return False

    def _get_random_clip_duration(self):
        """Get a random clip duration between MIN and MAX"""
        return random.randint(MIN_CLIP_DURATION, MAX_CLIP_DURATION)
    
    def clean_timestamps(self, text):
        """Clean all types of timestamps from text"""
        # Clean [MM:SS] style timestamps
        text = re.sub(r'\[\d+:\d+\]', '', text)
        # Clean MM:SS style timestamps
        text = re.sub(r'\d+:\d+', '', text)
        # Clean any remaining brackets with numbers
        text = re.sub(r'\[\d+\]', '', text)
        # Clean up extra spaces
        text = re.sub(r'\s+', ' ', text)
        return text.strip()

    def download_youtube_materials(self, video_id):
        """Download transcript and thumbnail for a YouTube video ID"""
        try:
            materials_dir = YOUTUBE_MATERIALS_DIR / video_id
            materials_dir.mkdir(parents=True, exist_ok=True)

            # Download transcript
            transcript_path = materials_dir / f"{video_id}_transcript.txt"
            transcript_json_path = materials_dir / f"{video_id}_transcript.json"

            # Завантажуємо або створюємо оригінальний transcript
            import json
            if not transcript_json_path.exists():
                cprint(f"🎥 Getting transcript for video ID: {video_id}", "cyan")

                # Use the new API
                api = YouTubeTranscriptApi()
                transcript_obj = api.fetch(video_id, languages=['en', 'uk', 'ru', 'auto'])
                transcript = list(transcript_obj)  # Convert to list of snippets

                # Save raw transcript with timestamps for subtitles
                transcript_data = []
                for entry in transcript:
                    transcript_data.append({
                        'text': entry.text.strip(),
                        'start': entry.start,
                        'duration': entry.duration
                    })

                with open(transcript_json_path, 'w') as f:
                    json.dump(transcript_data, f, indent=2, ensure_ascii=False)

                cprint("✨ Transcript downloaded and saved!", "green")
            else:
                cprint("✨ Transcript already exists!", "green")
                # Завантажуємо існуючий оригінальний transcript
                with open(transcript_json_path, 'r', encoding='utf-8') as f:
                    transcript_data = json.load(f)

            # Створюємо full_text для AI аналізу (БЕЗ перекладу - переклад буде для кожного кліпу окремо)
            full_text = []
            for entry in transcript_data:
                text = entry['text'].strip()
                text = self.clean_timestamps(text)
                if text:  # Only add non-empty lines
                    full_text.append(text)

            # Join into a single string and clean up any double spaces
            full_text = ' '.join(full_text)
            full_text = re.sub(r'\s+', ' ', full_text)

            # Save combined text file
            if not transcript_path.exists():
                with open(transcript_path, 'w', encoding='utf-8') as f:
                    f.write(full_text)

            cprint(f"📝 Transcript ready: {len(full_text)} chars", "cyan")
            
            # Download thumbnail
            thumbnail_path = materials_dir / f"{video_id}_thumbnail.jpg"
            if not thumbnail_path.exists():
                cprint("🖼️ Downloading thumbnail...", "cyan")
                thumbnail_url = f"https://img.youtube.com/vi/{video_id}/maxresdefault.jpg"
                import requests
                response = requests.get(thumbnail_url)
                if response.status_code == 200:
                    with open(thumbnail_path, 'wb') as f:
                        f.write(response.content)
                    cprint("✨ Thumbnail downloaded and saved!", "green")
                else:
                    cprint("⚠️ Could not download thumbnail, trying fallback...", "yellow")
                    # Try fallback thumbnail
                    thumbnail_url = f"https://img.youtube.com/vi/{video_id}/hqdefault.jpg"
                    response = requests.get(thumbnail_url)
                    if response.status_code == 200:
                        with open(thumbnail_path, 'wb') as f:
                            f.write(response.content)
                        cprint("✨ Fallback thumbnail downloaded and saved!", "green")
                    else:
                        cprint("❌ Could not download thumbnail", "red")
            else:
                cprint("✨ Thumbnail already exists!", "green")
            
            return full_text
            
        except Exception as e:
            cprint(f"❌ Error downloading YouTube materials: {str(e)}", "red")
            return None

    def generate_voice_intro(self, text, video_id):
        """Generate voice intro from text and save as MP3"""
        try:
            cprint("\n🗣️ Generating voice intro with ElevenLabs...", "cyan")

            # Generate voice using ElevenLabs
            audio_generator = self.elevenlabs_client.text_to_speech.convert(
                voice_id=VOICE_ID,
                text=text,
                model_id="eleven_multilingual_v2"
            )

            # Save to materials directory
            intro_path = YOUTUBE_MATERIALS_DIR / video_id / f"{video_id}_intro.mp3"

            # Write audio data to file
            with open(intro_path, 'wb') as f:
                for chunk in audio_generator:
                    if chunk:
                        f.write(chunk)

            cprint(f"✨ Voice intro saved to: {intro_path}", "green")
            return intro_path

        except Exception as e:
            cprint(f"❌ Error generating voice intro: {str(e)}", "red")
            return None

    def merge_voice_with_clip(self, voice_path, clip_path, output_path, intro_text=None):
        """Merge voice intro with video clip and add subtitles to intro"""
        try:
            cprint("\n🎞️ Merging voice with video...", "cyan")

            # Load the video and voice
            video = VideoFileClip(str(clip_path))
            voice = AudioFileClip(str(voice_path))

            # Get voice duration
            voice_duration = voice.duration

            # Create a subclip of the video for the intro duration using slicing (moviepy 2.x)
            intro_video = video.subclipped(0, voice_duration)

            # Mute the intro portion (moviepy 2.x)
            intro_video = intro_video.with_audio(None)

            # Add subtitles to intro if enabled and text provided
            if intro_text and subtitles_config.SUBTITLES_ON_INTRO:
                cprint("📝 Adding subtitles to intro...", "cyan")
                intro_video = add_intro_subtitles(intro_video, intro_text)

            # Create the rest of the video
            main_video = video.subclipped(voice_duration, video.duration)

            # Combine intro with voice
            intro_with_voice = intro_video.with_audio(voice)

            # Concatenate intro with main video
            from moviepy import concatenate_videoclips
            final_video = concatenate_videoclips([intro_with_voice, main_video])

            # Create temp audio path in TEMP_DIR
            temp_audio_path = TEMP_DIR / 'temp-audio.m4a'

            # Write final video
            final_video.write_videofile(
                str(output_path),
                codec='libx264',
                audio_codec='aac',
                temp_audiofile=str(temp_audio_path),
                remove_temp=True
            )

            # Clean up
            video.close()
            voice.close()
            final_video.close()

            # Extra cleanup of temp file if it still exists
            if temp_audio_path.exists():
                temp_audio_path.unlink()

            cprint(f"✨ Final video saved to: {output_path}", "green")
            return voice_duration  # Return voice duration for subtitle timing

        except Exception as e:
            cprint(f"❌ Error merging voice with video: {str(e)}", "red")
            return None

    def add_subtitles_to_video(self, video_path, transcript_json_path, output_path, clip_start_time=0, clip_end_time=None, intro_duration=0):
        """Add animated subtitles to video using transcript with timestamps"""
        try:
            cprint("\n📝 Adding animated subtitles to video...", "cyan")
            if intro_duration > 0:
                cprint(f"   ⏱️ Intro duration: {intro_duration:.2f}s - субтитри почнуться після інтро", "cyan")

            # Завантажуємо оригінальний transcript
            import json
            with open(transcript_json_path, 'r', encoding='utf-8') as f:
                original_transcript = json.load(f)

            # Якщо переклад увімкнений - перекладаємо ТІЛЬКИ сегмент для цього кліпу
            transcript_to_use = transcript_json_path
            if subtitles_config.ENABLE_TRANSLATION and subtitles_config.TRANSLATION_TARGET_LANGUAGE != 'original':
                cprint(f"   🌐 Translating clip segment to {subtitles_config.TRANSLATION_TARGET_LANGUAGE}...", "cyan")

                # Фільтруємо тільки сегменти що входять в timerange кліпу
                clip_segments = []
                for entry in original_transcript:
                    segment_start = entry['start']
                    segment_end = entry['start'] + entry['duration']

                    # Якщо сегмент перетинається з кліпом
                    if clip_end_time is None or (segment_start < clip_end_time and segment_end > clip_start_time):
                        clip_segments.append(entry)

                cprint(f"   📝 Clip segments to translate: {len(clip_segments)}", "cyan")

                if clip_segments:
                    # Перекладаємо тільки ці сегменти
                    source_lang = 'auto' if subtitles_config.AUTO_DETECT_SOURCE_LANGUAGE else 'en'

                    translated_segments = translate_transcript(
                        clip_segments,
                        target_lang=subtitles_config.TRANSLATION_TARGET_LANGUAGE,
                        source_lang=source_lang,
                        model_type=subtitles_config.TRANSLATION_MODEL
                    )

                    # Зберігаємо як тимчасовий файл
                    temp_transcript_path = TEMP_DIR / f"temp_translated_{Path(video_path).stem}.json"
                    with open(temp_transcript_path, 'w', encoding='utf-8') as f:
                        json.dump(translated_segments, f, ensure_ascii=False, indent=2)

                    transcript_to_use = temp_transcript_path
                    cprint(f"   ✅ Clip translation complete!", "green")

            # Load video
            video = VideoFileClip(str(video_path))

            # Add animated subtitles using new module
            final_video = add_animated_subtitles(
                video,
                transcript_to_use,
                clip_start_time,
                intro_duration=intro_duration
            )

            if final_video:
                # Write final video
                temp_audio_path = TEMP_DIR / 'temp-audio-subs.m4a'
                final_video.write_videofile(
                    str(output_path),
                    codec='libx264',
                    audio_codec='aac',
                    temp_audiofile=str(temp_audio_path),
                    remove_temp=True
                )

                # Clean up
                video.close()
                final_video.close()

                if temp_audio_path.exists():
                    temp_audio_path.unlink()

                # Cleanup temp translated transcript if exists
                if transcript_to_use != transcript_json_path and Path(transcript_to_use).exists():
                    Path(transcript_to_use).unlink()

                cprint(f"✨ Video with animated subtitles saved to: {output_path}", "green")
                return True
            else:
                cprint("⚠️ No subtitles added, saving without subtitles", "yellow")
                # Just copy the video if no subtitles
                import shutil
                shutil.copy(str(video_path), str(output_path))
                video.close()
                return True

        except Exception as e:
            cprint(f"❌ Error adding subtitles: {str(e)}", "red")
            import traceback
            traceback.print_exc()
            # Fallback: copy video without subtitles
            try:
                import shutil
                shutil.copy(str(video_path), str(output_path))
                cprint("⚠️ Saved video without subtitles as fallback", "yellow")
                return True
            except:
                return False

    def generate_thumbnail_for_clip(self, video_path, transcript_segment: str, clip_number: int, original_video_path=None, clip_start_time=None):
        """
        Генерує thumbnail для кліпу з AI текстом

        Args:
            video_path: Шлях до фінального відео (з субтитрами)
            transcript_segment: Сегмент транскрипту
            clip_number: Номер кліпу
            original_video_path: Шлях до ОРИГІНАЛЬНОГО відео БЕЗ субтитрів
            clip_start_time: Час початку кліпу (для витягу кадру з оригіналу)
        """
        try:
            from subtitles_config import ENABLE_THUMBNAIL_GENERATION
            if not ENABLE_THUMBNAIL_GENERATION:
                return None

            cprint("\n🖼️ Generating viral thumbnail...", "cyan")

            from thumbnail_generator import ThumbnailGenerator
            from thumbnail_ai_text import generate_viral_thumbnail_text

            # Визначаємо мову для thumbnail тексту
            thumbnail_lang = 'en'  # За замовчуванням англійська
            if subtitles_config.ENABLE_TRANSLATION and subtitles_config.TRANSLATION_TARGET_LANGUAGE != 'original':
                thumbnail_lang = subtitles_config.TRANSLATION_TARGET_LANGUAGE

            viral_text = generate_viral_thumbnail_text(
                content=transcript_segment[:500],
                platform='youtube_shorts',
                style='shocking',
                lang=thumbnail_lang,
                max_length=35
            )

            cprint(f"   💬 AI Text: {viral_text}", "yellow")

            gen = ThumbnailGenerator()

            # Якщо є оригінальне відео - беремо кадр з нього (БЕЗ субтитрів)
            if original_video_path and clip_start_time is not None:
                frame = gen.extract_frame_from_video(str(original_video_path), timestamp=clip_start_time + 2)  # +2s від початку кліпу
            else:
                # Fallback - беремо з фінального відео (може мати субтитри)
                frame = gen.extract_frame_from_video(str(video_path), timestamp=None)
            thumbnail = gen.create_thumbnail(
                image=frame,
                text=viral_text,
                platform='youtube_shorts',
                template='explosive'
            )

            thumbnail_path = video_path.parent / f"{video_path.stem}_thumbnail.jpg"
            gen.save_thumbnail(thumbnail, str(thumbnail_path))

            cprint(f"   ✅ Thumbnail: {thumbnail_path.name}", "green")
            return thumbnail_path

        except Exception as e:
            cprint(f"   ⚠️ Thumbnail failed: {e}", "yellow")
            return None

    def add_background_music_to_clip(self, video_path, transcript_segment=""):
        """
        Додає фонову музику на основі sentiment аналізу

        Args:
            video_path: Шлях до відео
            transcript_segment: Текст транскрипту для аналізу настрою
        """
        try:
            from subtitles_config import ENABLE_BACKGROUND_MUSIC, BACKGROUND_MUSIC_MODE, BACKGROUND_MUSIC_VOLUME
            if not ENABLE_BACKGROUND_MUSIC or BACKGROUND_MUSIC_MODE == 'off':
                return None

            cprint("\n🎵 Adding background music...", "cyan")

            from music_manager import MusicManager
            from moviepy import VideoFileClip, AudioFileClip, CompositeAudioClip

            manager = MusicManager()

            # Визначаємо mood на основі режиму
            if BACKGROUND_MUSIC_MODE == 'auto' and transcript_segment:
                # Автоматичний аналіз sentiment
                try:
                    from sentiment_analyzer import SentimentAnalyzer
                    analyzer = SentimentAnalyzer()

                    # Аналізуємо текст
                    sentiment = analyzer.analyze_text_sentiment(transcript_segment)

                    # Конвертуємо в mood_data для music_manager
                    mood_data = {
                        'dominant_emotion': sentiment.get('dominant_emotion', 'neutral'),
                        'overall_sentiment': sentiment.get('overall_sentiment', 'neutral'),
                        'avg_virality_score': sentiment.get('engagement_score', 5.0),
                        'top_keywords': sentiment.get('keywords', [])
                    }

                    cprint(f"   📊 Sentiment: {mood_data['dominant_emotion']} (score: {mood_data['avg_virality_score']})", "yellow")

                except Exception as e:
                    cprint(f"   ⚠️  Sentiment analysis failed: {e}, using default", "yellow")
                    mood_data = {'dominant_emotion': 'excitement', 'avg_virality_score': 8.0, 'top_keywords': []}

            elif BACKGROUND_MUSIC_MODE in ['upbeat', 'chill', 'epic', 'funny']:
                # Ручний вибір категорії через конфіг
                mood_mapping = {
                    'upbeat': {'dominant_emotion': 'excitement', 'avg_virality_score': 8},
                    'chill': {'dominant_emotion': 'neutral', 'avg_virality_score': 5},
                    'epic': {'dominant_emotion': 'fear', 'avg_virality_score': 7},
                    'funny': {'dominant_emotion': 'joy', 'top_keywords': ['funny']}
                }
                mood_data = mood_mapping.get(BACKGROUND_MUSIC_MODE, mood_mapping['upbeat'])
                cprint(f"   ⚙️  Manual mode: {BACKGROUND_MUSIC_MODE}", "yellow")

            else:
                # Fallback на excitement
                mood_data = {'dominant_emotion': 'excitement', 'avg_virality_score': 8.0, 'top_keywords': []}

            music_track = manager.select_track_by_mood(mood_data)

            if not music_track or not Path(music_track).exists():
                cprint("   ⚠️ No music", "yellow")
                return None

            cprint(f"   🎵 {Path(music_track).name}", "green")

            video = VideoFileClip(str(video_path))
            music = AudioFileClip(music_track).with_duration(video.duration).with_volume_scaled(BACKGROUND_MUSIC_VOLUME)

            final_audio = CompositeAudioClip([video.audio, music]) if video.audio else music
            video = video.with_audio(final_audio)

            temp_path = video_path.parent / f"{video_path.stem}_temp.mp4"
            video.write_videofile(str(temp_path), codec='libx264', audio_codec='aac', preset='fast', logger=None)

            import shutil
            shutil.move(str(temp_path), str(video_path))

            cprint(f"   ✅ Music added!", "green")
            return video_path

        except Exception as e:
            cprint(f"   ⚠️ Music failed: {e}", "yellow")
            return None

    def run(self):
        """Main processing loop"""
        mode_name = "📱 YouTube Shorts" if SHORTS_MODE else "🎬 Regular Clips"
        format_info = f"{TARGET_WIDTH}x{TARGET_HEIGHT} (9:16)" if SHORTS_MODE else "Original format"

        cprint(f"\n🎬 Moon Dev's Clips Agent starting... {mode_name}", "cyan")
        cprint(f"⚙️ Min clip duration: {MIN_CLIP_DURATION}s", "cyan")
        cprint(f"⚙️ Max clip duration: {MAX_CLIP_DURATION}s", "cyan")
        cprint(f"⚙️ Video format: {format_info}", "cyan")
        
        while True:
            try:
                video_files = self._get_video_files()
                
                if not video_files:
                    cprint("😴 No videos found, sleeping for 10 seconds...", "yellow")
                    time.sleep(10)
                    continue
                
                for video_path in video_files:
                    cprint(f"\n🎥 Processing video: {video_path.name}", "cyan")
                    
                    # Get video ID from filename
                    video_id = video_path.stem
                    
                    if PROCESS_YOUTUBE:
                        # Download transcript and thumbnail
                        full_transcript = self.download_youtube_materials(video_id)
                        if not full_transcript:
                            cprint("⚠️ Could not get YouTube materials, skipping AI analysis", "yellow")
                    
                    # Get video duration
                    duration = self._get_video_duration(video_path)
                    if not duration:
                        cprint("❌ Could not get video duration", "red")
                        continue
                    
                    cprint(f"⏱️ Video duration: {duration:.2f} seconds", "cyan")

                    # Select clip boundaries using AI or random selection
                    if USE_AI_CLIP_SELECTION and PROCESS_YOUTUBE and full_transcript:
                        # Convert transcript to text for AI analysis
                        if isinstance(full_transcript, list):
                            full_transcript_text = ' '.join([entry.get('text', '') for entry in full_transcript])
                        else:
                            full_transcript_text = str(full_transcript)

                        # Use AI to select viral moments
                        clip_boundaries = self.select_viral_moments(
                            full_transcript_text=full_transcript_text,
                            duration=duration,
                            max_clips=2  # Тільки 2 кліпи для швидкого тесту
                        )
                    else:
                        # Fallback to random selection
                        cprint("📌 Using random clip selection", "yellow")
                        clip_boundaries = self._get_random_clip_boundaries(duration, max_clips=2)

                    cprint(f"📊 Will create {len(clip_boundaries)} clips", "cyan")

                    # Display clip info if available
                    for idx, clip in enumerate(clip_boundaries, 1):
                        if clip.get('title'):
                            cprint(f"  {idx}. {clip['title']} (score: {clip.get('score', 0)})", "green")
                    
                    # Process each clip
                    for i, clip in enumerate(clip_boundaries, 1):
                        cprint(f"\n✂️ Processing clip {i}/{len(clip_boundaries)}...", "cyan")
                        cprint(f"⏱️ Time range: {clip['start_time']:.1f}s to {clip['end_time']:.1f}s", "cyan")
                        
                        # Create initial clip
                        temp_clip_path = TEMP_DIR / f"{video_id}_clip_{i}_temp.mp4"
                        output_path = OUTPUT_DIR / f"{video_id}_clip_{i}.mp4"
                        
                        if PROCESS_YOUTUBE and full_transcript:
                            # Get transcript segment for this clip
                            transcript_segment = self.get_transcript_segment(
                                full_transcript,
                                clip['start_percent'],
                                clip['end_percent']
                            )

                            if transcript_segment:
                                cprint(f"📜 Transcript segment length: {len(transcript_segment)} chars", "cyan")

                                # Debug print the transcript segment
                                cprint("\n=== Start Transcript Segment ===", "yellow")
                                cprint(transcript_segment[:500] + "..." if len(transcript_segment) > 500 else transcript_segment, "yellow")
                                cprint("=== End Transcript Segment ===\n", "yellow")

                                # Analyze with AI
                                cprint("\n🧠 Analyzing clip content with AI...", "green")
                                analysis = self.analyze_transcript(transcript_segment)

                                if analysis and ENABLE_VOICE_INTRO:
                                    # Generate voice intro
                                    voice_path = self.generate_voice_intro(analysis, video_id)

                                    if voice_path:
                                        # Create initial clip
                                        if self._split_video_ffmpeg(video_path, clip['start_time'], clip['end_time'], temp_clip_path):
                                            # Merge voice with clip (returns voice_duration for subtitle timing)
                                            voice_duration = self.merge_voice_with_clip(voice_path, temp_clip_path, output_path, intro_text=analysis)

                                            if voice_duration:
                                                cprint(f"✨ Created clip {i} with voice intro ({voice_duration:.2f}s): {output_path.name}", "green")

                                                # Add subtitles if enabled
                                                if ADD_SUBTITLES:
                                                    transcript_json_path = YOUTUBE_MATERIALS_DIR / video_id / f"{video_id}_transcript.json"
                                                    if transcript_json_path.exists():
                                                        temp_subs_path = TEMP_DIR / f"{video_id}_clip_{i}_with_subs.mp4"
                                                        # Pass intro_duration so subtitles start after the voice intro
                                                        if self.add_subtitles_to_video(output_path, transcript_json_path, temp_subs_path, clip['start_time'], clip['end_time'], intro_duration=voice_duration):
                                                            # Replace output with subtitled version
                                                            import shutil
                                                            shutil.move(str(temp_subs_path), str(output_path))
                                                            cprint(f"✨ Added subtitles to clip {i}", "green")

                                                            # Генеруємо thumbnail з AI текстом (з оригінального відео БЕЗ субтитрів)
                                                            self.generate_thumbnail_for_clip(output_path, transcript_segment, i,
                                                                                            original_video_path=video_path,
                                                                                            clip_start_time=clip['start_time'])

                                                            # Додаємо background music з динамічним sentiment
                                                            self.add_background_music_to_clip(output_path, transcript_segment)

                                            else:
                                                cprint(f"❌ Failed to merge voice with clip {i}", "red")
                                        else:
                                            cprint(f"❌ Failed to create initial clip {i}", "red")
                                    else:
                                        cprint(f"❌ Failed to generate voice intro for clip {i}", "red")
                                else:
                                    # Create clip without voice intro (only subtitles)
                                    cprint("📹 Creating clip without voice intro (ENABLE_VOICE_INTRO=False)...", "cyan")
                                    if self._split_video_ffmpeg(video_path, clip['start_time'], clip['end_time'], output_path):
                                        cprint(f"✨ Created clip {i}: {output_path.name}", "green")

                                        # Add AI-generated hook as subtitle overlay (перші 2-3 секунди)
                                        if analysis and subtitles_config.ENABLE_HOOK_SUBTITLE:
                                            cprint("🎯 Adding hook subtitle overlay...", "cyan")
                                            try:
                                                video = VideoFileClip(str(output_path))
                                                video_with_hook = add_hook_subtitle_overlay(video, analysis)

                                                # Зберігаємо відео з hook
                                                temp_hook_path = TEMP_DIR / f"{video_id}_clip_{i}_with_hook.mp4"
                                                video_with_hook.write_videofile(
                                                    str(temp_hook_path),
                                                    codec='libx264',
                                                    audio_codec='aac',
                                                    preset='fast',
                                                    logger=None
                                                )

                                                video.close()
                                                video_with_hook.close()

                                                # Замінюємо оригінальний файл
                                                import shutil
                                                shutil.move(str(temp_hook_path), str(output_path))
                                                cprint(f"✅ Hook subtitle added ({subtitles_config.HOOK_DISPLAY_DURATION}s)", "green")
                                            except Exception as e:
                                                cprint(f"⚠️ Failed to add hook subtitle: {e}", "yellow")

                                        # Add subtitles if enabled (no intro, so intro_duration=0)
                                        if ADD_SUBTITLES:
                                            transcript_json_path = YOUTUBE_MATERIALS_DIR / video_id / f"{video_id}_transcript.json"
                                            if transcript_json_path.exists():
                                                temp_subs_path = TEMP_DIR / f"{video_id}_clip_{i}_with_subs.mp4"
                                                if self.add_subtitles_to_video(output_path, transcript_json_path, temp_subs_path, clip['start_time'], clip['end_time'], intro_duration=0):
                                                    import shutil
                                                    shutil.move(str(temp_subs_path), str(output_path))
                                                    cprint(f"✨ Added subtitles to clip {i}", "green")

                                                    # Генеруємо thumbnail з AI текстом (з оригінального відео БЕЗ субтитрів)
                                                    self.generate_thumbnail_for_clip(output_path, transcript_segment, i,
                                                                                    original_video_path=video_path,
                                                                                    clip_start_time=clip['start_time'])

                                                    # Додаємо background music з динамічним sentiment
                                                    self.add_background_music_to_clip(output_path, transcript_segment)

                                    else:
                                        cprint(f"❌ Failed to create clip {i}", "red")
                        else:
                            # Simple mode - just create clips without AI processing
                            cprint("📹 Creating clip without AI processing...", "cyan")
                            if self._split_video_ffmpeg(video_path, clip['start_time'], clip['end_time'], output_path):
                                cprint(f"✨ Created clip {i}: {output_path.name}", "green")

                                # Add subtitles if enabled and transcript exists
                                if ADD_SUBTITLES and PROCESS_YOUTUBE:
                                    transcript_json_path = YOUTUBE_MATERIALS_DIR / video_id / f"{video_id}_transcript.json"
                                    if transcript_json_path.exists():
                                        temp_subs_path = TEMP_DIR / f"{video_id}_clip_{i}_with_subs.mp4"
                                        if self.add_subtitles_to_video(output_path, transcript_json_path, temp_subs_path, clip['start_time'], clip['end_time']):
                                            # Replace output with subtitled version
                                            import shutil
                                            shutil.move(str(temp_subs_path), str(output_path))
                                            cprint(f"✨ Added subtitles to clip {i}", "green")

                                            # Генеруємо thumbnail з AI текстом (з оригінального відео БЕЗ субтитрів)
                                            transcript_segment = clip.get('content', '')
                                            self.generate_thumbnail_for_clip(output_path, transcript_segment, i,
                                                                            original_video_path=video_path,
                                                                            clip_start_time=clip['start_time'])

                                            # Додаємо background music з динамічним sentiment
                                            self.add_background_music_to_clip(output_path, transcript_segment)

                            else:
                                cprint(f"❌ Failed to create clip {i}", "red")

                        # Clean up temp files
                        if temp_clip_path.exists():
                            temp_clip_path.unlink()
                    
                    cprint(f"\n✅ Finished processing {video_path.name}!", "green")

                    # Move processed video out of input directory to prevent reprocessing
                    try:
                        video_path.unlink()
                        cprint(f"🗑️ Removed processed video: {video_path.name}", "yellow")
                    except Exception as e:
                        cprint(f"⚠️ Could not remove video: {str(e)}", "yellow")
                    
            except KeyboardInterrupt:
                cprint("\n👋 Clips Agent shutting down gracefully...", "yellow")
                if TEMP_DIR.exists():
                    shutil.rmtree(TEMP_DIR)
                break
            except Exception as e:
                cprint(f"❌ Error in main loop: {str(e)}", "red")
                time.sleep(5)

    def get_transcript_segment(self, transcript, start_percent, end_percent):
        """Extract segment of transcript based on percentage of video duration"""
        try:
            # Clean any remaining timestamps from the transcript
            cleaned_transcript = self.clean_timestamps(transcript)
            
            # Split transcript into words
            words = cleaned_transcript.split()
            
            # Calculate word indices based on percentages
            start_idx = int(len(words) * start_percent)
            end_idx = int(len(words) * end_percent)
            
            # Get segment words
            segment_words = words[start_idx:end_idx]
            
            # Join back into text
            segment = ' '.join(segment_words)
            
            # Debug info
            cprint(f"\n📊 Transcript Segment Stats:", "cyan")
            cprint(f"  ├─ Total words: {len(words)}", "cyan")
            cprint(f"  ├─ Segment words: {len(segment_words)}", "cyan")
            cprint(f"  └─ Final length: {len(segment)} chars", "cyan")
            
            return segment
            
        except Exception as e:
            cprint(f"❌ Error getting transcript segment: {str(e)}", "red")
            return None

    def analyze_transcript(self, transcript):
        """Analyze transcript using AI"""
        try:
            # Transcript is already cleaned by get_transcript_segment
            # No need for additional cleaning
            cleaned_transcript = transcript.strip()

            cprint("\n🎬 Input Transcript:", "magenta")
            cprint("═" * 100, "magenta")
            cprint(cleaned_transcript, "white")
            cprint("═" * 100, "magenta")
            
            cprint(f"\n🧠 Analyzing transcript with {MODEL_TYPE.upper()} ({MODEL_NAME})...", "cyan")

            # Format prompt with transcript first
            formatted_prompt = TRANSCRIPT_PROMPT.format(transcript=cleaned_transcript)

            # For AI models (Gemini or Claude), we handle the response directly
            if MODEL_TYPE in ["gemini", "claude"]:
                response = self.model.generate_response(
                    system_prompt="You are a helpful video intro writer. Write clear, informative introductions.",
                    user_content=formatted_prompt,
                    temperature=0.7
                )
                if response:
                    # Clean the response (Gemini returns clean text)
                    content = response.strip()
                    # Remove quotes if present
                    if content.startswith('"') and content.endswith('"'):
                        content = content[1:-1]
                    
                    # Verify response length
                    sentences = [s.strip() for s in content.replace('"','').split('.') if s.strip()]
                    if len(sentences) > MAX_SENTENCES:
                        cprint(f"\n⚠️ Response too long ({len(sentences)} sentences) - retrying...", "yellow")
                        max_retries = 3
                        retry_count = 0
                        
                        while len(sentences) > MAX_SENTENCES and retry_count < max_retries:
                            retry_count += 1
                            cprint(f"🔄 Retry attempt {retry_count}/{max_retries}...", "yellow")
                            
                            # Use the same prompt but with a new temperature
                            response = self.model.generate_response(
                                system_prompt="You are a helpful video intro writer. Write clear, informative introductions.",
                                user_content=formatted_prompt,
                                temperature=0.7 + (retry_count * 0.1)  # Increase temperature slightly each retry
                            )
                            
                            if response:
                                if '"' in response:
                                    content = response[response.find('"'):response.rfind('"')+1]
                                else:
                                    content = f'"{response.strip()}"'
                                sentences = [s.strip() for s in content.replace('"','').split('.') if s.strip()]
                                
                                if len(sentences) <= MAX_SENTENCES:
                                    cprint("✨ Got a good response!", "green")
                                    break
                        
                        if len(sentences) > MAX_SENTENCES:
                            cprint(f"⚠️ Still got {len(sentences)} sentences after {max_retries} retries. Using best attempt.", "yellow")
                    
                    cprint("\n🎙️ AI Response:", "green")
                    cprint("═" * 100, "green")
                    cprint(content, "cyan", attrs=['bold'])
                    cprint("═" * 100, "green")
                    
                    return content
            else:
                # For other models, use the standard generate_response
                response = self.model.generate_response(
                    system_prompt="You are Moon Dev's Hype AI. You write short, exciting video intros.",
                    user_content=formatted_prompt
                )
                
                if response and hasattr(response, 'content') and response.content:
                    content = response.content
                    cprint("\n🎙️ AI Response:", "green")
                    cprint("═" * 100, "green")
                    cprint(content, "cyan", attrs=['bold'])
                    cprint("═" * 100, "green")
                    return content
                elif isinstance(response, str):
                    content = response
                    cprint("\n🎙️ AI Response:", "green")
                    cprint("═" * 100, "green")
                    cprint(content, "cyan", attrs=['bold'])
                    cprint("═" * 100, "green")
                    return content
            
            cprint("❌ No valid response from AI model", "red")
            return None
                
        except Exception as e:
            cprint(f"❌ Error analyzing transcript: {str(e)}", "red")
            if hasattr(e, '__traceback__'):
                import traceback
                cprint(f"Traceback:\n{traceback.format_exc()}", "red")
            return None

if __name__ == "__main__":
    try:
        agent = ClipsAgent()
        agent.run()
    except KeyboardInterrupt:
        cprint("\n👋 Clips Agent shutting down gracefully...", "yellow")
        # Clean up temp directory
        if TEMP_DIR.exists():
            shutil.rmtree(TEMP_DIR)
    except Exception as e:
        cprint(f"\n❌ Fatal error: {str(e)}", "red")
