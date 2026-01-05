# field.py
from ursina import Entity, color, Vec3, Text
import config

def create_pitch():
    """Draws the pitch, center circle, boxes, goals, and corner flags."""
    # Pitch base
    Entity(model='plane', scale=(config.PITCH_LENGTH, 1, config.PITCH_WIDTH), color=config.PITCH_COLOR, collider='box')

    # Pitch lines (borders)
    Entity(model='cube', scale=(config.PITCH_LENGTH, 0.2, 0.5), position=(0,0.1,config.PITCH_WIDTH/2), color=config.LINE_COLOR)
    Entity(model='cube', scale=(config.PITCH_LENGTH, 0.2, 0.5), position=(0,0.1,-config.PITCH_WIDTH/2), color=config.LINE_COLOR)
    Entity(model='cube', scale=(0.5, 0.2, config.PITCH_WIDTH), position=(config.PITCH_LENGTH/2,0.1,0), color=config.LINE_COLOR)
    Entity(model='cube', scale=(0.5, 0.2, config.PITCH_WIDTH), position=(-config.PITCH_LENGTH/2,0.1,0), color=config.LINE_COLOR)

    # Center circle
    Entity(model='circle', scale=(config.CENTER_CIRCLE_RADIUS*2,1,config.CENTER_CIRCLE_RADIUS*2), color=color.clear, collider='mesh', rotation_x=90, position=(0,0.05,0))
    Entity(model='circle', scale=(1,1,1), color=config.LINE_COLOR, rotation_x=90, position=(0,0.1,0))  # small center spot

    # Penalty boxes (18-yard)
    for side in [-1, 1]:
        Entity(model='cube', scale=(config.PENALTY_BOX_18[1],0.2,config.PENALTY_BOX_18[0]),
               position=(0,0.1,side*(config.PITCH_LENGTH/2 - config.PENALTY_BOX_18[0]/2)),
               color=color.clear, collider='box')
        # Goal box (6-yard)
        Entity(model='cube', scale=(config.GOAL_BOX_6[1],0.2,config.GOAL_BOX_6[0]),
               position=(0,0.1,side*(config.PITCH_LENGTH/2 - config.GOAL_BOX_6[0]/2)),
               color=color.clear, collider='box')
        # Goal posts
        goal_x = config.GOAL_BOX_6[1]/2
        goal_z = side*(config.PITCH_LENGTH/2 + config.GOAL_HEIGHT/2)
        Entity(model='cube', scale=(0.5, config.GOAL_HEIGHT, config.GOAL_WIDTH), position=(0, config.GOAL_HEIGHT/2, side*config.PITCH_LENGTH/2), color=config.GOAL_COLOR, collider='box')

    # Corner flags
    for x in [-config.PITCH_WIDTH/2, config.PITCH_WIDTH/2]:
        for z in [-config.PITCH_LENGTH/2, config.PITCH_LENGTH/2]:
            Entity(model='cone', scale=(0.5,3,0.5), position=(x,1.5,z), color=config.CORNER_FLAG_COLOR)
