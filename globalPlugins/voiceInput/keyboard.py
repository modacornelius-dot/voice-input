import time
import ctypes
from ctypes import wintypes

KEYEVENTF_UNICODE = 0x0004
KEYEVENTF_KEYUP = 0x0002
INPUT_KEYBOARD = 1

VK_LCONTROL = 162
VK_LSHIFT = 160
VK_RCONTROL = 163

class KEYBDINPUT(ctypes.Structure):
    _fields_ = [
        ("wVk", wintypes.WORD),
        ("wScan", wintypes.WORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ctypes.c_size_t)
    ]

class MOUSEINPUT(ctypes.Structure):
    _fields_ = [
        ("dx", wintypes.LONG),
        ("dy", wintypes.LONG),
        ("mouseData", wintypes.DWORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ctypes.c_size_t)
    ]

class HARDWAREINPUT(ctypes.Structure):
    _fields_ = [
        ("uMsg", wintypes.DWORD),
        ("wParamL", wintypes.WORD),
        ("wParamH", wintypes.WORD)
    ]

class INPUT_UNION(ctypes.Union):
    _fields_ = [
        ("ki", KEYBDINPUT),
        ("mi", MOUSEINPUT),
        ("hi", HARDWAREINPUT)
    ]

class INPUT(ctypes.Structure):
    _fields_ = [
        ("type", wintypes.DWORD),
        ("u", INPUT_UNION)
    ]

def send_shortcut_combo(vks=(VK_LCONTROL, VK_LSHIFT, VK_RCONTROL)):
    user32 = ctypes.windll.user32
    for vk in vks:
        user32.keybd_event(vk, 0, 0, 0)
    time.sleep(0.03)
    for vk in reversed(vks):
        user32.keybd_event(vk, 0, KEYEVENTF_KEYUP, 0)

def type_text(text):
    if not text:
        return
    
    utf16_bytes = text.encode("utf-16-le")
    code_units = []
    for i in range(0, len(utf16_bytes), 2):
        code_units.append(utf16_bytes[i] | (utf16_bytes[i + 1] << 8))
        
    n_inputs = len(code_units) * 2
    InputArray = INPUT * n_inputs
    inputs = InputArray()
    
    idx = 0
    for code_unit in code_units:
        inputs[idx].type = INPUT_KEYBOARD
        inputs[idx].u.ki.wVk = 0
        inputs[idx].u.ki.wScan = code_unit
        inputs[idx].u.ki.dwFlags = KEYEVENTF_UNICODE
        inputs[idx].u.ki.time = 0
        inputs[idx].u.ki.dwExtraInfo = 0
        idx += 1
        
        inputs[idx].type = INPUT_KEYBOARD
        inputs[idx].u.ki.wVk = 0
        inputs[idx].u.ki.wScan = code_unit
        inputs[idx].u.ki.dwFlags = KEYEVENTF_UNICODE | KEYEVENTF_KEYUP
        inputs[idx].u.ki.time = 0
        inputs[idx].u.ki.dwExtraInfo = 0
        idx += 1
        
    ctypes.windll.user32.SendInput(n_inputs, ctypes.byref(inputs), ctypes.sizeof(INPUT))
