"""
ui.py
Reusable cartoon-arcade UI components, typography loader, outlined text
rendering, glossy buttons, toggles, sliders, text input, medals, and icons.

Demonstrates:
- Functions & Classes (clean reusable UI widgets)
- Strings (text rendering, clipping, formatting, cursor handling)
- Tuples & Dictionaries (colors, rects, widget options)
- Conditionals & Loops (hover/press states, wrapped text layout)
"""

import math

import pygame

from settings import (
    CORAL,
    CORAL_DARK,
    CREAM,
    FONTS_DIR,
    GOLD,
    GOLD_DARK,
    GOLD_LIGHT,
    GRAY_BTN,
    GRAY_BTN_DARK,
    GREEN_BTN,
    GREEN_BTN_DARK,
    NAVY,
    NAVY_SOFT,
    OFF_WHITE,
    SKY_BTN,
    SKY_BTN_DARK,
    WHITE,
)


def load_font(size: int, bold: bool = True) -> pygame.font.Font:
    """Load an optional custom font from assets/fonts/, else pick a crisp rounded system font."""
    if FONTS_DIR.exists():
        for ext in ("*.ttf", "*.otf"):
            found = sorted(FONTS_DIR.glob(ext))
            if found:
                try:
                    return pygame.font.Font(str(found[0]), size)
                except pygame.error:
                    pass

    candidates = [
        "Arial Rounded MT Bold",
        "Trebuchet MS",
        "Segoe UI",
        "Verdana",
        "DejaVu Sans",
    ]
    for name in candidates:
        matched = pygame.font.match_font(name, bold=bold)
        if matched:
            try:
                return pygame.font.Font(matched, size)
            except pygame.error:
                pass
    return pygame.font.SysFont(None, size, bold=bold)


def draw_outlined_text(
    surface: pygame.Surface,
    text: str,
    font: pygame.font.Font,
    center: tuple[int, int],
    color: tuple[int, int, int] = WHITE,
    outline_color: tuple[int, int, int] = NAVY,
    outline_width: int = 3,
    shadow_offset: tuple[int, int] | None = (0, 4),
) -> pygame.Rect:
    """Render crisp arcade text with dark outline and optional drop shadow."""
    cx, cy = int(center[0]), int(center[1])
    if shadow_offset is not None:
        shad = font.render(text, True, (18, 30, 48))
        shad.set_alpha(95)
        surface.blit(shad, shad.get_rect(center=(cx + shadow_offset[0], cy + shadow_offset[1])))

    outline = font.render(text, True, outline_color)
    for dx in (-outline_width, 0, outline_width):
        for dy in (-outline_width, 0, outline_width):
            if dx == 0 and dy == 0:
                continue
            surface.blit(outline, outline.get_rect(center=(cx + dx, cy + dy)))

    label = font.render(text, True, color)
    rect = label.get_rect(center=(cx, cy))
    surface.blit(label, rect)
    return rect


def draw_panel(
    surface: pygame.Surface,
    rect: pygame.Rect,
    fill: tuple[int, int, int] = CREAM,
    border: tuple[int, int, int] = NAVY,
    radius: int = 24,
    border_width: int = 4,
    shadow: bool = True,
) -> None:
    """Draw a rounded cartoon card panel with soft shadow and inner sheen."""
    if shadow:
        shad_surf = pygame.Surface((rect.width + 12, rect.height + 16), pygame.SRCALPHA)
        pygame.draw.rect(
            shad_surf,
            (15, 28, 52, 92),
            (6, 10, rect.width, rect.height),
            border_radius=radius,
        )
        surface.blit(shad_surf, (rect.x - 6, rect.y - 2))

    pygame.draw.rect(surface, fill, rect, border_radius=radius)
    # Soft top inner highlight stripe
    hi_rect = pygame.Rect(rect.x + 12, rect.y + 8, rect.width - 24, 10)
    hi_surf = pygame.Surface((max(1, hi_rect.width), max(1, hi_rect.height)), pygame.SRCALPHA)
    pygame.draw.rect(hi_surf, (255, 255, 255, 115), hi_surf.get_rect(), border_radius=5)
    surface.blit(hi_surf, hi_rect.topleft)
    pygame.draw.rect(surface, border, rect, border_width, border_radius=radius)


def draw_pill(
    surface: pygame.Surface,
    rect: pygame.Rect,
    fill: tuple[int, int, int] = (22, 42, 74),
    alpha: int = 190,
    border: tuple[int, int, int] | None = WHITE,
    border_width: int = 2,
) -> None:
    """Draw a translucent rounded HUD pill badge."""
    pill_surf = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    pygame.draw.rect(pill_surf, (*fill, alpha), pill_surf.get_rect(), border_radius=rect.height // 2)
    if border is not None:
        pygame.draw.rect(
            pill_surf,
            (*border, min(255, alpha + 35)),
            pill_surf.get_rect(),
            border_width,
            border_radius=rect.height // 2,
        )
    surface.blit(pill_surf, rect.topleft)


def draw_crown(surface: pygame.Surface, center: tuple[int, int], size: int = 12) -> None:
    cx, cy = center
    pts = [
        (cx - size, cy + size * 0.55),
        (cx - size * 0.9, cy - size * 0.35),
        (cx - size * 0.35, cy + size * 0.1),
        (cx, cy - size * 0.65),
        (cx + size * 0.35, cy + size * 0.1),
        (cx + size * 0.9, cy - size * 0.35),
        (cx + size, cy + size * 0.55),
    ]
    pygame.draw.polygon(surface, GOLD, pts)
    pygame.draw.polygon(surface, GOLD_DARK, pts, 2)


def draw_mini_star(surface: pygame.Surface, center: tuple[int, int], outer_r: float = 9.0) -> None:
    cx, cy = center
    inner_r = outer_r * 0.48
    pts = []
    for i in range(10):
        ang = i * (math.pi / 5.0) - math.pi / 2.0
        r = outer_r if i % 2 == 0 else inner_r
        pts.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r))
    pygame.draw.polygon(surface, GOLD, pts)
    pygame.draw.polygon(surface, GOLD_DARK, pts, 2)


def draw_speaker_icon(surface: pygame.Surface, center: tuple[int, int], enabled: bool, color: tuple[int, int, int] = WHITE) -> None:
    cx, cy = center
    poly = [(cx - 9, cy - 4), (cx - 4, cy - 4), (cx + 2, cy - 9), (cx + 2, cy + 9), (cx - 4, cy + 4), (cx - 9, cy + 4)]
    pygame.draw.polygon(surface, color, poly)
    if enabled:
        pygame.draw.arc(surface, color, (cx + 1, cy - 7, 8, 14), -1.0, 1.0, 2)
        pygame.draw.arc(surface, color, (cx + 2, cy - 11, 12, 22), -0.9, 0.9, 2)
    else:
        pygame.draw.line(surface, CORAL, (cx + 5, cy - 5), (cx + 12, cy + 5), 3)
        pygame.draw.line(surface, CORAL, (cx + 12, cy - 5), (cx + 5, cy + 5), 3)


def draw_pause_icon(surface: pygame.Surface, center: tuple[int, int], color: tuple[int, int, int] = WHITE) -> None:
    cx, cy = center
    pygame.draw.rect(surface, color, (cx - 7, cy - 9, 5, 18), border_radius=2)
    pygame.draw.rect(surface, color, (cx + 2, cy - 9, 5, 18), border_radius=2)


def draw_medal(
    surface: pygame.Surface,
    center: tuple[int, int],
    medal: tuple[str, tuple[int, int, int], tuple[int, int, int]] | None,
    font: pygame.font.Font,
) -> None:
    """Draw a shiny arcade medal badge (or empty dashed slot if none earned)."""
    cx, cy = center
    if medal is None:
        pygame.draw.circle(surface, (218, 224, 232), (cx, cy), 34)
        pygame.draw.circle(surface, (166, 178, 192), (cx, cy), 34, 3)
        lbl = font.render("—", True, (142, 154, 168))
        surface.blit(lbl, lbl.get_rect(center=(cx, cy)))
        return

    name, fill, rim = medal
    # Ribbons underneath
    left_ribbon = [(cx - 16, cy + 16), (cx - 24, cy + 48), (cx - 11, cy + 41), (cx - 3, cy + 48), (cx - 3, cy + 20)]
    right_ribbon = [(cx + 16, cy + 16), (cx + 24, cy + 48), (cx + 11, cy + 41), (cx + 3, cy + 48), (cx + 3, cy + 20)]
    pygame.draw.polygon(surface, CORAL, left_ribbon)
    pygame.draw.polygon(surface, CORAL_DARK, left_ribbon, 2)
    pygame.draw.polygon(surface, SKY_BTN, right_ribbon)
    pygame.draw.polygon(surface, SKY_BTN_DARK, right_ribbon, 2)

    # Outer rim & inner coin
    pygame.draw.circle(surface, rim, (cx, cy), 36)
    pygame.draw.circle(surface, NAVY, (cx, cy), 36, 3)
    pygame.draw.circle(surface, fill, (cx, cy), 28)
    pygame.draw.circle(surface, WHITE, (cx - 9, cy - 10), 6)
    draw_mini_star(surface, (cx, cy), 13.0)

    tag = font.render(name.upper(), True, NAVY)
    surface.blit(tag, tag.get_rect(center=(cx, cy + 59)))


def _brighten(color: tuple[int, int, int], amount: int) -> tuple[int, int, int]:
    return (
        max(0, min(255, color[0] + amount)),
        max(0, min(255, color[1] + amount)),
        max(0, min(255, color[2] + amount)),
    )


class Button:
    """Clickable rounded button widget that highlights when hovered."""

    def __init__(
        self,
        rect: tuple[int, int, int, int] | pygame.Rect,
        text: str,
        color: tuple[int, int, int] = GREEN_BTN,
        dark_color: tuple[int, int, int] = GREEN_BTN_DARK,
        text_color: tuple[int, int, int] = WHITE,
        font: pygame.font.Font | None = None,
        radius: int = 16,
    ) -> None:
        self.base_rect = pygame.Rect(rect)
        self.text = text
        self.color = color
        self.dark_color = dark_color
        self.text_color = text_color
        self.font = font
        self.radius = radius
        self.hovered = False
        self.pressed = False

    def update(self, mouse_pos: tuple[int, int], mouse_down: bool) -> None:
        self.hovered = self.base_rect.collidepoint(mouse_pos)
        self.pressed = self.hovered and mouse_down

    def is_clicked(self, event: pygame.event.Event) -> bool:
        return (
            event.type == pygame.MOUSEBUTTONUP
            and event.button == 1
            and self.base_rect.collidepoint(event.pos)
        )

    def draw(self, surface: pygame.Surface, fallback_font: pygame.font.Font | None = None) -> None:
        font = self.font or fallback_font
        lift = 3 if self.pressed else (-2 if self.hovered else 0)
        face_rect = self.base_rect.move(0, lift)
        lip_height = 6

        # Drop shadow under button base
        shad = pygame.Surface((self.base_rect.width + 8, self.base_rect.height + 10), pygame.SRCALPHA)
        pygame.draw.rect(
            shad,
            (15, 28, 52, 85),
            (4, 6, self.base_rect.width, self.base_rect.height),
            border_radius=self.radius,
        )
        surface.blit(shad, (self.base_rect.x - 4, self.base_rect.y))

        # 3D bottom lip
        base_lip = self.base_rect.copy()
        base_lip.height += lip_height - 2
        pygame.draw.rect(surface, self.dark_color, base_lip, border_radius=self.radius)
        pygame.draw.rect(surface, NAVY, base_lip, 3, border_radius=self.radius)

        # Face surface
        face_col = _brighten(self.color, 18) if self.hovered and not self.pressed else self.color
        pygame.draw.rect(surface, face_col, face_rect, border_radius=self.radius)

        # Glossy top highlight strip
        hi_w = max(8, face_rect.width - 24)
        hi_surf = pygame.Surface((hi_w, 10), pygame.SRCALPHA)
        pygame.draw.rect(hi_surf, (255, 255, 255, 92), hi_surf.get_rect(), border_radius=5)
        surface.blit(hi_surf, (face_rect.x + 12, face_rect.y + 6))

        pygame.draw.rect(surface, NAVY, face_rect, 3, border_radius=self.radius)

        if font is not None and self.text:
            draw_outlined_text(
                surface,
                self.text,
                font,
                face_rect.center,
                color=self.text_color,
                outline_color=NAVY,
                outline_width=2,
                shadow_offset=(0, 2),
            )


class IconButton:
    """Small circular icon button used for Pause and Sound toggles."""

    def __init__(self, center: tuple[int, int], radius: int = 23, color: tuple[int, int, int] = SKY_BTN) -> None:
        self.center = center
        self.radius = radius
        self.color = color
        self.rect = pygame.Rect(center[0] - radius, center[1] - radius, radius * 2, radius * 2)
        self.hovered = False

    def update(self, mouse_pos: tuple[int, int]) -> None:
        self.hovered = self.rect.collidepoint(mouse_pos)

    def is_clicked(self, event: pygame.event.Event) -> bool:
        return (
            event.type == pygame.MOUSEBUTTONUP
            and event.button == 1
            and self.rect.collidepoint(event.pos)
        )

    def draw_shell(self, surface: pygame.Surface) -> None:
        fill = _brighten(self.color, 20) if self.hovered else self.color
        shad_size = self.radius * 2 + 8
        shad = pygame.Surface((shad_size, shad_size), pygame.SRCALPHA)
        pygame.draw.circle(shad, (15, 28, 52, 92), (shad_size // 2, shad_size // 2), self.radius)
        surface.blit(shad, (self.center[0] - shad_size // 2, self.center[1] - shad_size // 2 + 4))
        pygame.draw.circle(surface, fill, self.center, self.radius)
        pygame.draw.circle(surface, WHITE, self.center, self.radius, 3)


class ToggleSwitch:
    """Simple ON/OFF switch widget used on the Settings screen."""

    def __init__(self, rect: tuple[int, int, int, int], value: bool = True) -> None:
        self.rect = pygame.Rect(rect)
        self.value = value
        self.hovered = False

    def update(self, mouse_pos: tuple[int, int]) -> None:
        self.hovered = self.rect.collidepoint(mouse_pos)

    def handle_click(self, event: pygame.event.Event) -> bool:
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self.rect.collidepoint(event.pos):
            self.value = not self.value
            return True
        return False

    def draw(self, surface: pygame.Surface, font: pygame.font.Font) -> None:
        bg = GREEN_BTN if self.value else GRAY_BTN
        if self.hovered:
            bg = _brighten(bg, 14)
        pygame.draw.rect(surface, bg, self.rect, border_radius=self.rect.height // 2)
        pygame.draw.rect(surface, NAVY, self.rect, 3, border_radius=self.rect.height // 2)

        knob_r = self.rect.height // 2 - 5
        knob_x = self.rect.right - knob_r - 5 if self.value else self.rect.left + knob_r + 5
        knob_y = self.rect.centery
        pygame.draw.circle(surface, WHITE, (knob_x, knob_y), knob_r)
        pygame.draw.circle(surface, NAVY, (knob_x, knob_y), knob_r, 2)

        text = "ON" if self.value else "OFF"
        text_x = self.rect.left + 26 if self.value else self.rect.right - 28
        lbl = font.render(text, True, WHITE)
        surface.blit(lbl, lbl.get_rect(center=(text_x, self.rect.centery)))


class VolumeSlider:
    """Horizontal slider widget for changing master volume."""

    def __init__(self, rect: tuple[int, int, int, int], value: float = 0.7) -> None:
        self.rect = pygame.Rect(rect)
        self.value = max(0.0, min(1.0, value))
        self.dragging = False

    def handle_event(self, event: pygame.event.Event) -> bool:
        changed = False
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.inflate(14, 18).collidepoint(event.pos):
                self.dragging = True
                changed = self._set_from_x(event.pos[0])
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.dragging = False
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            changed = self._set_from_x(event.pos[0])
        return changed

    def _set_from_x(self, x: int) -> bool:
        new_val = max(0.0, min(1.0, (x - self.rect.left) / max(1, self.rect.width)))
        if abs(new_val - self.value) > 0.005:
            self.value = round(new_val, 2)
            return True
        return False

    def draw(self, surface: pygame.Surface, font: pygame.font.Font) -> None:
        track = pygame.Rect(self.rect.x, self.rect.centery - 6, self.rect.width, 12)
        pygame.draw.rect(surface, (206, 218, 232), track, border_radius=6)
        fill_w = int(track.width * self.value)
        if fill_w > 0:
            pygame.draw.rect(surface, SKY_BTN, (track.x, track.y, fill_w, track.height), border_radius=6)
        pygame.draw.rect(surface, NAVY, track, 2, border_radius=6)

        knob_x = track.x + fill_w
        pygame.draw.circle(surface, GOLD, (knob_x, track.centery), 12)
        pygame.draw.circle(surface, NAVY, (knob_x, track.centery), 12, 3)

        pct = font.render(f"{int(round(self.value * 100))}%", True, NAVY_SOFT)
        surface.blit(pct, (self.rect.right + 14, self.rect.centery - pct.get_height() // 2))


class TextInputBox:
    """Editable box where the player types their name in Settings."""

    def __init__(self, rect: tuple[int, int, int, int], text: str = "Sky Pilot", max_len: int = 16) -> None:
        self.rect = pygame.Rect(rect)
        self.text = text
        self.max_len = max_len
        self.focused = False
        self.cursor_timer = 0.0

    def handle_event(self, event: pygame.event.Event) -> tuple[bool, bool]:
        """Returns (changed, submitted)."""
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            was_focused = self.focused
            self.focused = self.rect.collidepoint(event.pos)
            return (False, was_focused and not self.focused)

        if not self.focused or event.type != pygame.KEYDOWN:
            return (False, False)

        if event.key == pygame.K_RETURN:
            self.focused = False
            return (False, True)
        if event.key == pygame.K_ESCAPE:
            self.focused = False
            return (False, False)
        if event.key == pygame.K_BACKSPACE:
            self.text = self.text[:-1]
            return (True, False)
        if len(self.text) < self.max_len and event.unicode:
            if event.unicode.isalnum() or event.unicode in {" ", "-", "_"}:
                self.text += event.unicode
                return (True, False)
        return (False, False)

    def update(self, dt: float) -> None:
        self.cursor_timer += dt

    def draw(self, surface: pygame.Surface, font: pygame.font.Font) -> None:
        border_col = SKY_BTN if self.focused else NAVY
        pygame.draw.rect(surface, WHITE, self.rect, border_radius=12)
        pygame.draw.rect(surface, border_col, self.rect, 3, border_radius=12)
        shown = self.text
        if self.focused and int(self.cursor_timer * 2.4) % 2 == 0:
            shown += "|"
        lbl = font.render(shown or "Sky Pilot", True, NAVY if self.text else (150, 162, 178))
        surface.blit(lbl, (self.rect.x + 14, self.rect.centery - lbl.get_height() // 2))


def draw_title_banner(
    surface: pygame.Surface,
    center_x: int,
    center_y: int,
    title_font: pygame.font.Font,
    sub_font: pygame.font.Font,
    bob_offset: float = 0.0,
) -> None:
    """Render the signature glossy 'FLAPPY BIRD / SKY ADVENTURE' logo."""
    cy = int(center_y + bob_offset)
    draw_outlined_text(
        surface,
        "FLAPPY BIRD",
        title_font,
        (center_x, cy - 16),
        color=GOLD_LIGHT,
        outline_color=NAVY,
        outline_width=5,
        shadow_offset=(0, 6),
    )
    # Ribbon pill underneath for subtitle
    ribbon = pygame.Rect(0, 0, 290, 38)
    ribbon.center = (center_x, cy + 32)
    pygame.draw.rect(surface, CORAL_DARK, ribbon.move(0, 4), border_radius=19)
    pygame.draw.rect(surface, CORAL, ribbon, border_radius=19)
    pygame.draw.rect(surface, WHITE, ribbon, 3, border_radius=19)
    draw_outlined_text(
        surface,
        "SKY ADVENTURE",
        sub_font,
        ribbon.center,
        color=WHITE,
        outline_color=NAVY,
        outline_width=2,
        shadow_offset=None,
    )


def draw_card_header(
    surface: pygame.Surface,
    panel_rect: pygame.Rect,
    title: str,
    font: pygame.font.Font,
    color: tuple[int, int, int] = SKY_BTN,
) -> None:
    """Draw a decorative raised header badge overlapping the top of a panel."""
    badge = pygame.Rect(0, 0, 310, 54)
    badge.center = (panel_rect.centerx, panel_rect.top + 4)
    pygame.draw.rect(surface, NAVY, badge.move(0, 4), border_radius=27)
    pygame.draw.rect(surface, color, badge, border_radius=27)
    pygame.draw.rect(surface, WHITE, badge, 3, border_radius=27)
    draw_outlined_text(
        surface,
        title,
        font,
        badge.center,
        color=WHITE,
        outline_color=NAVY,
        outline_width=3,
        shadow_offset=None,
    )
