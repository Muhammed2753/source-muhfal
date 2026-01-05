# config.py
from ursina import color

# --- Window / Display ---
WINDOW_TITLE = "FC26 Mini Soccer"
WINDOW_FULLSCREEN = False
WINDOW_BORDERLESS = False
SCREEN_WIDTH = 1366
SCREEN_HEIGHT = 768

# --- Pitch dimensions (Ursina units, adjust to taste) ---
PITCH_LENGTH = 120
PITCH_WIDTH = 80
CENTER_CIRCLE_RADIUS = 10
PENALTY_BOX_18 = (18, 44)  # depth, width
GOAL_BOX_6 = (6, 20)       # depth, width
GOAL_WIDTH = 24
GOAL_HEIGHT = 8

# --- Player scaling ---
PLAYER_SCALE = (1, 2.2, 1)  # width, height, depth
PLAYER_BODY_RADIUS = 0.5
PLAYER_LEG_RADIUS = 0.2
PLAYER_ARM_RADIUS = 0.15
PLAYER_HEAD_RADIUS = 0.3

# --- Ball ---
BALL_RADIUS = 0.5
BALL_SPEED = 0.6
BALL_STICK_DISTANCE = 1.5

# --- Match settings ---
MATCH_MINUTES = 5  # default, editable in UI
DIFFICULTY_SETTINGS = {
    'Beginner': {'ai_speed': 0.1, 'press_chance': 0.05, 'pass_prob': 0.05,  'shoot_prob': 0.01},
    'Intermediate': {'ai_speed': 0.15, 'press_chance': 0.1, 'pass_prob': 0.1, 'shoot_prob': 0.03},
    'Advanced': {'ai_speed': 0.22, 'press_chance': 0.2, 'pass_prob': 0.2, 'shoot_prob': 0.05}
}

# --- Colors ---
PITCH_COLOR = color.green.tint(-0.2)
LINE_COLOR = color.white
GOAL_COLOR = color.white
CORNER_FLAG_COLOR = color.red
PLAYER_HOME_COLOR = color.red
PLAYER_AWAY_COLOR = color.blue
REFEREE_COLOR = color.yellow

# --- Kits ---
HOME_KIT = "assets/kits/man_utd.png"
AWAY_KIT = "assets/kits/man_city.png"

# --- Misc ---
FPS = 60
