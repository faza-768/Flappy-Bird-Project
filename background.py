"""
background.py
Multi-layer parallax sky, clouds, dynamic time-of-day transitions,
distant mountains, rolling green hills, trees, and scrolling textured ground.

Demonstrates:
- Lists & Dictionaries (clouds, stars, hill layers, theme palettes)
- Tuples (RGB colors, positions)
- Loops & Conditionals (parallax wrapping, star twinkle, theme interpolation)
- Functions (color interpolation and procedural cloud/tree drawing)
"""

import math
import random

import pygame

from settings import (
    GRASS_HIGHLIGHT,
    GRASS_SHADOW,
    GRASS_TOP,
    GROUND_HEIGHT,
    PLAYABLE_HEIGHT,
    SCREEN_WIDTH,
    SKY_THEMES,
    SOIL_DARK,
    SOIL_LIGHT,
    SOIL_MID,
)


def _lerp_color(
    c1: tuple[int, int, int],
    c2: tuple[int, int, int],
    t: float,
) -> tuple[int, int, int]:
    """Linearly interpolate between two RGB color tuples."""
    t = max(0.0, min(1.0, t))
    return (
        int(c1[0] + (c2[0] - c1[0]) * t),
        int(c1[1] + (c2[1] - c1[1]) * t),
        int(c1[2] + (c2[2] - c1[2]) * t),
    )


class ParallaxBackground:
    """Draws the moving sky, sun/moon, stars, clouds, mountains, hills, and ground."""

    def __init__(self) -> None:
        self.ground_scroll: float = 0.0
        self.hill_far_scroll: float = 0.0
        self.hill_near_scroll: float = 0.0
        self.mountain_scroll: float = 0.0
        self.time: float = 0.0

        # Smooth theme blending state (0..len(SKY_THEMES)-1)
        self.target_theme_idx: int = 0
        self.theme_blend_from: int = 0
        self.theme_blend_t: float = 1.0

        # Generate parallax cloud puffs (list of dicts)
        self.clouds: list[dict[str, float | int]] = []
        for i in range(7):
            self.clouds.append(
                {
                    "x": i * 165.0 + random.uniform(-25, 35),
                    "y": random.uniform(46, 205),
                    "scale": random.uniform(0.72, 1.32),
                    "speed": random.uniform(14, 34),
                    "layer": 0 if i % 2 == 0 else 1,
                }
            )

        # Twinkling stars visible during Golden Horizon / Starlight Dusk
        self.stars: list[tuple[float, float, float, float]] = [
            (
                random.uniform(18, SCREEN_WIDTH - 18),
                random.uniform(18, 250),
                random.uniform(1.2, 2.8),
                random.uniform(0.0, math.tau),
            )
            for _ in range(42)
        ]

        # Pre-rendered ground tile for crisp fast scrolling
        self.ground_tile_w = 120
        self.ground_tile = self._build_ground_tile()
        # Cached sky surface rebuilt only when theme blend updates significantly
        self._last_sky_key: tuple[int, int, int] | None = None
        self._sky_surface = pygame.Surface((SCREEN_WIDTH, PLAYABLE_HEIGHT))

    def _build_ground_tile(self) -> pygame.Surface:
        """Create a seamless textured ground & lush grass lip tile."""
        tile = pygame.Surface((self.ground_tile_w, GROUND_HEIGHT))
        tile.fill(SOIL_LIGHT)

        # Diagonal warm soil stripes
        for sx in range(-GROUND_HEIGHT, self.ground_tile_w + GROUND_HEIGHT, 30):
            pts = [
                (sx, 22),
                (sx + 14, 22),
                (sx - 18, GROUND_HEIGHT),
                (sx - 32, GROUND_HEIGHT),
            ]
            pygame.draw.polygon(tile, SOIL_MID, pts)

        # Subtle pebbles / speckles
        pebbles = [(16, 42, 4), (54, 58, 5), (92, 46, 4), (34, 72, 5), (76, 68, 3), (108, 62, 4)]
        for px, py, pr in pebbles:
            pygame.draw.circle(tile, SOIL_DARK, (px, py), pr)
            pygame.draw.circle(tile, (238, 212, 158), (px - 1, py - 1), max(1, pr - 2))

        # Thick grass top lip with highlight bevel and scalloped edge
        pygame.draw.rect(tile, GRASS_SHADOW, (0, 0, self.ground_tile_w, 24))
        pygame.draw.rect(tile, GRASS_TOP, (0, 0, self.ground_tile_w, 17))
        pygame.draw.rect(tile, GRASS_HIGHLIGHT, (0, 2, self.ground_tile_w, 5))
        for gx in range(0, self.ground_tile_w, 20):
            pygame.draw.circle(tile, GRASS_TOP, (gx + 10, 17), 9)
            pygame.draw.arc(
                tile,
                GRASS_SHADOW,
                pygame.Rect(gx + 1, 10, 18, 16),
                math.pi,
                2 * math.pi,
                2,
            )
        # Crisp dark border line separating ground from sky
        pygame.draw.line(tile, (40, 96, 32), (0, 1), (self.ground_tile_w, 1), 3)
        return tile

    def set_level_theme(self, level: int) -> None:
        """Select a sky theme based on current Sky Adventure level."""
        desired = (max(1, level) - 1) % len(SKY_THEMES)
        if desired != self.target_theme_idx:
            self.theme_blend_from = self.target_theme_idx
            self.target_theme_idx = desired
            self.theme_blend_t = 0.0

    def _current_palette(self) -> dict[str, tuple[int, int, int]]:
        t_from = SKY_THEMES[self.theme_blend_from]
        t_to = SKY_THEMES[self.target_theme_idx]
        t = self.theme_blend_t
        keys = ("sky_top", "sky_mid", "sky_bottom", "mountain", "hill_far", "hill_near")
        return {k: _lerp_color(t_from[k], t_to[k], t) for k in keys}

    def _update_sky_surface(self, palette: dict[str, tuple[int, int, int]]) -> None:
        key = (self.theme_blend_from, self.target_theme_idx, int(self.theme_blend_t * 32))
        if key == self._last_sky_key:
            return
        self._last_sky_key = key

        top_col = palette["sky_top"]
        mid_col = palette["sky_mid"]
        bot_col = palette["sky_bottom"]
        half_h = PLAYABLE_HEIGHT * 0.56

        for y in range(0, PLAYABLE_HEIGHT, 2):
            if y < half_h:
                col = _lerp_color(top_col, mid_col, y / half_h)
            else:
                col = _lerp_color(mid_col, bot_col, (y - half_h) / (PLAYABLE_HEIGHT - half_h))
            pygame.draw.rect(self._sky_surface, col, (0, y, SCREEN_WIDTH, 2))

    def update(self, dt: float, scroll_speed: float) -> None:
        self.time += dt
        if self.theme_blend_t < 1.0:
            self.theme_blend_t = min(1.0, self.theme_blend_t + dt * 0.65)

        self.ground_scroll = (self.ground_scroll + scroll_speed * dt) % self.ground_tile_w
        self.hill_near_scroll = (self.hill_near_scroll + scroll_speed * 0.24 * dt) % 360.0
        self.hill_far_scroll = (self.hill_far_scroll + scroll_speed * 0.13 * dt) % 450.0
        self.mountain_scroll = (self.mountain_scroll + scroll_speed * 0.06 * dt) % 480.0

        for cloud in self.clouds:
            cloud["x"] = float(cloud["x"]) - (float(cloud["speed"]) + scroll_speed * 0.05) * dt
            if float(cloud["x"]) < -160:
                cloud["x"] = SCREEN_WIDTH + random.uniform(60, 150)
                cloud["y"] = random.uniform(42, 200)
                cloud["scale"] = random.uniform(0.72, 1.32)

    def draw_sky_and_hills(self, surface: pygame.Surface) -> None:
        """Draw everything behind the pipes and bird."""
        palette = self._current_palette()
        self._update_sky_surface(palette)
        surface.blit(self._sky_surface, (0, 0))

        is_dusk = bool(SKY_THEMES[self.target_theme_idx]["stars"])
        from_dusk = bool(SKY_THEMES[self.theme_blend_from]["stars"])
        star_alpha_factor = (
            self.theme_blend_t if (is_dusk and not from_dusk)
            else (1.0 - self.theme_blend_t if (from_dusk and not is_dusk)
                  else (1.0 if is_dusk else 0.0))
        )

        # Twinkling stars at Starlight Dusk
        if star_alpha_factor > 0.05:
            star_layer = pygame.Surface((SCREEN_WIDTH, 280), pygame.SRCALPHA)
            for sx, sy, sr, phase in self.stars:
                twinkle = 0.55 + 0.45 * math.sin(self.time * 2.6 + phase)
                alpha = int(235 * twinkle * star_alpha_factor)
                pygame.draw.circle(star_layer, (255, 250, 224, alpha), (int(sx), int(sy)), max(1, int(sr)))
            surface.blit(star_layer, (0, 0))

        # Sun (or Moon during Starlight Dusk) with soft rotating rays
        celestial_pos = (SCREEN_WIDTH - 135, 96)
        glow_surf = pygame.Surface((220, 220), pygame.SRCALPHA)
        for r, a in ((96, 20), (68, 34), (48, 52)):
            glow_col = (210, 228, 255, a) if star_alpha_factor > 0.5 else (255, 246, 178, a)
            pygame.draw.circle(glow_surf, glow_col, (110, 110), r)
        surface.blit(glow_surf, (celestial_pos[0] - 110, celestial_pos[1] - 110))
        if star_alpha_factor > 0.55:
            pygame.draw.circle(surface, (242, 246, 255), celestial_pos, 32)
            pygame.draw.circle(surface, palette["sky_top"], (celestial_pos[0] + 12, celestial_pos[1] - 8), 26)
        else:
            pygame.draw.circle(surface, (255, 232, 118), celestial_pos, 34)
            pygame.draw.circle(surface, (255, 248, 198), celestial_pos, 26)

        # Far cloud layer
        for cloud in self.clouds:
            if cloud["layer"] == 0:
                self._draw_cloud(surface, float(cloud["x"]), float(cloud["y"]), float(cloud["scale"]))

        # Distant misty mountains
        self._draw_mountains(surface, palette["mountain"], self.mountain_scroll)

        # Mid cloud layer
        for cloud in self.clouds:
            if cloud["layer"] == 1:
                self._draw_cloud(surface, float(cloud["x"]), float(cloud["y"]), float(cloud["scale"]))

        # Far and near lush rolling green hills
        self._draw_hills(surface, palette["hill_far"], self.hill_far_scroll, 450, 74, PLAYABLE_HEIGHT - 44, trees=False)
        self._draw_hills(surface, palette["hill_near"], self.hill_near_scroll, 360, 56, PLAYABLE_HEIGHT - 16, trees=True)

    def draw_ground(self, surface: pygame.Surface) -> None:
        """Draw the scrolling textured ground foreground (over pipe bases)."""
        offset = int(self.ground_scroll)
        x = -offset
        while x < SCREEN_WIDTH + self.ground_tile_w:
            surface.blit(self.ground_tile, (x, PLAYABLE_HEIGHT))
            x += self.ground_tile_w

    def _draw_cloud(self, surface: pygame.Surface, x: float, y: float, scale: float) -> None:
        w = int(130 * scale)
        h = int(60 * scale)
        cloud_surf = pygame.Surface((w, h), pygame.SRCALPHA)
        puffs = [
            (w * 0.24, h * 0.62, h * 0.30),
            (w * 0.44, h * 0.44, h * 0.38),
            (w * 0.64, h * 0.50, h * 0.34),
            (w * 0.78, h * 0.65, h * 0.26),
        ]
        # Soft sky-tinted underside shadow
        for px, py, pr in puffs:
            pygame.draw.circle(cloud_surf, (214, 232, 248, 200), (int(px), int(py + 5)), int(pr))
        # Crisp bright cloud body
        for px, py, pr in puffs:
            pygame.draw.circle(cloud_surf, (255, 255, 255, 238), (int(px), int(py)), int(pr))
        pygame.draw.rect(
            cloud_surf,
            (255, 255, 255, 238),
            pygame.Rect(int(w * 0.22), int(h * 0.58), int(w * 0.58), int(h * 0.28)),
            border_radius=int(h * 0.14),
        )
        surface.blit(cloud_surf, (int(x), int(y)))

    def _draw_mountains(
        self,
        surface: pygame.Surface,
        color: tuple[int, int, int],
        scroll: float,
    ) -> None:
        span = 480
        start_x = -int(scroll) - span
        peak_highlight = _lerp_color(color, (255, 255, 255), 0.28)
        while start_x < SCREEN_WIDTH + span:
            # Tall rounded mountain peaks
            pts = [
                (start_x, PLAYABLE_HEIGHT),
                (start_x + 120, PLAYABLE_HEIGHT - 128),
                (start_x + 250, PLAYABLE_HEIGHT - 64),
                (start_x + 360, PLAYABLE_HEIGHT - 152),
                (start_x + span, PLAYABLE_HEIGHT),
            ]
            pygame.draw.polygon(surface, color, pts)
            # Soft snowy/misty cap accent on taller peak
            cap = [
                (start_x + 332, PLAYABLE_HEIGHT - 118),
                (start_x + 360, PLAYABLE_HEIGHT - 152),
                (start_x + 388, PLAYABLE_HEIGHT - 114),
                (start_x + 368, PLAYABLE_HEIGHT - 122),
                (start_x + 350, PLAYABLE_HEIGHT - 114),
            ]
            pygame.draw.polygon(surface, peak_highlight, cap)
            start_x += span

    def _draw_hills(
        self,
        surface: pygame.Surface,
        color: tuple[int, int, int],
        scroll: float,
        span: int,
        height: int,
        base_y: int,
        trees: bool = False,
    ) -> None:
        highlight = _lerp_color(color, (255, 255, 220), 0.20)
        trunk_col = (102, 72, 46)
        leaf_col = _lerp_color(color, (34, 120, 44), 0.22)
        leaf_hi = _lerp_color(color, (176, 236, 120), 0.28)

        start_x = -int(scroll) - span
        while start_x < SCREEN_WIDTH + span:
            # Rolling hill dome
            hill_rect = pygame.Rect(start_x, base_y - height, span, height * 2)
            pygame.draw.ellipse(surface, color, hill_rect)
            # Soft sunlit crest arc
            pygame.draw.arc(surface, highlight, hill_rect, 0.35, math.pi - 0.35, 4)

            if trees:
                # Stylized tiny bushes/trees sitting on the hill ridge
                for tx, tr in ((span * 0.24, 14), (span * 0.52, 18), (span * 0.78, 12)):
                    cx = int(start_x + tx)
                    cy = int(base_y - height * 0.86)
                    pygame.draw.rect(surface, trunk_col, (cx - 3, cy, 6, 18))
                    pygame.draw.circle(surface, leaf_col, (cx, cy - 4), tr)
                    pygame.draw.circle(surface, leaf_hi, (cx - tr // 3, cy - tr // 2), max(4, tr // 2))
            start_x += span
        # Ensure solid base below hills
        pygame.draw.rect(surface, color, (0, base_y, SCREEN_WIDTH, PLAYABLE_HEIGHT - base_y))
