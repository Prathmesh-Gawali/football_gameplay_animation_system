from manim import *
import json
import os
import numpy as np

class corner(Scene):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
        # Load route data from JSON file
        route_definitions_path = "/Users/prathmeshgawali/manimations/shared_assets/route_definitions.json"
        
        if os.path.exists(route_definitions_path):
            with open(route_definitions_path, 'r') as f:
                route_data = json.load(f)
                self.corner_data = route_data.get("corner", {})
        else:
            # Fallback data if file not found
            self.corner_data = {
                "name": "Corner",
                "type": "deep",
                "variations": {
                    "slot_inside": {
                        "steps": 10,
                        "cut_foot": "inside",
                        "angle": "high",
                        "adjustable": True
                    },
                    "4_6_corner": {
                        "initial": {
                            "angle": 45,
                            "steps": 4,
                            "release": "inside"
                        },
                        "vertical": {
                            "steps": 6
                        },
                        "cut": {
                            "foot": "inside",
                            "angle": "high",
                            "adjustable": True
                        }
                    },
                    "terp_corner": {
                        "initial": {
                            "angle": 45,
                            "steps": 4,
                            "release": "inside"
                        },
                        "vertical": {
                            "steps": 4
                        },
                        "cut": {
                            "foot": "inside",
                            "angle": "high",
                            "adjustable": True
                        }
                    }
                },
                "audio_description": [
                    "When run in the slot or inside - Run vertical 10 steps then cut out off the inside foot at a high angle but still climbing vertically downfield (the angle can change based upon the defenders leverage whether to cut higher or flatter).",
                    "4/6 Corner -- Run off the ball at a 45 degree angle taking an inside release 4 steps then cut off of the inside foot to run vertically downfield for 6 steps then cut out off the inside foot at a high angle but still climbing vertically downfield (the angle can change based upon the defenders leverage whether to cut higher or flatter).",
                    "Terp Corner - Run off the ball at a 45 degree angle taking an inside release 4 steps then cut off of the inside foot to run vertically downfield for 4 steps then cut out off the inside foot at a high angle but still climbing vertically downfield (the angle can change based upon the defenders leverage whether to cut higher or flatter)."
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
        
        # Draw the Corner route
        self.draw_corner_route(players)
    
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

        # Create players for the Corner route
        qb = create_player("QB", 0, -2, "offense")
        # Single receiver for Corner route
        receiver = create_player("WR", 0, -2, "offense")
        
        # Add some defensive players for context
        cb = create_player("CB", 0, 1, "defense")
        safety = create_player("S", 0, 2.5, "defense")
        
        # Add football
        football = Dot(point=[0, -1.5, 0], color="#D37F00", radius=0.15)
        
        self.add(qb, receiver, cb, safety, football)
        
        return {
            "qb": qb,
            "wr": receiver,
            "cb": cb,
            "safety": safety,
            "football": football
        }
    
    def add_route_info(self):
        """Add route name and description"""
        # Create a semi-transparent black box for captions - INCREASED SIZE BY 1.2x
        caption_box = Rectangle(
            width=config.frame_width * 0.9,
            height=2.16,  # Increased from 1.8 to 2.16 (1.8 * 1.2)
            color=BLACK,
            fill_color=BLACK,
            fill_opacity=0.7,
            stroke_width=0
        )
        caption_box.to_edge(DOWN, buff=0.1)
        self.add(caption_box)
        
        # Add title at the top - INCREASED FONT SIZE BY 1.5x
        title = Text(self.corner_data.get('name', 'Corner Route'), font_size=54, color=WHITE)  # Increased from 36 to 54
        title.to_edge(UP)
        self.play(Write(title))
        
        # Add description in the caption box - INCREASED FONT SIZE BY 1.5x
        desc = Text("Deep route with multiple variations: Slot, 4/6, and Terp", font_size=30, color=YELLOW)  # Increased from 20 to 30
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
    
    def draw_corner_route(self, players):
        """Draw Corner route with all variations"""
        # Create caption text function with multi-line support
        def update_caption(text_lines, duration=2):
            # Create a VGroup of text lines
            caption_group = VGroup()
            for i, line in enumerate(text_lines):
                # Add spaces between words for better horizontal spacing
                spaced_line = "  ".join(line.split())
                # INCREASED FONT SIZE BY 1.5x (from 16 to 24)
                caption_text = Text(spaced_line, font_size=24, color=WHITE)
                caption_group.add(caption_text)
            
            # Arrange the lines vertically with reduced spacing
            caption_group.arrange(DOWN, center=False, aligned_edge=LEFT, buff=0.1)
            caption_group.move_to(self.caption_box.get_center())
            
            self.play(Write(caption_group), run_time=0.5)
            self.wait(duration)
            self.play(FadeOut(caption_group), run_time=0.5)
        
        # Store original positions for all players
        original_positions = {}
        for key, player in players.items():
            if key != "football":  # Don't store football position
                original_positions[key] = player.get_center().copy()
        
        # Break the description into multiple lines to prevent overflow
        description_lines = [
            "Corner Route: Deep route with multiple variations",
            "Slot/Inside: 10 steps vertical, then high-angle cut",
            "4/6 Corner: 45° release for 4 steps, 6 steps vertical, then cut",
            "Terp Corner: 45° release for 4 steps, 4 steps vertical, then cut",
            "All variations: Angle can be adjusted based on defender leverage"
        ]
        
        # Show the combined description
        update_caption(description_lines, 8)
        
        # Get the receiver
        receiver = players["wr"]
        start_pos = receiver.get_center()
        
        # 1. Slot/Inside variation
        update_caption(["Slot/Inside Corner: 10 steps vertical, then high-angle cut"], 3)
        
        # Create path for slot/inside variation
        slot_vert_end = start_pos + UP * 3  # 10 steps vertical
        slot_corner_end = slot_vert_end + UP * 1.8 + LEFT * 3.5  # High-angle cut
        
        slot_path = VMobject()
        slot_path.set_points_smoothly([start_pos, slot_vert_end, slot_corner_end])
        slot_path.set_color(BLUE)
        
        # Draw the path and animate
        self.play(Create(slot_path), run_time=0.5)
        self.play(MoveAlongPath(receiver, slot_path), run_time=4)
        self.play(FadeOut(slot_path), run_time=0.5)
        
        # Reset receiver position for next variation
        self.play(receiver.animate.move_to(start_pos), run_time=1)
        
        # 2. 4/6 Corner variation
        update_caption(["4/6 Corner: 45° release for 4 steps, 6 steps vertical, then cut"], 3)
        
        # Create path for 4/6 corner variation
        four_six_initial_end = start_pos + UP * 0.5 + RIGHT * 1  # 45° release for 4 steps
        four_six_vert_end = four_six_initial_end + UP * 3  # 6 steps vertical
        four_six_corner_end = four_six_vert_end + UP * 1 + RIGHT * 3  # High-angle cut
        
        four_six_path = VMobject()
        four_six_path.set_points_smoothly([
            start_pos, 
            four_six_initial_end, 
            four_six_vert_end, 
            four_six_corner_end
        ])
        four_six_path.set_color(GREEN)
        
        # Draw the path and animate
        self.play(Create(four_six_path), run_time=0.5)
        self.play(MoveAlongPath(receiver, four_six_path), run_time=5)
        self.play(FadeOut(four_six_path), run_time=0.5)
        
        # Reset receiver position for next variation
        self.play(receiver.animate.move_to(start_pos), run_time=1)
        
        # 3. Terp Corner variation
        update_caption(["Terp Corner: 45° release for 4 steps, 4 steps vertical, then cut"], 3)
        
        # Create path for terp corner variation
        terp_initial_end = start_pos + UP * 1 + RIGHT * 1  # 45° release for 4 steps
        terp_vert_end = terp_initial_end + UP * 2  # 4 steps vertical
        terp_corner_end = terp_vert_end + UP * 1 + RIGHT * 2  # High-angle cut
        
        terp_path = VMobject()
        terp_path.set_points_smoothly([
            start_pos, 
            terp_initial_end, 
            terp_vert_end, 
            terp_corner_end
        ])
        terp_path.set_color(YELLOW)
        
        # Draw the path and animate
        self.play(Create(terp_path), run_time=0.5)
        self.play(MoveAlongPath(receiver, terp_path), run_time=4)
        self.play(FadeOut(terp_path), run_time=0.5)
        
        # Show adjustable angle option for all variations
        update_caption(["Corner Route: Angle can be adjusted based on defender leverage"], 3)
        
        # Create paths showing different angles for the slot variation
        angle_path_1 = VMobject()
        angle_path_1.set_points_smoothly([slot_vert_end, slot_vert_end + UP * 2 + RIGHT * 4])
        angle_path_1.set_color(RED)
        
        angle_path_2 = VMobject()
        angle_path_2.set_points_smoothly([slot_vert_end, slot_vert_end + UP * 0.5 + RIGHT * 2])
        angle_path_2.set_color(PURPLE)
        
        self.play(Create(angle_path_1), run_time=0.5)
        self.wait(0.5)
        self.play(Create(angle_path_2), run_time=0.5)
        self.wait(1)
        self.play(FadeOut(angle_path_1), FadeOut(angle_path_2), run_time=0.5)
        
        # Final summary
        update_caption(["Corner Route: Deep outside route that attacks the corner of the end zone"], 3)
        
        # Fade out everything
        self.play(*[FadeOut(mob) for mob in self.mobjects])