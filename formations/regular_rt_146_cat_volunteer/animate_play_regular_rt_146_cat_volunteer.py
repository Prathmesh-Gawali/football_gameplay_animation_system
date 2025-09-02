from manim import *
import json
import os
import numpy as np
import time
import cv2  # Required for VideoMobject
from PIL import Image, ImageOps  # Required for image operations
from dataclasses import dataclass

# Custom VideoMobject class for embedding videos - FIXED VERSION
@dataclass
class VideoStatus:
    time: float = 0
    videoObject: cv2.VideoCapture = None
    
    def __deepcopy__(self, memo):
        return self

class VideoMobject(ImageMobject):
    def __init__(self, filename=None, imageops=None, speed=1.0, loop=False, **kwargs):
        self.filename = filename
        self.imageops = imageops
        self.speed = speed
        self.loop = loop
        self.status = VideoStatus()
        
        # Initialize with a placeholder image first to satisfy ImageMobject requirements
        placeholder_array = np.zeros((100, 100, 4), dtype=np.uint8)
        placeholder_array[:, :, 3] = 255  # Fully opaque
        super().__init__(placeholder_array, **kwargs)
        
        # Initialize video capture
        self.status.videoObject = cv2.VideoCapture(filename)
        if not self.status.videoObject.isOpened():
            print(f"Error: Could not open video file {filename}")
            return
            
        # Read first frame to initialize the image
        self.status.videoObject.set(cv2.CAP_PROP_POS_FRAMES, 0)
        ret, frame = self.status.videoObject.read()
        
        if ret:
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(frame)
            if imageops is not None:
                img = imageops(img)
            
            # Convert to RGBA if needed
            if img.mode != 'RGBA':
                img = img.convert('RGBA')
            
            # Update the pixel array with the actual video frame
            self.pixel_array = np.array(img)
            self.add_updater(self.videoUpdater)
        else:
            print(f"Error: Could not read first frame from video file {filename}")

    def videoUpdater(self, mobj, dt):
        if dt == 0:
            return
        status = self.status
        status.time += 1000 * dt * mobj.speed
        self.status.videoObject.set(cv2.CAP_PROP_POS_MSEC, status.time)
        ret, frame = self.status.videoObject.read()
        
        if not ret and self.loop:
            status.time = 0
            self.status.videoObject.set(cv2.CAP_PROP_POS_MSEC, status.time)
            ret, frame = self.status.videoObject.read()
            
        if ret:
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(frame)
            if mobj.imageops is not None:
                img = mobj.imageops(img)
            
            # Convert to RGBA if needed
            if img.mode != 'RGBA':
                img = img.convert('RGBA')
            
            mobj.pixel_array = np.array(img)

class Regular_rt_146_cat_volunteer(Scene):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.audio_durations = {}
        self.yard_to_point = None
        
        # Load animation data with correct path
        animation_data_path = os.path.join(os.path.dirname(__file__), 'animation_data.json')
        with open(animation_data_path, 'r') as f:
            self.animation_data = json.load(f)
    
    def construct(self):
        self.preload_audio_durations()
        field, yard_scale, yard_to_point = self.setup_field()
        self.yard_to_point = yard_to_point
        self.yard_scale = yard_scale
        players = self.setup_players(yard_to_point, yard_scale)
        
        # Play each segment in sequence matching the audio script
        self.play_segment("formation_intro", players, field)
        self.play_segment("snap", players)
        self.play_segment("protection", players)
        self.play_segment("te_route", players)
        self.play_segment("wr_z_route", players)
        self.play_segment("wr_x_route", players)
        self.play_segment("fb_route", players)
        self.play_segment("rb_route", players)
        self.play_segment("qb_read_z", players)
        self.play_segment("qb_read_te", players)
        self.play_segment("qb_read_x", players)
        self.play_segment("qb_read_fb", players)
        self.play_segment("qb_read_rb", players)
        self.play_segment("passing_primary", players)
        self.play_segment("passing_checkdowns", players)
    
    def preload_audio_durations(self):
        # Load audio script with correct path
        audio_script_path = os.path.join(os.path.dirname(__file__), 'audio_script.json')
        with open(audio_script_path, 'r') as f:
            audio_script = json.load(f)
        
        for segment in audio_script['segments']:
            self.audio_durations[segment['name']] = segment['duration']
    
    def play_segment(self, segment_name, players, field=None):
        # Play audio for this segment
        audio_duration = self.play_audio(segment_name)
        
        # Execute the appropriate animation for this segment
        if segment_name == "formation_intro":
            self.formation_intro(players, field, audio_duration)
        elif segment_name == "snap":
            self.snap_animation(players, audio_duration)
        elif segment_name == "protection":
            self.offensive_line_protection(players, audio_duration)
        elif segment_name.endswith("_route"):
            self.player_route_animation(players, segment_name, audio_duration)
        elif segment_name.startswith("qb_read"):
            self.qb_read_animation(players, segment_name, audio_duration)
        elif "passing" in segment_name:
            self.passing_options_animation(players, segment_name, audio_duration)
    
    def play_audio(self, segment_name):
        # Correct audio path based on your folder structure
        audio_path = os.path.join(
            os.path.dirname(__file__), 
            '..', '..', 'media', 'audio', 'regular_rt_146_cat_volunteer', 'male',
            f"{segment_name}.mp3"
        )
        audio_path = os.path.normpath(audio_path)
        
        if os.path.exists(audio_path):
            self.add_sound(audio_path)
            return self.audio_durations.get(segment_name, 0)
        else:
            print(f"Audio file not found: {audio_path}")
            return 0

    def setup_field(self):
        # Correct path for field image
        field_img = os.path.join(
            os.path.dirname(__file__), 
            '..', '..', 'shared_assets', 'Grass-football-field-clipart.png'
        )
        field_img = os.path.normpath(field_img)
        
        # If the field image doesn't exist, create a simple green rectangle
        if not os.path.exists(field_img):
            print(f"Field image not found: {field_img}. Using placeholder.")
            field = Rectangle(
                width=config.frame_width * 0.9,
                height=config.frame_height * 0.6,
                color=GREEN,
                fill_opacity=0.7,
                stroke_width=0
            )
            field.to_edge(DOWN, buff=0.1)
        else:
            field = ImageMobject(field_img)
            field.stretch(-1, 1)
            field.scale_to_fit_width(config.frame_width * 0.9)
            field.to_edge(DOWN, buff=0.1)
        
        # Use .width property instead of deprecated get_width()
        field_width = field.width
        field_center = field.get_center()
        yard_scale = field_width / 100
        
        def yard_to_point(x_yards, y_yards):
            x = field_center[0] + (x_yards * yard_scale)
            y = field_center[1] + (y_yards * yard_scale * 0.5)
            return np.array([x, y, 0])
        
        self.add(field)
        
        scrimmage_line = Line(
            yard_to_point(-50, 0),
            yard_to_point(50, 0),
            color=WHITE,
            stroke_width=yard_scale*0.1
        )
        self.add(scrimmage_line)
        
        return field, yard_scale, yard_to_point

    def setup_players(self, yard_to_point, yard_scale):
        def create_player(position, x_yards, y_yards, team="offense", color_override=None):
            point = yard_to_point(x_yards, y_yards)
            team_colors = {"offense": "#B85300", "defense": "#000080"}
            inner_color = color_override if color_override else team_colors[team]
            
            outer = Circle(radius=yard_scale*2, color=WHITE, 
                          fill_opacity=1, stroke_width=yard_scale*0.1)
            inner = Circle(radius=yard_scale*1.4, color=inner_color, 
                          fill_opacity=1)
            
            font_size = yard_scale * 6 if len(position) > 1 else yard_scale * 10
            label = Text(position, font_size=font_size, 
                         color=WHITE, weight=BOLD)
            # scale label to inner circle width
            try:
                label.scale_to_fit_width(inner.width * 0.6)
            except Exception:
                # fallback: do nothing if scale_to_fit_width not available or fails
                pass
            
            player = VGroup(outer, inner, label)
            player.move_to(point)
            
            # **CRUCIAL**: store original position for every created player (so later we can return to it)
            # store as a numpy array (copy) so in-place changes don't alter it
            player.original_position = np.array(player.get_center(), dtype=float)
            return player

        # Create players based on animation_data.json
        formation = self.animation_data["formation"]["positions"]
        
        # Offensive line
        offensive_line = VGroup()
        for ol_pos in formation["ol"]:
            player = create_player("O", ol_pos["x"], ol_pos["y"], "offense", ol_pos.get("color", None))
            offensive_line.add(player)
        
        # Skill positions with custom colors from animation_data
        qb = create_player("Q", formation["qb"]["x"], formation["qb"]["y"], "offense", formation["qb"].get("color", None))
        rb = create_player("R", formation["rb"]["x"], formation["rb"]["y"], "offense", formation["rb"].get("color", None))
        fb = create_player("F", formation["fb"]["x"], formation["fb"]["y"], "offense", formation["fb"].get("color", None))
        x_wr = create_player("W", formation["wr_x"]["x"], formation["wr_x"]["y"], "offense", formation["wr_x"].get("color", None))
        te = create_player("T", formation["te"]["x"], formation["te"]["y"], "offense", formation["te"].get("color", None))
        z_wr = create_player("W", formation["wr_z"]["x"], formation["wr_z"]["y"], "offense", formation["wr_z"].get("color", None))
        
        # Defense (using default positions)
        dl_positions = [(-10, 10), (-5, 10), (0, 10), (5, 10), (10, 10)]
        defensive_line = VGroup()
        for i, (x, y) in enumerate(dl_positions):
            player = create_player("D", x, y, "defense")
            defensive_line.add(player)
        
        lb_positions = [(-15, 15), (0, 15), (15, 15)]
        linebackers = VGroup()
        for i, (x, y) in enumerate(lb_positions):
            player = create_player("L", x, y, "defense")
            linebackers.add(player)
        
        cb1 = create_player("C", -25, 20, "defense")
        cb2 = create_player("C", 25, 20, "defense")
        s1 = create_player("S", -10, 25, "defense")
        s2 = create_player("S", 10, 25, "defense")
        
        football_point = yard_to_point(0, 4.0)
        football = self.create_football(football_point, yard_scale)
        
        offense = VGroup(offensive_line, qb, rb, fb, x_wr, te, z_wr)
        defense = VGroup(defensive_line, linebackers, cb1, cb2, s1, s2)
        
        self.add(offense, defense, football)
        
        return {
            "ol": offensive_line, "qb": qb, "rb": rb, "fb": fb,
            "x_wr": x_wr, "te": te, "z_wr": z_wr, "dl": defensive_line,
            "lb": linebackers, "football": football,
            "sam": linebackers[2], "mike": linebackers[1]
        }
    
    def pre_snap_movement(self, players):
        # Create small movements for all players to simulate getting ready
        animations = []
        
        # Offensive players
        for player in [players["ol"], players["qb"], players["rb"], players["fb"], 
                      players["x_wr"], players["te"], players["z_wr"]]:
            if isinstance(player, VGroup):
                for p in player:
                    shift = np.random.uniform(-0.3, 0.3, size=3)
                    shift[2] = 0  # Keep z-axis at 0
                    animations.append(p.animate.shift(shift))
            else:
                shift = np.random.uniform(-0.3, 0.3, size=3)
                shift[2] = 0  # Keep z-axis at 0
                animations.append(player.animate.shift(shift))
        
        # Defensive players
        for player in [players["dl"], players["lb"]]:
            for p in player:
                shift = np.random.uniform(-0.3, 0.3, size=3)
                shift[2] = 0  # Keep z-axis at 0
                animations.append(p.animate.shift(shift))
        
        # Play all animations at once
        self.play(*animations, run_time=0.5)
        
        # Return to original positions
        return_animations = []
        for player in [players["ol"], players["qb"], players["rb"], players["fb"], 
                      players["x_wr"], players["te"], players["z_wr"], 
                      players["dl"], players["lb"]]:
            if isinstance(player, VGroup):
                for p in player:
                    # p.original_position was set in create_player
                    # safe fallback if attribute missing
                    target = getattr(p, "original_position", p.get_center())
                    return_animations.append(p.animate.move_to(target))
            else:
                target = getattr(player, "original_position", player.get_center())
                return_animations.append(player.animate.move_to(target))
        
        self.play(*return_animations, run_time=0.5)
    
    def create_football(self, point, scale):
        football = Circle(
            radius=scale*0.7,
            color="#D37F00",
            fill_opacity=1,
            stroke_width=2
        )
        football.move_to(point)
        
        stripe1 = Line(
            football.get_left(),
            football.get_right(),
            color="#FFFFFF",
            stroke_width=scale*0.15
        )
        stripe2 = Line(
            football.get_top(),
            football.get_bottom(),
            color="#FFFFFF",
            stroke_width=scale*0.15
        )
        return VGroup(football, stripe1, stripe2)

    def formation_intro(self, players, field, audio_duration):
        key_players = [players["z_wr"], players["x_wr"], players["te"], 
                      players["fb"], players["rb"], players["qb"]]
        
        highlights = VGroup()
        for player in key_players:
            # player[0] is outer circle
            highlight = Circle(radius=player[0].radius*1.5, color=YELLOW, stroke_width=3)
            highlight.move_to(player)
            highlights.add(highlight)
        
        formation_text = Text("Regular RT 146 Cat Volunteer", font_size=36, color=YELLOW)
        formation_text.to_edge(UP)
        
        # Add formation details
        formation_details = Text(
            "2 WR, 1 TE, 1 RB, 1 FB | Strength: Right",
            font_size=24,
            color=WHITE
        )
        formation_details.next_to(formation_text, DOWN)
        
        start_time = time.time()
        self.play(FadeIn(highlights, run_time=1))
        self.play(Write(formation_text, run_time=1), Write(formation_details, run_time=1))
        self.wait(1)  # Additional display time
        
        elapsed = time.time() - start_time
        remaining = max(0, audio_duration - elapsed)
        if remaining > 0:
            self.wait(remaining)
            
        self.play(
            FadeOut(highlights, run_time=0.5), 
            FadeOut(formation_text, run_time=0.5),
            FadeOut(formation_details, run_time=0.5)
        )

    def snap_animation(self, players, audio_duration):
        center = players["ol"][2]
        snap_path = ArcBetweenPoints(
            center.get_center(),
            players["qb"].get_center(),
            angle=-TAU/4
        )
        
        # Add a snap effect
        snap_circle = Circle(radius=0.5, color=WHITE, fill_opacity=0.5).move_to(center.get_center())
        snap_flash = VGroup(snap_circle.copy().set_fill(WHITE, opacity=1), snap_circle.copy().set_fill(WHITE, opacity=0.5))
        
        start_time = time.time()
        self.play(
            GrowFromCenter(snap_flash, run_time=0.2),
            MoveAlongPath(players["football"], snap_path, run_time=1)
        )
        self.play(FadeOut(snap_flash, run_time=0.3))
        
        elapsed = time.time() - start_time
        remaining = max(0, audio_duration - elapsed)
        if remaining > 0:
            self.wait(remaining)

    def offensive_line_protection(self, players, audio_duration):
        arrows = VGroup()
        for i, ol in enumerate(players["ol"]):
            dl = players["dl"][i]
            arrow = Arrow(
                ol.get_top(), dl.get_bottom(),
                buff=0.2, color=RED, stroke_width=8,
                max_tip_length_to_length_ratio=0.2
            )
            arrows.add(arrow)
        
        prot_text = Text("146 Protection Scheme", font_size=30, color=RED)
        prot_text.to_edge(UP)
        
        start_time = time.time()
        self.play(Write(prot_text, run_time=0.5))
        self.play(LaggedStart(*[GrowArrow(arrow) for arrow in arrows], run_time=1.5))
        self.wait(1)  # Additional display time
        
        block_anims = []
        for i, (ol, dl) in enumerate(zip(players["ol"], players["dl"])):
            block_anims.append(ol.animate.shift(UP*0.3))
            block_anims.append(dl.animate.shift(DOWN*0.2))
        
        self.play(LaggedStart(*block_anims), run_time=2)
        
        elapsed = time.time() - start_time
        remaining = max(0, audio_duration - elapsed)
        if remaining > 0:
            self.wait(remaining)
        
        self.play(FadeOut(arrows, run_time=0.5), FadeOut(prot_text, run_time=0.5))

    def player_route_animation(self, players, segment_name, audio_duration):
        # Extract player position from segment name
        player_pos = segment_name.split('_')[0]
        
        # Get the player object
        if player_pos == "te":
            player = players["te"]
            route_data = self.animation_data["routes"]["te"]
        elif player_pos == "wr" and "z" in segment_name:
            player = players["z_wr"]
            route_data = self.animation_data["routes"]["wr_z"]
        elif player_pos == "wr" and "x" in segment_name:
            player = players["x_wr"]
            route_data = self.animation_data["routes"]["wr_x"]
        elif player_pos == "fb":
            player = players["fb"]
            route_data = self.animation_data["routes"]["fb"]
        elif player_pos == "rb":
            player = players["rb"]
            route_data = self.animation_data["routes"]["rb"]
        else:
            return
        
        # Store original position
        if not hasattr(player, 'original_position'):
            player.original_position = np.array(player.get_center(), dtype=float)
        
        # Create path from route data using relative movements
        current_pos = np.array(player.original_position, dtype=float).copy()
        path_points = [current_pos]
        
        for step in route_data["path"]:
            # Calculate movement in points (not scaled)
            dx = step.get("right", 0) - step.get("left", 0)
            dy = step.get("up", 0) - step.get("down", 0)
            
            # Convert to absolute coordinates
            new_pos = current_pos + np.array([dx * self.yard_scale, dy * self.yard_scale * 1.5, 0])
            path_points.append(new_pos)
            current_pos = new_pos
        
        # Create the path
        path = VMobject()
        path.set_points_smoothly(path_points)
        path.set_color(route_data.get("color", WHITE))
        
        # Create route label
        route_label = Text(route_data.get("label", ""), font_size=24, color=route_data.get("color", WHITE))
        route_label.next_to(player, UP)
        
        start_time = time.time()
        
        # Animate the player moving along the path (fixed 3 seconds)
        self.play(Create(path, run_time=0.5), Write(route_label, run_time=0.5))
        self.play(MoveAlongPath(player, path, run_time=3))
        
        elapsed = time.time() - start_time
        remaining = max(0, audio_duration - elapsed - 3)
        
        # Play route video if available
        if remaining > 0:
            route_type = route_data["type"]
            video_path = os.path.join(
                os.path.dirname(__file__), 
                '..', '..', 'media', 'videos', 'route_animator', '480p15',
                f"{route_type}.mp4"
            )
            video_path = os.path.normpath(video_path)
            
            if os.path.exists(video_path):
                # Use VideoMobject to embed the video
# Use VideoMobject to embed the video
                try:
                    route_video = VideoMobject(
                        filename=video_path,
                        speed=1.0,
                        loop=True if remaining > 10 else False  # Loop if remaining time is long
                    )
                    
                    # Set custom width and height
                    route_video.set_width(12)  # Set your desired width here
                    route_video.set_height(6)  # Set your desired height here
                    
                    # Position in top right corner
                    route_video.to_corner(DOWN+RIGHT, buff=1)
                    
                    self.add(route_video)
                    self.wait(remaining)
                    self.remove(route_video)
                except Exception as e:
                    print(f"Error loading video: {e}")
                    # Fallback to waiting if video fails
                    self.wait(remaining)
            else:
                print(f"Video file not found: {video_path}")
                # If no video, just wait the remaining time
                self.wait(remaining)
        else:
            # If no time remaining, just finish
            pass
        
        self.play(FadeOut(path), FadeOut(route_label), run_time=0.5)

    def qb_read_animation(self, players, segment_name, audio_duration):
        # Extract the read target from segment name
        read_target = segment_name.split('_')[-1]
        
        if read_target == "z":
            target = players["z_wr"]
            color = self.animation_data["routes"]["wr_z"]["color"]
            label = "First Read: WR Post"
        elif read_target == "te":
            target = players["te"]
            color = self.animation_data["routes"]["te"]["color"]
            label = "Second Read: TE Flag"
        elif read_target == "x":
            target = players["x_wr"]
            color = self.animation_data["routes"]["wr_x"]["color"]
            label = "Third Read: WR Corner"
        elif read_target == "fb":
            target = players["fb"]
            color = self.animation_data["routes"]["fb"]["color"]
            label = "Checkdown 1: FB Flat"
        elif read_target == "rb":
            target = players["rb"]
            color = self.animation_data["routes"]["rb"]["color"]
            label = "Checkdown 2: RB Spot"
        else:
            return
        
        # Create visuals for the read
        arrow = Arrow(
            players["qb"].get_center(), target.get_center(),
            color=color, buff=0.2, stroke_width=4,
            max_tip_length_to_length_ratio=0.15
        )
        
        # Create a big circle around the quarterback to show his range
        qb_range = Circle(
            radius=players["qb"][0].radius * 20,  # 10 times the size of QB's circle
            color=color,
            stroke_width=3,
            fill_opacity=0.2  # Slight fill to show the area
        )
        qb_range.move_to(players["qb"].get_center())
        
        circle = Circle(radius=target[0].radius*1.2, color=color, stroke_width=3)
        circle.move_to(target.get_center())
        
        read_text = Text(label, font_size=20, color=color)
        read_text.next_to(target, UP)
        
        start_time = time.time()
        
        # Animate the read (fixed 2 seconds)
        self.play(
            Create(arrow, run_time=0.5),
            Create(qb_range, run_time=0.5),  # Add the QB range circle
            Create(circle, run_time=0.5),
            Write(read_text, run_time=0.5)
        )
        
        # Add a pulsing effect to highlight the target
        self.play(
            circle.animate.scale(1.2).set_stroke(opacity=0.7),
            run_time=0.5
        )
        self.play(
            circle.animate.scale(1/1.2).set_stroke(opacity=1),
            run_time=0.5
        )
        
        elapsed = time.time() - start_time
        remaining = max(0, audio_duration - elapsed - 2)
        if remaining > 0:
            self.wait(remaining)
        
        self.play(
            FadeOut(arrow, run_time=0.3),
            FadeOut(qb_range, run_time=0.3),  # Fade out the QB range circle
            FadeOut(circle, run_time=0.3),
            FadeOut(read_text, run_time=0.3)
        )

    def passing_options_animation(self, players, segment_name, audio_duration):
        if "primary" in segment_name:
            # Highlight primary receivers
            targets = [players["z_wr"], players["te"], players["x_wr"]]
            color = "#FF6B6B"  # Reddish color for primary
            label = "Primary Targets"
        else:
            # Highlight checkdown receivers
            targets = [players["fb"], players["rb"]]
            color = "#4ECDC4"  # Teal color for checkdowns
            label = "Checkdown Options"
        
        circles = VGroup()
        for target in targets:
            # Create area around targets to show receiving range
            area = Circle(
                radius=target[0].radius * 3,  # Slightly larger than the player
                color=color,
                stroke_width=2,
                fill_opacity=0.15  # Light fill to show the area
            )
            area.move_to(target.get_center())
            circles.add(area)
        
        option_text = Text(label, font_size=24, color=color)
        option_text.to_edge(UP)
        
        start_time = time.time()
        
        # Animate the options (fixed 2 seconds)
        self.play(
            LaggedStart(*[Create(circle) for circle in circles], run_time=1),
            Write(option_text, run_time=1)
        )
        
        # Add pulsing effect
        self.play(
            circles.animate.scale(1.1).set_stroke(opacity=0.7).set_fill(opacity=0.2),
            run_time=0.5
        )
        self.play(
            circles.animate.scale(1/1.1).set_stroke(opacity=1).set_fill(opacity=0.15),
            run_time=0.5
        )
        
        elapsed = time.time() - start_time
        remaining = max(0, audio_duration - elapsed - 2)
        if remaining > 0:
            self.wait(remaining)
        
        self.play(
            FadeOut(circles, run_time=0.5),
            FadeOut(option_text, run_time=0.5)
        )