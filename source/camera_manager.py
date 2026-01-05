# camera_manager.py
from ursina import camera, Vec3, lerp, held_keys
import time  # Needed for time.dt

# Camera settings
CAM_DISTANCE = 25        # How far behind the player
CAM_HEIGHT = 12          # Height above player
CAM_LERP_SPEED = 5       # Smooth follow speed
CAM_ROTATE_SPEED = 50    # Speed when rotating with keys

def update_camera(active_player):
    """
    Smoothly follow the active player like FIFA.
    """
    global CAM_DISTANCE  # MUST be declared at the top before usage

    if not active_player:
        return

    # Desired camera position
    target_pos = active_player.position - active_player.forward * CAM_DISTANCE
    target_pos.y += CAM_HEIGHT

    # Smoothly interpolate camera position
    camera.position = lerp(camera.position, target_pos, CAM_LERP_SPEED * time.dt)

    # Look at player's head
    head_pos = active_player.position + Vec3(0, 2, 0)
    camera.look_at(head_pos)

    # Optional rotation control with arrow keys
    if held_keys['left arrow']:
        camera.rotation_y += CAM_ROTATE_SPEED * time.dt
    if held_keys['right arrow']:
        camera.rotation_y -= CAM_ROTATE_SPEED * time.dt

    # Optional zoom in/out with Q/E
    if held_keys['q']:
        CAM_DISTANCE = max(10, CAM_DISTANCE - 10 * time.dt)
    if held_keys['e']:
        CAM_DISTANCE = min(50, CAM_DISTANCE + 10 * time.dt)
