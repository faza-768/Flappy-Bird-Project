"""
bird.py
Player bird physics, smooth wing animation, velocity-based rotation,
and high-craft procedural cartoon rendering.

Demonstrates:
- Variables & Math (gravity, velocity, rotation clamping, bobbing sine wave)
- Tuples & Dictionaries (color palettes from BIRD_SKINS, coordinates)
- Conditional Statements (alive/dead/ready states, blinking, rotation)
- Functions & Classes (clean reusable draw helpers)
"""

import math

import pygame

from settings import (
    BIRD_RADIUS,
    BIRD_SKINS,
    BIRD_START_X,
    BIRD_START_Y,
    PLAYABLE_HEIGHT,
)


def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


class Bird:
    """Represents the player's bird: position, gravity, wing flap, and drawing."""

    def __init__(self, skin_name: str = "Sunny Gold") -> None:
        self.x: float = float(BIRD_START_X)
        self.y: float = float(BIRD_START_Y)
        self.vy: float = 0.0
        self.radius: float = float(BIRD_RADIUS)
        self.angle: float = 0.0
        self.wing_phase: float = 0.0
        self.hover_time: float = 0.0
        self.blink_timer: float = 2.4
        self.is_blinking: bool = False
        self.alive: bool = True
        self.hit_ground: bool = False
        self.flap_boost_timer: float = 0.0
        self.skin_name: str = skin_name if skin_name in BIRD_SKINS else "Sunny Gold"

        # Slightly forgiving hitbox makes arcade gameplay feel fair and crisp
        self.hitbox_radius: float = self.radius * 0.80

        # Reusable supersampled drawing canvas for crisp smooth curves
        self._sprite_size = 96
        self._base_surface = pygame.Surface((self._sprite_size, self._sprite_size), pygame.SRCALPHA)

    def set_skin(self, skin_name: str) -> None:
        """Switch the bird's color palette safely."""
        if skin_name in BIRD_SKINS:
            self.skin_name = skin_name

    def reset(self, x: float = BIRD_START_X, y: float = BIRD_START_Y) -> None:
        """Return the bird to its starting position and healthy state."""
        self.x = float(x)
        self.y = float(y)
        self.vy = 0.0
        self.angle = 0.0
        self.wing_phase = 0.0
        self.hover_time = 0.0
        self.blink_timer = 2.6
        self.is_blinking = False
        self.alive = True
        self.hit_ground = False
        self.flap_boost_timer = 0.0

    def flap(self, jump_velocity: float) -> None:
        """Apply an upward impulse and kick off the wing flap animation."""
        if not self.alive:
            return
        self.vy = jump_velocity
        self.angle = 26.0
        self.wing_phase = 0.0
        self.flap_boost_timer = 0.16

    def update_idle(self, dt: float, center_x: float | None = None, center_y: float | None = None) -> None:
        """Gentle floating hover animation used on the Main Menu and Ready state."""
        self.hover_time += dt
        if center_x is not None:
            self.x = center_x
        base_y = float(BIRD_START_Y) if center_y is None else center_y
        self.y = base_y + math.sin(self.hover_time * 3.8) * 10.0
        self.angle = math.sin(self.hover_time * 3.8 + 0.6) * 8.0
        self.wing_phase += dt * 11.0
        self._update_blink(dt)

    def update_playing(self, dt: float, gravity: float) -> bool:
        """
        Advance physics during active flight.

        Returns True if the bird touched the ground this frame.
        """
        self.vy = min(680.0, self.vy + gravity * dt)
        self.y += self.vy * dt

        # Ceiling clamp keeps the bird visible inside the sky
        if self.y - self.radius < 4:
            self.y = self.radius + 4
            if self.vy < 0:
                self.vy = 0.0

        # Smooth rotation proportional to vertical velocity
        target_angle = _clamp(-self.vy * 0.088 + 6.0, -78.0, 28.0)
        blend = min(1.0, dt * 11.5)
        self.angle += (target_angle - self.angle) * blend

        # Wing beats faster while rising or just after flapping
        flap_speed = 18.0 if (self.vy < 0 or self.flap_boost_timer > 0) else 7.5
        self.wing_phase += dt * flap_speed
        if self.flap_boost_timer > 0:
            self.flap_boost_timer = max(0.0, self.flap_boost_timer - dt)

        self._update_blink(dt)

        # Ground collision check
        if self.y + self.hitbox_radius >= PLAYABLE_HEIGHT:
            self.y = PLAYABLE_HEIGHT - self.hitbox_radius
            self.vy = 0.0
            self.hit_ground = True
            return True
        return False

    def update_falling(self, dt: float, gravity: float) -> None:
        """Tumble downward gracefully after hitting a pipe until reaching ground."""
        if self.hit_ground:
            return
        self.vy = min(760.0, self.vy + gravity * 1.15 * dt)
        self.y += self.vy * dt
        self.angle = max(-90.0, self.angle - 260.0 * dt)
        if self.y + self.hitbox_radius >= PLAYABLE_HEIGHT:
            self.y = PLAYABLE_HEIGHT - self.hitbox_radius
            self.vy = 0.0
            self.hit_ground = True

    def _update_blink(self, dt: float) -> None:
        self.blink_timer -= dt
        if self.is_blinking:
            if self.blink_timer <= 0:
                self.is_blinking = False
                self.blink_timer = 2.6 + (math.sin(self.hover_time * 7.3) + 1.0) * 0.9
        else:
            if self.blink_timer <= 0:
                self.is_blinking = True
                self.blink_timer = 0.13

    def get_hitbox(self) -> tuple[float, float, float]:
        """Return (center_x, center_y, radius) for accurate circle collision."""
        return (self.x, self.y, self.hitbox_radius)

    def draw_sprite_to(
        self,
        surface: pygame.Surface,
        pos: tuple[float, float],
        scale: float = 1.0,
        angle: float | None = None,
        wing_phase: float | None = None,
        skin_name: str | None = None,
        alive: bool | None = None,
    ) -> None:
        """Render the layered cartoon bird at any position and scale (reused in UI preview!)."""
        palette = BIRD_SKINS.get(skin_name or self.skin_name, BIRD_SKINS["Sunny Gold"])
        body_col = palette["body"]
        belly_col = palette["belly"]
        wing_col = palette["wing"]
        outline_col = palette["outline"]
        cheek_col = palette["cheek"]

        is_alive = self.alive if alive is None else alive
        rot_angle = self.angle if angle is None else angle
        phase = self.wing_phase if wing_phase is None else wing_phase

        canvas = self._base_surface
        canvas.fill((0, 0, 0, 0))
        cx, cy = self._sprite_size // 2, self._sprite_size // 2

        # Tail feathers (drawn behind body)
        tail_pts_top = [(cx - 20, cy + 1), (cx - 38, cy - 8), (cx - 31, cy + 4)]
        tail_pts_bot = [(cx - 20, cy + 5), (cx - 36, cy + 12), (cx - 26, cy + 11)]
        pygame.draw.polygon(canvas, wing_col, tail_pts_top)
        pygame.draw.polygon(canvas, outline_col, tail_pts_top, 3)
        pygame.draw.polygon(canvas, wing_col, tail_pts_bot)
        pygame.draw.polygon(canvas, outline_col, tail_pts_bot, 3)

        # Little tuft crest on top of head
        crest_pts = [(cx - 2, cy - 20), (cx - 10, cy - 30), (cx + 2, cy - 25), (cx + 6, cy - 31), (cx + 10, cy - 19)]
        pygame.draw.polygon(canvas, body_col, crest_pts)
        pygame.draw.polygon(canvas, outline_col, crest_pts, 3)

        # Main plump body
        body_rect = pygame.Rect(cx - 25, cy - 20, 50, 40)
        pygame.draw.ellipse(canvas, outline_col, body_rect.inflate(6, 6))
        pygame.draw.ellipse(canvas, body_col, body_rect)

        # Soft cream belly
        belly_rect = pygame.Rect(cx - 16, cy - 1, 36, 20)
        pygame.draw.ellipse(canvas, belly_col, belly_rect)

        # Subtle glossy top highlight (alpha-blended via temp SRCALPHA surface)
        shine_surf = pygame.Surface((26, 9), pygame.SRCALPHA)
        pygame.draw.ellipse(shine_surf, (255, 255, 255, 110), shine_surf.get_rect())
        canvas.blit(shine_surf, (cx - 14, cy - 16))

        # Cute rosy cheek blush
        pygame.draw.ellipse(canvas, cheek_col, pygame.Rect(cx + 4, cy + 2, 11, 7))

        # Cartoon orange beak (upper + lower halves)
        upper_beak = [(cx + 20, cy - 4), (cx + 39, cy + 2), (cx + 20, cy + 6)]
        lower_beak = [(cx + 19, cy + 5), (cx + 35, cy + 8), (cx + 18, cy + 12)]
        pygame.draw.polygon(canvas, (255, 162, 36), upper_beak)
        pygame.draw.polygon(canvas, outline_col, upper_beak, 2)
        pygame.draw.polygon(canvas, (230, 108, 22), lower_beak)
        pygame.draw.polygon(canvas, outline_col, lower_beak, 2)

        # Expressive eye
        eye_center = (cx + 10, cy - 6)
        if not is_alive:
            # Dizzy 'X' eye after collision
            pygame.draw.circle(canvas, (255, 255, 255), eye_center, 10)
            pygame.draw.circle(canvas, outline_col, eye_center, 10, 2)
            ex, ey = eye_center
            pygame.draw.line(canvas, outline_col, (ex - 4, ey - 4), (ex + 4, ey + 4), 3)
            pygame.draw.line(canvas, outline_col, (ex - 4, ey + 4), (ex + 4, ey - 4), 3)
        elif self.is_blinking and skin_name is None:
            pygame.draw.circle(canvas, body_col, eye_center, 10)
            pygame.draw.arc(
                canvas,
                outline_col,
                pygame.Rect(eye_center[0] - 8, eye_center[1] - 4, 16, 10),
                math.pi,
                2 * math.pi,
                3,
            )
        else:
            pygame.draw.circle(canvas, (255, 255, 255), eye_center, 10)
            pygame.draw.circle(canvas, outline_col, eye_center, 10, 2)
            pupil_pos = (eye_center[0] + 3, eye_center[1])
            pygame.draw.circle(canvas, (24, 30, 42), pupil_pos, 5)
            pygame.draw.circle(canvas, (255, 255, 255), (pupil_pos[0] + 2, pupil_pos[1] - 2), 2)

        # Animated flapping wing
        wing_offset_y = math.sin(phase) * 9.0
        wing_tilt = math.cos(phase) * 18.0
        wing_surf = pygame.Surface((40, 28), pygame.SRCALPHA)
        w_rect = pygame.Rect(4, 4, 30, 18)
        pygame.draw.ellipse(wing_surf, outline_col, w_rect.inflate(4, 4))
        pygame.draw.ellipse(wing_surf, wing_col, w_rect)
        pygame.draw.ellipse(wing_surf, belly_col, pygame.Rect(10, 8, 16, 7))
        rotated_wing = pygame.transform.rotozoom(wing_surf, wing_tilt, 1.0)
        wing_pos = rotated_wing.get_rect(center=(cx - 7, cy + 5 + wing_offset_y))
        canvas.blit(rotated_wing, wing_pos)

        # Scale & rotate whole bird smoothly
        target_scale = scale * 0.78
        final_surf = pygame.transform.rotozoom(canvas, rot_angle, target_scale)
        rect = final_surf.get_rect(center=(int(pos[0]), int(pos[1])))
        surface.blit(final_surf, rect)

    def draw(self, surface: pygame.Surface) -> None:
        """Draw soft ground shadow beneath the bird and the bird itself."""
        height_ratio = _clamp((PLAYABLE_HEIGHT - self.y) / PLAYABLE_HEIGHT, 0.0, 1.0)
        shadow_w = int(34 * (0.45 + 0.55 * (1.0 - height_ratio)))
        shadow_h = int(10 * (0.45 + 0.55 * (1.0 - height_ratio)))
        shadow_alpha = int(75 * (1.0 - height_ratio * 0.72))
        shadow_surf = pygame.Surface((shadow_w + 4, shadow_h + 4), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow_surf, (18, 42, 24, shadow_alpha), (2, 2, shadow_w, shadow_h))
        surface.blit(shadow_surf, (int(self.x - shadow_w // 2 - 2), PLAYABLE_HEIGHT - 2))

        self.draw_sprite_to(surface, (self.x, self.y), scale=1.0)
