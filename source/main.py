import arcade
from menu import Start_menuView
import sys

if sys.platform == "win32":
    import ctypes
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        pass

def main():
    screen_width, screen_height = arcade.get_display_size()

    window = arcade.Window(screen_width, screen_height, "Code in the Dungeon", fullscreen=True, antialiasing=True, vsync=True)
    game = Start_menuView()
    window.show_view(game)
    arcade.run()

if __name__ == "__main__":
    main()