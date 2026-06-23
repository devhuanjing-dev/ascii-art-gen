#!/usr/bin/env python3
"""Interactive ASCII Art Generator — type text, switch fonts with arrow keys."""

import curses
import pyfiglet

FONTS = [
    "slant", "banner", "big", "block", "bubble", "digital",
    "doom", "epic", "isometric1", "larry3d", "lean", "mini",
    "script", "shadow", "speed", "standard", "smkeyboard", "thin",
]

COLORS = [
    curses.COLOR_CYAN,
    curses.COLOR_GREEN,
    curses.COLOR_YELLOW,
    curses.COLOR_MAGENTA,
    curses.COLOR_RED,
    curses.COLOR_BLUE,
]


def render(stdscr, text, font_idx, color_idx):
    stdscr.erase()
    h, w = stdscr.getmaxyx()
    font = FONTS[font_idx % len(FONTS)]
    color = color_idx % len(COLORS)

    # Header bar
    header = " ASCII ART GENERATOR "
    stdscr.attron(curses.color_pair(1) | curses.A_BOLD)
    stdscr.addstr(0, max(0, (w - len(header)) // 2), header[:w])
    stdscr.attroff(curses.color_pair(1) | curses.A_BOLD)

    # Controls
    controls = "← → font  ↑ ↓ color  ^C quit  ^S save"
    stdscr.attron(curses.color_pair(2))
    stdscr.addstr(1, max(0, (w - len(controls)) // 2), controls[:w])
    stdscr.attroff(curses.color_pair(2))

    # Font name
    font_label = f"[ {font} ]  ({font_idx % len(FONTS) + 1}/{len(FONTS)})"
    stdscr.attron(curses.color_pair(3) | curses.A_BOLD)
    stdscr.addstr(2, max(0, (w - len(font_label)) // 2), font_label[:w])
    stdscr.attroff(curses.color_pair(3) | curses.A_BOLD)

    # Input prompt
    prompt = f"Text: {text}_"
    stdscr.attron(curses.color_pair(2))
    stdscr.addstr(3, 2, prompt[:w - 2])
    stdscr.attroff(curses.color_pair(2))

    # Divider
    stdscr.addstr(4, 0, "─" * (w - 1))

    if text.strip():
        try:
            art = pyfiglet.figlet_format(text, font=font, width=w - 2)
        except pyfiglet.FontNotFound:
            art = pyfiglet.figlet_format(text, font="standard", width=w - 2)

        art_lines = art.splitlines()
        start_row = 5
        for i, line in enumerate(art_lines):
            row = start_row + i
            if row >= h - 1:
                break
            stdscr.attron(curses.color_pair(4 + color) | curses.A_BOLD)
            stdscr.addstr(row, max(0, (w - len(line)) // 2), line[:w])
            stdscr.attroff(curses.color_pair(4 + color) | curses.A_BOLD)
    else:
        placeholder = "← テキストを入力してください →"
        stdscr.attron(curses.color_pair(2))
        stdscr.addstr(h // 2, max(0, (w - len(placeholder)) // 2), placeholder[:w])
        stdscr.attroff(curses.color_pair(2))

    stdscr.refresh()


def save_art(text, font_idx):
    font_name = FONTS[font_idx % len(FONTS)]
    art = pyfiglet.figlet_format(text, font=font_name)
    filename = f"art_{text[:10].replace(' ', '_')}.txt"
    with open(filename, "w") as f:
        f.write(f"Font: {font_name}\n")
        f.write(f"Text: {text}\n\n")
        f.write(art)
    return filename


def main(stdscr):
    curses.curs_set(0)
    curses.start_color()
    curses.use_default_colors()

    # Pair 1: header (white on blue)
    curses.init_pair(1, curses.COLOR_WHITE, curses.COLOR_BLUE)
    # Pair 2: dim info (dark)
    curses.init_pair(2, curses.COLOR_WHITE, -1)
    # Pair 3: font label
    curses.init_pair(3, curses.COLOR_YELLOW, -1)
    # Pairs 4-9: art colors
    for i, color in enumerate(COLORS):
        curses.init_pair(4 + i, color, -1)

    text = ""
    font_idx = 0
    color_idx = 0
    message = ""

    render(stdscr, text, font_idx, color_idx)

    while True:
        try:
            key = stdscr.getch()
        except KeyboardInterrupt:
            break

        if key == 3:  # Ctrl+C
            break
        elif key == 19:  # Ctrl+S
            if text.strip():
                filename = save_art(text, font_idx)
                message = f"Saved to {filename}"
        elif key == curses.KEY_LEFT:
            font_idx -= 1
        elif key == curses.KEY_RIGHT:
            font_idx += 1
        elif key == curses.KEY_UP:
            color_idx -= 1
        elif key == curses.KEY_DOWN:
            color_idx += 1
        elif key in (curses.KEY_BACKSPACE, 127, 8):
            text = text[:-1]
        elif key == curses.KEY_RESIZE:
            pass
        elif 32 <= key <= 126:
            if len(text) < 40:
                text += chr(key)

        render(stdscr, text, font_idx, color_idx)

        if message:
            h, w = stdscr.getmaxyx()
            stdscr.attron(curses.color_pair(3) | curses.A_BOLD)
            stdscr.addstr(h - 1, 2, message[:w - 2])
            stdscr.attroff(curses.color_pair(3) | curses.A_BOLD)
            stdscr.refresh()
            message = ""


if __name__ == "__main__":
    curses.wrapper(main)
