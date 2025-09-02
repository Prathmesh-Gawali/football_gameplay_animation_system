from manim import *
import json
import os
import numpy as np

class spot_rb(Scene):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
        # Load route data from JSON file
        route_definitions_path = "/Users/prathmeshgawali/manimations/shared_assets/route_definitions.json"
        
        if os.path.exists(route_definitions_path):
            with open(route_definitions_path, 'r') as f:
                route_data = json.load(f)
                self.spot_rb_data = route_data.get("spot_rb", {})
        else:
            # Fallback data if file not found
            self.spot_rb_data = {
                "name": "Spot (RB)",
                "type": "spot",
                "depth": "4-5 yards",
                "cut_foot": "inside",
                "cut_angle": "sharp",
                "landmark": "over_offensive_tackle",
                "vs_man": "cut_and_continue_flat",
                "audio_description": [
                    "Consists of running 4-5 yards down field and cutting back at a sharp angle off of the inside foot with the landmark being over the offensive tackles original alignment.",
                    "If it is vs man coverage the route can be cut at 4-5 yards and run flat out continuing to run parallel with the line of scrimmage towards the sideline."
                ]
            }
            print(f"Route definitions file not found: {route_definitions_path}. Using fallback data.")
        
        # Set up yard scale
        self.yard_scale = 0.3  # Adjusted for better visualization of the route
        
    def construct(self):
        # Create a football field background
        self.setup_field()
        
        # Set up players
        players = self.setup_players()
        
        # Add route name and description
        self.add_route_info()
        
        # Draw the Spot (RB) route
        self.draw_spot_route(players)
    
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
        
        # Add offensive tackle landmark
        ot_landmark = Dot(point=[-2, 0, 0], color=RED, radius=0.15)
        ot_label = Text("OT", font_size=16, color=RED)
        ot_label.next_to(ot_landmark, DOWN, buff=0.1)
        self.add(ot_landmark, ot_label)
    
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

        # Create players for the Spot route (RB in backfield)
        qb = create_player("QB", 0, -2, "offense")
        # Running back positioned in the backfield
        rb = create_player("RB", -1, -3, "offense")
        
        # Add some defensive players for context
        lb = create_player("LB", 0, 0, "defense")  # Linebacker
        cb = create_player("CB", 2, 1, "defense")  # Cornerback
        
        # Add football
        football = Dot(point=[0, -1.5, 0], color="#D37F00", radius=0.15)
        
        self.add(qb, rb, lb, cb, football)
        
        return {
            "qb": qb,
            "rb": rb,
            "lb": lb,
            "cb": cb,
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
        title = Text(self.spot_rb_data.get('name', 'Spot (RB) Route'), font_size=54, color=WHITE)  # Increased from 36 to 54
        title.to_edge(UP)
        self.play(Write(title))
        
        # Add description in the caption box - INCREASED FONT SIZE BY 1.5x
        desc = Text("RB runs spot route: right 2, up 4 → right 3, up 15 → right 3, down 1", font_size=27, color=YELLOW)  # Increased from 18 to 27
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
    
    def draw_spot_route(self, players):
        """Draw Spot (RB) route with the correct path pattern"""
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
        
        # Break the description into multiple lines to prevent overflow
        description_lines = [
            "Spot Route (RB): Running back route pattern",
            "Path: Right 2, Up 4 → Right 3, Up 15 → Right 3, Down 1",
            "Vs man coverage: Can adjust to run flat after cut"
        ]
        
        # Show the combined description
        update_caption(description_lines, 7)
        
        # Get the running back
        rb = players["rb"]
        start_pos = rb.get_center()
        
        # Create path for the spot route based on the provided pattern
        # Segment 1: Right 2, Up 4
        segment1_end = start_pos + RIGHT * 2 * self.yard_scale + UP * 4 * self.yard_scale
        
        # Segment 2: Right 3, Up 15
        segment2_end = segment1_end + RIGHT * 3 * self.yard_scale + UP * 8 * self.yard_scale
        
        # Segment 3: Right 3, Down 1
        segment3_end = segment2_end + RIGHT * 3 * self.yard_scale + DOWN * 1 * self.yard_scale
        
        # Create the path using VMobject
        path = VMobject()
        path.set_points_smoothly([start_pos, segment1_end, segment2_end, segment3_end])
        path.set_color("#4ECDC4")  # Using the specified color from the JSON
        
        # Draw the path
        self.play(Create(path), run_time=0.5)
        
        # Animate RB along the path
        self.play(MoveAlongPath(rb, path), run_time=5)
        
        # Fade out the path but keep the RB in its new position
        self.play(FadeOut(path), run_time=0.5)
        
        # Reset RB position for man coverage variation
        self.play(rb.animate.move_to(start_pos), run_time=1)
        
        # Show man coverage variation
        update_caption(["Vs Man Coverage: Cut at 4-5 yards and run flat toward sideline"], 3)
        
        # Create path for man coverage variation
        # First segment remains the same: Right 2, Up 4
        man_segment1_end = start_pos + LEFT * 2 * self.yard_scale + UP * 4 * self.yard_scale
        man_segment2_end = man_segment1_end + LEFT * 1.5 * self.yard_scale + UP * 8 * self.yard_scale
        man_segment3_end = man_segment2_end + LEFT * 1 * self.yard_scale + DOWN * 1 * self.yard_scale
        
        
        man_path = VMobject()
        man_path.set_points_smoothly([start_pos, man_segment1_end, man_segment2_end, man_segment3_end])
        man_path.set_color(GREEN)
        
        # Draw the path
        self.play(Create(man_path), run_time=0.5)
        
        # Animate RB along the path
        self.play(MoveAlongPath(rb, man_path), run_time=4)
        
        # Fade out the path but keep the RB in its new position
        self.play(FadeOut(man_path), run_time=0.5)
        
        # Final summary
        update_caption(["Spot Route (RB): Versatile route with adjustments for coverage"], 3)
        
        # Fade out everything
        self.play(*[FadeOut(mob) for mob in self.mobjects])