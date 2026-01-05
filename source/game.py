from ursina import *
import random, time, math

app = Ursina()
window.title = "FC26 Mini Soccer"
window.borderless = False
window.fullscreen = False

# --- Game State ---
game_paused = False
paused_time = 0
match_over = False
difficulty = None

# --- Difficulty Settings ---
difficulty_settings = {
    'Beginner':   {'ai_speed': 0.25, 'press_chance': 0.30, 'pass_prob': 0.55, 'shoot_prob': 0.35, 'gk_reflex': 0.25, 'dribble_skill': 0.3},
    'Amateur':    {'ai_speed': 0.32, 'press_chance': 0.40, 'pass_prob': 0.65, 'shoot_prob': 0.45, 'gk_reflex': 0.45, 'dribble_skill': 0.45},
    'Semi-pro':   {'ai_speed': 0.42, 'press_chance': 0.48, 'pass_prob': 0.75, 'shoot_prob': 0.60, 'gk_reflex': 0.65, 'dribble_skill': 0.6},
    'Pro':        {'ai_speed': 0.52, 'press_chance': 0.52, 'pass_prob': 0.82, 'shoot_prob': 0.70, 'gk_reflex': 0.80, 'dribble_skill': 0.75},
    'Legendary':  {'ai_speed': 0.65, 'press_chance': 0.85, 'pass_prob': 0.92, 'shoot_prob': 0.82, 'gk_reflex': 0.92, 'dribble_skill': 0.85},
    'World Class':{'ai_speed': 0.75, 'press_chance': 0.95, 'pass_prob': 0.96, 'shoot_prob': 0.88, 'gk_reflex': 0.97, 'dribble_skill': 0.95},
}

# --- Globals ---
player_speed = 0.28
match_length = 90
start_time = 0

ball_carrier = None
players_blue, players_red = [], []
positions_blue, positions_red = [], []
ball = None
score_blue, score_red = 0, 0
controlled_index = 8
kick_power = 0

playing_width = 68
field_width = 75
field_length = 120

goal_left_x, goal_right_x = -52, 52
goal_z_range = 15

# --- CAMERA ---
camera_base_offset = Vec3(-15, 18, -25)
camera.rotation_x = 25
camera.rotation_y = -10

# Game state flags
throw_in = False
corner_kick = False
free_kick = False
penalty_kick = False
last_touch_team = "blue"
restart_position = Vec3(0, 0, 0)
set_piece_taker = None
set_piece_target = None

# UI Elements
ui_elements = []
game_entities = []

# --- CLEAN DESTROY FUNCTION ---
def destroy_all_game_entities():
    global ball, ball_carrier, players_blue, players_red
    ball_carrier = None
    
    for entity in game_entities:
        destroy(entity)
    game_entities.clear()
    
    players_blue.clear()
    players_red.clear()
    
    global score_blue, score_red, match_over, game_paused, throw_in, corner_kick, free_kick, penalty_kick
    score_blue = 0
    score_red = 0
    match_over = False
    game_paused = False
    throw_in = False
    corner_kick = False
    free_kick = False
    penalty_kick = False

# --- Difficulty Panel ---
difficulty_panel = WindowPanel(content=None, position=(0.01, 0.1), scale=(0.35, 0.7), popup=True)
Text("Select your difficulty:", parent=difficulty_panel, y=0.5, x=0.1, scale=5, color=color.white)
btn_colors = [color.red, color.orange, color.yellow, color.green, color.blue, color.violet]
btn_names = list(difficulty_settings.keys())
for i, name in enumerate(btn_names):
    Button(text=name, parent=difficulty_panel, color=btn_colors[i], scale=(1, 0.15),
           position=(0, 0.3 - (i * 0.2)), on_click=Func(lambda level=name: start_game(level)))

def start_game(level):
    global difficulty, start_time
    difficulty = level
    difficulty_panel.enabled = False
    init_game()
    kickoff()
    start_time = time.time()

# --- Pause Menu ---
def setup_pause_menu():
    global pause_menu
    if 'pause_menu' in globals():
        destroy(pause_menu)
    
    pause_menu = WindowPanel(
        title='Game Paused',
        content=(
            Button('Resume', color=color.green, on_click=resume_game),
            Button('Quit to Menu', color=color.red, on_click=quit_to_menu),
        ),
        popup=True,
        enabled=False
    )

def resume_game():
    global game_paused
    game_paused = False
    if 'pause_menu' in globals():
        pause_menu.enabled = False

def quit_to_menu():
    global game_paused, difficulty
    game_paused = False
    difficulty = None
    destroy_all_game_entities()
    if 'pause_menu' in globals():
        pause_menu.enabled = False
    difficulty_panel.enabled = True

def toggle_pause():
    global game_paused, paused_time
    game_paused = not game_paused
    if game_paused:
        paused_time = time.time()
        setup_pause_menu()
        pause_menu.enabled = True
    else:
        global start_time
        pause_duration = time.time() - paused_time
        start_time += pause_duration
        if 'pause_menu' in globals():
            pause_menu.enabled = False

# --- PROFESSIONAL PLAYER CREATION ---
def create_player(position, team_color, kit_color, is_goalkeeper=False):
    """Create a professional-looking footballer"""
    if is_goalkeeper:
        body_scale = (1.4, 3.0, 1.4)  # Taller goalkeeper
        y_position = 1.5  # Higher position to avoid floating
    else:
        body_scale = (1.1, 2.2, 1.1)
        y_position = 0.5  # Ground level
    
    body = Entity(
        model='capsule',
        color=team_color,
        scale=body_scale,
        position=position + Vec3(0, y_position, 0),
        collider='box',
        collision=True
    )
    
    head = Entity(
        parent=body,
        model='sphere',
        color=color.peach,
        scale=0.8,
        position=(0, 1.2, 0)
    )
    
    if not is_goalkeeper:
        jersey = Entity(
            parent=body,
            model='cube',
            color=kit_color,
            scale=(0.9, 1.4, 0.9),
            position=(0, 0.7, 0)
        )
        if team_color == color.white:  # Blue team
            stripe = Entity(
                parent=jersey,
                model='cube',
                color=color.blue,
                scale=(0.1, 1.4, 0.9),
                position=(0, 0, 0)
            )
        else:  # Red team
            stripe = Entity(
                parent=jersey,
                model='cube',
                color=color.red,
                scale=(0.9, 0.1, 0.9),
                position=(0, 0, 0)
            )
    
    leg_offset = -0.9 if not is_goalkeeper else -1.2
    left_leg = Entity(
        parent=body,
        model='cube',
        color=color.black if not is_goalkeeper else team_color,
        scale=(0.3, 0.8, 0.3),
        position=(-0.2, leg_offset, 0)
    )
    right_leg = Entity(
        parent=body,
        model='cube',
        color=color.black if not is_goalkeeper else team_color,
        scale=(0.3, 0.8, 0.3),
        position=(0.2, leg_offset, 0)
    )
    
    foot_offset = -1.2 if not is_goalkeeper else -1.5
    left_foot = Entity(
        parent=body,
        model='cube',
        color=color.brown,
        scale=(0.4, 0.2, 0.5),
        position=(-0.2, foot_offset, 0.2)
    )
    right_foot = Entity(
        parent=body,
        model='cube',
        color=color.brown,
        scale=(0.4, 0.2, 0.5),
        position=(0.2, foot_offset, 0.2)
    )
    
    body.team = 'blue' if team_color == color.white else 'red'
    body.is_goalkeeper = is_goalkeeper
    return body

# --- Helper Functions ---
def commentary(msg):
    commentary_text.text = msg
    invoke(setattr, commentary_text, "text", "", delay=3)

def distance_point_to_point(a, b):
    return (a - b).length()

def get_nearest_teammate_blue(idx):
    nearest, best_dist = None, 999
    for i, p in enumerate(players_blue):
        if i == idx: continue
        d = distance_point_to_point(p.position, players_blue[idx].position)
        if d < best_dist:
            best_dist = d
            nearest = p
    return nearest

def get_nearest_teammate_red(idx):
    nearest, best_dist = None, 999
    for i, p in enumerate(players_red):
        if i == idx: continue
        d = distance_point_to_point(p.position, players_red[idx].position)
        if d < best_dist:
            best_dist = d
            nearest = p
    return nearest

def avoid_overlap_all():
    all_entities = players_blue + players_red + [goalkeeper_blue, goalkeeper_red]
    min_dist = 2.4
    for i in range(len(all_entities)):
        for j in range(i+1, len(all_entities)):
            a, b = all_entities[i], all_entities[j]
            if not a or not b: continue
            dist = distance_point_to_point(a.position, b.position)
            if dist < 0.01:
                a.x += random.uniform(-0.1, 0.1)
                b.x += random.uniform(-0.1, 0.1)
                dist = distance_point_to_point(a.position, b.position)
            if 0.01 < dist < min_dist:
                push_dir = (a.position - b.position).normalized()
                a.position += push_dir * (min_dist - dist) * 0.5
                b.position -= push_dir * (min_dist - dist) * 0.5

def track_last_touch():
    global last_touch_team, ball_carrier
    if ball_carrier in players_blue:
        last_touch_team = "blue"
    elif ball_carrier in players_red:
        last_touch_team = "red"

# --- FIXED VECTOR REFLECTION (no .reflect() method) ---
def reflect_vector(velocity, normal):
    """Manual vector reflection since Vec3.reflect() doesn't exist"""
    dot_product = velocity.dot(normal)
    reflection = velocity - normal * (2 * dot_product)
    return reflection

def throw_in_restart():
    global throw_in, restart_position, set_piece_taker
    throw_in = True
    restart_position = Vec3(ball.x, 1.0, clamp(ball.z, -field_width/2 + 1, field_width/2 - 1))
    ball.position = restart_position
    ball.velocity = Vec3(0, 0, 0)
    ball_carrier = None
    
    restart_team = "red" if last_touch_team == "blue" else "blue"
    
    if restart_team == "blue":
        set_piece_taker = min(players_blue, key=lambda p: distance_point_to_point(p.position, restart_position))
        set_piece_taker.position = restart_position + Vec3(0, 0, -2 if restart_position.z > 0 else 2)
    else:
        set_piece_taker = min(players_red, key=lambda p: distance_point_to_point(p.position, restart_position))
        set_piece_taker.position = restart_position + Vec3(0, 0, -2 if restart_position.z > 0 else 2)
    
    commentary(f"Throw-in for Manchester {restart_team.capitalize()}")
    invoke(execute_throw_in, delay=2)

def execute_throw_in():
    global throw_in
    throw_in = False
    # Execute throw-in
    direction = Vec3(0, 0.5, 0)  # Throw slightly upward
    if set_piece_taker.team == "blue":
        direction += Vec3(1, 0, 0)
    else:
        direction += Vec3(-1, 0, 0)
    ball.velocity = direction.normalized() * 20
    commentary("Throw-in executed!")

def corner_kick_restart():
    global corner_kick, restart_position, set_piece_taker, set_piece_target
    corner_kick = True
    restart_team = "blue" if ball.x < 0 else "red"
    restart_position = Vec3(
        -52 if ball.x < 0 else 52,
        1,
        33.75 if ball.z > 0 else -33.75
    )
    ball.position = restart_position
    ball.velocity = Vec3(0, 0, 0)
    ball_carrier = None
    
    if restart_team == "blue":
        set_piece_taker = players_blue[5] if restart_position.z > 0 else players_blue[6]
        set_piece_taker.position = restart_position + Vec3(1, 0, 0)
        # Set target for cross
        set_piece_target = Vec3(-45, 2, 8 if restart_position.z > 0 else -8)
    else:
        set_piece_taker = players_red[6] if restart_position.z > 0 else players_red[8]
        set_piece_taker.position = restart_position + Vec3(-1, 0, 0)
        set_piece_target = Vec3(45, 2, 8 if restart_position.z > 0 else -8)
    
    commentary(f"Corner kick for Manchester {restart_team.capitalize()}")
    invoke(execute_corner_kick, delay=2)

def execute_corner_kick():
    global corner_kick
    corner_kick = False
    if set_piece_taker and set_piece_target:
        direction = (set_piece_target - set_piece_taker.position).normalized()
        ball.velocity = direction * 25
        commentary("Cross into the box!")

def kickoff(scorer=None, halftime=False):
    global controlled_index, ball_carrier, last_touch_team
    ball.position = Vec3(0, 1, 0)
    ball.velocity = Vec3(0, 0, 0)
    ball_carrier = None
    controlled_index = 8
    last_touch_team = "blue"

    for i, p in enumerate(players_blue):
        p.position = Vec3(positions_blue[i])
    for i, p in enumerate(players_red):
        p.position = Vec3(positions_red[i])

    goalkeeper_blue.position = Vec3(goal_right_x-2, 1.5, 0)
    goalkeeper_red.position = Vec3(goal_left_x+2, 1.5, 0)

    if halftime:
        last_touch_team = "red"
        commentary("Second half — Manchester Red kick-off!")
    elif scorer == "blue":
        last_touch_team = "red"
        commentary("Manchester Red kick-off!")
    elif scorer == "red":
        last_touch_team = "blue"
        commentary("Manchester Blue kick-off!")
    else:
        last_touch_team = "blue"
        commentary("Kick-off!")

def update_ball_carrier():
    global ball_carrier
    
    if ball_carrier:
        if distance_point_to_point(ball_carrier.position, ball.position) > 2.8:
            ball_carrier = None
        return

    for p in players_blue + players_red:
        if distance_point_to_point(p.position, ball.position) < 2.0:
            ball_carrier = p
            ball.velocity = Vec3(0, 0, 0)
            track_last_touch()
            return

# --- Init Game ---
def init_game():
    global ui_elements, game_entities, players_blue, players_red
    global goalkeeper_blue, goalkeeper_red
    destroy_all_game_entities()
    
    for element in ui_elements:
        destroy(element)
    ui_elements.clear()
    
    # === YOUR ORIGINAL FIELD CODE ===
    Entity(model='plane', texture='grass', texture_scale=(30, 30), color=color.green,
           scale=(field_length, 1, field_width), position=(0, 0, 0))
    center_line_length = playing_width
    Entity(model='cube', color=color.white, scale=(0.1, 0.5, center_line_length), position=(0, 0.01, 0))
    sideline_z_top = playing_width / 2
    sideline_z_bottom = -playing_width / 2
    Entity(model='cube', color=color.white, scale=(104, 0.05, 0.35), position=(0, 0.01, sideline_z_top))
    Entity(model='cube', color=color.white, scale=(104, 0.05, 0.35), position=(0, 0.01, sideline_z_bottom))
    ring = Entity(model=Circle(50), color=color.white, scale=(2.5), position=(0, 0.02, 0), rotation=(90))
    ring = Entity(model=Circle(150, mode='line'), color=color.white, scale=(20), position=(0, 0.02, 0), rotation=(90))

    post_thickness = 0.7
    post_width = 30
    post_height = 10
    for gx in [goal_left_x, goal_right_x]:
        Entity(model='cube', color=color.white, scale=(post_thickness, post_height, post_thickness), position=(gx, post_height/2, -post_width/2))
        Entity(model='cube', color=color.white, scale=(post_thickness, post_height, post_thickness), position=(gx, post_height/2, post_width/2))
        Entity(model='cube', color=color.white, scale=(post_thickness, post_height, post_width), position=(gx, post_height, 0))
    Entity(model='cube', color=color.white, scale=(0.1, 0.5, 67.5), position=(52, 0.01, 0))
    Entity(model='cube', color=color.white, scale=(0.1, 0.5, 67.5), position=(-52, 0.01, 0))
    penalty_depth = 25.0
    penalty_width = 21
    left_pen_x = goal_left_x + 25
    Entity(model='cube', color=color.white, scale=(0.1, 0.02, penalty_width*2), position=(left_pen_x, 0.02, 0))
    Entity(model='cube', color=color.white, scale=(penalty_depth, 0.02, 0.1), position=(left_pen_x - penalty_depth/2, 0.02, -penalty_width))
    Entity(model='cube', color=color.white, scale=(penalty_depth, 0.02, 0.1), position=(left_pen_x - penalty_depth/2, 0.02, penalty_width))
    right_pen_x = goal_right_x - 25
    Entity(model='cube', color=color.white, scale=(0.1, 0.02, penalty_width*2), position=(right_pen_x, 0.02, 0))
    Entity(model='cube', color=color.white, scale=(penalty_depth, 0.02, 0.1), position=(right_pen_x + penalty_depth/2, 0.02, -penalty_width))
    Entity(model='cube', color=color.white, scale=(penalty_depth, 0.02, 0.1), position=(right_pen_x + penalty_depth/2, 0.02, penalty_width))

    penalty_depth = 16.5
    penalty_width = 15
    left_pen_x = goal_left_x + 16.5
    Entity(model='cube', color=color.white, scale=(0.1, 0.02, penalty_width*2), position=(left_pen_x, 0.02, 0))
    Entity(model='cube', color=color.white, scale=(penalty_depth, 0.02, 0.1), position=(left_pen_x - penalty_depth/2, 0.02, -penalty_width))
    ring = Entity(model=Circle(50), color=color.white, scale=(2.5), position=(left_pen_x, 3, -3), rotation=(90))
    Entity(model='cube', color=color.white, scale=(penalty_depth, 0.02, 0.1), position=(left_pen_x - penalty_depth/2, 0.02, penalty_width))
    right_pen_x = goal_right_x - 16.5
    Entity(model='cube', color=color.white, scale=(0.1, 0.02, penalty_width*2), position=(right_pen_x, 0.02, 0))
    Entity(model='cube', color=color.white, scale=(penalty_depth, 0.02, 0.1), position=(right_pen_x + penalty_depth/2, 0.02, -penalty_width))
    ring = Entity(model=Circle(50), color=color.white, scale=(2.5), position=(right_pen_x, 3, -3), rotation=(90))
    Entity(model='cube', color=color.white, scale=(penalty_depth, 0.02, 0.1), position=(right_pen_x + penalty_depth/2, 0.02, penalty_width))
    # === END FIELD ===

    # === CORNER FLAGS AND ARCS ===
    corner_positions = [
        Vec3(-52, 0, -33.75), Vec3(-52, 0, 33.75), Vec3(52, 0, -33.75), Vec3(52, 0, 33.75)
    ]
    
    for pos in corner_positions:
        flag_post = Entity(model='cube', color=color.white, scale=(0.2, 3, 0.2), position=pos + Vec3(0, 1.5, 0))
        arc_points = []
        if pos.x < 0 and pos.z < 0:
            for angle in range(0, 91, 10):
                rad = math.radians(angle)
                arc_points.append(Vec3(pos.x + math.cos(rad)*2, 0.02, pos.z + math.sin(rad)*2))
        elif pos.x < 0 and pos.z > 0:
            for angle in range(90, 181, 10):
                rad = math.radians(angle)
                arc_points.append(Vec3(pos.x + math.cos(rad)*2, 0.02, pos.z + math.sin(rad)*2))
        elif pos.x > 0 and pos.z < 0:
            for angle in range(270, 361, 10):
                rad = math.radians(angle)
                arc_points.append(Vec3(pos.x + math.cos(rad)*2, 0.02, pos.z + math.sin(rad)*2))
        else:
            for angle in range(180, 271, 10):
                rad = math.radians(angle)
                arc_points.append(Vec3(pos.x + math.cos(rad)*2, 0.02, pos.z + math.sin(rad)*2))
        
        arc = Entity(model=Mesh(vertices=arc_points, mode='line'), color=color.white, scale=1)
        game_entities.extend([flag_post, arc])

    # Ball
    global ball
    ball = Entity(model='sphere', color=color.orange, scale=1.8, position=(0, 1, 0), collider='sphere', collision=True)
    ball.velocity = Vec3(0, 0, 0)

    # Positions
    global positions_blue, positions_red
    positions_blue = [
        Vec3(-35, 0, -15), Vec3(-38, 0, -5), Vec3(-38, 0, 5), Vec3(-35, 0, 15),
        Vec3(-25, 0, 0), Vec3(-20, 0, -20), Vec3(-20, 0, 20), Vec3(-15, 0, 0),
        Vec3(-10, 0, -7), Vec3(-10, 0, 7)
    ]
    positions_red = [
        Vec3(35, 0, 15), Vec3(35, 0, 5), Vec3(35, 0, -5), Vec3(35, 0, -15),
        Vec3(25, 0, 5), Vec3(25, 0, -5), Vec3(15, 0, 15), Vec3(15, 0, 0),
        Vec3(15, 0, -15), Vec3(10, 0, 0)
    ]

    # Players
    players_blue.clear(); players_red.clear()
    for pos in positions_blue:
        player = create_player(pos, color.white, color.blue)
        players_blue.append(player)
        game_entities.append(player)
    for pos in positions_red:
        player = create_player(pos, color.black, color.red)
        players_red.append(player)
        game_entities.append(player)

    # Goalkeepers - FIXED: Proper size and ground position
    goalkeeper_blue = create_player(Vec3(goal_right_x-2, 0, 0), color.blue, color.blue, is_goalkeeper=True)
    goalkeeper_red = create_player(Vec3(goal_left_x+2, 0, 0), color.red, color.red, is_goalkeeper=True)
    game_entities.extend([goalkeeper_blue, goalkeeper_red])

    # UI
    global score_text, timer_text, commentary_text
    score_text = Text(text=f"Manchester Blue {score_blue} - {score_red} Manchester Red", position=(-0.5, 0.45), scale=2, color=color.black)
    timer_text = Text(text="0'", position=(0.5, 0.45), scale=2, color=color.black)
    commentary_text = Text(text="", position=(-0.1, 0.35), scale=1.5, color=color.gold)
    ui_elements.extend([score_text, timer_text, commentary_text])
    pause_btn = Button('Pause', scale=(0.1, 0.05), color=color.orange, position=(0.8, 0.45), on_click=toggle_pause)
    ui_elements.append(pause_btn)

# --- FIXED INPUT WITH PROPER TAB SWITCHING ---
def input(key):
    global controlled_index, kick_power, ball_carrier, game_paused, match_over, difficulty
    
    if game_paused or match_over or difficulty is None:
        return

    if key == 'tab':
        # Switch to next outfield player only (skip goalkeeper if present)
        controlled_index = (controlled_index + 1) % len(players_blue)
        ball_carrier = None

    if key == 'space up':
        player = players_blue[controlled_index]
        if (player.position - ball.position).length() < 3.0:
            direction = player.forward
            # Add upward arc based on kick power
            power = kick_power * 50 + 20
            upward_force = kick_power * 15  # More power = higher arc
            ball.velocity = direction.normalized() * power + Vec3(0, upward_force, 0)
            ball_carrier = None
            track_last_touch()
            commentary("Shot!")
            kick_power = 0.0

    if key == 'b':
        player = players_blue[controlled_index]
        if (player.position - ball.position).length() < 3.0:
            teammate = get_nearest_teammate_blue(controlled_index)
            if teammate:
                direction = (teammate.position - player.position).normalized()
                ball.velocity = direction * 25
                ball_carrier = None
                controlled_index = players_blue.index(teammate)
                track_last_touch()
                commentary("Pass!")

    if key == 'escape':
        toggle_pause()

# --- MAIN UPDATE ---
def update():
    global match_over, score_blue, score_red, kick_power, start_time, throw_in, ball_carrier, controlled_index, game_paused, difficulty
    global corner_kick, free_kick, penalty_kick, last_touch_team, goalkeeper_blue, goalkeeper_red
    
    if game_paused or difficulty is None:
        return
        
    settings = difficulty_settings[difficulty]

    # Timer
    if not match_over:
        elapsed = time.time() - start_time
        minutes = int(elapsed)
        timer_text.text = f"{minutes}'"
        if minutes == 45:
            commentary("Half time — Manchester Red kick-off!")
            kickoff(halftime=True)
        if elapsed >= match_length:
            match_over = True
            timer_text.text = "Full-Time"
            replay_btn = Button('Replay', scale=(0.1, 0.05), color=color.azure, position=(0, -0.4), on_click=replay)
            ui_elements.append(replay_btn)

    # Game interruptions
    if throw_in or corner_kick or free_kick or penalty_kick:
        return

    # Charge kick power
    if held_keys['space']:
        kick_power = min(kick_power + time.dt * 2.0, 1.0)

    # Player movement
    sprinting = held_keys['shift']
    actual_speed = player_speed * (1.8 if sprinting else 1.0)
    
    if players_blue:
        move_vec = Vec3(
            (held_keys['right arrow'] + held_keys['d'] - held_keys['left arrow'] - held_keys['a']) * actual_speed,
            0,
            (held_keys['down arrow'] + held_keys['s'] - held_keys['up arrow'] - held_keys['w']) * actual_speed
        )
        player = players_blue[controlled_index]
        player.position += move_vec
        
        if move_vec != Vec3(0, 0, 0):
            player.rotation_y = math.degrees(math.atan2(move_vec.x, move_vec.z))
            player.rotation_x = -10 if move_vec.length() > 0.1 else 0

    # === ENHANCED AI BEHAVIOR (FIFA 20 STYLE) ===
    blue_has_ball = ball_carrier in players_blue
    red_has_ball = ball_carrier in players_red

    # Blue AI - More intelligent behavior
    for i, p in enumerate(players_blue):
        if i == controlled_index: continue
        
        if blue_has_ball:
            # Support the attack
            if i >= 8:  # Strikers push forward
                target = positions_blue[i] + Vec3(12, 0, 0)
            elif i >= 7:  # CAM supports
                target = positions_blue[i] + Vec3(8, 0, 0)
            elif i >= 5:  # Wingers make runs
                target = positions_blue[i] + Vec3(6, 0, random.uniform(-8, 8))
            else:  # Defenders hold position
                target = positions_blue[i]
        elif red_has_ball and ball.x > -20:
            # Press the ball
            if random.random() < settings['press_chance']:
                target = ball.position + Vec3(random.uniform(-3, 3), 0, random.uniform(-3, 3))
            else:
                target = positions_blue[i]
        else:
            # Return to position
            target = positions_blue[i]
        
        dir = target - p.position
        if dir.length() > 0.5:
            p.position += dir.normalized() * settings['ai_speed'] * time.dt * 60
            p.rotation_y = math.degrees(math.atan2(dir.x, dir.z))
            p.rotation_x = -8

    # Red AI - FIFA 20 intelligent behavior
    for i, r in enumerate(players_red):
        if red_has_ball:
            # Red team has ball - make intelligent decisions
            if random.random() < settings['dribble_skill']:
                # Dribble forward
                dribble_target = r.position + r.forward * 3
                r.position = dribble_target
            elif random.random() < settings['pass_prob']:
                # Look for pass
                teammate = get_nearest_teammate_red(i)
                if teammate and distance_point_to_point(r.position, teammate.position) < 25:
                    direction = (teammate.position - r.position).normalized()
                    ball.velocity = direction * 22
                    ball_carrier = None
                    track_last_touch()
                    commentary("Manchester Red pass!")
                    continue
            elif random.random() < settings['shoot_prob'] and ball.x < -10:
                # Shoot
                z_target = random.uniform(-goal_z_range, goal_z_range)
                goal_pos = Vec3(goal_left_x - 3, 1, z_target)
                goal_dir = (goal_pos - r.position).normalized()
                power = random.uniform(30, 40)
                upward = random.uniform(5, 10)
                ball.velocity = goal_dir * power + Vec3(0, upward, 0)
                ball_carrier = None
                track_last_touch()
                commentary("Manchester Red shoots!")
                continue
            
            # Move with ball
            move_dir = r.forward * settings['ai_speed'] * 2
            r.position += move_dir
        else:
            # Red team defending or neutral
            if blue_has_ball and ball.x > 0:
                # Press the ball
                if random.random() < settings['press_chance']:
                    target = ball.position + Vec3(random.uniform(-2, 2), 0, random.uniform(-2, 2))
                else:
                    target = positions_red[i]
            else:
                # Hold position
                target = positions_red[i]
            
            dir = target - r.position
            if dir.length() > 0.5:
                r.position += dir.normalized() * settings['ai_speed'] * time.dt * 60
                r.rotation_y = math.degrees(math.atan2(dir.x, dir.z))
                r.rotation_x = -8

    # Goalkeeper AI - FIXED: Proper ground position
    gk_blue_target = Vec3(goal_right_x - 2, 0, clamp(ball.z * 0.7, -12, 12)) if ball.x > 20 else Vec3(goal_right_x - 2, 0, 0)
    if (goalkeeper_blue.position - gk_blue_target).length() > 0.5:
        goalkeeper_blue.position += (gk_blue_target - goalkeeper_blue.position).normalized() * settings['ai_speed'] * 0.7 * time.dt * 60

    gk_red_target = Vec3(goal_left_x + 2, 0, clamp(ball.z * settings['gk_reflex'], -12, 12)) if ball.x < -20 else Vec3(goal_left_x + 2, 0, 0)
    if (goalkeeper_red.position - gk_red_target).length() > 0.5:
        goalkeeper_red.position += (gk_red_target - goalkeeper_red.position).normalized() * settings['ai_speed'] * 0.7 * time.dt * 60

    # Prevent overlap
    avoid_overlap_all()

    # Keep players above ground
    for p in players_blue + players_red:
        if p.y < 0.5:
            p.y = 0.5
    if goalkeeper_blue.y < 1.5: goalkeeper_blue.y = 1.5
    if goalkeeper_red.y < 1.5: goalkeeper_red.y = 1.5

    # Update ball carrier
    update_ball_carrier()

    # Ball physics
    if ball_carrier:
        feet_pos = ball_carrier.position + Vec3(0, -0.8, 0)
        front_pos = feet_pos + ball_carrier.forward * 0.6
        ball.position = front_pos
        ball.velocity = Vec3(0, 0, 0)
        ball.y = 1.0
    else:
        ball.velocity.y -= 20 * time.dt
        ball.position += ball.velocity * time.dt
        
        if ball.y < 1:
            ball.y = 1
            if ball.velocity.y < 0:
                ball.velocity.y *= -0.5
            else:
                ball.velocity.y = 0
        
        ball.velocity *= 0.98
        
        # Wall collisions
        if abs(ball.z) > field_width/2 - 1:
            ball.velocity.z *= -0.7
        if abs(ball.x) > field_length/2 - 1:
            ball.velocity.x *= -0.7

    # === FIXED GOALKEEPER COLLISION (no .reflect()) ===
    for gk in [goalkeeper_blue, goalkeeper_red]:
        if not gk: continue
        offset = ball.position - gk.position
        dist = offset.length()
        if dist < 2.5 and ball.y < 2.5:
            normal = offset.normalized()
            ball.position = gk.position + normal * 2.5
            ball.velocity = reflect_vector(ball.velocity, normal) * 0.7
            commentary("Great save!")

    # Goal detection
    if ball.x <= goal_left_x - 1 and abs(ball.z) < goal_z_range:
        score_red += 1
        score_text.text = f"Manchester Blue {score_blue} - {score_red} Manchester Red"
        commentary("GOAL!!! (Manchester Red)")
        kickoff(scorer="red")
        return
    if ball.x >= goal_right_x + 1 and abs(ball.z) < goal_z_range:
        score_blue += 1
        score_text.text = f"Manchester Blue {score_blue} - {score_red} Manchester Red"
        commentary("GOAL!!! (Manchester Blue)")
        kickoff(scorer="blue")
        return

    # Camera
    focus = ball.position
    desired_cam_pos = focus + camera_base_offset
    if players_blue:
        controlled = players_blue[controlled_index]
        side_offset = Vec3((controlled.x - focus.x) * 0.15, 0, 0)
        desired_cam_pos += side_offset
    camera.position = lerp(camera.position, desired_cam_pos, 0.06)
    camera.look_at(focus + Vec3(0, 1.5, 0))

def replay():
    global match_over, score_blue, score_red, start_time
    match_over = False
    score_blue = 0
    score_red = 0
    score_text.text = f"Manchester Blue {score_blue} - {score_red} Manchester Red"
    timer_text.text = "0'"
    start_time = time.time()
    kickoff()
    for element in ui_elements[:]:
        if hasattr(element, 'text') and element.text == 'Replay':
            destroy(element)
            ui_elements.remove(element)

app.run()