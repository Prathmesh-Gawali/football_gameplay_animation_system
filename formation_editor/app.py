import streamlit as st
import json
import os
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, Arrow, FancyBboxPatch
from matplotlib.collections import PatchCollection
import matplotlib.patches as mpatches
import numpy as np
from pathlib import Path

# Set page configuration
st.set_page_config(
    page_title="Football Formation Editor",
    page_icon="🏈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Field dimensions (in yards) - showing 40 yards total (20 behind and 20 ahead of scrimmage)
FIELD_WIDTH = 53.3  # Standard NFL width
FIELD_LENGTH = 40   # Showing 40 yards total

# Scaling factors for player positions (background)
X_SCALE_BG = 0.55
Y_SCALE_BG = 0.35

# Scaling factors for routes
X_SCALE_ROUTE = 0.65
Y_SCALE_ROUTE = 0.9

# Background scaling factor (1.5x to make 15 yards appear as 10 yards)
BACKGROUND_SCALE = 1.5

# Defensive player positions (from the animation script)
DEFENSIVE_POSITIONS = {
    "dl": [(-10, 10), (-5, 10), (0, 10), (5, 10), (10, 10)],
    "lb": [(-15, 15), (0, 15), (15, 15)],
    "cb": [(-25, 20), (25, 20)],
    "s": [(-10, 25), (10, 25)]
}

class FootballFormationEditor:
    def __init__(self):
        self.fig, self.ax = None, None
        self.current_file = None
        self.data = None
    
    def load_formation_data(self, file_path):
        """Load formation data from JSON file"""
        try:
            with open(file_path, 'r') as f:
                self.data = json.load(f)
            self.current_file = file_path
            return True
        except Exception as e:
            st.error(f"Error loading file: {e}")
            return False
    
    def save_formation_data(self, file_path=None):
        """Save formation data to JSON file"""
        if file_path is None:
            file_path = self.current_file
        
        try:
            # Create directory if it doesn't exist
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            
            with open(file_path, 'w') as f:
                json.dump(self.data, f, indent=2)
            st.success(f"Successfully saved to {file_path}")
            return True
        except Exception as e:
            st.error(f"Error saving file: {e}")
            return False
    
    def list_formation_files(self):
        """List all formation JSON files in the project"""
        formation_files = []
        for root, dirs, files in os.walk(".."):
            # Skip hidden directories and the formation_editor itself
            dirs[:] = [d for d in dirs if not d.startswith('.') and d != 'formation_editor']
            
            for file in files:
                if file.endswith(".json") and "animation_data" in file:
                    full_path = os.path.join(root, file)
                    formation_files.append(full_path)
        return formation_files
    
    def draw_field(self):
        """Draw a schematic football field with formations and routes"""
        if self.fig is None:
            self.fig, self.ax = plt.subplots(figsize=(12, 9))  # Increased figure height
        
        self.ax.clear()
        
        # Draw the field background (white)
        field = Rectangle(
            xy=(-FIELD_WIDTH/2, -FIELD_LENGTH/2),
            width=FIELD_WIDTH,
            height=FIELD_LENGTH,
            facecolor='white',
            edgecolor='black',
            linewidth=1
        )
        self.ax.add_patch(field)
        
        # Draw line of scrimmage (y=0)
        self.ax.axhline(0, color='blue', linestyle='-', linewidth=3, alpha=0.7)
        
        # Draw yard lines with background scaling (1.5x)
        # This makes 15 yards appear as 10 yards (three 5-yard segments instead of two)
        for y in range(-20, 21, 5):
            # Apply background scaling
            scaled_y = y / BACKGROUND_SCALE
            
            if y == 0:  # Line of scrimmage
                continue  # Already drawn above
            elif y % 20 == 0:  # Every 10 yards (in the original scale)
                self.ax.axhline(scaled_y, color='black', linestyle='-', linewidth=2)
                # Add yard numbers on both sides (showing the original yard values)
                self.ax.text(FIELD_WIDTH/2 - 2, scaled_y, f"{abs(y/2)}", 
                            fontsize=10, ha='center', va='center',
                            bbox=dict(facecolor='white', alpha=0.7, boxstyle='round'))
                self.ax.text(-FIELD_WIDTH/2 + 2, scaled_y, f"{abs(y/2)}", 
                            fontsize=10, ha='center', va='center',
                            bbox=dict(facecolor='white', alpha=0.7, boxstyle='round'))
            else:  # Every 5 yards
                self.ax.axhline(scaled_y, color='black', linestyle='-', linewidth=0.3)
        
        # Draw hash marks (simplified) with background scaling
        for y in range(-20, 21, 1):
            if y % 10 == 0:  # Every 5 yards
                scaled_y = y / BACKGROUND_SCALE
                self.ax.plot([-FIELD_WIDTH/2, -FIELD_WIDTH/2 + 1], [scaled_y, scaled_y], 'k-', linewidth=1)
                self.ax.plot([FIELD_WIDTH/2, FIELD_WIDTH/2 - 1], [scaled_y, scaled_y], 'k-', linewidth=1)
                self.ax.text(FIELD_WIDTH/2 - 2, scaled_y, f"{abs(y/2)}", 
                            fontsize=10, ha='center', va='center',
                            bbox=dict(facecolor='white', alpha=0.7, boxstyle='round'))
                self.ax.text(-FIELD_WIDTH/2 + 2, scaled_y, f"{abs(y/2)}", 
                            fontsize=10, ha='center', va='center',
                            bbox=dict(facecolor='white', alpha=0.7, boxstyle='round'))
        
        # Draw defensive players (immutable positions)
        defensive_color = "#000080"  # Navy blue for defense
        for position_type, positions in DEFENSIVE_POSITIONS.items():
            for x, y in positions:
                scaled_x = x * X_SCALE_BG
                scaled_y = y * Y_SCALE_BG
                
                if position_type == "dl":
                    label = "D"
                elif position_type == "lb":
                    label = "L"
                elif position_type == "cb":
                    label = "C"
                elif position_type == "s":
                    label = "S"
                
                self.draw_player(scaled_x, scaled_y, defensive_color, label)
        
        # Draw formations
        if self.data and 'formation' in self.data:
            formation = self.data['formation']
            positions = formation['positions']
            
            # Draw offensive linemen
            if 'ol' in positions:
                for i, ol in enumerate(positions['ol']):
                    # Apply scaling to player positions
                    scaled_x = ol['x'] * X_SCALE_BG
                    scaled_y = ol['y'] * Y_SCALE_BG
                    self.draw_player(scaled_x, scaled_y, ol['color'], ol['label'])
            
            # Draw other players
            for key, player in positions.items():
                if key != 'ol':
                    # Apply scaling to player positions
                    scaled_x = player['x'] * X_SCALE_BG
                    scaled_y = player['y'] * Y_SCALE_BG
                    self.draw_player(scaled_x, scaled_y, player['color'], player['label'])
            
            # Draw routes - THIS IS THE PART THAT CONTROLS ROUTE DRAWING
            if 'routes' in self.data:
                for player_key, route in self.data['routes'].items():
                    if player_key in positions:
                        # Apply background scaling to starting positions
                        start_x = positions[player_key]['x'] * X_SCALE_BG
                        start_y = positions[player_key]['y'] * Y_SCALE_BG
                        self.draw_route(start_x, start_y, route['path'], route['color'])
        
        self.ax.set_xlim(-FIELD_WIDTH/2, FIELD_WIDTH/2)
        self.ax.set_ylim(-FIELD_LENGTH/2, FIELD_LENGTH/2)
        self.ax.set_aspect('equal')
        self.ax.set_title("Football Formation Editor (Line of Scrimmage at y=0)", fontsize=16, fontweight='bold')
        
        # Remove axis ticks and labels
        self.ax.set_xticks([])
        self.ax.set_yticks([])
        
        return self.fig
    
    def draw_player(self, x, y, color, label):
        """Draw a player on the field with smaller size"""
        # Smaller circle radius (reduced from 1.8 to 1.2)
        circle = Circle((x, y), radius=1.2, color=color, alpha=0.9, ec='black', linewidth=1.5)
        self.ax.add_patch(circle)
        # Smaller text
        self.ax.text(x, y, label, ha='center', va='center', 
                    color='white', fontsize=6, fontweight='bold')
    
    def draw_route(self, start_x, start_y, path, color):
        """Draw a player's route on the field - THIS FUNCTION CONTROLS ROUTE DRAWING"""
        current_x, current_y = start_x, start_y
        points = [(current_x, current_y)]
        
        for step in path:
            if 'up' in step:
                current_y += step['up'] * Y_SCALE_ROUTE
            if 'down' in step:
                current_y -= step['down'] * Y_SCALE_ROUTE
            if 'right' in step:
                current_x += step['right'] * X_SCALE_ROUTE
            if 'left' in step:
                current_x -= step['left'] * X_SCALE_ROUTE
            points.append((current_x, current_y))
        
        # Draw the route line
        x_vals, y_vals = zip(*points)
        self.ax.plot(x_vals, y_vals, color=color, linewidth=2.5, alpha=0.8)
        
        # Draw arrows along the route
        for i in range(len(points) - 1):
            dx = points[i+1][0] - points[i][0]
            dy = points[i+1][1] - points[i][1]
            if abs(dx) > 0.1 or abs(dy) > 0.1:  # Only draw arrow if there's significant movement
                self.ax.arrow(points[i][0], points[i][1], dx*0.7, dy*0.7, 
                             head_width=0.6, head_length=0.8, fc=color, ec=color, alpha=0.8)
    
    def create_formation_template(self):
        """Create a template for new formations with complete routes"""
        return {
            "formation": {
                "name": "New Formation",
                "play_name": "New Play",
                "positions": {
                    "qb": {"x": 0, "y": -7, "color": "#B85300", "label": "QB"},  # Moved forward to be visible
                    "rb": {"x": 0, "y": -4, "color": "#B85300", "label": "RB"},  # Moved forward to be visible
                    "fb": {"x": 0, "y": -2, "color": "#B85300", "label": "FB"},  # Moved forward to be visible
                    "te": {"x": 15, "y": -1.5, "color": "#B85300", "label": "TE"},
                    "wr_x": {"x": -25, "y": -1.5, "color": "#B85300", "label": "WR"},
                    "wr_z": {"x": 25, "y": -3, "color": "#B85300", "label": "WR"},
                    "ol": [
                        {"x": -10, "y": 0, "color": "#B85300", "label": "OT"},
                        {"x": -5, "y": 0, "color": "#B85300", "label": "OG"},
                        {"x": 0, "y": 0, "color": "#B85300", 'label': "C"},
                        {"x": 5, "y": 0, "color": "#B85300", "label": "OG"},
                        {"x": 10, "y": 0, "color": "#B85300", "label": "OT"}
                    ]
                }
            },
            "routes": {
                "te": {
                    "type": "flag",
                    "path": [
                        {"up": 5},
                        {"up": 5, "right": 1},
                        {"up": 6, "right": 10}
                    ],
                    "color": "#6A0572",
                    "label": "Flag Route"
                },
                "wr_z": {
                    "type": "post",
                    "path": [
                        {"up": 5},
                        {"up": 5, "left": 1},
                        {"up": 5.5, "left": 10}
                    ],
                    "color": "#FFE66D",
                    "label": "Post Route"
                },
                "wr_x": {
                    "type": "corner",
                    "path": [
                        {"up": 0.66, "right": 1},
                        {"up": 2, "right": 3},
                        {"up": 3},
                        {"up": 5},
                        {"up": 5.2, "left": 3}
                    ],
                    "color": "#FFE66D",
                    "label": "Corner Route"
                },
                "fb": {
                    "type": "flat",
                    "path": [
                        {"right": 1, "up": 4},
                        {"right": 5, "up": 5},
                        {"right": 16}
                    ],
                    "color": "#4ECDC4",
                    "label": "Flat Route"
                },
                "rb": {
                    "type": "spot",
                    "path": [
                        {"right": 2, "up": 4},
                        {"right": 3, "up": 15},
                        {"right": 3, "down": 1}
                    ],
                    "color": "#4ECDC4",
                    "label": "Spot Route"
                }
            },
            "protection": {
                "scheme": "146",
                "assignments": [
                    {"ol_index": 0, "dl_index": 0},
                    {"ol_index": 1, "dl_index": 1},
                    {"ol_index": 2, "dl_index": 2},
                    {"ol_index": 3, "dl_index": 3},
                    {"ol_index": 4, "dl_index": 4}
                ]
            },
            "read_progression": [
                {"player": "wr_z", "route": "post", "color": "#FFE66D", "label": "First Read"},
                {"player": "te", "route": "flag", "color": "#6A0572", "label": "Second Read"},
                {"player": "wr_x", "route": "corner", "color": "#FFE66D", "label": "Third Read"},
                {"player": "fb", "route": "flat", "color": "#4ECDC4", "label": "Checkdown 1"},
                {"player": "rb", "route": "spot", "color": "#4ECDC4", "label": "Checkdown 2"}
            ],
            "passing_options": {
                "primary": ["wr_z", "te", "wr_x"],
                "checkdowns": ["fb", "rb"]
            }
        }

def main():
    st.title("🏈 American Football Formation Editor")
    
    # Initialize the editor in session state
    if 'editor' not in st.session_state:
        st.session_state.editor = FootballFormationEditor()
    
    editor = st.session_state.editor
    
    # Sidebar for file operations
    st.sidebar.header("File Operations")
    
    # List available formation files
    formation_files = editor.list_formation_files()
    
    if formation_files:
        selected_file = st.sidebar.selectbox("Select Formation File", formation_files)
        
        col1, col2 = st.sidebar.columns(2)
        with col1:
            if st.button("Load Formation") and selected_file:
                if editor.load_formation_data(selected_file):
                    st.sidebar.success(f"Loaded {selected_file}")
                    st.rerun()
        with col2:
            if st.button("New Formation"):
                editor.data = editor.create_formation_template()
                editor.current_file = None
                st.sidebar.success("Created new formation template")
                st.rerun()
    else:
        st.sidebar.info("No formation files found. Create a new one.")
        if st.sidebar.button("New Formation"):
            editor.data = editor.create_formation_template()
            editor.current_file = None
            st.sidebar.success("Created new formation template")
            st.rerun()
    
    # Display the formation if data is loaded
    if editor.data:
        # Formation visualization at the top
        st.header("Formation Visualization")
        fig = editor.draw_field()
        st.pyplot(fig)
        
        # Editor options below
        col1, col2 = st.columns([3, 1])
        with col1:
            st.header("Formation Editor")
        with col2:
            # Place the Update Visualization button next to the header
            if st.button("Update Visualization", key="update_positions"):
                st.rerun()
        
        # Create tabs for better organization
        tab1, tab2, tab3 = st.tabs(["Formation Details", "Player Positions", "Routes & Strategy"])
        
        with tab1:
            # Formation metadata
            col1, col2 = st.columns(2)
            with col1:
                formation_name = st.text_input("Formation Name", 
                                             value=editor.data['formation']['name'],
                                             key="formation_name")
            with col2:
                play_name = st.text_input("Play Name", 
                                        value=editor.data['formation']['play_name'],
                                        key="play_name")
            
            editor.data['formation']['name'] = formation_name
            editor.data['formation']['play_name'] = play_name
            
        with tab2:
            # Player position editing
            st.subheader("Player Positions")
            positions = editor.data['formation']['positions']
            
            # Group players by position type
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("**Offensive Line:**")
                if 'ol' in positions:
                    for i, ol_player in enumerate(positions['ol']):
                        with st.expander(f"{ol_player['label']} (OL {i})"):
                            # Display scaled values for editing but store unscaled values
                            scaled_x = ol_player['x'] * X_SCALE_BG
                            scaled_y = ol_player['y'] * Y_SCALE_BG
                            new_x = st.number_input(f"X Position {i}", 
                                                   value=float(scaled_x), 
                                                   key=f"ol_x_{i}")
                            new_y = st.number_input(f"Y Position {i}", 
                                                   value=float(scaled_y), 
                                                   key=f"ol_y_{i}")
                            ol_player['x'] = new_x / X_SCALE_BG
                            ol_player['y'] = new_y / Y_SCALE_BG
                            ol_player['label'] = st.text_input(f"Label {i}", 
                                                             value=ol_player['label'], 
                                                             key=f"ol_label_{i}")
                            ol_player['color'] = st.color_picker(f"Color {i}", 
                                                               value=ol_player['color'], 
                                                               key=f"ol_color_{i}")
                
                st.write("**Skill Positions:**")
                skill_positions = {k: v for k, v in positions.items() if k != 'ol'}
                for player_key, player_data in skill_positions.items():
                    with st.expander(player_data['label']):
                        # Display scaled values for editing but store unscaled values
                        scaled_x = player_data['x'] * X_SCALE_BG
                        scaled_y = player_data['y'] * Y_SCALE_BG
                        new_x = st.number_input(f"X Position {player_key}", 
                                               value=float(scaled_x), 
                                               key=f"{player_key}_x")
                        new_y = st.number_input(f"Y Position {player_key}", 
                                               value=float(scaled_y), 
                                               key=f"{player_key}_y")
                        player_data['x'] = new_x / X_SCALE_BG
                        player_data['y'] = new_y / Y_SCALE_BG
                        player_data['label'] = st.text_input(f"Label {player_key}", 
                                                           value=player_data['label'], 
                                                           key=f"{player_key}_label")
                        player_data['color'] = st.color_picker(f"Color {player_key}", 
                                                             value=player_data['color'], 
                                                             key=f"{player_key}_color")
            
        with tab3:
            # Route editing
            st.subheader("Routes")
            if 'routes' not in editor.data:
                editor.data['routes'] = {}
                
            route_players = ['te', 'wr_z', 'wr_x', 'fb', 'rb']
            for player_key in route_players:
                if player_key not in editor.data['routes']:
                    editor.data['routes'][player_key] = {
                        "type": "custom",
                        "path": [{"up": 5}],
                        "color": "#FFFFFF",
                        "label": f"{player_key.upper()} Route"
                    }
            
            for player_key, route_data in editor.data['routes'].items():
                with st.expander(f"Route for {player_key.upper()}"):
                    # Route type
                    route_type = st.selectbox(
                        "Route Type",
                        ["flag", "post", "corner", "flat", "spot", "custom","backfield", "break", "checkdown", "combo", "comeback", "crossing", "curl", "deep", "double_move", "fade", "hitch", "hook", "in", "option", "out", "post", "quick", "slant", "spot", "vertical","volunteer", "custom"],
                        index=["flag", "post", "corner", "flat", "spot", "custom","backfield", "break", "checkdown", "combo", "comeback", "crossing", "curl", "deep", "double_move", "fade", "hitch", "hook", "in", "option", "out", "post", "quick", "slant", "spot", "vertical","volunteer", "custom"].index(
                            route_data.get("type", "custom")
                        ),
                        key=f"route_type_{player_key}"
                    )
                    route_data['type'] = route_type
                    
                    # Route color
                    route_data['color'] = st.color_picker(
                        "Route Color",
                        value=route_data.get("color", "#FFFFFF"),
                        key=f"route_color_{player_key}"
                    )
                    
                    # Route label
                    route_data['label'] = st.text_input(
                        "Route Label",
                        value=route_data.get("label", f"{player_key.upper()} Route"),
                        key=f"route_label_{player_key}"
                    )
                    
                    # Path editing
                    st.write("Path Steps:")
                    if 'path' not in route_data or not route_data['path']:
                        route_data['path'] = [{"up": 5}]
                    
                    for i, step in enumerate(route_data['path']):
                        col1, col2, col3, col4 = st.columns(4)
                        with col1:
                            up = st.number_input(f"Up {i}", value=step.get("up", 0), 
                                               key=f"path_{player_key}_up_{i}")
                        with col2:
                            down = st.number_input(f"Down {i}", value=step.get("down", 0), 
                                                 key=f"path_{player_key}_down_{i}")
                        with col3:
                            right = st.number_input(f"Right {i}", value=step.get("right", 0), 
                                                  key=f"path_{player_key}_right_{i}")
                        with col4:
                            left = st.number_input(f"Left {i}", value=step.get("left", 0), 
                                                 key=f"path_{player_key}_left_{i}")
                        
                        # Update the step
                        new_step = {}
                        if up > 0: new_step['up'] = up
                        if down > 0: new_step['down'] = down
                        if right > 0: new_step['right'] = right
                        if left > 0: new_step['left'] = left
                        
                        route_data['path'][i] = new_step
                    
                    # Add/remove path steps
                    col1, col2 = st.columns(2)
                    with col1:
                        if st.button("Add Step", key=f"add_step_{player_key}"):
                            route_data['path'].append({"up": 5})
                            st.rerun()
                    with col2:
                        if st.button("Remove Step", key=f"remove_step_{player_key}") and len(route_data['path']) > 1:
                            route_data['path'].pop()
                            st.rerun()
            
            # Strategy options
            st.subheader("Strategy")
            if 'read_progression' not in editor.data:
                editor.data['read_progression'] = []
            
            if 'passing_options' not in editor.data:
                editor.data['passing_options'] = {"primary": [], "checkdowns": []}
        
        # Save options at the bottom
        st.divider()
        st.subheader("Save Options")
        if editor.current_file:
            save_path = editor.current_file
        else:
            save_path = st.text_input("Save Path", "formations/new_formation/animation_data.json")
        
        if st.button("Save Formation", type="primary"):
            if editor.save_formation_data(save_path):
                st.rerun()
    
    else:
        st.info("Please load a formation or create a new one to get started.")

if __name__ == "__main__":
    main()