from manim import *
import json
import os
import numpy as np

class panther(Scene):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
        # Load route data from JSON file
        route_definitions_path = "/Users/prathmeshgawali/manimations/shared_assets/route_definitions.json"
        
        if os.path.exists(route_definitions_path):
            with open(route_definitions_path, 'r') as f:
                route_data = json.load(f)
                self.panther_data = route_data.get("panther", {})
        else:
            # Fallback data if file not found
            self.panther_data = {
                "name": "Panther",
                "type": "quick",
                "steps": 3,
                "cut_foot": "outside",
                "cut_angle": "sharp",
                "description": "Three step slant route climbing slightly up field",
                "adjustable": True,
                "audio_description": [
                    "Three step slant route which consists of running vertically three steps and cutting off of the outside leg at a sharp angle climbing slightly up field but can adjust based off of the defenders leverage."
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
        
        # Draw the Panther route
        self.draw_panther_route(players)
    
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

        # Create players for the Panther route
        qb = create_player("QB", 0, -2, "offense")
        # Position receiver for a slant route (slightly to the right)
        receiver = create_player("WR", 2, -2, "offense")
        
        # Add some defensive players for context
        cb = create_player("CB", 2, 1, "defense")
        linebacker = create_player("LB", 0, 0, "defense")
        
        # Add football
        football = Dot(point=[0, -1.5, 0], color="#D37F00", radius=0.15)
        
        self.add(qb, receiver, cb, linebacker, football)
        
        return {
            "qb": qb,
            "wr": receiver,
            "cb": cb,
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
        title = Text(self.panther_data.get('name', 'Panther Route'), font_size=54, color=WHITE)  # Increased from 36 to 54
        title.to_edge(UP)
        self.play(Write(title))
        
        # Add description in the caption box - INCREASED FONT SIZE BY 1.5x
        desc = Text(self.panther_data.get('description', 'Three step slant route'), font_size=30, color=YELLOW)  # Increased from 20 to 30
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
    
    def draw_panther_route(self, players):
        """Draw Panther route with simplified explanations"""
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
            caption_group.arrange(DOWN, center=False, aligned_edge=LEFT, buff=0.1)  # Reduced line spacing
            caption_group.move_to(self.caption_box.get_center())
            
            self.play(Write(caption_group), run_time=0.5)
            self.wait(duration)
            self.play(FadeOut(caption_group), run_time=0.5)
        
        # Store original positions for all players (for reference, not for returning)
        original_positions = {}
        for key, player in players.items():
            if key != "football":  # Don't store football position
                original_positions[key] = player.get_center().copy()
        
        # Break the description into multiple lines to prevent overflow
        description_lines = [
            "Panther Route: Three step slant route",
            "Cut off the outside leg at a sharp angle",
            "Climb slightly up field, adjustable based on defender leverage"
        ]
        
        # Show the combined description
        update_caption(description_lines, 7)
        
        # Get the receiver
        receiver = players["wr"]
        
        # Create path for the route
        start_pos = receiver.get_center()
        
        # Vertical movement (3 steps)
        vert_end = start_pos + UP * 1.75  # Shorter vertical distance for 3 steps
        
        # Sharp slant cut (panther route)
        # For a panther route, the cut is a sharp slant
        slant_end = vert_end + UP * 0.5 + LEFT * 2  # Diagonal up and left (sharp slant)
        
        # Create the path using VMobject
        path = VMobject()
        path.set_points_smoothly([start_pos, vert_end, slant_end])
        path.set_color(BLUE)
        
        # Draw the path
        self.play(Create(path), run_time=0.5)
        
        # Animate receiver along the path
        self.play(MoveAlongPath(receiver, path), run_time=2.5)  # Shorter time for quicker route
        
        # Fade out the path but keep the receiver in its new position
        self.play(FadeOut(path), run_time=0.5)
        
        # Show adjustable angle option
        # Create a second path showing an alternative angle
        alt_slant_end = vert_end + UP * 0.75 + LEFT * 1.5  # Different angle
        alt_path = VMobject()
        alt_path.set_points_smoothly([vert_end, alt_slant_end])
        alt_path.set_color(GREEN)
        
        self.play(Create(alt_path), run_time=0.5)
        self.wait(1)
        self.play(FadeOut(alt_path), run_time=0.5)
        
        # Final summary
        update_caption(["Panther Route: Quick slant, adjustable based on defender leverage"], 3)
        
        # Fade out everything
        self.play(*[FadeOut(mob) for mob in self.mobjects])