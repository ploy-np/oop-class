# Tests for blocks_v2.Game: the rules, with no window and no mouse.
import os
import random

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
import pygame  # noqa: E402

from blocks_v2 import GOLD, PINK, Block, Game  # noqa: E402


def game_with(*blocks):
    game = Game(n_gold=0, n_pink=0, rng=random.Random(1))
    game.blocks.add(*blocks)
    return game


def put_under_player(game, block):
    block.rect.center = game.player.rect.center
    block.y = block.rect.y


def test_gold_scores_and_comes_back():
    gold = Block(GOLD, +1, random.Random(2))
    game = game_with(gold)
    put_under_player(game, gold)
    game.update(0.0)
    assert game.score == 1
    assert gold.alive() and gold.rect.bottom <= 0      # respawned above the window, not killed


def test_pink_costs_three():
    pink = Block(PINK, -3, random.Random(3))
    game = game_with(pink)
    put_under_player(game, pink)
    game.update(0.0)
    assert game.score == -3


def test_mouse_moves_player():
    game = game_with()
    game.handle_event(pygame.event.Event(pygame.MOUSEMOTION, pos=(100, 50)))
    assert game.player.rect.center == (100, 50)


def test_time_up_then_click_resets():
    game = Game(rng=random.Random(4))
    game.score = 7
    game.update(20.0)
    assert game.over
    game.update(1.0)                                    # nothing moves after time up
    game.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=(0, 0), button=1))
    assert not game.over and game.score == 0 and len(game.blocks) == 48


def test_same_speed_at_any_frame_rate():
    slow, fast = Block(GOLD, 1, random.Random(5)), Block(GOLD, 1, random.Random(5))
    slow.y = fast.y = -200.0
    for _ in range(30):
        slow.update(1 / 30)
    for _ in range(144):
        fast.update(1 / 144)
    assert abs(slow.y - fast.y) < 1e-6                  # both fell 60 px in one second
