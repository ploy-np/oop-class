# Tests for platformer_v2: physics and the camera, with no window and no keyboard.
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
import pygame  # noqa: E402

from platformer_v2 import SCREEN_HEIGHT, Camera, MovingPlatform, Platform, Player  # noqa: E402


def frames(n, player, platforms):
    for _ in range(n):
        player.update(platforms)
        platforms.update(player)


def test_player_lands_on_a_platform():
    player, platforms = Player(), pygame.sprite.Group(Platform(200, 20, 0, 300))
    player.rect.midbottom = (100, 200)
    frames(60, player, platforms)
    assert player.rect.bottom == 300 and player.change_y == 0


def test_player_stands_on_the_ground():
    player = Player()
    frames(120, player, pygame.sprite.Group())
    assert player.rect.bottom == SCREEN_HEIGHT


def test_moving_platform_carries_its_rider():
    lift = MovingPlatform((70, 20), (100, 300), change_x=1, left=0, right=1000)
    player, platforms = Player(), pygame.sprite.Group(lift)
    player.rect.midbottom = (135, 300)
    frames(30, player, platforms)
    assert lift.rect.x == 130
    assert player.rect.bottom == 300 and player.rect.centerx - lift.rect.centerx == 0


def test_camera_keeps_player_between_margins():
    camera, rect = Camera(left=120, right=500), pygame.Rect(0, 0, 40, 60)
    for x in (300, 900, 2000, 1500, 100):
        rect.x = x
        camera.follow(rect)
        screen = camera.apply(rect)
        assert 120 <= screen.left and screen.right <= 500
