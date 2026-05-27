"""Testable core logic for a pygame Duck Hunt game."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from random import uniform
from typing import Callable


class GameState(str, Enum):
    """Possible game states."""

    READY = "ready"
    RUNNING = "running"
    GAME_OVER = "game_over"


class ShotResult(str, Enum):
    """Possible outcomes of a shot."""

    HIT = "hit"
    MISS = "miss"
    IGNORED = "ignored"


@dataclass
class Duck:
    """A moving duck target."""

    x: float
    y: float
    width: int = 72
    height: int = 44
    speed_x: float = 180.0
    speed_y: float = 0.0

    @classmethod
    def spawn_random(cls, screen_width: int, screen_height: int) -> "Duck":
        """Create a duck just outside the left side of the screen."""

        return cls(
            x=-72,
            y=uniform(90, screen_height - 150),
            speed_x=uniform(170, 260),
            speed_y=uniform(-80, 80),
        )

    @property
    def right(self) -> float:
        """Return the right edge of the duck."""

        return self.x + self.width

    @property
    def bottom(self) -> float:
        """Return the bottom edge of the duck."""

        return self.y + self.height

    def contains_point(self, x: float, y: float) -> bool:
        """Return whether a shot position hits the duck."""

        return self.x <= x <= self.right and self.y <= y <= self.bottom

    def update(self, delta_seconds: float, screen_height: int) -> None:
        """Move the duck and bounce it away from the sky boundaries."""

        if delta_seconds < 0:
            raise ValueError("Delta seconds cannot be negative.")

        self.x += self.speed_x * delta_seconds
        self.y += self.speed_y * delta_seconds

        top_limit = 70
        bottom_limit = screen_height - 120

        if self.y < top_limit:
            self.y = top_limit
            self.speed_y = abs(self.speed_y)
        elif self.bottom > bottom_limit:
            self.y = bottom_limit - self.height
            self.speed_y = -abs(self.speed_y)

    def has_escaped(self, screen_width: int) -> bool:
        """Return whether the duck has fully left the screen."""

        return self.x > screen_width


DuckFactory = Callable[[int, int], Duck]


@dataclass
class DuckHuntGame:
    """Game state and rules independent from pygame rendering."""

    screen_width: int = 900
    screen_height: int = 600
    duration_seconds: float = 45.0
    max_misses: int = 5
    score_per_hit: int = 100
    duck_factory: DuckFactory = Duck.spawn_random
    score: int = 0
    misses: int = 0
    time_left: float = 45.0
    state: GameState = GameState.READY
    duck: Duck | None = None

    def __post_init__(self) -> None:
        self.time_left = self.duration_seconds

    def start(self) -> None:
        """Start a new game."""

        self.score = 0
        self.misses = 0
        self.time_left = self.duration_seconds
        self.state = GameState.RUNNING
        self.duck = self.duck_factory(self.screen_width, self.screen_height)

    def restart(self) -> None:
        """Restart the game after a game over."""

        self.start()

    def update(self, delta_seconds: float) -> None:
        """Advance game time and duck movement."""

        if delta_seconds < 0:
            raise ValueError("Delta seconds cannot be negative.")
        if self.state != GameState.RUNNING:
            return

        self.time_left = max(0.0, self.time_left - delta_seconds)
        if self.duck is not None:
            self.duck.update(delta_seconds, self.screen_height)
            if self.duck.has_escaped(self.screen_width):
                self._register_miss()
                self._spawn_duck()

        if self.time_left <= 0 or self.misses >= self.max_misses:
            self.state = GameState.GAME_OVER

    def shoot(self, x: float, y: float) -> ShotResult:
        """Process a shot and return its outcome."""

        if self.state != GameState.RUNNING or self.duck is None:
            return ShotResult.IGNORED

        if self.duck.contains_point(x, y):
            self.score += self.score_per_hit
            self._spawn_duck()
            return ShotResult.HIT

        self._register_miss()
        if self.misses >= self.max_misses:
            self.state = GameState.GAME_OVER
        return ShotResult.MISS

    def _spawn_duck(self) -> None:
        self.duck = self.duck_factory(self.screen_width, self.screen_height)

    def _register_miss(self) -> None:
        self.misses += 1
