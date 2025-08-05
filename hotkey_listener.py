from pynput.keyboard import Listener
from pynput import keyboard
import subprocess

class Listener():
    def __init__(self) -> None:
        pass

    def on_activate(self):
        print('Global hotkey activated!')
        #Change this to use python.exe for debug
        a = subprocess.Popen(['.macsnipvenv13/bin/python3', 'qt_screenshots.py'])
        print("A created")
        
    def for_canonical(self, f):
        return lambda k: f(self.l.canonical(k))

    def restart_hotkey(self):
        hotkey = keyboard.HotKey(
            keyboard.HotKey.parse('<ctrl>+<shift>+l'),
            self.on_activate)
        with keyboard.Listener(
                on_press=self.for_canonical(hotkey.press),
                on_release=self.for_canonical(hotkey.release)) as self.l:
            self.l.join()

listen = Listener()
listen.restart_hotkey()
    