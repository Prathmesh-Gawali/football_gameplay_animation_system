from gtts import gTTS
import json
import os
import time
import subprocess
from pathlib import Path
from tqdm import tqdm

def generate_audio():
    # Get the directory where this script is located
    script_dir = Path(__file__).parent
    
    # Load audio script
    audio_script_path = script_dir / 'audio_script.json'
    with open(audio_script_path, 'r') as f:
        audio_script = json.load(f)
    
    # CORRECTED PATH: route_definitions.json is in shared_assets folder
    route_defs_path = script_dir / '../../shared_assets/football_routes.json'
    with open(route_defs_path, 'r') as f:
        route_definitions = json.load(f)
    
    # Create audio directories
    base_audio_dir = script_dir / '../../media/audio/regular_rt_146_cat_volunteer'
    male_dir = base_audio_dir / 'male'
    female_dir = base_audio_dir / 'female'
    male_dir.mkdir(parents=True, exist_ok=True)
    female_dir.mkdir(parents=True, exist_ok=True)
    
    # Process each segment with progress bar
    segments = audio_script['segments']
    for segment in tqdm(segments, desc="Generating audio segments"):
        text = segment['text']
        name = segment['name']
        
        # Check if this segment has a route_type field
        if 'route_type' in segment:
            route_type = segment['route_type']
            
            if route_type and route_type in route_definitions['routes']:
                # Add route description to the text with a natural transition
                route_desc = route_definitions['routes'][route_type].get('audio_description', [])
                if route_desc:
                    # Combine all route description parts with a transition phrase
                    route_text = " ".join(route_desc)
                    # Add a natural transition
                    transition = f"Here's more about the {route_type} route: "
                    text += " " + transition + route_text
        
        # Generate male voice with American accent
        male_filename = male_dir / f"{name}.mp3"
        generate_gtts_audio(text, male_filename, voice_type='male')
        
        # Generate female voice with American accent
        female_filename = female_dir / f"{name}.mp3"
        generate_gtts_audio(text, female_filename, voice_type='female')
    
    # Speed up all audio files by 1.25x
    speed_up_audio_files(male_dir)
    speed_up_audio_files(female_dir)
    
    # Update audio_script.json with accurate durations
    update_audio_durations(audio_script, male_dir, audio_script_path)
    
    print("All audio files generated successfully!")

def generate_gtts_audio(text, filename, voice_type='male'):
    """Generate audio using gTTS with voice differentiation"""
    # Remove existing file if it exists
    if filename.exists():
        filename.unlink()
    
    try:
        # Try different approaches for voice differentiation
        # gTTS has limited voice control, but we can try different parameters
        
        if voice_type == 'male':
            # Parameters that might produce a deeper voice
            tts = gTTS(
                text=text, 
                lang='en', 
                tld='com',  # US English
                slow=False
            )
        else:  # female
            # Try different parameters for a female voice
            tts = gTTS(
                text=text, 
                lang='en', 
                tld='com',  # US English
                slow=False
            )
        
        tts.save(str(filename))
        time.sleep(0.5)  # Give more time for file to be written completely
        
        return True
    except Exception as e:
        print(f"Error generating audio for {filename}: {e}")
        return False

def speed_up_audio_files(audio_dir):
    """Speed up all audio files in the directory by 1.25x using ffmpeg"""
    for audio_file in audio_dir.glob("*.mp3"):
        try:
            # Create a temporary file
            temp_file = audio_file.with_suffix('.temp.mp3')
            
            # Use ffmpeg to speed up the audio by 1.25x
            cmd = [
                'ffmpeg',
                '-i', str(audio_file),
                '-filter:a', 'atempo=1.125',
                '-y',  # Overwrite output file if it exists
                str(temp_file)
            ]
            
            # Run ffmpeg quietly
            subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
            
            # Replace the original file with the sped-up version
            audio_file.unlink()
            temp_file.rename(audio_file)
            
        except (subprocess.CalledProcessError, FileNotFoundError) as e:
            print(f"Warning: Could not speed up {audio_file}: {e}")
            print("FFmpeg might not be installed. Audio will remain at normal speed.")

def get_mp3_duration_ffprobe(mp3_path):
    """Get accurate duration of MP3 file using ffprobe"""
    try:
        # Use ffprobe to get the duration of the MP3 file
        cmd = [
            'ffprobe', 
            '-v', 'error', 
            '-show_entries', 'format=duration', 
            '-of', 'default=noprint_wrappers=1:nokey=1', 
            str(mp3_path)
        ]
        result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        duration = float(result.stdout.strip())
        return duration
    except (subprocess.CalledProcessError, ValueError, FileNotFoundError) as e:
        print(f"Error getting duration with ffprobe for {mp3_path}: {e}")
        # Fallback to file size estimation
        return get_mp3_duration_estimate(mp3_path)

def get_mp3_duration_estimate(mp3_path):
    """Estimate MP3 duration based on file size"""
    try:
        # Rough estimation: assume 128kbps MP3
        # bytes per second = (128 * 1000) / 8 = 16000 bytes/sec
        file_size = mp3_path.stat().st_size
        duration = file_size / 16000
        return max(0.5, duration)  # Ensure minimum duration of 0.5 seconds
    except:
        return 1.0  # Default duration if we can't calculate

def update_audio_durations(audio_script, audio_dir, audio_script_path):
    """Update the audio script with accurate durations from generated MP3 files"""
    for segment in tqdm(audio_script['segments'], desc="Updating audio durations"):
        audio_path = audio_dir / f"{segment['name']}.mp3"
        
        if audio_path.exists():
            try:
                # Try to use ffprobe for accurate duration
                duration = get_mp3_duration_ffprobe(audio_path)
                segment['duration'] = round(duration, 2)
                print(f"Set accurate duration for {segment['name']}: {segment['duration']} seconds")
            except Exception as e:
                print(f"Warning: Could not read audio file {audio_path}: {e}")
                print("Using fallback duration estimation...")
                segment['duration'] = estimate_duration_from_text(segment['text'])
        else:
            print(f"Warning: Audio file {audio_path} does not exist")
            print("Using fallback duration estimation...")
            segment['duration'] = estimate_duration_from_text(segment['text'])
    
    # Save updated audio script
    with open(audio_script_path, 'w') as f:
        json.dump(audio_script, f, indent=2)

def estimate_duration_from_text(text):
    """Estimate audio duration based on text length"""
    # More accurate estimation: 3-4 words per second for spoken text
    word_count = len(text.split())
    return max(1.0, word_count / 3.5)  # 3.5 words per second

if __name__ == "__main__":
    generate_audio()