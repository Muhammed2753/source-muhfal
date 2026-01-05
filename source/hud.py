# hud.py
from ursina import *

class MatchHUD(Entity):
    def __init__(self, match_manager, **kwargs):
        super().__init__(**kwargs)
        self.match_manager = match_manager

        # --- Scoreboard ---
        self.score_text = Text(
            text=self._get_score_text(),
            scale=2,
            origin=(0, 0),
            position=(0, 0.45),
            color=color.white
        )

        # --- Timer ---
        self.timer_text = Text(
            text=self._get_timer_text(),
            scale=1.5,
            origin=(0, 0),
            position=(0, 0.4),
            color=color.yellow
        )

        # --- Active Player Info ---
        self.active_player_text = Text(
            text=self._get_active_player_text(),
            scale=1.2,
            origin=(0, 0),
            position=(0, 0.35),
            color=color.azure
        )

    # --- Helpers ---
    def _get_score_text(self):
        return f"{self.match_manager.team1_name} {self.match_manager.team1_score} : {self.match_manager.team2_score} {self.match_manager.team2_name}"

    def _get_timer_text(self):
        minutes = self.match_manager.elapsed_time // 60
        seconds = self.match_manager.elapsed_time % 60
        return f"{minutes:02}:{seconds:02}"

    def _get_active_player_text(self):
        player = self.match_manager.active_player
        if player:
            return f"{player['name']} ({player['num']}) - {player['pos']}"
        return ""

    # --- Update HUD ---
    def update(self):
        self.score_text.text = self._get_score_text()
        self.timer_text.text = self._get_timer_text()
        self.active_player_text.text = self._get_active_player_text()
