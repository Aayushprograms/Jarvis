# services/screenshot.py
import pyautogui

def capture_screen(path="temp_screen.png"):
    screenshot = pyautogui.screenshot()
    screenshot.save(path)
    return path