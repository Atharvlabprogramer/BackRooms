"""THE EXIT DOESN'T EXIST - entry point and application director.

Run from the project folder:  python3 main.py
Uses the system Python installation (no virtual environment).
"""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))

from config import load_settings, save_settings, load_progress, delete_progress, GAME_TITLE, PALETTE, hex_rgb  # noqa: E402
from graphics import presets  # noqa: E402

SETTINGS = load_settings()
presets.prc_startup(SETTINGS)  # MSAA and VSync must be configured before the window opens

from ursina import Ursina, Entity, camera, mouse, scene, window, Vec3, color, application, invoke, held_keys  # noqa: E402

app = Ursina(title=GAME_TITLE, size=tuple(SETTINGS["resolution"]), fullscreen=SETTINGS["fullscreen"],
             borderless=False, development_mode=False, vsync=SETTINGS["vsync"])
from ursina import application as _app
_app.asset_folder = ROOT  # assets resolve from the project root, whatever the launcher
window.color = color.rgba(0.07, 0.07, 0.06, 1)
window.exit_button.visible = False
window.fps_counter.enabled = False

from environment.level import Level  # noqa: E402
from environment.lighting import LightingRig  # noqa: E402
from input.input_manager import InputManager  # noqa: E402
from audio.audio_manager import AudioManager  # noqa: E402
from ui.screens import HUD, Menu, Overlay, txt, panel, C, TEXT, MUTED  # noqa: E402
from ui.settings_menu import SettingsMenu  # noqa: E402
from gameplay.game import Game, COMPONENT_NAMES  # noqa: E402

presets.apply_runtime(SETTINGS)


class Director(Entity):
    """Owns every screen and forwards input. Ursina calls update() and input() on this entity."""

    def __init__(self):
        super().__init__()
        self.settings = SETTINGS
        self.inp = InputManager(SETTINGS)
        self.app = self
        self.audio = AudioManager(SETTINGS)
        self.hud = HUD(SETTINGS)
        self.overlay = Overlay()
        self.game = None
        self.state = "menu"
        self.attract = None
        self._entering = 0.0
        self._menu = None
        self._settings = None
        self._note_open = False
        self._inventory_panel = []
        self._death_panel = []
        self._credits_entities = []
        self._timer = 0.0
        from environment.lighting import init_default_uniforms
        init_default_uniforms()
        self.show_menu()

    # ----------------------------------------------------------- helpers
    def _clear_menu(self):
        if self._menu:
            self._menu.destroy()
            self._menu = None
        if getattr(self, "_death_menu", None):
            self._death_menu.destroy()
            self._death_menu = None
        for e in self._death_panel + self._inventory_panel + self._credits_entities:
            try:
                e.disable()
            except Exception:
                pass
        self._death_panel = []
        self._inventory_panel = []
        self._credits_entities = []
        if self._settings:
            self._settings.set_visible(False)

    def apply_settings_live(self):
        presets.apply_runtime(self.settings, self.game)
        self.audio.refresh_volumes()
        self.hud.s = self.settings

    def _free_camera(self):
        camera.parent = scene
        camera.rotation = Vec3(0, 0, 0)
        camera.position = Vec3(0, 0, 0)

    # ----------------------------------------------------------- attract / menu
    def _build_attract(self):
        self._destroy_attract()
        self.attract = Level(seed=1337)
        self.attract_lights = LightingRig(self.attract, pool_size=3, flicker=True)
        from environment.lighting import bind_grid
        bind_grid(self.attract)
        self._attract_t = 0.0
        self.attract_start = self.attract.spawn

    def _destroy_attract(self):
        if self.attract:
            self.attract.destroy()
            for pl in self.attract_lights.pool:
                pl.disable()
            self.attract = None

    def show_menu(self):
        self.state = "menu"
        self.hud.show_game_hud(False)
        mouse.locked = False
        mouse.visible = True
        if self.game is not None:
            self._free_camera()
            self.game.teardown()
            self.game = None
        self._clear_menu()
        if not self.attract:
            self._build_attract()
        self._free_camera()
        self.audio.loop("menu_hum", "amb_fluorescent_hum", volume=0.35, category="ambience")
        has_progress = load_progress() is not None
        items = [
            ("NEW GAME", self.new_game),
            ("CONTINUE" if has_progress else "CONTINUE (no save)", self.continue_game if has_progress else (lambda: None)),
            ("SETTINGS", self.open_settings_from_menu),
            ("CREDITS", self.show_credits),
            ("QUIT", application.quit),
        ]
        self._menu = Menu(GAME_TITLE, items, y=0.02, subtitle="a game about the rooms you were never meant to leave",
                          sound=lambda n: self.audio.play(n, volume=0.6))
        self.overlay.fade_to(0.0)

    def new_game(self):
        delete_progress()
        self._start_session(None)

    def continue_game(self):
        self._start_session(load_progress())

    def _start_session(self, progress):
        self._clear_menu()
        self._destroy_attract()
        self.audio.stop_loop("menu_hum")
        self.game = Game(self, self.settings, progress=progress, seed=1337)
        self.game.start()
        self.state = "playing"
        mouse.locked = True
        mouse.visible = False
        self.overlay.fade_to(0.0)
        self.hud.show_game_hud(True)

    def show_credits(self):
        self.state = "credits"
        self._clear_menu()
        lines = [
            (GAME_TITLE, 1.8),
            ("", 0.8),
            ("Built with Python, Ursina Engine 8 and Panda3D 1.10", 0.9),
            ("", 0.8),
            ("Textures (CC0 1.0, Poly Haven):", 0.9),
            ("dirty_carpet, decrepit_wallpaper, ceiling_interior,", 0.75),
            ("concrete_floor_02, green_metal_rust", 0.75),
            ("", 0.8),
            ("Sound effects and ambience: generated in-house by", 0.9),
            ("tools/gen_audio.py (original, no third-party licence)", 0.75),
            ("", 0.8),
            ("Font: Special Elite by Brian J. Bonislawsky (SIL OFL 1.1)", 0.9),
            ("", 0.8),
            ("Monster and flashlight: built in code from primitives", 0.9),
            ("", 0.8),
            ("See ASSET_LICENSES.md for full records.", 0.8),
            ("", 1.2),
            ("Press Esc or Enter to return", 0.9),
        ]
        y = -0.1
        for text, sc in lines:
            self._credits_entities.append(txt(text, x=0, y=y, scale=sc, col=TEXT()))
            y -= 0.055 * sc
        self._credits_y = 0.0
        self._credits_root = self._credits_entities
        self._credits_lines = len(lines)
        self.overlay.fade_to(0.0)

    def open_settings_from_menu(self):
        self._clear_menu()
        self.state = "settings"
        self._open_settings(return_to="menu")

    def _open_settings(self, return_to):
        self._settings_return = return_to
        if self._settings is None:
            self._settings = SettingsMenu(self, self.settings)
        self._settings.set_visible(True)
        self._settings.refresh()
        mouse.locked = False
        mouse.visible = True

    # ----------------------------------------------------------- pause / inventory
    def pause_game(self):
        if self.game is None or not self.game.playing:
            return
        self.game.pause()
        self._show_pause_menu()

    def _show_pause_menu(self):
        """Build the pause menu. Used by pause_game() and when leaving settings back to pause."""
        self.state = "paused"
        self.hud.show_game_hud(False)
        mouse.locked = False
        mouse.visible = True
        self._pause_idx = 0
        self._menu = Menu("PAUSED", [
            ("RESUME", self.resume_game),
            ("INVENTORY", self.show_inventory),
            ("SETTINGS", lambda: (self._clear_menu(), setattr(self, "state", "settings"), self._open_settings("pause"))),
            ("RESTART", self.restart_game),
            ("MAIN MENU", self.show_menu),
            ("QUIT", application.quit),
        ], y=0.05, sound=lambda n: self.audio.play(n, volume=0.6))
        self.audio.muffled = 0.5
        self.audio.refresh_volumes()

    def resume_game(self):
        if self.game is None:
            return
        self._clear_menu()
        self.audio.muffled = 0.0
        self.audio.refresh_volumes()
        self.game.resume()
        self.state = "playing"
        self.hud.show_game_hud(True)
        mouse.locked = True
        mouse.visible = False

    def restart_game(self):
        self._clear_menu()
        if self.game is not None:
            self._free_camera()
            self.game.teardown()
            self.game = None
        delete_progress()
        self._start_session(None)

    def show_inventory(self):
        if self.game is None:
            return
        was = self.state
        self._clear_menu()
        self.state = "inventory"
        self._inv_return = was if was in ("playing", "paused") else "paused"
        self.game.playing = False
        self.hud.show_game_hud(False)
        mouse.locked = False
        mouse.visible = True
        self._inventory_panel = [panel(0, 0, 0.9, 0.7, alpha=0.93)]
        self._inventory_panel.append(txt("INVENTORY", x=0, y=0.28, scale=1.6))
        lines = self.game.inventory.summary_lines(COMPONENT_NAMES)
        lines.append(f"Time in the building: {int(self.game.elapsed // 60):02d}:{int(self.game.elapsed % 60):02d}")
        lines.append(f"Distance walked: {self.game.player.distance:.0f} m")
        for i, line in enumerate(lines):
            self._inventory_panel.append(txt(line, x=-0.36, y=0.17 - i * 0.05, scale=0.85, origin=(-0.5, 0)))
        self._inventory_panel.append(txt("Esc / B: back", x=0, y=-0.3, scale=0.7, col=MUTED()))

    # ----------------------------------------------------------- death & win
    def on_death(self, game):
        self.state = "dead"
        self.hud.show_game_hud(False)
        self.audio.play("mon_growl", volume=1.0, category="monster")
        self.overlay.flash_now(1.0)
        self.overlay.fade_to(1.0, speed=0.8)
        self._death_timer = 2.8
        self._pending_death = game

    def _show_death_screen(self, game):
        mouse.locked = False
        mouse.visible = True
        self._clear_menu()
        mins, secs = int(game.elapsed // 60), int(game.elapsed % 60)
        # The fade overlay sits at z=-5, in front of normal UI (z=-3). Death UI is set to z=-6
        # so it is drawn over the black screen instead of being hidden by it.
        self._death_panel = [
            txt("YOU WERE FOUND.", x=0, y=0.2, scale=2.2, col=C("danger"), z=-6),
            txt(f"Survival time      {mins:02d}:{secs:02d}", x=0, y=0.05, scale=0.95, z=-6),
            txt(f"Parts collected    {game.stats['components']} of 3", x=0, y=0.0, scale=0.95, z=-6),
            txt(f"Spare batteries    {game.stats['batteries']} found", x=0, y=-0.05, scale=0.95, z=-6),
            txt(f"Distance explored  {game.player.distance:.0f} m", x=0, y=-0.1, scale=0.95, z=-6),
            txt("Press Enter to return to the home screen", x=0, y=-0.4, scale=0.6, col=MUTED(), z=-6),
        ]
        self._death_menu = Menu(None, [
            ("RETURN TO HOME SCREEN", self.return_home_from_death),
        ], y=-0.25, sound=lambda n: self.audio.play(n, volume=0.6))
        for mi in self._death_menu.items:
            mi.z = -6
            mi.label.z = -6
            mi.line.z = -6
        self.state = "death_screen"

    def return_home_from_death(self):
        self.show_menu()

    def new_game_retry(self):
        self._clear_menu()
        if getattr(self, "_death_menu", None):
            self._death_menu.destroy()
            self._death_menu = None
        if self.game is not None:
            self._free_camera()
            self.game.teardown()
            self.game = None
        self.audio.muffled = 0.0
        self.audio.refresh_volumes()
        self._start_session(None)

    def on_win(self, game):
        self.state = "ending"
        self.hud.show_game_hud(False)
        self.overlay.fade_to(1.0, speed=0.35)
        self._ending_t = 0.0
        self._ending_entities = [txt("THE EXIT DOESN'T EXIST", x=0, y=0.05, scale=2.0, col=C("portal_cyan"))]

    # ----------------------------------------------------------- input
    def input(self, key):
        if key in ("left mouse down", "right mouse down"):
            return
        if self.state == "menu":
            self._menu_key(key)
        elif self.state == "playing":
            self._play_key(key)
        elif self.state == "paused":
            if key in ("escape", "p"):
                self.resume_game()
            elif key in ("enter", "e"):
                self._menu.activate()
            elif key in ("up arrow", "w"):
                self._menu.move(-1)
            elif key in ("down arrow", "s"):
                self._menu.move(1)
        elif self.state == "inventory":
            if key in ("escape", "tab", "e", "enter"):
                self._clear_menu()
                self.state = "paused" if self._inv_return == "paused" else "playing"
                if self.state == "paused":
                    self.pause_game()
                else:
                    self.resume_game()
        elif self.state == "settings":
            self._settings_key(key)
        elif self.state == "credits":
            if key in ("escape", "enter", "e"):
                self.show_menu()
        elif self.state == "death_screen":
            if key in ("enter", "e", "escape"):
                self._death_menu.activate()
            elif key in ("up arrow", "down arrow", "w", "s"):
                self._death_menu.move(1)

    def _menu_key(self, key):
        if key in ("up arrow", "w"):
            self._menu.move(-1)
        elif key in ("down arrow", "s"):
            self._menu.move(1)
        elif key in ("enter", "e", "space"):
            self._menu.activate()

    def _settings_key(self, key):
        s = self._settings
        if key in ("escape", "backspace"):
            self._settings.set_visible(False)
            if self._settings_return == "pause" and self.game is not None:
                # The game is still paused; rebuild the pause menu directly (pause_game() would
                # return early because playing is False, which left the player stuck).
                self._clear_menu()
                self._show_pause_menu()
            else:
                self.show_menu()
        elif key in ("up arrow", "w"):
            s.move(-1)
        elif key in ("down arrow", "s"):
            s.move(1)
        elif key in ("left arrow", "a"):
            s.adjust(-1)
        elif key in ("right arrow", "d"):
            s.adjust(1)
        elif key == "tab":
            s.change_category(1)
        elif key == "enter":
            s.adjust(1)

    def _play_key(self, key):
        g = self.game
        if g is None:
            return
        if self.hud.note_open:
            if key in ("e", "escape", "enter"):
                self.hud.hide_note()
                g.playing = True
            return
        if key == "escape":
            self.pause_game()
        elif key == "tab":
            self.show_inventory()
        elif key == "e":
            g.interact()
        elif key == "f":
            g.flashlight.toggle(g)
        elif key == "r":
            g.flashlight.replace_battery(g)

    # ----------------------------------------------------------- per frame
    def update(self):
        from ursina import time as t
        dt = min(t.dt, 0.05)
        self.inp.update(dt)
        self.overlay.update(dt)
        if self.state == "menu":
            self._update_attract(dt)
        elif self.state == "playing" and self.game is not None:
            self.game.update(dt)
        elif self.state == "dead":
            self._death_timer -= dt
            if self._death_timer <= 0 and getattr(self, "_pending_death", None):
                g = self._pending_death
                self._pending_death = None
                self._show_death_screen(g)
        elif self.state == "ending":
            self._ending_t += dt
            if self._ending_t > 6.0:
                self.show_credits()
        elif self.state == "credits":
            self._update_credits(dt)
        if self.game is not None and self.game.dead and self.state == "playing":
            self.state = "dead"

    def _update_attract(self, dt):
        if self.attract is None:
            return
        self._attract_t += dt
        self.attract_lights.update(dt, self.attract_start, 3)
        # Slow drift through the corridor and a gentle look-around
        import math
        cx = self.attract_start.x + math.sin(self._attract_t * 0.05) * 3.0
        cz = self.attract_start.z + math.cos(self._attract_t * 0.04) * 2.0
        camera.parent = scene
        camera.position = Vec3(cx, 1.55 + math.sin(self._attract_t * 0.5) * 0.02, cz)
        camera.rotation_y = 40 + math.sin(self._attract_t * 0.08) * 35
        camera.rotation_x = -2 + math.sin(self._attract_t * 0.2) * 1.2
        camera.fov = 75

    def _update_credits(self, dt):
        for e in self._credits_entities:
            e.y += dt * 0.035

director = Director()
director.app = director
window.color = color.rgba(0.07, 0.07, 0.06, 1)

if __name__ == "__main__":
    app.run()
