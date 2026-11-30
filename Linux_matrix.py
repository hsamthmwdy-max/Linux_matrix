#!/usr/bin/env python3
"""Matrix rain + Linux penguin (Tux) for Termux. Quit with q."""
import curses
import locale
import random
import time

locale.setlocale(locale.LC_ALL, "")

TUX = [
    r"    .--.    ",
    r"   |o_o |   ",
    r"   |:_/ |   ",
    r"  //   \ \  ",
    r" (|     | ) ",
    r"/'\_   _/`\ ",
    r"\___)=(___/ ",
]
LABEL = "L I N U X"
CHARS = "0123456789abcdefghijklmnopqrstuvwxyz@#$%&*+=<>?/\\|{}[]"


def make_drop(h):
    return {
        "y": random.randint(-h, 0),
        "len": random.randint(5, max(6, h // 2)),
        "speed": random.choice([1, 1, 2, 3]),
        "tick": 0,
    }


def main(scr):
    curses.curs_set(0)
    scr.nodelay(True)
    curses.start_color()
    curses.use_default_colors()
    curses.init_pair(1, curses.COLOR_GREEN, -1)
    curses.init_pair(2, curses.COLOR_WHITE, -1)
    curses.init_pair(3, curses.COLOR_YELLOW, -1)
    curses.init_pair(4, curses.COLOR_CYAN, -1)
    curses.init_pair(5, curses.COLOR_RED, -1)
    logo_colors = [1, 2, 3, 4, 5]
    logo_i = 0
    delay = 0.05
    paused = False
    show_help = True
    head = curses.color_pair(2) | curses.A_BOLD
    bright = curses.color_pair(1) | curses.A_BOLD
    dim = curses.color_pair(1) | curses.A_DIM
    mid = curses.color_pair(1)

    h, w = scr.getmaxyx()
    drops = [make_drop(h) for _ in range(w)]

    while True:
        key = scr.getch()
        if key in (ord("q"), ord("Q"), 27):
            break
        if key in (ord("+"), ord("=")):
            delay = max(0.01, delay - 0.01)
        elif key in (ord("-"), ord("_")):
            delay = min(0.3, delay + 0.01)
        elif key in (ord("c"), ord("C")):
            logo_i = (logo_i + 1) % len(logo_colors)
        elif key in (ord("p"), ord("P"), ord(" ")):
            paused = not paused
        elif key in (ord("h"), ord("H")):
            show_help = not show_help
        if paused:
            time.sleep(0.05)
            continue
        if key == curses.KEY_RESIZE or scr.getmaxyx() != (h, w):
            h, w = scr.getmaxyx()
            drops = [make_drop(h) for _ in range(w)]
            scr.clear()

        scr.erase()

        th, tw = len(TUX), len(TUX[0])
        top = max(0, h // 2 - th // 2 - 1)
        left = max(0, w // 2 - tw // 2)
        lab_y = top + th + 1
        lab_x = max(0, w // 2 - len(LABEL) // 2)
        box = (top - 1, lab_y + 1, left - 2, left + tw + 2)

        for x in range(w):
            d = drops[x]
            d["tick"] += 1
            if d["tick"] >= d["speed"]:
                d["tick"] = 0
                d["y"] += 1
            if d["y"] - d["len"] > h:
                drops[x] = make_drop(h)
                drops[x]["y"] = 0
                continue
            for i in range(d["len"]):
                y = d["y"] - i
                if y < 0 or y >= h:
                    continue
                if box[0] <= y <= box[1] and box[2] <= x <= box[3]:
                    continue
                if i == 0:
                    attr = head
                elif i < 3:
                    attr = bright
                elif i < d["len"] // 2:
                    attr = mid
                else:
                    attr = dim
                try:
                    scr.addstr(y, x, random.choice(CHARS), attr)
                except curses.error:
                    pass

        logo = curses.color_pair(logo_colors[logo_i]) | curses.A_BOLD
        if h > th + 4 and w > tw + 2:
            for i, line in enumerate(TUX):
                try:
                    scr.addstr(top + i, left, line, logo)
                except curses.error:
                    pass
            try:
                scr.addstr(lab_y, lab_x, LABEL, logo)
            except curses.error:
                pass

        if show_help and h > 2:
            try:
                scr.addstr(h - 1, 0, "+/-:speed c:color p:pause h:help q:quit"[: w - 1], head)
            except curses.error:
                pass

        scr.refresh()
        time.sleep(delay)


if __name__ == "__main__":
    curses.wrapper(main)
