import logging
import sys
from time import time

import pygame as pg

from game.screenpage import screen_pages
from util.event_bus import event_bus
from util.logging import zip_logs

logger = logging.getLogger(__name__)

track_performance = False
if track_performance:
    import cProfile
    import pstats

    profiler = cProfile.Profile()
    profiler.enable()


pg.init()
clock = pg.time.Clock()
if len(sys.argv) > 2:
    screen = pg.display.set_mode((int(sys.argv[1]), int(sys.argv[2])), pg.RESIZABLE)
    SCREEN_WIDTH = int(sys.argv[1])
    SCREEN_HEIGHT = int(sys.argv[2])
else:
    screen = pg.display.set_mode((pg.display.Info().current_w, pg.display.Info().current_h - 100), pg.RESIZABLE)
from game.gameplay import Game
from game.globals import GLOBALS
from game.main_menu import MainMenu

running = True

# Set so that first frame runs as if at 60fps
frame_start_time = time() - 1 / 60
event_bus.create_bus("input_bus")
event_bus.create_bus("ui_bus")
event_bus.create_bus("game_event_bus")
event_bus.create_bus("game_end_of_round_bus")
event_bus.create_bus("generic_registry_l1_bus")
event_bus.create_bus("generic_registry_l2_bus")
event_bus.create_bus("trash")
main_menu = MainMenu(screen)
curr_screen = "main_menu"
try:
    while running:
        event_bus.clear_events("trash")
        current_time = time()
        time_since_last_frame = min(current_time - frame_start_time, 1 / 45)
        frame_start_time = current_time
        GLOBALS.frame_time = time_since_last_frame
        for event in pg.event.get():
            if event.type == pg.QUIT:
                running = False
            if event.type in (pg.KEYDOWN, pg.KEYUP, pg.MOUSEBUTTONDOWN, pg.MOUSEBUTTONUP, pg.MOUSEWHEEL) and not (
                event.type == pg.MOUSEBUTTONUP and event.button in (4, 5)
            ):
                event_bus.add_event("input_bus", event)
            if event.type == pg.VIDEORESIZE:
                for screen_obj in screen_pages.values():
                    SCREEN_WIDTH = screen.get_width()
                    SCREEN_HEIGHT = screen.get_height()
                    screen_obj.__screen_init__()
        match curr_screen:
            case "main_menu":
                curr_screen = main_menu.update()
                if curr_screen != "main_menu":
                    game = Game(screen)
            case "game":
                curr_screen = game.update()
            case _:
                curr_screen = screen_pages[curr_screen].update()
        pg.display.flip()
        clock.tick(180)
        # print(1/time_since_last_frame)
    pg.quit()
except Exception:
    logger.exception("Uncaught exception")
    raise
finally:
    zip_logs()
    if track_performance:
        profiler.disable()
        stats = pstats.Stats(profiler)
        stats.sort_stats("cumulative").print_stats()
