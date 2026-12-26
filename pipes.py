"""
pipes.py
Obstacle pipe pair generation, cylindrical cartoon rendering, collectible
golden sky stars, progressive difficulty scaling, and collision detection.

Demonstrates:
- Lists (active pipe pairs list)
- Tuples (top/bottom rectangles, star coordinates)
- Conditionals & Loops (spawning, moving, pruning offscreen pipes, collisions)
- Functions & Classes (circle-vs-rect collision math)
"""

import math
import random

import pygame

from settings import (
    DIFFICULTY_PRESETS,
    GOLD,
    GOLD_DARK,
    GOLD_LIGHT,
    PIPE_BODY,
    PIPE_CAP_HEIGHT,
    PIPE_CAP_WIDTH,
    PIPE_HIGHLIGHT,
    PIPE_MIN_GAP_Y,
    PIPE_MIN_MARGIN_BOTTOM,
    PIPE_OUTLINE,
    PIPE_SHADE,
    PIPE_WIDTH,
    PLAYABLE_HEIGHT,
    SCREEN_WIDTH,
)


def circle_intersects_rect(
    cx: float,
    cy: float,
    radius: float,
    rect: pygame.Rect,
) -> bool:
    """Accurate circle-vs-axis-aligned-rectangle collision check."""
    closest_x = max(rect.left, min(cx, rect.right))
    closest_y = max(rect.top, min(cy, rect.bottom))
    dx = cx - closest_x
    dy = cy - closest_y
    return (dx * dx + dy * dy) <= (radius * radius)


def _draw_star(
    surface: pygame.Surface,
    center: tuple[float, float],
    outer_r: float,
    inner_r: float,
    rotation: float = 0.0,
) -> None:
    """Draw a crisp glossy 5-point golden sky star."""
    points: list[tuple[float, float]] = []
    cx, cy = center
    for i in range(10):
        angle = rotation + i * (math.pi / 5.0) - math.pi / 2.0
        r = outer_r if i % 2 == 0 else inner_r
        points.append((cx + math.cos(angle) * r, cy + math.sin(angle) * r))

    pygame.draw.polygon(surface, GOLD, points)
    pygame.draw.polygon(surface, GOLD_DARK, points, 2)
    # Bright center highlight
    pygame.draw.circle(surface, GOLD_LIGHT, (int(cx - 2), int(cy - 2)), max(2, int(inner_r * 0.48)))


class PipePair:
    """Represents one top-and-bottom pipe obstacle with an optional golden star."""

    def __init__(
        self,
        pipe_id: int,
        x: float,
        gap_center_y: int,
        gap_size: int,
        has_star: bool = False,
    ) -> None:
        self.pipe_id: int = pipe_id
        self.x: float = float(x)
        self.width: int = PIPE_WIDTH
        self.gap_center_y: int = int(gap_center_y)
        self.gap_size: int = int(gap_size)
        self.has_star: bool = has_star
        self.star_collected: bool = False
        self.star_phase: float = random.uniform(0.0, math.tau)
        self.passed: bool = False

    def get_top_height(self):
        return max(34, self.gap_center_y - self.gap_size // 2)

    def get_bottom_y(self):
        return min(PLAYABLE_HEIGHT - 34, self.gap_center_y + self.gap_size // 2)

    def get_center_x(self):
        return self.x + self.width / 2.0

    def get_rects(self):
        """Return (top_rect, bottom_rect) covering both pipe body and cap flange."""
        x_int = int(self.x)
        top_rect = pygame.Rect(x_int, 0, self.width, self.get_top_height())
        bottom_rect = pygame.Rect(x_int, self.get_bottom_y(), self.width, PLAYABLE_HEIGHT - self.get_bottom_y())
        return (top_rect, bottom_rect)

    def get_collision_rects(self):
        """Return body and cap rectangles for precise collision testing."""
        x_int = int(self.x)
        cap_offset = (PIPE_CAP_WIDTH - self.width) // 2
        top_h = self.get_top_height()
        bot_y = self.get_bottom_y()
        return [
            pygame.Rect(x_int, 0, self.width, max(0, top_h - PIPE_CAP_HEIGHT)),
            pygame.Rect(x_int - cap_offset, top_h - PIPE_CAP_HEIGHT, PIPE_CAP_WIDTH, PIPE_CAP_HEIGHT),
            pygame.Rect(x_int - cap_offset, bot_y, PIPE_CAP_WIDTH, PIPE_CAP_HEIGHT),
            pygame.Rect(x_int, bot_y + PIPE_CAP_HEIGHT, self.width, max(0, PLAYABLE_HEIGHT - bot_y - PIPE_CAP_HEIGHT)),
        ]

    def get_star_pos(self):
        """Return current animated (x, y) center of the optional bonus star."""
        bob = math.sin(self.star_phase) * 7.0
        return (self.get_center_x(), self.gap_center_y + bob)

    def update(self, dt: float, speed: float) -> None:
        self.x -= speed * dt
        self.star_phase += dt * 4.2

    def check_collision(self, bird_hitbox: tuple[float, float, float]) -> bool:
        bx, by, br = bird_hitbox
        for rect in self.get_collision_rects():
            if circle_intersects_rect(bx, by, br, rect):
                return True
        return False

    def check_star_pickup(self, bird_hitbox: tuple[float, float, float]) -> bool:
        if not self.has_star or self.star_collected:
            return False
        bx, by, br = bird_hitbox
        sx, sy = self.get_star_pos()
        dist_sq = (bx - sx) ** 2 + (by - sy) ** 2
        if dist_sq <= (br + 18.0) ** 2:
            self.star_collected = True
            return True
        return False

    def is_offscreen(self) -> bool:
        return self.x + PIPE_CAP_WIDTH < -20

    def draw(self, surface):
        x_int = int(self.x)
        cap_offset = (PIPE_CAP_WIDTH - self.width) // 2
        top_h = self.get_top_height()
        bot_y = self.get_bottom_y()
        bot_h = PLAYABLE_HEIGHT - bot_y

        # Subtle cast shadow to the right for layered depth
        shadow_surf = pygame.Surface((PIPE_CAP_WIDTH + 10, PLAYABLE_HEIGHT), pygame.SRCALPHA)
        pygame.draw.rect(shadow_surf, (15, 35, 25, 42), (cap_offset + 8, 0, self.width, top_h))
        pygame.draw.rect(shadow_surf, (15, 35, 25, 42), (cap_offset + 8, bot_y, self.width, bot_h))
        surface.blit(shadow_surf, (x_int - cap_offset, 0))

        # Top pipe shaft & cap
        if top_h > 0:
            self._draw_cylinder(surface, pygame.Rect(x_int, -4, self.width, top_h + 4))
            self._draw_cap(
                surface,
                pygame.Rect(x_int - cap_offset, top_h - PIPE_CAP_HEIGHT, PIPE_CAP_WIDTH, PIPE_CAP_HEIGHT),
                is_top=True,
            )

        # Bottom pipe shaft & cap
        if bot_h > 0:
            self._draw_cylinder(surface, pygame.Rect(x_int, bot_y, self.width, bot_h + 6))
            self._draw_cap(
                surface,
                pygame.Rect(x_int - cap_offset, bot_y, PIPE_CAP_WIDTH, PIPE_CAP_HEIGHT),
                is_top=False,
            )

        # Optional collectible golden star inside the gap
        if self.has_star and not self.star_collected:
            sx, sy = self.get_star_pos()
            glow_r = 22 + int(math.sin(self.star_phase * 2.0) * 3)
            glow = pygame.Surface((glow_r * 2 + 4, glow_r * 2 + 4), pygame.SRCALPHA)
            pygame.draw.circle(glow, (255, 232, 118, 70), (glow_r + 2, glow_r + 2), glow_r)
            surface.blit(glow, (int(sx - glow_r - 2), int(sy - glow_r - 2)))
            _draw_star(surface, (sx, sy), 14.0, 6.5, rotation=math.sin(self.star_phase) * 0.25)

    def _draw_cylinder(self, surface: pygame.Surface, rect: pygame.Rect) -> None:
        pygame.draw.rect(surface, PIPE_BODY, rect)
        # Left bright specular band
        pygame.draw.rect(surface, PIPE_HIGHLIGHT, (rect.x + 8, rect.y, 13, rect.height))
        pygame.draw.rect(surface, (206, 248, 178), (rect.x + 11, rect.y, 4, rect.height))
        # Right shadow band
        pygame.draw.rect(surface, PIPE_SHADE, (rect.right - 22, rect.y, 22, rect.height))
        pygame.draw.rect(surface, (30, 108, 42), (rect.right - 9, rect.y, 9, rect.height))
        # Crisp dark outline
        pygame.draw.rect(surface, PIPE_OUTLINE, rect, 3)

    def _draw_cap(self, surface: pygame.Surface, rect: pygame.Rect, is_top: bool) -> None:
        pygame.draw.rect(surface, PIPE_BODY, rect, border_radius=6)
        pygame.draw.rect(surface, PIPE_HIGHLIGHT, (rect.x + 8, rect.y + 3, 16, rect.height - 6), border_radius=3)
        pygame.draw.rect(surface, PIPE_SHADE, (rect.right - 24, rect.y + 3, 22, rect.height - 6), border_radius=3)
        # Horizontal lip bevel line
        bevel_y = rect.y + 5 if not is_top else rect.bottom - 7
        pygame.draw.line(surface, (208, 250, 182), (rect.x + 6, bevel_y), (rect.right - 6, bevel_y), 2)
        pygame.draw.rect(surface, PIPE_OUTLINE, rect, 3, border_radius=6)


class PipeManager:
    """Creates, moves, draws, and removes all pipe pairs on screen."""

    def __init__(self, difficulty: str = "Normal") -> None:
        self.difficulty: str = difficulty if difficulty in DIFFICULTY_PRESETS else "Normal"
        self.pipes: list[PipePair] = []
        self.spawn_timer: float = 0.0
        self._next_id: int = 1
        self._last_gap_y: int = PLAYABLE_HEIGHT // 2

    def set_difficulty(self, difficulty: str) -> None:
        if difficulty in DIFFICULTY_PRESETS:
            self.difficulty = difficulty

    def reset(self) -> None:
        self.pipes.clear()
        self.spawn_timer = 0.55  # Short fair lead-in before first pipe appears
        self._next_id = 1
        self._last_gap_y = PLAYABLE_HEIGHT // 2

    def get_current_speed(self, level: int) -> float:
        preset = DIFFICULTY_PRESETS[self.difficulty]
        speed = float(preset["pipe_speed"]) + (level - 1) * float(preset["speed_step"])
        return min(float(preset["max_speed"]), speed)

    def get_current_gap(self, level: int) -> int:
        preset = DIFFICULTY_PRESETS[self.difficulty]
        gap = int(preset["pipe_gap"]) - (level - 1) * int(preset["gap_shrink"])
        return max(int(preset["min_gap"]), gap)

    def get_spawn_interval(self, level: int) -> float:
        preset = DIFFICULTY_PRESETS[self.difficulty]
        interval = float(preset["spawn_interval"]) - (level - 1) * 0.045
        return max(1.08, interval)

    def spawn_pipe(self, level: int, x: float | None = None, force_star: bool | None = None) -> PipePair:
        """Spawn a new PipePair with a smooth, reachable random gap height."""
        gap_size = self.get_current_gap(level)
        half_gap = gap_size // 2
        min_center = PIPE_MIN_GAP_Y + half_gap - 24
        max_center = PLAYABLE_HEIGHT - PIPE_MIN_MARGIN_BOTTOM - half_gap + 24
        if min_center >= max_center:
            center_y = PLAYABLE_HEIGHT // 2
        else:
            # Keep consecutive gaps reachable (max jump delta ~145 px)
            local_min = max(min_center, self._last_gap_y - 145)
            local_max = min(max_center, self._last_gap_y + 145)
            center_y = random.randint(int(local_min), int(local_max))

        self._last_gap_y = center_y
        spawn_x = float(SCREEN_WIDTH + 34) if x is None else float(x)
        has_star = (random.random() < 0.36) if force_star is None else force_star

        pipe = PipePair(
            pipe_id=self._next_id,
            x=spawn_x,
            gap_center_y=center_y,
            gap_size=gap_size,
            has_star=has_star,
        )
        self._next_id += 1
        self.pipes.append(pipe)
        return pipe

    def update(self, dt: float, level: int) -> None:
        speed = self.get_current_speed(level)
        self.spawn_timer -= dt
        if self.spawn_timer <= 0.0:
            self.spawn_pipe(level)
            self.spawn_timer = self.get_spawn_interval(level)

        for pipe in self.pipes:
            pipe.update(dt, speed)

        self.pipes = [pipe for pipe in self.pipes if not pipe.is_offscreen()]

    def draw(self, surface: pygame.Surface) -> None:
        for pipe in self.pipes:
            pipe.draw(surface)
