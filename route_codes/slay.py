from manim import *
import json
import os
import numpy as np

class slay(Scene):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
        # Load route data from JSON file
        route_definitions_path = "/Users/prathmeshgawali/manimations/shared_assets/route_definitions.json"
        
        if os.path.exists(route_definitions_path):
            with open(route_definitions_path, 'r') as f:
                route_data = json.load(f)
                self.slay_data = route_data.get("slay", {})
        else:
            # Fallback data if file not found
            self.slay_data = {
                "name": "Slay",
                "type": "combo",
                "outside_receiver": {
                    "steps": 3,
                    "route": "slant",
                    "cut_foot": "outside"
                },
                "inside_receiver": {
                    "route": "bubble"
                },
                "te_variation": "flat",
                "audio_description": [
                    "Three step slant route which consists of running vertically three steps and cutting off of the outside leg at a sharp angle climbing slightly up field by the outside receiver.",
                    "The inside wide receiver will run a bubble route which is run directly toward the sideline with a little bow backwards.",
                    "If a tight end is line up inside they will run a flat route which they take one step vertically and immediately run directly down the line of scrimmage to the sideline."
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
        
        # Draw the Slay route
        self.draw_slay_route(players)
    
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
        """Set up players in a formation for Slay route"""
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

        # Create players for the Slay route
        qb = create_player("QB", 0, -2, "offense")
        
        # Outside receiver (runs slant)
        outside_wr = create_player("WR", 4, -2, "offense")
        
        # Inside receiver (runs bubble)
        inside_wr = create_player("WR", 2, -2, "offense")
        
        # TE (runs flat)
        te = create_player("TE", -2, -2, "offense")
        
        # Add defensive players for context
        cb_outside = create_player("CB", 4, 1, "defense")
        cb_inside = create_player("CB", 2, 1, "defense")
        lb = create_player("LB", -2, 0, "defense")
        
        # Add football
        football = Dot(point=[0, -1.5, 0], color="#D37F00", radius=0.15)
        
        self.add(qb, outside_wr, inside_wr, te, cb_outside, cb_inside, lb, football)
        
        return {
            "qb": qb,
            "outside_wr": outside_wr,
            "inside_wr": inside_wr,
            "te": te,
            "cb_outside": cb_outside,
            "cb_inside": cb_inside,
            "lb": lb,
            "football": football
        }
    
    def add_route_info(self):
        """Add route name and description"""
        # Create a semi-transparent black box for captions - INCREASED SIZE BY 1.2x
        caption_box = Rectangle(
            width=config.frame_width * 0.9,
            height=2.4,  # Increased from 2.0 to 2.4 (2.0 * 1.2)
            color=BLACK,
            fill_color=BLACK,
            fill_opacity=0.7,
            stroke_width=0
        )
        caption_box.to_edge(DOWN, buff=0.1)
        self.add(caption_box)
        
        # Add title at the top - INCREASED FONT SIZE BY 1.5x
        title = Text(self.slay_data.get('name', 'Slay Route'), font_size=54, color=WHITE)  # Increased from 36 to 54
        title.to_edge(UP)
        self.play(Write(title))
        
        # Add description in the caption box - INCREASED FONT SIZE BY 1.5x
        desc = Text("Combo route: Outside WR slant, Inside WR bubble, TE flat", font_size=30, color=YELLOW)  # Increased from 20 to 30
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
    
    def draw_slay_route(self, players):
        """Draw Slay combo route with multiple receivers"""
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
            "Slay: Combo route with three different patterns",
            "Outside WR: 3-step slant with outside foot cut",
            "Inside WR: Bubble route toward sideline",
            "TE: Flat route along line of scrimmage"
        ]
        
        update_caption(description_lines, 7)
        
        # Get the receivers
        outside_wr = players["outside_wr"]
        inside_wr = players["inside_wr"]
        te = players["te"]
        
        # Create paths for each receiver
        
        # Outside WR: 3-step slant
        outside_start = outside_wr.get_center()
        outside_vert_end = outside_start + UP * 1.5  # 3 steps vertical
        outside_slant_end = outside_vert_end + UP * 1.0 + LEFT * 2.5  # Sharp angle inward
        
        # Inside WR: Bubble route
        inside_start = inside_wr.get_center()
        # Bubble: directly toward sideline with a little bow backwards
        inside_bubble1 = inside_start + RIGHT * 1.5 + UP * 0.5  # Initial movement
        inside_bubble2 = inside_bubble1 + RIGHT * 2.5 + DOWN * 0.5  # Bow backwards
        
        # TE: Flat route
        te_start = te.get_center()
        te_vert_end = te_start + UP * 0.5  # One step vertically
        te_flat_end = te_vert_end + LEFT * 3.5  # Directly along line of scrimmage
        
        # Create paths using VMobject with different colors
        outside_path = VMobject()
        outside_path.set_points_smoothly([outside_start, outside_vert_end, outside_slant_end])
        outside_path.set_color(BLUE)  # Blue for slant
        
        inside_path = VMobject()
        inside_path.set_points_smoothly([inside_start, inside_bubble1, inside_bubble2])
        inside_path.set_color(GREEN)  # Green for bubble
        
        te_path = VMobject()
        te_path.set_points_smoothly([te_start, te_vert_end, te_flat_end])
        te_path.set_color(ORANGE)  # Orange for flat
        
        # Draw all paths
        self.play(
            Create(outside_path), 
            Create(inside_path), 
            Create(te_path), 
            run_time=0.5
        )
        
        # Animate receivers along their paths simultaneously
        self.play(
            MoveAlongPath(outside_wr, outside_path),
            MoveAlongPath(inside_wr, inside_path),
            MoveAlongPath(te, te_path),
            run_time=4
        )
        
        # Fade out the paths but keep the receivers in their new positions
        self.play(
            FadeOut(outside_path), 
            FadeOut(inside_path), 
            FadeOut(te_path), 
            run_time=0.5
        )
        
        # Highlight specific aspects of each route
        
        # Outside WR: 3-step slant with outside foot cut
        update_caption(["Slay: Outside WR runs 3-step slant with outside foot cut"], 3)
        step_markers = VGroup()
        for i in range(1, 4):  # 3 steps
            marker = Dot(point=outside_start + UP * (i * 0.5), color=YELLOW, radius=0.1)
            step_markers.add(marker)
        
        self.play(Create(step_markers), run_time=1)
        self.wait(1)
        self.play(FadeOut(step_markers), run_time=0.5)
        
        # Inside WR: Bubble route
        update_caption(["Slay: Inside WR runs bubble with bow backwards"], 3)
        bubble_curve = Arc(
            start_angle=PI/4,
            angle=-PI/2,
            radius=1.0,
            color=PURPLE,
            stroke_width=4
        )
        bubble_curve.move_to(inside_bubble1 + RIGHT * 0.5 + DOWN * 0.25)
        self.play(Create(bubble_curve), run_time=1)
        self.wait(1)
        self.play(FadeOut(bubble_curve), run_time=0.5)
        
        # TE: Flat route
        update_caption(["Slay: TE runs flat route along line of scrimmage"], 3)
        flat_line = Line(
            te_vert_end, 
            te_flat_end, 
            color=RED, 
            stroke_width=4
        )
        self.play(Create(flat_line), run_time=1)
        self.wait(1)
        self.play(FadeOut(flat_line), run_time=0.5)
        
        # Final summary
        update_caption(["Slay: Combo route creating multiple options for the QB"], 3)
        
        # Draw arrows from QB to each receiver to show options
        qb_pos = players["qb"].get_center()
        option_arrows = VGroup()
        for receiver in [outside_wr, inside_wr, te]:
            arrow = Arrow(
                qb_pos, 
                receiver.get_center(), 
                color=YELLOW, 
                buff=0.1,
                stroke_width=3
            )
            option_arrows.add(arrow)
        
        self.play(Create(option_arrows), run_time=1.5)
        self.wait(1)
        self.play(FadeOut(option_arrows), run_time=0.5)
        
        # Fade out everything
        self.play(*[FadeOut(mob) for mob in self.mobjects])