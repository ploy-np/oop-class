# Tests for Button: fake mouse events, no window needed.
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
import pygame  # noqa: E402
import pytest  # noqa: E402

from button import Button  # noqa: E402

DOWN, UP = pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP
MOVE = pygame.MOUSEMOTION
IN, OUT = (50, 30), (500, 500)


def ev(kind, pos):
    return pygame.event.Event(kind, pos=pos, button=1,
                              rel=(0, 0), buttons=(0, 0, 0))


@pytest.fixture
def clicks():
    return []


@pytest.fixture
def button(clicks):
    return Button((0, 0, 100, 60), "OK",
                  on_click=lambda: clicks.append("ok"))


@pytest.mark.parametrize("events, expected", [
    ([(DOWN, IN), (UP, IN)], 1),                   # a click
    ([(DOWN, OUT), (MOVE, IN), (UP, IN)], 0),      # pressed elsewhere
    ([(DOWN, IN), (MOVE, OUT), (UP, OUT)], 0),     # changed my mind
    ([(DOWN, IN), (MOVE, OUT), (MOVE, IN), (UP, IN)], 1),   # and back
])
def test_click_sequences(button, clicks, events, expected):
    for kind, pos in events:
        button.handle_event(ev(kind, pos))
    assert len(clicks) == expected
    assert button.state == Button.IDLE


def test_keyboard_events_are_ignored(button):
    key = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)
    assert button.handle_event(key) is False
