# Football Gameplay Animation System

This project provides a system to create, edit, and animate football formations with integrated audio and video playback.  

---

## Virtual Environment Setup

The system requires two separate virtual environments:  

### 1. `manimations`
```bash
python3 -m venv ~/manimations/manimations && \
source ~/manimations/manimations/bin/activate && \
pip install --upgrade pip setuptools wheel && \
pip install manim[opengl] numpy scipy pillow tqdm
2. .venv
bash
Copy code
python3 -m venv /Users/prathmeshgawali/manimations/.venv && \
source /Users/prathmeshgawali/manimations/.venv/bin/activate && \
pip install --upgrade pip setuptools wheel && \
pip install manim[opengl] numpy scipy pillow tqdm matplotlib pandas rich networkx moderngl moderngl-window pycairo pyglm pyarrow streamlit gtts srt watchdog
Steps to Run and Understand the System
1. Formation Scripts
Inside the formations folder, you will find various folders, each containing scripts for different formations.
To create a new formation:

Copy one of the existing folders.

Rename it to match the new formation name (use underscores between words).

2. Formation Editor
Navigate to the formation_editor folder. Inside, you will find app.py. Run it as follows:

bash
Copy code
source .venv/bin/activate 
pip install -r formation_editor/requirements.txt
streamlit run formation_editor/app.py
This will launch the formation editor.

Create your formation.

Ensure player labels and routes are correct.

Save the formation with the correct name.

At this point, you will have the coordinates ready.

3. Audio Creation
Each formation includes an audio_script.json file.

Write your own narration (recommended).

Save the audio files.

Run the audio generation script for the formation:

bash
Copy code
python formations/<formation-folder-name>/generate_audio.py
4. Animating the Play
To animate the play:

Rename the target script file to follow the format:

php-template
Copy code
animate_play_<formation-name>.py
Update the following sections in the code:

Class Name:

python
Copy code
class <formation-name>(Scene):
Audio Path:

python
Copy code
audio_path = os.path.join(
    os.path.dirname(__file__), 
    '..', '..', 'media', 'audio', <formation-name>, 'male',
    f"{segment_name}.mp3"
)
Formation Text:

python
Copy code
formation_text = Text("<formation-name>", font_size=36, color=YELLOW)
Formation Details (adjust if needed):

python
Copy code
formation_details = Text(
    "2 WR, 1 TE, 1 RB, 1 FB | Strength: Right | Volunteer Variation",
    font_size=24,
    color=WHITE
)
Save the file and run the animation:

bash
Copy code
source manimations/bin/activate
manim -pql formations/<formation-folder-name>/animate_play_<formation-name>.py <Class-name>
The output video will be saved in:

bash
Copy code
/manimations/media/videos
Verification
Check the generated video in the media folder. If the animation and audio sync correctly with the formation, the setup is complete.

Support
For further details or any issues, contact:
Prathmesh Gawali
Email: prathmeshg@gmail.com

vbnet
Copy code

Do you want me to also add a **Project Structure** section (showing folders like `formations/`, `formation_editor/`, `media/`, etc.) to make the README more complete?