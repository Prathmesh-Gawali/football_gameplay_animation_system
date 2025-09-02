from manim import *
import json
import os
import numpy as np

class run_it(Scene):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
        # Load route data from JSON file
        route_definitions_path = "/Users/prathmeshgawali/manimations/shared_assets/route_definitions.json"
        
        if os.path.exists(route_definitions_path):
            with open(route_definitions_path, 'r') as f:
                route_data = json.load(f)
                self.runit_data = route_data.get("run_it", {})
        else:
            # Fallback data if file not found
            self.runit_data = {
                "name": "Run It",
                "type": "hitch",
                "distance": "8-9 yards",
                "cut_foot": "outside",
                "cut_angle": 45,
                "direction": "back_to_qb",
                "te_variation": "break_outward",
                "outside_receiver_release": "outside",
                "audio_description": [
                    "Consists of running a hitch route.",
                    "Each wide receiver runs vertically 8-9 yards and cuts off of their outside foot coming back to the QB at a 45 degree angle.",
                    "The outside receivers have to release outside the defender in coverage.",
                    "A tight end attached to the line of scrimmage will break outward instead of inward."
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
        
        # Draw the Run It route
        self.draw_runit_route(players)
    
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

        # Create players for the Run It route
        qb = create_player("QB", 0, -2, "offense")
        
        # Multiple receivers for Run It route
        wr_left = create_player("WR", -4, -2, "offense")
        wr_right = create_player("WR", 4, -2, "offense")
        te = create_player("TE", 2, -2, "offense")
        
        # Add defensive players for context
        cb_left = create_player("CB", -4, 1, "defense")
        cb_right = create_player("CB", 4, 1, "defense")
        lb = create_player("LB", 2, 0, "defense")
        
        # Add football
        football = Dot(point=[0, -1.5, 0], color="#D37F00", radius=0.15)
        
        self.add(qb, wr_left, wr_right, te, cb_left, cb_right, lb, football)
        
        return {
            "qb": qb,
            "wr_left": wr_left,
            "wr_right": wr_right,
            "te": te,
            "cb_left": cb_left,
            "cb_right": cb_right,
            "lb": lb,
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
        title = Text(self.runit_data.get('name', 'Run It Route'), font_size=54, color=WHITE)  # Increased from 36 to 54
        title.to_edge(UP)
        self.play(Write(title))
        
        # Add description in the caption box - INCREASED FONT SIZE BY 1.5x
        desc = Text("Multiple receivers run hitch routes with variations", font_size=30, color=YELLOW)  # Increased from 20 to 30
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
    
    def draw_runit_route(self, players):
        """Draw Run It route with multiple receivers"""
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
            "Run It: All receivers run hitch routes at 8-9 yards",
            "Outside receivers cut back to QB at 45° using outside foot",
            "Tight end breaks outward instead of inward"
        ]
        
        update_caption(description_lines, 7)
        
        # Get the receivers
        wr_left = players["wr_left"]
        wr_right = players["wr_right"]
        te = players["te"]
        
        # Create paths for each receiver
        # Left WR: vertical then 45° cut back to QB
        wr_left_start = wr_left.get_center()
        wr_left_vert_end = wr_left_start + UP * 3.5  # 8-9 yards vertical
        wr_left_cut_end = wr_left_vert_end + DOWN * 1.5 + RIGHT * 1.5  # 45° back toward QB
        
        # Right WR: vertical then 45° cut back to QB
        wr_right_start = wr_right.get_center()
        wr_right_vert_end = wr_right_start + UP * 3.5  # 8-9 yards vertical
        wr_right_cut_end = wr_right_vert_end + DOWN * 1.5 + LEFT * 1.5  # 45° back toward QB
        
        # TE: vertical then outward break
        te_start = te.get_center()
        te_vert_end = te_start + UP * 3.0  # Slightly less vertical for TE
        te_cut_end = te_vert_end + UP * 0.5 + RIGHT * 2  # Outward break
        
        # Create paths using VMobject
        wr_left_path = VMobject()
        wr_left_path.set_points_smoothly([wr_left_start, wr_left_vert_end, wr_left_cut_end])
        wr_left_path.set_color(BLUE)
        
        wr_right_path = VMobject()
        wr_right_path.set_points_smoothly([wr_right_start, wr_right_vert_end, wr_right_cut_end])
        wr_right_path.set_color(BLUE)
        
        te_path = VMobject()
        te_path.set_points_smoothly([te_start, te_vert_end, te_cut_end])
        te_path.set_color(GREEN)  # Different color for TE variation
        
        # Draw all paths
        self.play(
            Create(wr_left_path), 
            Create(wr_right_path), 
            Create(te_path), 
            run_time=0.5
        )
        
        # Animate receivers along their paths simultaneously
        self.play(
            MoveAlongPath(wr_left, wr_left_path),
            MoveAlongPath(wr_right, wr_right_path),
            MoveAlongPath(te, te_path),
            run_time=4
        )
        
        # Fade out the paths but keep the receivers in their new positions
        self.play(
            FadeOut(wr_left_path), 
            FadeOut(wr_right_path), 
            FadeOut(te_path), 
            run_time=0.5
        )
        
        # Highlight the 45° angle for the WRs
        # Create angle indicators for WRs
        left_angle = Angle(
            Line(wr_left_vert_end, wr_left_vert_end + DOWN * 2),
            Line(wr_left_vert_end, wr_left_vert_end + RIGHT * 2),
            radius=0.5,
            color=YELLOW
        )
        
        right_angle = Angle(
            Line(wr_right_vert_end, wr_right_vert_end + DOWN * 2),
            Line(wr_right_vert_end, wr_right_vert_end + LEFT * 2),
            radius=0.5,
            color=YELLOW
        )
        
        update_caption(["Run It: 45° cut back to QB for outside receivers"], 3)
        self.play(Create(left_angle), Create(right_angle), run_time=1)
        self.wait(1)
        self.play(FadeOut(left_angle), FadeOut(right_angle), run_time=0.5)
        
        # Highlight the TE variation
        te_arrow = Arrow(
            te_vert_end, 
            te_cut_end, 
            color=RED, 
            buff=0.1,
            stroke_width=4
        )
        
        update_caption(["Run It: TE breaks outward instead of inward"], 3)
        self.play(Create(te_arrow), run_time=1)
        self.wait(1)
        self.play(FadeOut(te_arrow), run_time=0.5)
        
        # Final summary
        update_caption(["Run It: Multiple hitch routes with position-specific variations"], 3)
        
        # Fade out everything
        self.play(*[FadeOut(mob) for mob in self.mobjects])