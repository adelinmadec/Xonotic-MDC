#!/usr/bin/env python3
"""GeniOS GTK/WebKit launcher for the bundled native Xonotic client."""
import os
import subprocess
from pathlib import Path

import gi
gi.require_version("Gtk", "3.0")
gi.require_version("WebKit2", "4.1")
from gi.repository import GLib, Gtk, WebKit2

APP_DIR = Path(__file__).resolve().parent
UI_FILE = APP_DIR / "ui" / "index.html"
ENGINE = APP_DIR / "xonotic-local-sdl"
FALLBACK = APP_DIR / "xonotic-linux-sdl.sh"

# Conservative defaults for older integrated GPUs and 4 GB systems.
# They are ordinary Xonotic cvars and can be changed later in the game menu.
PERFORMANCE_ARGS = [
    "+set", "cl_maxfps", "60",
    "+set", "vid_vsync", "0",
    "+set", "r_shadow_realtime_world", "0",
    "+set", "r_shadow_realtime_dlight", "0",
    "+set", "r_hdr", "0",
    "+set", "r_bloom", "0",
    "+set", "r_motionblur", "0",
    "+set", "r_coronas", "0",
    "+set", "cl_particles_quality", "0.5",
    "+set", "cl_decals", "0",
]

class XonoticLauncher:
    def __init__(self):
        self.process = None
        self.log_stream = None
        self.close_requested = False
        self.window = Gtk.Window(title="Xonotic · GeniOS")
        self.window.set_default_size(960, 640)
        self.window.set_position(Gtk.WindowPosition.CENTER)
        self.window.connect("delete-event", self.on_close)

        self.bridge = WebKit2.UserContentManager()
        self.bridge.register_script_message_handler("genios")
        self.bridge.connect("script-message-received::genios", self.on_message)

        self.view = WebKit2.WebView.new_with_user_content_manager(self.bridge)
        settings = self.view.get_settings()
        settings.set_enable_javascript(True)
        settings.set_enable_webgl(True)
        settings.set_enable_media(True)
        settings.set_enable_webaudio(True)
        self.view.load_uri(UI_FILE.as_uri())
        self.window.add(self.view)
        self.window.show_all()

    def set_status(self, message):
        safe = message.replace("\\", "\\\\").replace("'", "\\'")
        self.view.run_javascript(
            "const s=document.getElementById('status'); if(s) s.textContent='" + safe + "';",
            None, None, None
        )

    def on_message(self, _manager, result):
        command = result.get_js_value().to_string()
        if command == "launch":
            self.launch_game()
        elif command == "quit":
            self.close_requested = True
            if self.process is None or self.process.poll() is not None:
                Gtk.main_quit()
            else:
                self.window.hide()

    def launch_game(self):
        if self.process is not None and self.process.poll() is None:
            return
        if ENGINE.is_file() and os.access(ENGINE, os.X_OK):
            command = [str(ENGINE)]
        elif FALLBACK.is_file() and os.access(FALLBACK, os.X_OK):
            command = [str(FALLBACK)]
        else:
            self.set_status("Moteur Xonotic introuvable dans ce paquet.")
            return
        command.extend(PERFORMANCE_ARGS)
        self.window.hide()
        self.set_status("Xonotic démarre avec le profil performances…")
        log_path = Path.home() / ".xonotic-genios.log"
        self.log_stream = open(log_path, "ab")
        try:
            self.process = subprocess.Popen(
                command, cwd=str(APP_DIR), stdin=subprocess.DEVNULL,
                stdout=self.log_stream, stderr=subprocess.STDOUT,
                close_fds=True, start_new_session=True
            )
        except OSError as exc:
            self.log_stream.close()
            self.log_stream = None
            self.window.show_all()
            self.set_status("Impossible de lancer Xonotic : " + str(exc))
            return
        GLib.timeout_add(500, self.monitor_game)

    def monitor_game(self):
        if self.process is not None and self.process.poll() is None:
            return True
        if self.log_stream is not None:
            self.log_stream.close()
            self.log_stream = None
        if self.close_requested:
            Gtk.main_quit()
        else:
            self.window.show_all()
            self.set_status("Xonotic est fermé. Tu peux le relancer.")
        return False

    def on_close(self, _window, _event):
        if self.process is not None and self.process.poll() is None:
            self.close_requested = True
            self.window.hide()
            return True
        Gtk.main_quit()
        return True

def main():
    XonoticLauncher()
    Gtk.main()

if __name__ == "__main__":
    main()
