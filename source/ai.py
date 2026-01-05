from ursina import *
import time

class AIController:
    def __init__(self, match_manager, ai_params=None):
        self.match_manager = match_manager
        # Default AI parameters (speed and pressing behavior)
        self.ai_params = ai_params or {"ai_speed": 3.5, "press": 0.05}

        # Store initial positions for formation holding
        for player in self.match_manager.players["away"]:
            player.initial_pos = player.position

    def update(self):
        players_right = self.match_manager.players["away"]
        players_left = self.match_manager.players["home"]
        ball = self.match_manager.ball

        # Determine ball carrier
        carrier = None
        for p in players_right + players_left:
            if (p.position - ball.position).length() < 2.0:
                carrier = p
                break

        for p in players_right:
            # Goalkeeper tracks ball Z-axis
            if getattr(p, "is_goalkeeper", False):
                p.position = Vec3(
                    p.position.x,
                    p.position.y,
                    lerp(p.position.z, clamp(ball.position.z, -3.5, 3.5), 0.08)
                )
                continue

            # Attacking: if our team has the ball
            if carrier and getattr(carrier, "team", "right") == "away":
                move_dir = (ball.position - p.position).normalized()
                p.position += move_dir * self.ai_params.get("ai_speed", 3.5) * time.dt
            else:
                # Hold formation
                if hasattr(p, "initial_pos"):
                    p.position = Vec3(
                        lerp(p.position.x, p.initial_pos.x, 0.02),
                        p.position.y,
                        lerp(p.position.z, p.initial_pos.z, 0.02)
                    )
