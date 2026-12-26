"""
game.py
Central game controller managing the capped variable delta-time (dt) loop,
state machine, input handling, physics updates, collision checks, audio,
and all 6 screens:
  - MENU (Main Menu)
  - READY (Pre-flight hover prompt)
  - PLAYING (Active gameplay)
  - PAUSED (Pause overlay)
  - GAME_OVER (Results + Medal + NumPy stats)
  - INSTRUCTIONS (How to play)
  - SETTINGS (Audio, difficulty, bird skin, player name, particles, reset)

Demonstrates:
- Core gameplay loops, conditionals, dictionaries, lists, sets, tuples,
  strings, functions, recursion (via ScoreManager), NumPy (via stats.py),
  and persistent JSON file handling (via storage.py).
"""

import math
import sys

import pygame

from assets_generator import ensure_assets
from audio import AudioManager
from background import ParallaxBackground
from bird import Bird
from effects import EffectsManager
from pipes import PipeManager
from score import ScoreManager, get_medal_for_score
from settings import (
    BIRD_SKIN_ORDER,
    BIRD_SKINS,
    CORAL,
    CORAL_DARK,
    CREAM,
    DIFFICULTY_ORDER,
    DIFFICULTY_PRESETS,
    FPS,
    GAME_TITLE,
    GOLD,
    GOLD_DARK,
    GRAY_BTN,
    GRAY_BTN_DARK,
    GREEN_BTN,
    GREEN_BTN_DARK,
    ICON_FILE,
    MAX_DT,
    NAVY,
    NAVY_SOFT,
    ORANGE,
    PLAYABLE_HEIGHT,
    PURPLE_BTN,
    PURPLE_BTN_DARK,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    SKY_BTN,
    SKY_BTN_DARK,
    SKY_THEMES,
    WHITE,
    WINDOW_SIZE,
)
from storage import load_settings, sanitize_player_name, save_settings
from ui import (
    Button,
    IconButton,
    TextInputBox,
    ToggleSwitch,
    VolumeSlider,
    draw_card_header,
    draw_crown,
    draw_medal,
    draw_mini_star,
    draw_outlined_text,
    draw_panel,
    draw_pause_icon,
    draw_pill,
    draw_speaker_icon,
    draw_title_banner,
    load_font,
)


# Valid game states stored in a set for clear validation
GAME_STATES = {
    "MENU",
    "READY",
    "PLAYING",
    "DYING",
    "PAUSED",
    "GAME_OVER",
    "INSTRUCTIONS",
    "SETTINGS",
}

FLAP_KEYS = {pygame.K_SPACE, pygame.K_UP, pygame.K_w}


class FlappyBirdGame:
    """Main game class: holds all objects, updates each frame, and draws screens."""

    def __init__(self, disable_audio: bool = False, headless: bool = False) -> None:
        self.headless = headless
        if not headless:
            ensure_assets()

        pygame.init()
        self.clock = pygame.time.Clock()
        self.running = True
        self.state = "MENU"
        self.previous_state = "MENU"
        self.return_to_state = "MENU"
        self.ui_time = 0.0
        self.death_timer = 0.0
        self.gameover_anim_t = 0.0
        self.reset_confirm_timer = 0.0
        self.status_banner = ""
        self.status_timer = 0.0
        self.latest_stats: dict[str, object] = {}

        # Load persistent settings and high-score data
        self.settings = load_settings()
        self.score_manager = ScoreManager()

        # Setup display window
        if headless:
            self.screen = pygame.Surface(WINDOW_SIZE)
        else:
            pygame.display.set_caption(GAME_TITLE)
            if ICON_FILE.exists():
                try:
                    pygame.display.set_icon(pygame.image.load(str(ICON_FILE)))
                except pygame.error:
                    pass
            self.screen = pygame.display.set_mode(WINDOW_SIZE)

        self.world_surface = pygame.Surface(WINDOW_SIZE)

        # Load fonts
        self.font_title = load_font(66, bold=True)
        self.font_sub = load_font(22, bold=True)
        self.font_header = load_font(30, bold=True)
        self.font_score_big = load_font(58, bold=True)
        self.font_btn = load_font(24, bold=True)
        self.font_btn_sm = load_font(19, bold=True)
        self.font_body = load_font(19, bold=True)
        self.font_body_reg = load_font(17, bold=False)
        self.font_small = load_font(15, bold=True)

        # Initialize core subsystems
        self.audio = AudioManager(
            sound_enabled=bool(self.settings["sound_enabled"]),
            music_enabled=bool(self.settings["music_enabled"]),
            volume=float(self.settings["volume"]),
            disable_audio=disable_audio or headless,
        )
        self.background = ParallaxBackground()
        self.bird = Bird(skin_name=str(self.settings["bird_skin"]))
        self.pipes = PipeManager(difficulty=str(self.settings["difficulty"]))
        self.effects = EffectsManager()
        self.effects.enabled = bool(self.settings["show_particles"])
        self.effects.set_popup_font(self.font_btn)

        # Build reusable UI widgets for each screen
        self._build_ui()
        self.latest_stats = self.score_manager.get_statistics()
        self.audio.start_music()

    def _build_ui(self) -> None:
        cx = SCREEN_WIDTH // 2

        # Main Menu buttons
        self.btn_play = Button((cx - 125, 290, 250, 62), "PLAY", GREEN_BTN, GREEN_BTN_DARK, font=load_font(28))
        self.btn_instructions = Button((cx - 195, 374, 185, 50), "HOW TO PLAY", SKY_BTN, SKY_BTN_DARK, font=self.font_btn_sm)
        self.btn_settings = Button((cx + 10, 374, 185, 50), "SETTINGS", PURPLE_BTN, PURPLE_BTN_DARK, font=self.font_btn_sm)
        self.btn_quit = Button((cx - 95, 442, 190, 44), "QUIT", CORAL, CORAL_DARK, font=self.font_btn_sm)

        # HUD icon buttons
        self.btn_hud_pause = IconButton((SCREEN_WIDTH - 42, 40), radius=22, color=ORANGE)
        self.btn_hud_sound = IconButton((SCREEN_WIDTH - 96, 40), radius=22, color=SKY_BTN)

        # Pause Menu buttons
        self.btn_resume = Button((cx - 120, 238, 240, 52), "RESUME", GREEN_BTN, GREEN_BTN_DARK, font=self.font_btn)
        self.btn_pause_restart = Button((cx - 120, 304, 240, 52), "RESTART", SKY_BTN, SKY_BTN_DARK, font=self.font_btn)
        self.btn_pause_settings = Button((cx - 120, 370, 240, 48), "SETTINGS", PURPLE_BTN, PURPLE_BTN_DARK, font=self.font_btn_sm)
        self.btn_pause_menu = Button((cx - 120, 432, 240, 48), "MAIN MENU", CORAL, CORAL_DARK, font=self.font_btn_sm)

        # Game Over buttons
        self.btn_play_again = Button((cx - 210, 466, 200, 50), "PLAY AGAIN", GREEN_BTN, GREEN_BTN_DARK, font=self.font_btn_sm)
        self.btn_over_menu = Button((cx + 10, 466, 200, 50), "MAIN MENU", SKY_BTN, SKY_BTN_DARK, font=self.font_btn_sm)

        # Instructions Back button
        self.btn_inst_back = Button((cx - 105, 474, 210, 48), "BACK TO MENU", SKY_BTN, SKY_BTN_DARK, font=self.font_btn_sm)

        # Settings screen widgets
        panel_x = cx - 290
        self.toggle_sound = ToggleSwitch((panel_x + 410, 146, 98, 34), bool(self.settings["sound_enabled"]))
        self.toggle_music = ToggleSwitch((panel_x + 410, 194, 98, 34), bool(self.settings["music_enabled"]))
        self.slider_volume = VolumeSlider((panel_x + 250, 246, 210, 28), float(self.settings["volume"]))
        self.toggle_particles = ToggleSwitch((panel_x + 410, 384, 98, 34), bool(self.settings["show_particles"]))
        self.input_player_name = TextInputBox((panel_x + 250, 428, 258, 38), str(self.settings["player_name"]))

        self.btn_diff_prev = Button((panel_x + 250, 288, 42, 36), "<", GRAY_BTN, GRAY_BTN_DARK, font=self.font_btn_sm, radius=10)
        self.btn_diff_next = Button((panel_x + 466, 288, 42, 36), ">", GRAY_BTN, GRAY_BTN_DARK, font=self.font_btn_sm, radius=10)

        self.btn_skin_prev = Button((panel_x + 250, 336, 42, 36), "<", GRAY_BTN, GRAY_BTN_DARK, font=self.font_btn_sm, radius=10)
        self.btn_skin_next = Button((panel_x + 466, 336, 42, 36), ">", GRAY_BTN, GRAY_BTN_DARK, font=self.font_btn_sm, radius=10)

        self.btn_reset_scores = Button((panel_x + 28, 492, 195, 42), "RESET SCORES", CORAL, CORAL_DARK, font=self.font_small, radius=12)
        self.btn_settings_back = Button((panel_x + 357, 492, 195, 42), "SAVE & BACK", GREEN_BTN, GREEN_BTN_DARK, font=self.font_small, radius=12)

    # ------------------------------------------------------------------
    # State Management & Actions
    # ------------------------------------------------------------------

    def set_state(self, new_state: str, transition: bool = False) -> None:
        if new_state not in GAME_STATES:
            return
        self.previous_state = self.state
        self.state = new_state
        if transition:
            self.effects.start_transition()

    def start_new_run(self, immediate_flap: bool = False) -> None:
        self.score_manager.reset_run()
        self.bird.set_skin(str(self.settings["bird_skin"]))
        self.bird.reset()
        self.pipes.set_difficulty(str(self.settings["difficulty"]))
        self.pipes.reset()
        self.background.set_level_theme(1)
        self.effects.clear()
        self.death_timer = 0.0
        self.gameover_anim_t = 0.0
        self.audio.resume_music()

        if immediate_flap:
            self.set_state("PLAYING", transition=False)
            self._perform_flap()
        else:
            self.set_state("READY", transition=True)

    def _perform_flap(self) -> None:
        preset = DIFFICULTY_PRESETS[str(self.settings["difficulty"])]
        self.bird.flap(float(preset["jump_velocity"]))
        self.effects.emit_flap(self.bird.x, self.bird.y)
        self.audio.play("jump")

    def _toggle_quick_sound(self) -> None:
        new_val = not bool(self.settings["sound_enabled"])
        self.settings["sound_enabled"] = new_val
        self.settings["music_enabled"] = new_val
        self.toggle_sound.value = new_val
        self.toggle_music.value = new_val
        self.audio.apply_settings(new_val, new_val, float(self.settings["volume"]))
        save_settings(self.settings)

    def _save_current_settings(self) -> None:
        self.settings["sound_enabled"] = self.toggle_sound.value
        self.settings["music_enabled"] = self.toggle_music.value
        self.settings["volume"] = self.slider_volume.value
        self.settings["show_particles"] = self.toggle_particles.value
        self.settings["player_name"] = sanitize_player_name(self.input_player_name.text)
        self.input_player_name.text = str(self.settings["player_name"])
        self.effects.enabled = bool(self.settings["show_particles"])
        self.bird.set_skin(str(self.settings["bird_skin"]))
        self.pipes.set_difficulty(str(self.settings["difficulty"]))
        self.audio.apply_settings(
            bool(self.settings["sound_enabled"]),
            bool(self.settings["music_enabled"]),
            float(self.settings["volume"]),
        )
        save_settings(self.settings)

    def _cycle_difficulty(self, delta: int) -> None:
        current = str(self.settings["difficulty"])
        idx = (DIFFICULTY_ORDER.index(current) + delta) % len(DIFFICULTY_ORDER)
        self.settings["difficulty"] = DIFFICULTY_ORDER[idx]
        self._save_current_settings()
        self.audio.play("click")

    def _cycle_skin(self, delta: int) -> None:
        current = str(self.settings["bird_skin"])
        idx = (BIRD_SKIN_ORDER.index(current) + delta) % len(BIRD_SKIN_ORDER)
        self.settings["bird_skin"] = BIRD_SKIN_ORDER[idx]
        self._save_current_settings()
        self.audio.play("click")

    def _trigger_collision(self) -> None:
        if not self.bird.alive:
            return
        self.bird.alive = False
        skin_color = BIRD_SKINS[self.bird.skin_name]["body"]
        self.effects.emit_crash(self.bird.x, self.bird.y, skin_color)
        self.audio.play("hit")
        self.state = "DYING"
        self.death_timer = 0.0

    def _finish_game_over(self) -> None:
        self.latest_stats = self.score_manager.finalize_run(
            player_name=str(self.settings["player_name"]),
            difficulty=str(self.settings["difficulty"]),
        )
        self.gameover_anim_t = 0.0
        self.set_state("GAME_OVER")
        self.audio.play("gameover")

    # ------------------------------------------------------------------
    # Main Loop
    # ------------------------------------------------------------------

    def run(self) -> None:
        while self.running:
            dt = min(MAX_DT, self.clock.tick(FPS) / 1000.0)
            self.handle_events()
            self.update(dt)
            self.render()
            if not self.headless:
                pygame.display.flip()
        pygame.quit()

    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return

            if event.type == pygame.KEYDOWN and event.key == pygame.K_m and self.state != "SETTINGS":
                self._toggle_quick_sound()
                continue

            if self.state == "MENU":
                self._handle_menu_event(event)
            elif self.state == "READY":
                self._handle_ready_event(event)
            elif self.state == "PLAYING":
                self._handle_playing_event(event)
            elif self.state == "PAUSED":
                self._handle_paused_event(event)
            elif self.state == "GAME_OVER":
                self._handle_gameover_event(event)
            elif self.state == "INSTRUCTIONS":
                self._handle_instructions_event(event)
            elif self.state == "SETTINGS":
                self._handle_settings_event(event)

    def _handle_menu_event(self, event: pygame.event.Event) -> None:
        if self.btn_hud_sound.is_clicked(event):
            self._toggle_quick_sound()
        elif self.btn_play.is_clicked(event) or (event.type == pygame.KEYDOWN and event.key in {pygame.K_SPACE, pygame.K_RETURN}):
            self.audio.play("click")
            self.start_new_run()
        elif self.btn_instructions.is_clicked(event):
            self.audio.play("click")
            self.set_state("INSTRUCTIONS", transition=True)
        elif self.btn_settings.is_clicked(event):
            self.audio.play("click")
            self.return_to_state = "MENU"
            self.set_state("SETTINGS", transition=True)
        elif self.btn_quit.is_clicked(event) or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
            self.running = False

    def _is_on_hud_button(self, pos: tuple[int, int]) -> bool:
        return self.btn_hud_sound.rect.collidepoint(pos) or self.btn_hud_pause.rect.collidepoint(pos)

    def _handle_ready_event(self, event: pygame.event.Event) -> None:
        if self.btn_hud_sound.is_clicked(event):
            self._toggle_quick_sound()
            return
        if self.btn_hud_pause.is_clicked(event) or (event.type == pygame.KEYDOWN and event.key in {pygame.K_p, pygame.K_ESCAPE}):
            self.audio.play("click")
            self.set_state("PAUSED")
            return
        if (event.type == pygame.KEYDOWN and event.key in FLAP_KEYS) or (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and not self._is_on_hud_button(event.pos)
        ):
            self.set_state("PLAYING")
            self._perform_flap()

    def _handle_playing_event(self, event: pygame.event.Event) -> None:
        if self.btn_hud_sound.is_clicked(event):
            self._toggle_quick_sound()
            return
        if self.btn_hud_pause.is_clicked(event) or (event.type == pygame.KEYDOWN and event.key in {pygame.K_p, pygame.K_ESCAPE}):
            self.audio.play("click")
            self.audio.pause_music()
            self.set_state("PAUSED")
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
            self.start_new_run()
            return
        if (event.type == pygame.KEYDOWN and event.key in FLAP_KEYS) or (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and not self._is_on_hud_button(event.pos)
        ):
            self._perform_flap()

    def _handle_paused_event(self, event: pygame.event.Event) -> None:
        if self.btn_resume.is_clicked(event) or (event.type == pygame.KEYDOWN and event.key in {pygame.K_p, pygame.K_ESCAPE, pygame.K_SPACE}):
            self.audio.play("click")
            self.audio.resume_music()
            self.set_state("PLAYING" if self.pipes.pipes or self.score_manager.current_score > 0 else "READY")
        elif self.btn_pause_restart.is_clicked(event) or (event.type == pygame.KEYDOWN and event.key == pygame.K_r):
            self.audio.play("click")
            self.start_new_run()
        elif self.btn_pause_settings.is_clicked(event):
            self.audio.play("click")
            self.return_to_state = "PAUSED"
            self.set_state("SETTINGS", transition=True)
        elif self.btn_pause_menu.is_clicked(event):
            self.audio.play("click")
            self.audio.resume_music()
            self.background.set_level_theme(1)
            self.bird.reset()
            self.set_state("MENU", transition=True)

    def _handle_gameover_event(self, event: pygame.event.Event) -> None:
        if self.btn_play_again.is_clicked(event) or (
            event.type == pygame.KEYDOWN and event.key in {pygame.K_SPACE, pygame.K_RETURN, pygame.K_r}
        ):
            self.audio.play("click")
            self.start_new_run()
        elif self.btn_over_menu.is_clicked(event) or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
            self.audio.play("click")
            self.background.set_level_theme(1)
            self.bird.reset()
            self.set_state("MENU", transition=True)

    def _handle_instructions_event(self, event: pygame.event.Event) -> None:
        if self.btn_inst_back.is_clicked(event) or (event.type == pygame.KEYDOWN and event.key in {pygame.K_ESCAPE, pygame.K_RETURN}):
            self.audio.play("click")
            self.set_state("MENU", transition=True)

    def _handle_settings_event(self, event: pygame.event.Event) -> None:
        # Remember focus state BEFORE handling the event so ESC only exits the text box
        name_was_focused = self.input_player_name.focused
        changed, submitted = self.input_player_name.handle_event(event)
        if submitted:
            self._save_current_settings()
        # Return early ONLY for KEYDOWN while typing (never swallow mouse clicks!)
        if name_was_focused and event.type == pygame.KEYDOWN:
            return

        if self.toggle_sound.handle_click(event):
            self._save_current_settings()
            self.audio.play("click")
            return
        if self.toggle_music.handle_click(event):
            self._save_current_settings()
            self.audio.play("click")
            return
        if self.toggle_particles.handle_click(event):
            self._save_current_settings()
            self.audio.play("click")
            return
        if self.slider_volume.handle_event(event):
            self._save_current_settings()
            return
        if self.btn_diff_prev.is_clicked(event):
            if self.return_to_state == "PAUSED":
                self.status_banner = "Difficulty locked during a run"
                self.status_timer = 2.0
            else:
                self._cycle_difficulty(-1)
            return
        if self.btn_diff_next.is_clicked(event):
            if self.return_to_state == "PAUSED":
                self.status_banner = "Difficulty locked during a run"
                self.status_timer = 2.0
            else:
                self._cycle_difficulty(1)
            return
        if self.btn_skin_prev.is_clicked(event):
            self._cycle_skin(-1)
            return
        if self.btn_skin_next.is_clicked(event):
            self._cycle_skin(1)
            return
        if self.btn_reset_scores.is_clicked(event):
            if self.return_to_state == "PAUSED":
                self.status_banner = "Cannot reset scores during a run"
                self.status_timer = 2.0
                return
            if self.reset_confirm_timer > 0:
                self.score_manager.reset_all_data()
                self.latest_stats = self.score_manager.get_statistics()
                self.reset_confirm_timer = 0.0
                self.status_banner = "High scores cleared!"
                self.status_timer = 2.0
                self.audio.play("click")
            else:
                self.reset_confirm_timer = 3.0
                self.status_banner = "Click RESET again to confirm"
                self.status_timer = 3.0
                self.audio.play("click")
            return
        if self.btn_settings_back.is_clicked(event) or (
            not self.input_player_name.focused and event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
        ):
            self._save_current_settings()
            self.audio.play("click")
            self.set_state(self.return_to_state, transition=True)

    # ------------------------------------------------------------------
    # Update Logic
    # ------------------------------------------------------------------

    def update(self, dt: float) -> None:
        self.ui_time += dt
        mouse_pos = pygame.mouse.get_pos() if not self.headless else (0, 0)
        mouse_down = pygame.mouse.get_pressed()[0] if not self.headless else False

        if self.reset_confirm_timer > 0:
            self.reset_confirm_timer = max(0.0, self.reset_confirm_timer - dt)
        if self.status_timer > 0:
            self.status_timer = max(0.0, self.status_timer - dt)
            if self.status_timer == 0:
                self.status_banner = ""

        # Always keep hover states responsive
        self.btn_hud_sound.update(mouse_pos)
        self.btn_hud_pause.update(mouse_pos)

        if self.state == "MENU":
            self.background.update(dt, 90.0)
            self.bird.update_idle(dt, center_x=SCREEN_WIDTH // 2, center_y=232)
            self.btn_play.update(mouse_pos, mouse_down)
            self.btn_instructions.update(mouse_pos, mouse_down)
            self.btn_settings.update(mouse_pos, mouse_down)
            self.btn_quit.update(mouse_pos, mouse_down)
        elif self.state == "READY":
            self.background.update(dt, 145.0)
            self.bird.update_idle(dt)
        elif self.state == "PLAYING":
            preset = DIFFICULTY_PRESETS[str(self.settings["difficulty"])]
            speed = self.pipes.get_current_speed(self.score_manager.level)
            self.background.update(dt, speed)
            hit_ground = self.bird.update_playing(dt, float(preset["gravity"]))
            self.pipes.update(dt, self.score_manager.level)

            bird_box = self.bird.get_hitbox()
            if hit_ground:
                self._trigger_collision()
            else:
                for pipe in self.pipes.pipes:
                    if pipe.check_collision(bird_box):
                        self._trigger_collision()
                        break
                    if pipe.check_star_pickup(bird_box):
                        self.score_manager.collect_star()
                        sx, sy = pipe.get_star_pos()
                        self.effects.emit_star(sx, sy)
                        self.audio.play("star")
                    if not pipe.passed and pipe.get_center_x() < self.bird.x:
                        pipe.passed = True
                        scored, leveled_up = self.score_manager.register_pipe_pass(pipe.pipe_id)
                        if scored:
                            self.effects.emit_score(self.bird.x, self.bird.y - 16, self.score_manager.current_score)
                            self.audio.play("score")
                            if leveled_up:
                                self.background.set_level_theme(self.score_manager.level)
                                theme_name = str(
                                    SKY_THEMES[(self.score_manager.level - 1) % len(SKY_THEMES)]["name"]
                                )
                                self.effects.emit_level_up(self.score_manager.level, theme_name)
                                self.audio.play("levelup")
        elif self.state == "DYING":
            preset = DIFFICULTY_PRESETS[str(self.settings["difficulty"])]
            self.bird.update_falling(dt, float(preset["gravity"]))
            self.death_timer += dt
            if self.bird.hit_ground and self.death_timer >= 0.45:
                self._finish_game_over()
            elif self.death_timer >= 1.15:
                self._finish_game_over()
        elif self.state == "PAUSED":
            self.btn_resume.update(mouse_pos, mouse_down)
            self.btn_pause_restart.update(mouse_pos, mouse_down)
            self.btn_pause_settings.update(mouse_pos, mouse_down)
            self.btn_pause_menu.update(mouse_pos, mouse_down)
        elif self.state == "GAME_OVER":
            self.gameover_anim_t = min(1.0, self.gameover_anim_t + dt * 3.8)
            self.btn_play_again.update(mouse_pos, mouse_down)
            self.btn_over_menu.update(mouse_pos, mouse_down)
        elif self.state == "INSTRUCTIONS":
            self.background.update(dt, 70.0)
            self.btn_inst_back.update(mouse_pos, mouse_down)
        elif self.state == "SETTINGS":
            self.background.update(dt, 65.0)
            self.toggle_sound.update(mouse_pos)
            self.toggle_music.update(mouse_pos)
            self.toggle_particles.update(mouse_pos)
            self.input_player_name.update(dt)
            self.btn_diff_prev.update(mouse_pos, mouse_down)
            self.btn_diff_next.update(mouse_pos, mouse_down)
            self.btn_skin_prev.update(mouse_pos, mouse_down)
            self.btn_skin_next.update(mouse_pos, mouse_down)
            self.btn_reset_scores.update(mouse_pos, mouse_down)
            self.btn_settings_back.update(mouse_pos, mouse_down)

        self.effects.update(dt)

    # ------------------------------------------------------------------
    # Rendering
    # ------------------------------------------------------------------

    def render(self) -> None:
        target = self.world_surface
        self.background.draw_sky_and_hills(target)

        if self.state in {"READY", "PLAYING", "DYING", "PAUSED", "GAME_OVER"}:
            self.pipes.draw(target)
            self.background.draw_ground(target)
            self.bird.draw(target)
        else:
            self.background.draw_ground(target)

        if self.state == "MENU":
            self._render_menu(target)
        elif self.state == "READY":
            self._render_hud(target)
            self._render_ready_prompt(target)
        elif self.state in {"PLAYING", "DYING"}:
            self._render_hud(target)
        elif self.state == "PAUSED":
            self._render_hud(target)
            self._render_paused_overlay(target)
        elif self.state == "GAME_OVER":
            self._render_gameover_overlay(target)
        elif self.state == "INSTRUCTIONS":
            self._render_instructions(target)
        elif self.state == "SETTINGS":
            self._render_settings(target)

        self.effects.draw(target)

        # Apply subtle camera shake during collision impact
        ox, oy = self.effects.get_shake_offset()
        self.screen.fill((22, 42, 74))
        self.screen.blit(target, (ox, oy))

    def _render_menu(self, surface: pygame.Surface) -> None:
        # Best score & player pill top-left
        best_pill = pygame.Rect(20, 18, 178, 42)
        draw_pill(surface, best_pill, NAVY, alpha=175)
        draw_crown(surface, (44, 39), size=11)
        lbl = self.font_btn_sm.render(f"BEST: {self.score_manager.get_best_score()}", True, GOLD)
        surface.blit(lbl, (64, 27))

        # Player tag pill bottom-left
        player_text = f"PILOT: {self.settings['player_name']}"
        player_w = max(170, self.font_small.size(player_text)[0] + 34)
        player_pill = pygame.Rect(20, SCREEN_HEIGHT - 54, player_w, 34)
        draw_pill(surface, player_pill, NAVY, alpha=165)
        p_lbl = self.font_small.render(player_text, True, WHITE)
        surface.blit(p_lbl, p_lbl.get_rect(center=player_pill.center))

        # Difficulty tag bottom-right
        diff_text = f"MODE: {str(self.settings['difficulty']).upper()}"
        diff_pill = pygame.Rect(SCREEN_WIDTH - 190, SCREEN_HEIGHT - 54, 170, 34)
        draw_pill(surface, diff_pill, NAVY, alpha=165)
        d_lbl = self.font_small.render(diff_text, True, GOLD)
        surface.blit(d_lbl, d_lbl.get_rect(center=diff_pill.center))

        # Quick sound button top-right
        self.btn_hud_sound.draw_shell(surface)
        draw_speaker_icon(surface, self.btn_hud_sound.center, bool(self.settings["sound_enabled"]))

        # Animated Title + Hero Bird
        bob = math.sin(self.ui_time * 2.6) * 5.0
        draw_title_banner(surface, SCREEN_WIDTH // 2, 108, self.font_title, self.font_sub, bob_offset=bob)
        self.bird.draw_sprite_to(surface, (self.bird.x, self.bird.y), scale=1.28, alive=True)

        # Menu buttons
        self.btn_play.draw(surface)
        self.btn_instructions.draw(surface)
        self.btn_settings.draw(surface)
        self.btn_quit.draw(surface)

    def _render_hud(self, surface: pygame.Surface) -> None:
        # Big centered arcade score counter
        draw_outlined_text(
            surface,
            str(self.score_manager.current_score),
            self.font_score_big,
            (SCREEN_WIDTH // 2, 54),
            color=WHITE,
            outline_color=NAVY,
            outline_width=4,
            shadow_offset=(0, 4),
        )

        # Top-left HUD cluster: Best Score, Level, Stars
        best_pill = pygame.Rect(18, 18, 138, 38)
        draw_pill(surface, best_pill, NAVY, alpha=170)
        draw_crown(surface, (39, 37), size=9)
        b_lbl = self.font_small.render(f"BEST {self.score_manager.get_best_score()}", True, GOLD)
        surface.blit(b_lbl, (56, 28))

        lvl_pill = pygame.Rect(166, 18, 96, 38)
        draw_pill(surface, lvl_pill, PURPLE_BTN_DARK, alpha=190)
        l_lbl = self.font_small.render(f"LVL {self.score_manager.level}", True, WHITE)
        surface.blit(l_lbl, l_lbl.get_rect(center=lvl_pill.center))

        star_pill = pygame.Rect(272, 18, 76, 38)
        draw_pill(surface, star_pill, NAVY, alpha=170)
        draw_mini_star(surface, (295, 37), outer_r=8.5)
        s_lbl = self.font_small.render(str(self.score_manager.stars_collected), True, GOLD)
        surface.blit(s_lbl, (312, 28))

        # Top-right icon buttons
        self.btn_hud_sound.draw_shell(surface)
        draw_speaker_icon(surface, self.btn_hud_sound.center, bool(self.settings["sound_enabled"]))
        self.btn_hud_pause.draw_shell(surface)
        draw_pause_icon(surface, self.btn_hud_pause.center)

    def _render_ready_prompt(self, surface: pygame.Surface) -> None:
        cx = SCREEN_WIDTH // 2
        pulse = 1.0 + math.sin(self.ui_time * 5.0) * 0.04
        card = pygame.Rect(0, 0, int(330 * pulse), 76)
        card.center = (cx, 166)
        draw_pill(surface, card, NAVY, alpha=182, border=GOLD, border_width=3)
        draw_outlined_text(
            surface,
            "GET READY!",
            self.font_header,
            (cx, 152),
            color=GOLD,
            outline_color=NAVY,
            outline_width=3,
            shadow_offset=None,
        )
        hint = self.font_small.render("PRESS SPACE / UP / CLICK TO FLAP", True, WHITE)
        surface.blit(hint, hint.get_rect(center=(cx, 184)))

    def _render_dim_overlay(self, surface: pygame.Surface, alpha: int = 128) -> None:
        dim = pygame.Surface(WINDOW_SIZE, pygame.SRCALPHA)
        dim.fill((14, 26, 48, alpha))
        surface.blit(dim, (0, 0))

    def _render_paused_overlay(self, surface: pygame.Surface) -> None:
        self._render_dim_overlay(surface, 130)
        panel = pygame.Rect(0, 0, 360, 376)
        panel.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 12)
        draw_panel(surface, panel, CREAM, NAVY, radius=26)
        draw_card_header(surface, panel, "PAUSED", self.font_header, ORANGE)

        # Mini score summary line
        stat_txt = f"Score: {self.score_manager.current_score}   |   Level: {self.score_manager.level}   |   Stars: {self.score_manager.stars_collected}"
        s_lbl = self.font_small.render(stat_txt, True, NAVY_SOFT)
        surface.blit(s_lbl, s_lbl.get_rect(center=(panel.centerx, panel.top + 66)))

        self.btn_resume.draw(surface)
        self.btn_pause_restart.draw(surface)
        self.btn_pause_settings.draw(surface)
        self.btn_pause_menu.draw(surface)

    def _render_gameover_overlay(self, surface: pygame.Surface) -> None:
        self._render_dim_overlay(surface, int(138 * self.gameover_anim_t))
        slide_offset = int((1.0 - self.gameover_anim_t) * 60)
        panel = pygame.Rect(0, 0, 560, 442)
        panel.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 14 + slide_offset)
        draw_panel(surface, panel, CREAM, NAVY, radius=28)
        draw_card_header(surface, panel, "GAME OVER", self.font_header, CORAL)

        # Left column: Medal showcase
        medal_box = pygame.Rect(panel.x + 28, panel.y + 56, 174, 180)
        pygame.draw.rect(surface, (242, 232, 204), medal_box, border_radius=18)
        pygame.draw.rect(surface, (214, 198, 160), medal_box, 2, border_radius=18)
        m_title = self.font_small.render("MEDAL", True, NAVY_SOFT)
        surface.blit(m_title, m_title.get_rect(center=(medal_box.centerx, medal_box.top + 20)))
        medal = get_medal_for_score(self.score_manager.current_score)
        draw_medal(surface, (medal_box.centerx, medal_box.centery + 4), medal, self.font_small)

        # Right column: Score numbers
        score_box = pygame.Rect(panel.x + 220, panel.y + 56, 312, 180)
        pygame.draw.rect(surface, (242, 232, 204), score_box, border_radius=18)
        pygame.draw.rect(surface, (214, 198, 160), score_box, 2, border_radius=18)

        lbl_sc = self.font_small.render("FINAL SCORE", True, NAVY_SOFT)
        surface.blit(lbl_sc, (score_box.x + 22, score_box.y + 18))
        val_sc = self.font_header.render(str(self.score_manager.current_score), True, NAVY)
        surface.blit(val_sc, (score_box.right - 22 - val_sc.get_width(), score_box.y + 12))

        lbl_bst = self.font_small.render("BEST SCORE", True, NAVY_SOFT)
        surface.blit(lbl_bst, (score_box.x + 22, score_box.y + 72))
        val_bst = self.font_header.render(str(self.score_manager.get_best_score()), True, GOLD_DARK)
        surface.blit(val_bst, (score_box.right - 22 - val_bst.get_width(), score_box.y + 66))

        if self.score_manager.is_new_best:
            badge = pygame.Rect(score_box.x + 22, score_box.y + 102, 108, 22)
            pygame.draw.rect(surface, CORAL, badge, border_radius=11)
            nb = self.font_small.render("NEW BEST!", True, WHITE)
            surface.blit(nb, nb.get_rect(center=badge.center))

        # Divider + extras
        pygame.draw.line(surface, (214, 198, 160), (score_box.x + 18, score_box.y + 132), (score_box.right - 18, score_box.y + 132), 2)
        draw_mini_star(surface, (score_box.x + 32, score_box.y + 154), 8.0)
        extra_lbl = self.font_small.render(
            f"Stars: {self.score_manager.stars_collected}    |    Level Reached: {self.score_manager.level}",
            True,
            NAVY_SOFT,
        )
        surface.blit(extra_lbl, (score_box.x + 48, score_box.y + 145))

        # NumPy Performance Analytics bar
        stats_box = pygame.Rect(panel.x + 28, panel.y + 252, 504, 86)
        pygame.draw.rect(surface, (230, 240, 250), stats_box, border_radius=16)
        pygame.draw.rect(surface, (176, 200, 226), stats_box, 2, border_radius=16)
        st_head = self.font_small.render("PERFORMANCE ANALYTICS (NumPy)", True, SKY_BTN_DARK)
        surface.blit(st_head, (stats_box.x + 16, stats_box.y + 10))

        st = self.latest_stats
        items = [
            ("AVG", str(st.get("mean", 0.0))),
            ("MEDIAN", str(st.get("median", 0.0))),
            ("GAMES", str(st.get("games", 0))),
            ("TREND", str(st.get("trend_label", "Warming Up"))),
            ("STEADY", f"{st.get('consistency', 100.0)}%"),
        ]
        col_w = stats_box.width // len(items)
        for i, (k, v) in enumerate(items):
            ix = stats_box.x + col_w * i + col_w // 2
            k_lbl = self.font_small.render(k, True, NAVY_SOFT)
            v_lbl = self.font_body if len(v) <= 6 else self.font_small
            v_surf = v_lbl.render(v, True, NAVY)
            surface.blit(k_lbl, k_lbl.get_rect(center=(ix, stats_box.y + 42)))
            surface.blit(v_surf, v_surf.get_rect(center=(ix, stats_box.y + 66)))

        # Optional newly unlocked achievement note
        if self.score_manager.newly_unlocked:
            ach_txt = "Unlocked: " + ", ".join(self.score_manager.newly_unlocked[:2])
            a_lbl = self.font_small.render(ach_txt, True, GREEN_BTN_DARK)
            surface.blit(a_lbl, a_lbl.get_rect(center=(panel.centerx, panel.y + 356)))

        # Action buttons
        self.btn_play_again.draw(surface)
        self.btn_over_menu.draw(surface)

    def _render_instructions(self, surface: pygame.Surface) -> None:
        self._render_dim_overlay(surface, 88)
        panel = pygame.Rect(0, 0, 770, 448)
        panel.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 12)
        draw_panel(surface, panel, CREAM, NAVY, radius=28)
        draw_card_header(surface, panel, "HOW TO PLAY", self.font_header, SKY_BTN)

        sections = [
            ("CONTROLS", "Press SPACE, UP ARROW, W, or LEFT CLICK to flap upward."),
            ("OBJECTIVE", "Fly through green pipe gaps. Avoid hitting pipes or the ground."),
            ("SCORING", "Each pipe passed grants +1 point (duplicates are prevented)."),
            ("GOLDEN STARS", "Grab glowing sky stars inside pipe gaps to grow your star count."),
            ("LEVELS & SKY", "Higher scores raise the level, speed up pipes & shift the sky."),
            ("MEDALS", "Bronze: 5+   |   Silver: 12+   |   Gold: 25+   |   Platinum: 40+"),
            ("SHORTCUTS", "P / ESC: Pause   |   R: Restart   |   M: Mute / Unmute Audio"),
        ]

        y = panel.top + 60
        for heading, desc in sections:
            tag = pygame.Rect(panel.x + 28, y, 152, 34)
            pygame.draw.rect(surface, SKY_BTN, tag, border_radius=10)
            pygame.draw.rect(surface, NAVY, tag, 2, border_radius=10)
            h_lbl = self.font_small.render(heading, True, WHITE)
            surface.blit(h_lbl, h_lbl.get_rect(center=tag.center))

            d_lbl = self.font_body_reg.render(desc, True, NAVY)
            surface.blit(d_lbl, (tag.right + 18, y + 7))
            y += 48

        self.btn_inst_back.draw(surface)

    def _render_settings(self, surface: pygame.Surface) -> None:
        self._render_dim_overlay(surface, 88)
        panel = pygame.Rect(0, 0, 620, 468)
        panel.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 12)
        draw_panel(surface, panel, CREAM, NAVY, radius=28)
        draw_card_header(surface, panel, "SETTINGS", self.font_header, PURPLE_BTN)

        lx = panel.x + 42
        rows = [
            (152, "Sound Effects"),
            (200, "Background Music"),
            (248, "Master Volume"),
            (296, "Difficulty Mode"),
            (344, "Bird Skin"),
            (392, "Particle Effects"),
            (436, "Player Name"),
        ]
        for ry, label_text in rows:
            lbl = self.font_body.render(label_text, True, NAVY)
            surface.blit(lbl, (lx, ry))

        # Controls
        self.toggle_sound.draw(surface, self.font_small)
        self.toggle_music.draw(surface, self.font_small)
        self.slider_volume.draw(surface, self.font_small)

        # Difficulty selector display (locked when opened from Pause)
        diff_locked = self.return_to_state == "PAUSED"
        diff_name = str(self.settings["difficulty"])
        diff_box = pygame.Rect(self.btn_diff_prev.base_rect.right + 6, 288, 162, 36)
        box_fill = (224, 228, 234) if diff_locked else WHITE
        pygame.draw.rect(surface, box_fill, diff_box, border_radius=10)
        pygame.draw.rect(surface, NAVY, diff_box, 2, border_radius=10)
        shown_diff = f"{diff_name.upper()} (LOCKED)" if diff_locked else diff_name.upper()
        d_col = (108, 120, 136) if diff_locked else NAVY
        d_lbl = self.font_small.render(shown_diff, True, d_col)
        surface.blit(d_lbl, d_lbl.get_rect(center=diff_box.center))
        self.btn_diff_prev.draw(surface)
        self.btn_diff_next.draw(surface)

        # Bird skin selector display + live animated preview badge cleanly inside card!
        skin_name = str(self.settings["bird_skin"])
        skin_box = pygame.Rect(self.btn_skin_prev.base_rect.right + 6, 336, 162, 36)
        pygame.draw.rect(surface, WHITE, skin_box, border_radius=10)
        pygame.draw.rect(surface, NAVY, skin_box, 2, border_radius=10)
        s_lbl = self.font_small.render(skin_name, True, NAVY)
        surface.blit(s_lbl, s_lbl.get_rect(center=skin_box.center))
        self.btn_skin_prev.draw(surface)
        self.btn_skin_next.draw(surface)

        # Soft circular sky preview frame neatly tucked inside right edge
        preview_cx = self.btn_skin_next.base_rect.right + 34
        preview_cy = 354
        pygame.draw.circle(surface, (142, 212, 255), (preview_cx, preview_cy), 24)
        pygame.draw.circle(surface, NAVY, (preview_cx, preview_cy), 24, 2)
        self.bird.draw_sprite_to(
            surface,
            (preview_cx, preview_cy + math.sin(self.ui_time * 5.0) * 2.5),
            scale=0.62,
            angle=math.sin(self.ui_time * 4.0) * 6.0,
            wing_phase=self.ui_time * 12.0,
            skin_name=skin_name,
            alive=True,
        )

        self.toggle_particles.draw(surface, self.font_small)
        self.input_player_name.draw(surface, self.font_small)

        if self.status_banner:
            msg_col = CORAL_DARK if "confirm" in self.status_banner.lower() else GREEN_BTN_DARK
            msg = self.font_small.render(self.status_banner, True, msg_col)
            surface.blit(msg, msg.get_rect(center=(panel.centerx, 476)))

        if self.return_to_state == "PAUSED":
            self.btn_reset_scores.color = GRAY_BTN
            self.btn_reset_scores.dark_color = GRAY_BTN_DARK
            self.btn_reset_scores.text = "RESET (LOCKED)"
        else:
            self.btn_reset_scores.color = CORAL
            self.btn_reset_scores.dark_color = CORAL_DARK
            self.btn_reset_scores.text = "RESET SCORES"
        self.btn_reset_scores.draw(surface)
        self.btn_settings_back.draw(surface)


def main() -> None:
    disable_audio = "--no-audio" in sys.argv
    game = FlappyBirdGame(disable_audio=disable_audio)
    game.run()
