"""
effects.py
Visual juice: particle bursts, flap wind rings, floating score popups,
screen shake, impact flash, and smooth fade transitions.

Demonstrates:
- Lists (active particles, rings, floating popups)
- Tuples (RGB colors, positions)
- Loops & Conditionals (updating, fading, pruning expired effects)
- Functions & Classes (modular reusable visual effect manager)
"""

import math
import random

import pygame

from settings import GOLD, GOLD_LIGHT, SCREEN_HEIGHT, SCREEN_WIDTH, WHITE


class Particle:
    """Single animated particle (feather, sparkle, dust puff, or confetti)."""

    def __init__(
        self,
        x: float,
        y: float,
        vx: float,
        vy: float,
        radius: float,
        color: tuple[int, int, int],
        lifetime: float,
        gravity: float = 280.0,
    ) -> None:
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.radius = radius
        self.color = color
        self.lifetime = lifetime
        self.age = 0.0
        self.gravity = gravity

    def update(self, dt: float) -> bool:
        self.age += dt
        if self.age >= self.lifetime:
            return False
        self.vy += self.gravity * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        return True

    def draw(self, surface: pygame.Surface) -> None:
        ratio = max(0.0, 1.0 - self.age / self.lifetime)
        alpha = int(255 * ratio)
        r = max(1, int(self.radius * (0.35 + 0.65 * ratio)))
        dot = pygame.Surface((r * 2 + 2, r * 2 + 2), pygame.SRCALPHA)
        pygame.draw.circle(dot, (*self.color, alpha), (r + 1, r + 1), r)
        surface.blit(dot, (int(self.x - r - 1), int(self.y - r - 1)))


class ExpandingRing:
    """Subtle circular puff ring emitted when the bird flaps or scores."""

    def __init__(
        self,
        x: float,
        y: float,
        start_r: float,
        end_r: float,
        color: tuple[int, int, int],
        lifetime: float = 0.34,
    ) -> None:
        self.x = x
        self.y = y
        self.start_r = start_r
        self.end_r = end_r
        self.color = color
        self.lifetime = lifetime
        self.age = 0.0

    def update(self, dt: float) -> bool:
        self.age += dt
        return self.age < self.lifetime

    def draw(self, surface: pygame.Surface) -> None:
        t = self.age / self.lifetime
        radius = int(self.start_r + (self.end_r - self.start_r) * t)
        alpha = int(190 * (1.0 - t))
        width = max(1, int(4 * (1.0 - t)))
        size = radius * 2 + 8
        ring = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.circle(ring, (*self.color, alpha), (size // 2, size // 2), radius, width)
        surface.blit(ring, (int(self.x - size // 2), int(self.y - size // 2)))


class FloatingText:
    """Rising outlined score/status popup text (e.g. '+1', 'LEVEL 2!')."""

    def __init__(
        self,
        text: str,
        x: float,
        y: float,
        color: tuple[int, int, int],
        size: int = 28,
        lifetime: float = 0.85,
    ) -> None:
        self.text = text
        self.x = x
        self.y = y
        self.color = color
        self.size = size
        self.lifetime = lifetime
        self.age = 0.0

    def update(self, dt: float) -> bool:
        self.age += dt
        self.y -= 58.0 * dt
        return self.age < self.lifetime

    def draw(self, surface: pygame.Surface, font: pygame.font.Font) -> None:
        t = self.age / self.lifetime
        alpha = int(255 * max(0.0, 1.0 - max(0.0, (t - 0.35) / 0.65)))
        label = font.render(self.text, True, self.color)
        outline = font.render(self.text, True, (24, 34, 52))
        label.set_alpha(alpha)
        outline.set_alpha(alpha)
        cx, cy = int(self.x), int(self.y)
        for ox, oy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
            rect = outline.get_rect(center=(cx + ox, cy + oy))
            surface.blit(outline, rect)
        surface.blit(label, label.get_rect(center=(cx, cy)))


class EffectsManager:
    """Stores and draws particles, flap rings, popup texts, shake, and fades."""

    def __init__(self) -> None:
        self.enabled: bool = True
        self.particles: list[Particle] = []
        self.rings: list[ExpandingRing] = []
        self.popups: list[FloatingText] = []
        self.shake_timer: float = 0.0
        self.shake_intensity: float = 0.0
        self.flash_alpha: float = 0.0
        self.transition_alpha: float = 0.0
        self.transition_dir: int = 0  # 1 = fade in, -1 = fade out
        self._popup_font: pygame.font.Font | None = None

    def set_popup_font(self, font: pygame.font.Font) -> None:
        self._popup_font = font

    def clear(self) -> None:
        self.particles.clear()
        self.rings.clear()
        self.popups.clear()
        self.shake_timer = 0.0
        self.flash_alpha = 0.0

    def trigger_screen_flash(self, alpha: float = 210.0) -> None:
        self.flash_alpha = max(self.flash_alpha, alpha)

    def trigger_shake(self, duration: float = 0.28, intensity: float = 9.0) -> None:
        self.shake_timer = max(self.shake_timer, duration)
        self.shake_intensity = max(self.shake_intensity, intensity)

    def start_transition(self) -> None:
        """Start a crisp quick fade-from-sky transition when switching screens."""
        self.transition_alpha = 180.0
        self.transition_dir = -1

    def emit_flap(self, x: float, y: float) -> None:
        if not self.enabled:
            return
        self.rings.append(ExpandingRing(x - 6, y + 10, 6, 26, WHITE, lifetime=0.28))
        for _ in range(6):
            angle = random.uniform(math.pi * 0.55, math.pi * 1.15)
            speed = random.uniform(45, 110)
            self.particles.append(
                Particle(
                    x=x - 10,
                    y=y + 8,
                    vx=math.cos(angle) * speed,
                    vy=math.sin(angle) * speed + 20,
                    radius=random.uniform(3.0, 5.5),
                    color=WHITE,
                    lifetime=random.uniform(0.28, 0.48),
                    gravity=90.0,
                )
            )

    def emit_score(self, x: float, y: float, score_val: int) -> None:
        self.popups.append(FloatingText(f"+1", x, y - 34, GOLD_LIGHT, lifetime=0.72))
        if not self.enabled:
            return
        for _ in range(8):
            angle = random.uniform(0, math.tau)
            speed = random.uniform(55, 145)
            self.particles.append(
                Particle(
                    x=x,
                    y=y,
                    vx=math.cos(angle) * speed,
                    vy=math.sin(angle) * speed - 35,
                    radius=random.uniform(2.5, 4.8),
                    color=random.choice([GOLD, GOLD_LIGHT, WHITE]),
                    lifetime=random.uniform(0.35, 0.58),
                    gravity=220.0,
                )
            )

    def emit_star(self, x: float, y: float) -> None:
        self.popups.append(FloatingText("STAR!", x, y - 24, GOLD, lifetime=0.92))
        if not self.enabled:
            return
        self.rings.append(ExpandingRing(x, y, 8, 38, GOLD_LIGHT, lifetime=0.38))
        for _ in range(14):
            angle = random.uniform(0, math.tau)
            speed = random.uniform(70, 195)
            self.particles.append(
                Particle(
                    x=x,
                    y=y,
                    vx=math.cos(angle) * speed,
                    vy=math.sin(angle) * speed - 30,
                    radius=random.uniform(3.0, 5.5),
                    color=random.choice([GOLD, GOLD_LIGHT, WHITE, (255, 184, 72)]),
                    lifetime=random.uniform(0.4, 0.72),
                    gravity=180.0,
                )
            )

    def emit_level_up(self, level: int, theme_name: str) -> None:
        self.popups.append(
            FloatingText(f"LEVEL {level} - {theme_name.upper()}!", SCREEN_WIDTH / 2, 145, WHITE, lifetime=1.45)
        )
        if not self.enabled:
            return
        colors = [GOLD, (112, 224, 255), (124, 238, 128), (255, 144, 178)]
        for _ in range(20):
            self.particles.append(
                Particle(
                    x=SCREEN_WIDTH / 2 + random.uniform(-160, 160),
                    y=140 + random.uniform(-18, 18),
                    vx=random.uniform(-130, 130),
                    vy=random.uniform(-140, -30),
                    radius=random.uniform(3.5, 6.0),
                    color=random.choice(colors),
                    lifetime=random.uniform(0.65, 1.15),
                    gravity=220.0,
                )
            )

    def emit_crash(self, x: float, y: float, bird_color: tuple[int, int, int]) -> None:
        self.trigger_screen_flash(220.0)
        self.trigger_shake(0.32, 10.0)
        if not self.enabled:
            return
        self.rings.append(ExpandingRing(x, y, 10, 52, WHITE, lifetime=0.35))
        for _ in range(18):
            angle = random.uniform(0, math.tau)
            speed = random.uniform(60, 240)
            self.particles.append(
                Particle(
                    x=x,
                    y=y,
                    vx=math.cos(angle) * speed,
                    vy=math.sin(angle) * speed - 60,
                    radius=random.uniform(3.5, 6.5),
                    color=random.choice([bird_color, WHITE, GOLD_LIGHT]),
                    lifetime=random.uniform(0.45, 0.9),
                    gravity=420.0,
                )
            )

    def update(self, dt: float) -> None:
        self.particles = [p for p in self.particles if p.update(dt)]
        self.rings = [r for r in self.rings if r.update(dt)]
        self.popups = [p for p in self.popups if p.update(dt)]

        if self.shake_timer > 0:
            self.shake_timer = max(0.0, self.shake_timer - dt)
        if self.flash_alpha > 0:
            self.flash_alpha = max(0.0, self.flash_alpha - 640.0 * dt)
        if self.transition_alpha > 0:
            self.transition_alpha = max(0.0, self.transition_alpha - 580.0 * dt)

    def get_shake_offset(self) -> tuple[int, int]:
        if self.shake_timer <= 0:
            return (0, 0)
        strength = self.shake_intensity * (self.shake_timer / 0.32)
        return (
            int(random.uniform(-strength, strength)),
            int(random.uniform(-strength, strength)),
        )

    def draw(self, surface: pygame.Surface) -> None:
        for ring in self.rings:
            ring.draw(surface)
        for particle in self.particles:
            particle.draw(surface)
        if self._popup_font is not None:
            for popup in self.popups:
                popup.draw(surface, self._popup_font)

        if self.flash_alpha > 1:
            flash = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            flash.fill((255, 255, 255, int(self.flash_alpha)))
            surface.blit(flash, (0, 0))

        if self.transition_alpha > 1:
            fade = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            fade.fill((22, 42, 74, int(self.transition_alpha)))
            surface.blit(fade, (0, 0))
