from manim import *
import json
import os
import numpy as np

class flat(Scene):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
        # Load route data from JSON file
        route_definitions_path = "/Users/prathmeshgawali/manimations/shared_assets/route_definitions.json"
        
        if os.path.exists(route_definitions_path):
            with open(route_definitions_path, 'r') as f:
                route_data = json.load(f)
                self.flat_data = route_data.get("flat", {})
        else:
            # Fallback data if file not found
            self.flat_data = {
                "name": "Flat",
                "type": "checkdown",
                "depth": "2-3 yards",
                "direction": "designated_flat_area",
                "audio_description": [
                    "Run at an angle towards the designated flat area of the field at a depth of 2 to 3 yards as a checkdown option for the quarterback."
                ]
            }
            print(f"Route definitions file not found: {route_definitions_path}. Using fallback data.")
        
        # Set up yard scale
        self.yard_scale = 0.5
        
    def construct(self):
        # Create a football field background
        self.setup_field()
        
        # Set up players
        players = self.setup_players()
        
        # Add route name and description
        self.add_route_info()
        
        # Draw the Flat route
        self.draw_flat_route(players)
    
    def setup_field(self):
        """Create a football field using the provided image"""
        field_img_path = "/Users/prathmeshgawali/manimations/shared_assets/Grass-football-field-clipart.png"
        
        if os.path.exists(field_img_path):
            field = ImageMobject(field_img_path)
            field.scale_to_fit_width(config.frame_width * 0.9)
            field.to_edge(DOWN, buff=0.1)
            self.add(field)
        else:
            # Fallback to a simple green rectangle
            field = Rectangle(
                width=config.frame_width * 0.9,
                height=config.frame_height * 0.6,
                color=GREEN,
                fill_opacity=0.7,
                stroke_width=0
            )
            field.to_edge(DOWN, buff=0.1)
            self.add(field)
            print(f"Field image not found: {field_img_path}. Using placeholder.")
        
        # Add line of scrimmage
        scrimmage_line = Line(
            [-config.frame_width/2 * 0.9, 0, 0],
            [config.frame_width/2 * 0.9, 0, 0],
            color=YELLOW,
            stroke_width=3
        )
        self.add(scrimmage_line)
    
    def setup_players(self):
        """Set up players in a formation"""
        # Create a function to position players
        def create_player(position, x, y, team="offense", color_override=None):
            point = np.array([x, y, 0])
            team_colors = {"offense": "#B85300", "defense": "#000080"}
            inner_color = color_override if color_override else team_colors[team]
            
            outer = Circle(radius=0.3, color=WHITE, fill_opacity=1, stroke_width=2)
            inner = Circle(radius=0.2, color=inner_color, fill_opacity=1)
            
            label = Text(position, font_size=20, color=WHITE, weight=BOLD)
            label.scale_to_fit_width(inner.width * 0.8)
            
            player = VGroup(outer, inner, label)
            player.move_to(point)
            
            return player

        # Create players for the Flat route (typically run by a running back)
        qb = create_player("QB", 0, -2, "offense")
        rb = create_player("RB", -1, -3, "offense")  # Running back in backfield
        
        # Add defensive players for context
        linebacker = create_player("LB", 0, 0, "defense")
        
        # Add football
        football = Dot(point=[0, -1.5, 0], color="#D37F00", radius=0.15)
        
        self.add(qb, rb, linebacker, football)
        
        return {
            "qb": qb,
            "rb": rb,
            "lb": linebacker,
            "football": football
        }
    
    def add_route_info(self):
        """Add route name and description"""
        # Create a semi-transparent black box for captions - INCREASED SIZE BY 1.2x
        caption_box = Rectangle(
            width=config.frame_width * 0.9,
            height=1.8,  # Increased from 1.5 to 1.8 (1.5 * 1.2)
            color=BLACK,
            fill_color=BLACK,
            fill_opacity=0.7,
            stroke_width=0
        )
        caption_box.to_edge(DOWN, buff=0.1)
        self.add(caption_box)
        
        # Add title at the top - INCREASED FONT SIZE BY 1.5x
        title = Text(self.flat_data.get('name', 'Flat Route'), font_size=54, color=WHITE)  # Increased from 36 to 54
        title.to_edge(UP)
        self.play(Write(title))
        
        # Add description in the caption box - INCREASED FONT SIZE BY 1.5x
        desc = Text("Running back runs flat route: 2-3 yard depth to sideline", font_size=30, color=YELLOW)  # Increased from 20 to 30
        desc.move_to(caption_box.get_center())
        self.play(Write(desc))
        self.wait(2)
        
        # Fade out the initial info to make room for the animation
        self.play(
            FadeOut(desc),
            run_time=1
        )
        
        # Store the caption box for later use
        self.caption_box = caption_box
        self.title = title
    
    def draw_flat_route(self, players):
        """Draw Flat route with simplified explanations"""
        # Create caption text function with multi-line support
        def update_caption(text_lines, duration=2):
            # Create a VGroup of text lines
            caption_group = VGroup()
            for i, line in enumerate(text_lines):
                # Add spaces between words for better horizontal spacing
                spaced_line = "  ".join(line.split())
                # INCREASED FONT SIZE BY 1.5x (from 17 to 25.5, using 25)
                caption_text = Text(spaced_line, font_size=25, color=WHITE)
                caption_group.add(caption_text)
            
            # Arrange the lines vertically with reduced spacing
            caption_group.arrange(DOWN, center=False, aligned_edge=LEFT, buff=0.1)
            caption_group.move_to(self.caption_box.get_center())
            
            self.play(Write(caption_group), run_time=0.5)
            self.wait(duration)
            self.play(FadeOut(caption_group), run_time=0.5)
        
        # Show the route description
        description_lines = [
            "Flat Route: Run at an angle towards the designated flat area",
            "of the field at a depth of 2 to 3 yards as a checkdown option"
        ]
        
        update_caption(description_lines, 5)
        
        # Get the running back
        rb = players["rb"]
        
        # Create path for the flat route based on the reference path
        start_pos = rb.get_center()
        
        # Path points based on the reference: {"right": 1, "up": 4}, {"right": 5, "up": 5}, {"right": 16}
        point1 = start_pos + RIGHT * 1 + UP * 3
        point2 = point1 + RIGHT * 2.5 + UP * 1  # (5 total right, 5 total up from start)
        point3 = point2 + RIGHT * 1  # (16 total right from start)
        
        # Create the path using VMobject
        path = VMobject()
        path.set_points_smoothly([start_pos, point1, point2, point3])
        path.set_color("#4ECDC4")  # Using the color from the reference
        
        # Draw the path
        self.play(Create(path), run_time=0.5)
        
        # Animate running back along the path
        self.play(MoveAlongPath(rb, path), run_time=4)
        
        # Fade out the path but keep the running back in its new position
        self.play(FadeOut(path), run_time=0.5)
        
        # Show the checkdown purpose
        # Draw an arrow from QB to RB
        qb_pos = players["qb"].get_center()
        rb_pos = rb.get_center()
        checkdown_arrow = Arrow(qb_pos, rb_pos, color=YELLOW, buff=0.1)
        
        update_caption(["Flat Route: Checkdown option for the quarterback"], 3)
        self.play(Create(checkdown_arrow), run_time=1)
        self.wait(1)
        self.play(FadeOut(checkdown_arrow), run_time=0.5)
        
        # Final summary
        update_caption(["Flat Route: Short option to the flat area"], 3)
        
        # Fade out everything
        self.play(*[FadeOut(mob) for mob in self.mobjects])