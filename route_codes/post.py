from manim import *
import json
import os
import numpy as np

class post(Scene):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
        # Load route data from JSON file
        route_definitions_path = "/Users/prathmeshgawali/manimations/shared_assets/route_definitions.json"
        
        if os.path.exists(route_definitions_path):
            with open(route_definitions_path, 'r') as f:
                route_data = json.load(f)
                self.post_data = route_data.get("post", {})
        else:
            # Fallback data if file not found
            self.post_data = {
                "name": "Post",
                "type": "deep",
                "variations": {
                    "9_step": {
                        "steps": 9,
                        "cut_foot": "outside",
                        "landmark": "back_goal_post",
                        "adjustable": True
                    },
                    "7_step": {
                        "steps": 7,
                        "cut_foot": "outside",
                        "landmark": "back_goal_post",
                        "adjustable": True
                    }
                },
                "audio_description": [
                    "9 step post -- Run vertically and on the 9th step cut off the outside foot with the primary landmark of the cut being the back goal post but the angle can be changed based upon the defender's leverage.",
                    "7 step post -- Run vertically and on the 7th step cut off the outside foot with the primary landmark of the cut being the back goal post but the angle can be changed based upon the defender's leverage."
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
        
        # Draw the Post route
        self.draw_post_route(players)
    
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
        
        # Add goal posts
        goal_left = Dot(point=[-config.frame_width/2 * 0.8, 3, 0], color=YELLOW, radius=0.1)
        goal_right = Dot(point=[config.frame_width/2 * 0.8, 3, 0], color=YELLOW, radius=0.1)
        goal_crossbar = Line(
            goal_left.get_center(),
            goal_right.get_center(),
            color=YELLOW,
            stroke_width=2
        )
        self.add(goal_left, goal_right, goal_crossbar)
    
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

        # Create players for the Post route
        qb = create_player("QB", 0, -2, "offense")
        # Single receiver for Post route
        receiver = create_player("WR", -3, -2, "offense")
        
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
            height=1.8,  # Increased from 1.5 to 1.8 (1.5 * 1.2)
            color=BLACK,
            fill_color=BLACK,
            fill_opacity=0.7,
            stroke_width=0
        )
        caption_box.to_edge(DOWN, buff=0.1)
        self.add(caption_box)
        
        # Add title at the top - INCREASED FONT SIZE BY 1.5x
        title = Text(self.post_data.get('name', 'Post Route'), font_size=54, color=WHITE)  # Increased from 36 to 54
        title.to_edge(UP)
        self.play(Write(title))
        
        # Add description in the caption box - INCREASED FONT SIZE BY 1.5x
        desc = Text("Deep route: Cut toward goal post after vertical steps", font_size=30, color=YELLOW)  # Increased from 20 to 30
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
    
    def draw_post_route(self, players):
        """Draw Post route with simplified explanations"""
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
            "Post Route: Deep route toward the goal post",
            "Two variations: 9-step and 7-step",
            "Cut off the outside foot toward the back goal post",
            "Angle can be adjusted based on defender's leverage"
        ]
        
        # Show the combined description
        update_caption(description_lines, 7)
        
        # Get the receiver
        receiver = players["wr"]
        
        # First show the 9-step variation
        update_caption(["9-step Post: Run 9 steps vertical, then cut toward goal post"], 3)
        
        # Create path for the 9-step route
        start_pos = receiver.get_center()
        
        # Vertical movement (9 steps)
        vert_end_9 = start_pos + UP * 2.5  # 9 steps vertical
        
        # Post cut (toward goal post)
        post_end_9 = vert_end_9 + UP * 2.5 + RIGHT * 2  # Diagonal up and right toward goal post
        
        # Create the path using VMobject
        path_9 = VMobject()
        path_9.set_points_smoothly([start_pos, vert_end_9, post_end_9])
        path_9.set_color(BLUE)
        
        # Draw the path
        self.play(Create(path_9), run_time=0.5)
        
        # Animate receiver along the path
        self.play(MoveAlongPath(receiver, path_9), run_time=4)
        
        # Fade out the path but keep the receiver in its new position
        self.play(FadeOut(path_9), run_time=0.5)
        
        # Reset receiver position for next variation
        self.play(receiver.animate.move_to(start_pos), run_time=1)
        
        # Now show the 7-step variation
        update_caption(["7-step Post: Run 7 steps vertical, then cut toward goal post"], 3)
        
        # Vertical movement (7 steps)
        vert_end_7 = start_pos + UP * 1.5  # 7 steps vertical
        
        # Post cut (toward goal post)
        post_end_7 = vert_end_7 + UP * 2 + RIGHT * 2.5  # Diagonal up and right toward goal post
        
        # Create the path using VMobject
        path_7 = VMobject()
        path_7.set_points_smoothly([start_pos, vert_end_7, post_end_7])
        path_7.set_color(GREEN)
        
        # Draw the path
        self.play(Create(path_7), run_time=0.5)
        
        # Animate receiver along the path
        self.play(MoveAlongPath(receiver, path_7), run_time=3)
        
        # Fade out the path but keep the receiver in its new position
        self.play(FadeOut(path_7), run_time=0.5)
        
        # Show adjustable angle option
        update_caption(["Post Route: Angle can be adjusted based on defender leverage"], 3)
        
        # Create paths showing different angles
        angle_path_1 = VMobject()
        angle_path_1.set_points_smoothly([vert_end_7, vert_end_7 + UP * 1.5 + RIGHT * 3])
        angle_path_1.set_color(YELLOW)
        
        angle_path_2 = VMobject()
        angle_path_2.set_points_smoothly([vert_end_7, vert_end_7 + UP * 3 + RIGHT * 1])
        angle_path_2.set_color(RED)
        
        self.play(Create(angle_path_1), run_time=0.5)
        self.wait(0.5)
        self.play(Create(angle_path_2), run_time=0.5)
        self.wait(1)
        self.play(FadeOut(angle_path_1), FadeOut(angle_path_2), run_time=0.5)
        
        # Final summary
        update_caption(["Post Route: Deep threat that attacks the middle of the field"], 3)
        
        # Fade out everything
        self.play(*[FadeOut(mob) for mob in self.mobjects])