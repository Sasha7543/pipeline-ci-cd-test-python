"""Pygame graphical interface for Duck Hunt."""

from __future__ import annotations

import math

import pygame

from duckhunt.core import Duck, DuckHuntGame, GameState, ShotResult


WIDTH = 900
HEIGHT = 600
FPS = 60

SKY = (116, 190, 235)
SKY_DARK = (78, 151, 210)
GRASS = (69, 151, 72)
GRASS_DARK = (38, 108, 51)
WHITE = (245, 247, 250)
BLACK = (22, 24, 29)
RED = (218, 48, 64)
YELLOW = (246, 202, 83)
BROWN = (137, 83, 42)
DARK_BROWN = (83, 51, 32)
ORANGE = (237, 135, 46)
GREEN = (51, 132, 71)


class DuckHuntApp:
    """Pygame application wrapper."""

    def __init__(self) -> None:
        pygame.init()
        pygame.display.set_caption("Duck Hunt - CI/CD Test Lab")
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.title_font = pygame.font.SysFont("arial", 56, bold=True)
        self.large_font = pygame.font.SysFont("arial", 32, bold=True)
        self.font = pygame.font.SysFont("arial", 22)
        self.small_font = pygame.font.SysFont("arial", 18)
        self.game = DuckHuntGame(screen_width=WIDTH, screen_height=HEIGHT)
        self.crosshair = (WIDTH // 2, HEIGHT // 2)
        self.last_shot: ShotResult | None = None
        self.shot_flash = 0.0

    def run(self) -> None:
        """Run the main event loop."""

        running = True
        while running:
            delta = self.clock.tick(FPS) / 1000
            running = self._handle_events()
            self.game.update(delta)
            self.shot_flash = max(0.0, self.shot_flash - delta)
            self._draw()

        pygame.quit()

    def _handle_events(self) -> bool:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.MOUSEMOTION:
                self.crosshair = event.pos
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                if event.key == pygame.K_SPACE:
                    self.game.restart()
                    self.last_shot = None
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.game.state == GameState.READY:
                    self.game.start()
                elif self.game.state == GameState.GAME_OVER:
                    self.game.restart()
                else:
                    self.last_shot = self.game.shoot(*event.pos)
                    self.shot_flash = 0.12
        return True

    def _draw(self) -> None:
        self._draw_background()
        if self.game.state == GameState.READY:
            self._draw_start_screen()
        else:
            if self.game.duck is not None:
                self._draw_duck(self.game.duck)
            self._draw_hud()
            if self.game.state == GameState.GAME_OVER:
                self._draw_game_over()
        self._draw_crosshair(*self.crosshair)
        if self.shot_flash > 0:
            self._draw_shot_flash()
        pygame.display.flip()

    def _draw_background(self) -> None:
        for y in range(0, HEIGHT - 110):
            blend = y / max(1, HEIGHT - 110)
            color = (
                int(SKY[0] * (1 - blend) + SKY_DARK[0] * blend),
                int(SKY[1] * (1 - blend) + SKY_DARK[1] * blend),
                int(SKY[2] * (1 - blend) + SKY_DARK[2] * blend),
            )
            pygame.draw.line(self.screen, color, (0, y), (WIDTH, y))

        pygame.draw.circle(self.screen, YELLOW, (760, 90), 46)
        pygame.draw.rect(self.screen, GRASS, (0, HEIGHT - 110, WIDTH, 110))
        for x in range(-20, WIDTH, 38):
            pygame.draw.polygon(
                self.screen,
                GRASS_DARK if x % 76 == 0 else GREEN,
                [(x, HEIGHT), (x + 26, HEIGHT - 108), (x + 52, HEIGHT)],
            )

    def _draw_start_screen(self) -> None:
        title = self.title_font.render("DUCK HUNT", True, WHITE)
        subtitle = self.font.render(
            "Click to start. Shoot ducks before they escape.",
            True,
            WHITE,
        )
        hint = self.small_font.render(
            "Space - restart    Esc - exit",
            True,
            WHITE,
        )
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2, 190)))
        self.screen.blit(subtitle, subtitle.get_rect(center=(WIDTH // 2, 265)))
        self.screen.blit(hint, hint.get_rect(center=(WIDTH // 2, 305)))

    def _draw_hud(self) -> None:
        timer = math.ceil(self.game.time_left)
        labels = [
            f"Score: {self.game.score}",
            f"Misses: {self.game.misses}/{self.game.max_misses}",
            f"Time: {timer}s",
        ]
        x = 20
        for label in labels:
            text = self.font.render(label, True, WHITE)
            self.screen.blit(text, (x, 18))
            x += text.get_width() + 32

        if self.last_shot is not None and self.game.state == GameState.RUNNING:
            color = YELLOW if self.last_shot == ShotResult.HIT else RED
            result = self.font.render(self.last_shot.value.upper(), True, color)
            self.screen.blit(result, result.get_rect(center=(WIDTH // 2, 52)))

    def _draw_duck(self, duck: Duck) -> None:
        x = round(duck.x)
        y = round(duck.y)
        wing_offset = 8 if pygame.time.get_ticks() // 180 % 2 == 0 else -3

        pygame.draw.ellipse(self.screen, BROWN, (x, y + 11, 62, 31))
        pygame.draw.ellipse(self.screen, DARK_BROWN, (x + 28, y + wing_offset, 38, 24))
        pygame.draw.circle(self.screen, GREEN, (x + 62, y + 16), 18)
        pygame.draw.circle(self.screen, BLACK, (x + 67, y + 11), 3)
        pygame.draw.polygon(
            self.screen,
            ORANGE,
            [(x + 78, y + 16), (x + 98, y + 9), (x + 98, y + 23)],
        )
        pygame.draw.line(self.screen, ORANGE, (x + 28, y + 40), (x + 20, y + 52), 3)
        pygame.draw.line(self.screen, ORANGE, (x + 40, y + 40), (x + 36, y + 54), 3)

    def _draw_crosshair(self, x: int, y: int) -> None:
        pygame.draw.circle(self.screen, RED, (x, y), 18, 2)
        pygame.draw.line(self.screen, RED, (x - 27, y), (x - 8, y), 2)
        pygame.draw.line(self.screen, RED, (x + 8, y), (x + 27, y), 2)
        pygame.draw.line(self.screen, RED, (x, y - 27), (x, y - 8), 2)
        pygame.draw.line(self.screen, RED, (x, y + 8), (x, y + 27), 2)

    def _draw_shot_flash(self) -> None:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((255, 255, 255, 42))
        self.screen.blit(overlay, (0, 0))

    def _draw_game_over(self) -> None:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 130))
        self.screen.blit(overlay, (0, 0))

        title = self.title_font.render("GAME OVER", True, WHITE)
        score = self.large_font.render(f"Final score: {self.game.score}", True, WHITE)
        hint = self.font.render("Click or press Space to restart", True, WHITE)
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2, 230)))
        self.screen.blit(score, score.get_rect(center=(WIDTH // 2, 300)))
        self.screen.blit(hint, hint.get_rect(center=(WIDTH // 2, 350)))


def main() -> None:
    """Start the Duck Hunt pygame application."""

    DuckHuntApp().run()


if __name__ == "__main__":
    main()
