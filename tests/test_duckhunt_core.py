"""Tests for Duck Hunt core game logic."""

import pytest

from duckhunt.core import Duck, DuckHuntGame, GameState, ShotResult


@pytest.fixture
def fixed_duck() -> Duck:
    """Return a deterministic duck for unit tests."""

    return Duck(x=100, y=120, width=80, height=40, speed_x=100, speed_y=20)


@pytest.fixture
def game(fixed_duck: Duck) -> DuckHuntGame:
    """Return a game with deterministic duck spawning."""

    return DuckHuntGame(
        screen_width=500,
        screen_height=400,
        duration_seconds=10,
        max_misses=3,
        score_per_hit=50,
        duck_factory=lambda width, height: Duck(
            x=fixed_duck.x,
            y=fixed_duck.y,
            width=fixed_duck.width,
            height=fixed_duck.height,
            speed_x=fixed_duck.speed_x,
            speed_y=fixed_duck.speed_y,
        ),
    )


@pytest.mark.parametrize(
    ("x", "y", "expected"),
    [
        (100, 120, True),
        (140, 140, True),
        (180, 160, True),
        (99, 140, False),
        (181, 140, False),
        (140, 161, False),
    ],
)
def test_duck_hitbox_detects_points(
    fixed_duck: Duck,
    x: int,
    y: int,
    expected: bool,
) -> None:
    assert fixed_duck.contains_point(x, y) is expected


def test_game_starts_with_initial_values_and_duck(game: DuckHuntGame) -> None:
    game.start()

    assert game.state == GameState.RUNNING
    assert game.score == 0
    assert game.misses == 0
    assert game.time_left == 10
    assert game.duck == Duck(x=100, y=120, width=80, height=40, speed_x=100, speed_y=20)


def test_hit_increases_score_and_spawns_new_duck(game: DuckHuntGame) -> None:
    game.start()
    old_duck = game.duck

    result = game.shoot(130, 135)

    assert result == ShotResult.HIT
    assert game.score == 50
    assert game.misses == 0
    assert game.duck is not old_duck


def test_miss_increases_miss_count(game: DuckHuntGame) -> None:
    game.start()

    result = game.shoot(10, 10)

    assert result == ShotResult.MISS
    assert game.score == 0
    assert game.misses == 1
    assert game.state == GameState.RUNNING


def test_too_many_misses_end_game(game: DuckHuntGame) -> None:
    game.start()

    game.shoot(10, 10)
    game.shoot(10, 10)
    result = game.shoot(10, 10)

    assert result == ShotResult.MISS
    assert game.misses == 3
    assert game.state == GameState.GAME_OVER


def test_shots_are_ignored_before_game_starts(game: DuckHuntGame) -> None:
    assert game.shoot(130, 135) == ShotResult.IGNORED
    assert game.score == 0
    assert game.misses == 0


def test_duck_moves_when_game_updates(game: DuckHuntGame) -> None:
    game.start()

    game.update(0.5)

    assert game.duck is not None
    assert game.duck.x == 150
    assert game.duck.y == 130
    assert game.time_left == 9.5


def test_escaped_duck_counts_as_miss_and_respawns(game: DuckHuntGame) -> None:
    game.start()
    assert game.duck is not None
    game.duck.x = 501
    old_duck = game.duck

    game.update(0.1)

    assert game.misses == 1
    assert game.duck is not old_duck


@pytest.mark.slow
def test_game_ends_when_timer_reaches_zero(game: DuckHuntGame) -> None:
    game.start()

    game.update(10)

    assert game.time_left == 0
    assert game.state == GameState.GAME_OVER


def test_negative_delta_is_rejected(game: DuckHuntGame) -> None:
    game.start()

    with pytest.raises(ValueError, match="negative"):
        game.update(-0.1)


@pytest.mark.parametrize(
    ("start_y", "speed_y", "expected_y", "expected_speed_sign"),
    [
        (60, -25, 70, 1),
        (260, 50, 236, -1),
    ],
)
def test_duck_bounces_from_vertical_boundaries(
    start_y: int,
    speed_y: int,
    expected_y: int,
    expected_speed_sign: int,
) -> None:
    duck = Duck(x=20, y=start_y, height=44, speed_y=speed_y)

    duck.update(1, screen_height=400)

    assert duck.y == expected_y
    assert duck.speed_y * expected_speed_sign > 0


def test_random_spawn_uses_expected_ranges(mocker) -> None:
    mocked_uniform = mocker.patch(
        "duckhunt.core.uniform",
        side_effect=[125, 220, -35],
    )

    duck = Duck.spawn_random(screen_width=900, screen_height=600)

    assert duck == Duck(x=-72, y=125, speed_x=220, speed_y=-35)
    mocked_uniform.assert_any_call(90, 450)
    mocked_uniform.assert_any_call(170, 260)
    mocked_uniform.assert_any_call(-80, 80)
