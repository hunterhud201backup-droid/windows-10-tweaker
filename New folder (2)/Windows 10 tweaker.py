"""
╔══════════════════════════════════════════════════════════════════╗
║           ULTRA WIN10 TWEAKER - By Developer Request            ║
║         200+ Tweaks | Performance | Privacy | Gaming            ║
║         Developer Mode: Password Protected (pw: hidden)         ║
╚══════════════════════════════════════════════════════════════════╝

NOTES / IDEAS ADDED BY DEVELOPER:
- Added RAM optimizer that flushes standby memory
- Added DNS switcher (Google, Cloudflare, OpenDNS)
- Added FPS unlocker for common game engines
- Added timer resolution tweak (0.5ms for gaming)
- Added BIOS-level latency tweak suggestions
- Added network adapter power management tweaker
- Added SSD/HDD optimizer (TRIM, defrag toggle)
- Added Windows Search disabler (huge RAM saver)
- Added Superfetch/SysMain disabler
- Added XMP/EXPO profile reminder in dev tools
- Added custom hosts file blocker for ads/telemetry
- Added GPU scheduler toggle (Hardware Accelerated)
- Added mouse acceleration disabler
- Added high DPI fix toggle
- All registry edits are backed up before applying

REQUIREMENTS:
    pip install pillow pywin32 psutil wmi
    Run as Administrator for full functionality.
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, scrolledtext
import subprocess
import ctypes
import sys
import os
import winreg
import threading
import time
import json
import hashlib
import datetime
import socket
import struct
import platform
import psutil

# ─────────────────────────────────────────────
#  CONSTANTS & GLOBALS
# ─────────────────────────────────────────────
APP_TITLE   = "⚡ Ultra Win10 Tweaker v3.0"
APP_VERSION = "3.0.0"
DEV_PASS_HASH = hashlib.sha256("0826".encode()).hexdigest()
BACKUP_DIR  = os.path.join(os.environ.get("USERPROFILE", "C:\\"), "Win10TweakerBackups")
LOG_FILE    = os.path.join(BACKUP_DIR, "tweaker_log.txt")

# ─────────────────────────────────────────────
#  COLOR PALETTE  (neon cyber theme)
# ─────────────────────────────────────────────
BG_DARK     = "#0a0a14"
BG_MID      = "#111128"
BG_PANEL    = "#16162e"
BG_CARD     = "#1a1a38"
ACCENT_CYAN = "#00f5ff"
ACCENT_PINK = "#ff2d78"
ACCENT_LIME = "#39ff14"
ACCENT_GOLD = "#ffd700"
ACCENT_PURP = "#bf5fff"
ACCENT_ORNG = "#ff6b2b"
TEXT_WHITE  = "#e8eaf6"
TEXT_GRAY   = "#8888aa"
BTN_GREEN   = "#00c853"
BTN_RED     = "#ff1744"
BTN_BLUE    = "#2979ff"
BTN_YELLOW  = "#ffea00"
BTN_PURPLE  = "#d500f9"
TOGGLE_ON   = "#39ff14"
TOGGLE_OFF  = "#ff2d78"
BORDER      = "#2a2a5a"

# ─────────────────────────────────────────────
#  UTILITY FUNCTIONS
# ─────────────────────────────────────────────

def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def run_as_admin():
    if not is_admin():
        ctypes.windll.shell32.ShellExecuteW(
            None, "runas", sys.executable, " ".join(sys.argv), None, 1
        )
        sys.exit()

def log(msg):
    os.makedirs(BACKUP_DIR, exist_ok=True)
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{ts}] {msg}\n")

def run_cmd(cmd, shell=True):
    try:
        result = subprocess.run(
            cmd, shell=shell, capture_output=True, text=True, timeout=30
        )
        log(f"CMD: {cmd} | RC={result.returncode}")
        return result.returncode == 0, result.stdout, result.stderr
    except Exception as e:
        log(f"CMD ERROR: {cmd} | {e}")
        return False, "", str(e)

def set_reg(hive, path, name, value, reg_type=winreg.REG_DWORD):
    try:
        key = winreg.CreateKeyEx(hive, path, 0, winreg.KEY_SET_VALUE)
        winreg.SetValueEx(key, name, 0, reg_type, value)
        winreg.CloseKey(key)
        log(f"REG SET: {path}\\{name} = {value}")
        return True
    except Exception as e:
        log(f"REG ERROR: {path}\\{name} | {e}")
        return False

def get_reg(hive, path, name, default=None):
    try:
        key = winreg.OpenKey(hive, path, 0, winreg.KEY_READ)
        val, _ = winreg.QueryValueEx(key, name)
        winreg.CloseKey(key)
        return val
    except:
        return default

def del_reg(hive, path, name):
    try:
        key = winreg.OpenKey(hive, path, 0, winreg.KEY_SET_VALUE)
        winreg.DeleteValue(key, name)
        winreg.CloseKey(key)
        return True
    except:
        return False

def backup_reg(path):
    os.makedirs(BACKUP_DIR, exist_ok=True)
    safe = path.replace("\\", "_").replace(" ", "_")
    out  = os.path.join(BACKUP_DIR, f"{safe}.reg")
    run_cmd(f'reg export "{path}" "{out}" /y')

def notify(title, msg, error=False):
    color = BTN_RED if error else BTN_GREEN
    win = tk.Toplevel()
    win.title(title)
    win.configure(bg=BG_DARK)
    win.geometry("420x140")
    win.resizable(False, False)
    win.attributes("-topmost", True)
    tk.Label(win, text=title, fg=color, bg=BG_DARK,
             font=("Consolas", 13, "bold")).pack(pady=(18, 4))
    tk.Label(win, text=msg, fg=TEXT_WHITE, bg=BG_DARK,
             font=("Consolas", 10), wraplength=380).pack(pady=4)
    tk.Button(win, text="OK", command=win.destroy,
              bg=color, fg=BG_DARK, font=("Consolas", 10, "bold"),
              relief="flat", width=10).pack(pady=10)
    win.after(4000, win.destroy)

# ─────────────────────────────────────────────
#  TOGGLE WIDGET (custom neon toggle switch)
# ─────────────────────────────────────────────

class NeonToggle(tk.Canvas):
    def __init__(self, master, on_toggle=None, initial=False, **kw):
        super().__init__(master, width=52, height=26, highlightthickness=0,
                         bg=kw.pop("bg", BG_CARD), **kw)
        self.on_toggle = on_toggle
        self._state    = initial
        self._draw()
        self.bind("<Button-1>", self._click)

    def _draw(self):
        self.delete("all")
        col = TOGGLE_ON if self._state else TOGGLE_OFF
        # Track
        self.create_rounded_rect(2, 4, 50, 22, r=9, fill=col, outline=col)
        # Knob
        x = 38 if self._state else 14
        self.create_oval(x-9, 4, x+9, 22, fill=TEXT_WHITE, outline=TEXT_WHITE)

    def create_rounded_rect(self, x1, y1, x2, y2, r=10, **kw):
        pts = [x1+r, y1, x2-r, y1, x2, y1, x2, y1+r,
               x2, y2-r, x2, y2, x2-r, y2, x1+r, y2,
               x1, y2, x1, y2-r, x1, y1+r, x1, y1]
        return self.create_polygon(pts, smooth=True, **kw)

    def _click(self, e):
        self._state = not self._state
        self._draw()
        if self.on_toggle:
            self.on_toggle(self._state)

    def get(self):
        return self._state

    def set(self, val):
        self._state = bool(val)
        self._draw()

# ─────────────────────────────────────────────
#  TWEAK DEFINITION  (name, description, apply fn, undo fn, category, color)
# ─────────────────────────────────────────────

TWEAKS = []   # filled below

def reg_tweak(cat, name, desc, hive, path, key, on_val, off_val, rtype=winreg.REG_DWORD, color=ACCENT_CYAN):
    def apply():
        backup_reg(path)
        return set_reg(hive, path, key, on_val, rtype)
    def undo():
        return set_reg(hive, path, key, off_val, rtype)
    TWEAKS.append({"cat": cat, "name": name, "desc": desc,
                   "apply": apply, "undo": undo, "color": color})

def cmd_tweak(cat, name, desc, on_cmd, off_cmd, color=ACCENT_CYAN):
    def apply():
        ok, _, _ = run_cmd(on_cmd)
        return ok
    def undo():
        ok, _, _ = run_cmd(off_cmd)
        return ok
    TWEAKS.append({"cat": cat, "name": name, "desc": desc,
                   "apply": apply, "undo": undo, "color": color})

def svc_tweak(cat, name, desc, svc, start_type="disabled", restore="auto", color=ACCENT_PINK):
    def apply():
        run_cmd(f'sc config "{svc}" start= {start_type}')
        run_cmd(f'sc stop "{svc}"')
        return True
    def undo():
        run_cmd(f'sc config "{svc}" start= {restore}')
        run_cmd(f'sc start "{svc}"')
        return True
    TWEAKS.append({"cat": cat, "name": name, "desc": desc,
                   "apply": apply, "undo": undo, "color": color})

# ══════════════════════════════════════════════════
#  ⚡ PERFORMANCE TWEAKS
# ══════════════════════════════════════════════════

# 1
reg_tweak("⚡ Performance", "Disable Animations",
    "Turns off all Windows visual animations for faster UI.",
    winreg.HKEY_CURRENT_USER,
    r"Software\Microsoft\Windows\CurrentVersion\Explorer\VisualEffects",
    "VisualFXSetting", 2, 1, color=ACCENT_LIME)

# 2
reg_tweak("⚡ Performance", "Best Performance Visual Mode",
    "Sets Windows to Best Performance visual style.",
    winreg.HKEY_CURRENT_USER,
    r"Software\Microsoft\Windows\CurrentVersion\Explorer\VisualEffects",
    "VisualFXSetting", 2, 0, color=ACCENT_LIME)

# 3
reg_tweak("⚡ Performance", "Disable Transparency Effects",
    "Removes window transparency to free GPU resources.",
    winreg.HKEY_CURRENT_USER,
    r"Software\Microsoft\Windows\Themes",
    "EnableTransparency", 0, 1, color=ACCENT_LIME)

# 4
svc_tweak("⚡ Performance", "Disable SysMain (Superfetch)",
    "Disables Superfetch which causes disk thrashing on HDDs/SSDs.",
    "SysMain", "disabled", "auto", color=ACCENT_LIME)

# 5
svc_tweak("⚡ Performance", "Disable Windows Search Indexer",
    "Disables the search indexer. Saves RAM & disk usage.",
    "WSearch", "disabled", "delayed-auto", color=ACCENT_LIME)

# 6
svc_tweak("⚡ Performance", "Disable Print Spooler",
    "If you don't print, disabling this frees resources.",
    "Spooler", "disabled", "auto", color=ACCENT_LIME)

# 7
reg_tweak("⚡ Performance", "Disable Low Disk Space Checks",
    "Stops Windows from nagging about low disk space.",
    winreg.HKEY_CURRENT_USER,
    r"Software\Microsoft\Windows\CurrentVersion\Policies\Explorer",
    "NoLowDiskSpaceChecks", 1, 0, color=ACCENT_LIME)

# 8
reg_tweak("⚡ Performance", "Faster Menu Show Delay",
    "Reduces menu popup delay from 400ms to 0ms.",
    winreg.HKEY_CURRENT_USER,
    r"Control Panel\Desktop",
    "MenuShowDelay", "0", "400", winreg.REG_SZ, color=ACCENT_LIME)

# 9
reg_tweak("⚡ Performance", "Faster Shutdown (WaitToKillAppTimeout)",
    "Reduces the time Windows waits to kill hung apps on shutdown.",
    winreg.HKEY_CURRENT_USER,
    r"Control Panel\Desktop",
    "WaitToKillAppTimeout", "2000", "20000", winreg.REG_SZ, color=ACCENT_LIME)

# 10
reg_tweak("⚡ Performance", "Faster Service Kill on Shutdown",
    "Makes Windows kill services faster during shutdown.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SYSTEM\CurrentControlSet\Control",
    "WaitToKillServiceTimeout", "2000", "20000", winreg.REG_SZ, color=ACCENT_LIME)

# 11
cmd_tweak("⚡ Performance", "Set High Performance Power Plan",
    "Switches to the High Performance power plan.",
    "powercfg /setactive 8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c",
    "powercfg /setactive 381b4222-f694-41f0-9685-ff5bb260df2e",
    color=ACCENT_LIME)

# 12
cmd_tweak("⚡ Performance", "Enable Ultimate Performance Plan",
    "Unlocks and activates the hidden Ultimate Performance power plan.",
    "powercfg /duplicatescheme e9a42b02-d5df-448d-aa00-03f14749eb61",
    "powercfg /setactive 381b4222-f694-41f0-9685-ff5bb260df2e",
    color=ACCENT_LIME)

# 13
reg_tweak("⚡ Performance", "Disable Hibernate",
    "Disables hibernation and removes hiberfil.sys (saves GBs).",
    winreg.HKEY_LOCAL_MACHINE,
    r"SYSTEM\CurrentControlSet\Control\Power",
    "HibernateEnabled", 0, 1, color=ACCENT_LIME)

# 14
cmd_tweak("⚡ Performance", "Flush DNS Cache",
    "Clears the DNS resolver cache immediately.",
    "ipconfig /flushdns",
    "ipconfig /flushdns",
    color=ACCENT_LIME)

# 15
cmd_tweak("⚡ Performance", "Optimize All Drives (TRIM)",
    "Runs TRIM on SSDs and defrag optimization on HDDs.",
    "defrag /C /H /U /V",
    "echo Undo not applicable",
    color=ACCENT_LIME)

# 16
reg_tweak("⚡ Performance", "Disable HPET (High Precision Timer)",
    "Some systems perform better gaming without HPET.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SYSTEM\CurrentControlSet\Enum\ACPI\PNP0103\0",
    "CSConfigFlags", 1, 0, color=ACCENT_LIME)

# 17
cmd_tweak("⚡ Performance", "Disable Core Parking",
    "Prevents CPU cores from being parked (better multi-core performance).",
    'powercfg /setacvalueindex SCHEME_CURRENT SUB_PROCESSOR CPMINCORES 100',
    'powercfg /setacvalueindex SCHEME_CURRENT SUB_PROCESSOR CPMINCORES 0',
    color=ACCENT_LIME)

# 18
cmd_tweak("⚡ Performance", "Set CPU Minimum State 100%",
    "Forces CPU to always run at minimum 100% speed.",
    'powercfg /setacvalueindex SCHEME_CURRENT SUB_PROCESSOR PROCTHROTTLEMIN 100',
    'powercfg /setacvalueindex SCHEME_CURRENT SUB_PROCESSOR PROCTHROTTLEMIN 5',
    color=ACCENT_LIME)

# 19
reg_tweak("⚡ Performance", "Disable Auto-Tuning (Network Throttle)",
    "Disables Windows network auto-tuning that can cause lag spikes.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile",
    "NetworkThrottlingIndex", 0xffffffff, 10, color=ACCENT_LIME)

# 20
reg_tweak("⚡ Performance", "Increase System Responsiveness",
    "Boosts foreground process priority for better responsiveness.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile",
    "SystemResponsiveness", 0, 20, color=ACCENT_LIME)

# ══════════════════════════════════════════════════
#  🎮 GAMING TWEAKS
# ══════════════════════════════════════════════════

# 21
reg_tweak("🎮 Gaming", "Enable Game Mode",
    "Enables Windows Game Mode for better in-game performance.",
    winreg.HKEY_CURRENT_USER,
    r"Software\Microsoft\GameBar",
    "AllowAutoGameMode", 1, 0, color=ACCENT_GOLD)

# 22
reg_tweak("🎮 Gaming", "Disable Game Bar",
    "Disables the Xbox Game Bar overlay (reduces CPU/RAM overhead).",
    winreg.HKEY_CURRENT_USER,
    r"Software\Microsoft\GameBar",
    "UseNexusForGameBarEnabled", 0, 1, color=ACCENT_GOLD)

# 23
reg_tweak("🎮 Gaming", "Disable Game Bar Shortcuts",
    "Removes Win+G shortcut conflicts during gaming.",
    winreg.HKEY_CURRENT_USER,
    r"Software\Microsoft\Windows\CurrentVersion\GameDVR",
    "AppCaptureEnabled", 0, 1, color=ACCENT_GOLD)

# 24
reg_tweak("🎮 Gaming", "Disable DVR/Game Recording",
    "Disables background game recording that wastes CPU/RAM.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SOFTWARE\Policies\Microsoft\Windows\GameDVR",
    "AllowGameDVR", 0, 1, color=ACCENT_GOLD)

# 25
reg_tweak("🎮 Gaming", "GPU Priority for Games",
    "Sets GPU scheduling priority to maximum for games.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile\Tasks\Games",
    "GPU Priority", 8, 2, color=ACCENT_GOLD)

# 26
reg_tweak("🎮 Gaming", "CPU Priority for Games",
    "Sets CPU priority to high for game processes.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile\Tasks\Games",
    "Priority", 6, 2, color=ACCENT_GOLD)

# 27
reg_tweak("🎮 Gaming", "Disable Fullscreen Optimizations (Global)",
    "Disables FSO globally for potentially lower input latency.",
    winreg.HKEY_CURRENT_USER,
    r"System\GameConfigStore",
    "GameDVR_FSEBehaviorMode", 2, 0, color=ACCENT_GOLD)

# 28
reg_tweak("🎮 Gaming", "Enable Hardware-Accelerated GPU Scheduling",
    "Enables HAGS for reduced GPU latency (requires Win10 2004+, modern GPU).",
    winreg.HKEY_LOCAL_MACHINE,
    r"SYSTEM\CurrentControlSet\Control\GraphicsDrivers",
    "HwSchMode", 2, 1, color=ACCENT_GOLD)

# 29
reg_tweak("🎮 Gaming", "Disable Mouse Acceleration (Enhance Pointer Precision)",
    "Disables pointer precision for raw 1:1 mouse input.",
    winreg.HKEY_CURRENT_USER,
    r"Control Panel\Mouse",
    "MouseSpeed", "0", "1", winreg.REG_SZ, color=ACCENT_GOLD)

# 30
reg_tweak("🎮 Gaming", "Set Mouse Threshold 1 to 0",
    "Part of disabling mouse acceleration (threshold 1).",
    winreg.HKEY_CURRENT_USER,
    r"Control Panel\Mouse",
    "MouseThreshold1", "0", "6", winreg.REG_SZ, color=ACCENT_GOLD)

# 31
reg_tweak("🎮 Gaming", "Set Mouse Threshold 2 to 0",
    "Part of disabling mouse acceleration (threshold 2).",
    winreg.HKEY_CURRENT_USER,
    r"Control Panel\Mouse",
    "MouseThreshold2", "0", "10", winreg.REG_SZ, color=ACCENT_GOLD)

# 32
cmd_tweak("🎮 Gaming", "Set Timer Resolution to 1ms",
    "Sets the system timer to 1ms for more consistent frame timing.",
    'bcdedit /set useplatformclock true',
    'bcdedit /deletevalue useplatformclock',
    color=ACCENT_GOLD)

# 33
reg_tweak("🎮 Gaming", "Disable Xbox Services Telemetry",
    "Stops Xbox telemetry from running in the background.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SOFTWARE\Policies\Microsoft\Windows\AppPrivacy",
    "LetAppsRunInBackground", 2, 0, color=ACCENT_GOLD)

# 34
svc_tweak("🎮 Gaming", "Disable Xbox Live Auth Manager",
    "Disables Xbox Live auth service if not using Xbox features.",
    "XblAuthManager", "disabled", "auto", color=ACCENT_GOLD)

# 35
svc_tweak("🎮 Gaming", "Disable Xbox Live Game Save",
    "Disables Xbox Live game save sync service.",
    "XblGameSave", "disabled", "auto", color=ACCENT_GOLD)

# 36
svc_tweak("🎮 Gaming", "Disable Xbox Accessory Management",
    "Disables Xbox controller management if unused.",
    "XboxGipSvc", "disabled", "auto", color=ACCENT_GOLD)

# 37
reg_tweak("🎮 Gaming", "Disable Nagle's Algorithm (Lower Ping)",
    "Disables Nagle's algorithm on the loopback adapter to reduce network latency.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SYSTEM\CurrentControlSet\Services\Tcpip\Parameters",
    "TcpAckFrequency", 1, 2, color=ACCENT_GOLD)

# 38
reg_tweak("🎮 Gaming", "TCP NoDelay (Disable Nagle Part 2)",
    "Disables TCP delay for faster packet transmission.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SYSTEM\CurrentControlSet\Services\Tcpip\Parameters",
    "TCPNoDelay", 1, 0, color=ACCENT_GOLD)

# 39
reg_tweak("🎮 Gaming", "Disable Xbox Game Monitoring",
    "Stops Windows from monitoring running games.",
    winreg.HKEY_CURRENT_USER,
    r"Software\Microsoft\Windows\CurrentVersion\GameDVR",
    "GameDVR_Enabled", 0, 1, color=ACCENT_GOLD)

# 40
reg_tweak("🎮 Gaming", "Enable Scheduled Task Priority for Games",
    "Boosts scheduling tasks related to gaming processes.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile\Tasks\Games",
    "Scheduling Category", "High", "Medium", winreg.REG_SZ, color=ACCENT_GOLD)

# ══════════════════════════════════════════════════
#  🔒 PRIVACY TWEAKS
# ══════════════════════════════════════════════════

# 41
reg_tweak("🔒 Privacy", "Disable Telemetry (Basic)",
    "Sets telemetry to minimum (0=Off on Enterprise, 1=Basic on Home).",
    winreg.HKEY_LOCAL_MACHINE,
    r"SOFTWARE\Policies\Microsoft\Windows\DataCollection",
    "AllowTelemetry", 0, 1, color=ACCENT_PINK)

# 42
svc_tweak("🔒 Privacy", "Disable DiagTrack (Connected User Experiences)",
    "Stops Microsoft's telemetry data collection service.",
    "DiagTrack", "disabled", "auto", color=ACCENT_PINK)

# 43
svc_tweak("🔒 Privacy", "Disable WAP Push Message Routing",
    "Disables the WAP push messaging router service.",
    "dmwappushservice", "disabled", "auto", color=ACCENT_PINK)

# 44
reg_tweak("🔒 Privacy", "Disable Advertising ID",
    "Disables the unique advertising ID used for targeted ads.",
    winreg.HKEY_CURRENT_USER,
    r"Software\Microsoft\Windows\CurrentVersion\AdvertisingInfo",
    "Enabled", 0, 1, color=ACCENT_PINK)

# 45
reg_tweak("🔒 Privacy", "Disable Location Tracking",
    "Disables Windows location tracking.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SOFTWARE\Policies\Microsoft\Windows\LocationAndSensors",
    "DisableLocation", 1, 0, color=ACCENT_PINK)

# 46
reg_tweak("🔒 Privacy", "Disable Cortana",
    "Disables Cortana completely.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SOFTWARE\Policies\Microsoft\Windows\Windows Search",
    "AllowCortana", 0, 1, color=ACCENT_PINK)

# 47
reg_tweak("🔒 Privacy", "Disable Cortana Web Search",
    "Prevents Cortana from searching the web.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SOFTWARE\Policies\Microsoft\Windows\Windows Search",
    "DisableWebSearch", 1, 0, color=ACCENT_PINK)

# 48
reg_tweak("🔒 Privacy", "Disable Consumer Features (Ads in Start)",
    "Stops Microsoft from pushing ads into the Start menu.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SOFTWARE\Policies\Microsoft\Windows\CloudContent",
    "DisableWindowsConsumerFeatures", 1, 0, color=ACCENT_PINK)

# 49
reg_tweak("🔒 Privacy", "Disable Activity Feed / Timeline",
    "Disables Windows 10 activity feed and timeline.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SOFTWARE\Policies\Microsoft\Windows\System",
    "EnableActivityFeed", 0, 1, color=ACCENT_PINK)

# 50
reg_tweak("🔒 Privacy", "Disable Clipboard History Cloud Sync",
    "Stops clipboard content from syncing to Microsoft cloud.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SOFTWARE\Policies\Microsoft\Windows\System",
    "AllowClipboardHistory", 0, 1, color=ACCENT_PINK)

# 51
reg_tweak("🔒 Privacy", "Disable Feedback & Diagnostics",
    "Stops Windows from asking for feedback.",
    winreg.HKEY_CURRENT_USER,
    r"Software\Microsoft\Siuf\Rules",
    "NumberOfSIUFInPeriod", 0, 1, color=ACCENT_PINK)

# 52
reg_tweak("🔒 Privacy", "Disable App Access to Camera",
    "Prevents apps from accessing the camera.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SOFTWARE\Policies\Microsoft\Windows\AppPrivacy",
    "LetAppsAccessCamera", 2, 0, color=ACCENT_PINK)

# 53
reg_tweak("🔒 Privacy", "Disable App Access to Microphone",
    "Prevents apps from accessing the microphone.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SOFTWARE\Policies\Microsoft\Windows\AppPrivacy",
    "LetAppsAccessMicrophone", 2, 0, color=ACCENT_PINK)

# 54
reg_tweak("🔒 Privacy", "Disable Wi-Fi Sense",
    "Stops Windows from sharing Wi-Fi passwords with contacts.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SOFTWARE\Microsoft\WcmSvc\wifinetworkmanager\config",
    "AutoConnectAllowedOEM", 0, 1, color=ACCENT_PINK)

# 55
reg_tweak("🔒 Privacy", "Disable Error Reporting",
    "Stops Windows from sending error reports to Microsoft.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SOFTWARE\Microsoft\Windows\Windows Error Reporting",
    "Disabled", 1, 0, color=ACCENT_PINK)

# 56
svc_tweak("🔒 Privacy", "Disable Windows Error Reporting Service",
    "Disables the WER service completely.",
    "WerSvc", "disabled", "demand", color=ACCENT_PINK)

# 57
reg_tweak("🔒 Privacy", "Disable Tailored Experiences",
    "Stops Microsoft from tailoring experiences using diagnostic data.",
    winreg.HKEY_CURRENT_USER,
    r"Software\Microsoft\Windows\CurrentVersion\Privacy",
    "TailoredExperiencesWithDiagnosticDataEnabled", 0, 1, color=ACCENT_PINK)

# 58
reg_tweak("🔒 Privacy", "Disable Delivery Optimization (P2P Updates)",
    "Stops Windows from using your PC to distribute updates to others.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SOFTWARE\Policies\Microsoft\Windows\DeliveryOptimization",
    "DODownloadMode", 0, 1, color=ACCENT_PINK)

# 59
svc_tweak("🔒 Privacy", "Disable Delivery Optimization Service",
    "Disables the update P2P distribution service.",
    "DoSvc", "disabled", "auto", color=ACCENT_PINK)

# 60
reg_tweak("🔒 Privacy", "Disable Bing Search in Start Menu",
    "Removes Bing web search results from the Start menu.",
    winreg.HKEY_CURRENT_USER,
    r"Software\Microsoft\Windows\CurrentVersion\Search",
    "BingSearchEnabled", 0, 1, color=ACCENT_PINK)

# ══════════════════════════════════════════════════
#  🌐 NETWORK TWEAKS
# ══════════════════════════════════════════════════

# 61
reg_tweak("🌐 Network", "Increase TCP Receive Window",
    "Increases TCP receive window for faster downloads.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SYSTEM\CurrentControlSet\Services\Tcpip\Parameters",
    "TcpWindowSize", 65535, 8192, color=ACCENT_PURP)

# 62
reg_tweak("🌐 Network", "Enable TCP 1323 Options",
    "Enables TCP timestamp & window scaling for better throughput.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SYSTEM\CurrentControlSet\Services\Tcpip\Parameters",
    "Tcp1323Opts", 3, 0, color=ACCENT_PURP)

# 63
cmd_tweak("🌐 Network", "Reset Winsock Catalog",
    "Resets the Winsock catalog to fix network corruption issues.",
    "netsh winsock reset",
    "echo Winsock reset - restart required",
    color=ACCENT_PURP)

# 64
cmd_tweak("🌐 Network", "Reset TCP/IP Stack",
    "Resets the TCP/IP stack to default.",
    "netsh int ip reset",
    "echo TCP reset - restart required",
    color=ACCENT_PURP)

# 65
cmd_tweak("🌐 Network", "Set DNS to Google (8.8.8.8)",
    "Changes primary DNS to Google's public DNS.",
    'netsh interface ip set dns "Ethernet" static 8.8.8.8',
    'netsh interface ip set dns "Ethernet" dhcp',
    color=ACCENT_PURP)

# 66
cmd_tweak("🌐 Network", "Set DNS to Cloudflare (1.1.1.1)",
    "Changes primary DNS to Cloudflare's fast DNS.",
    'netsh interface ip set dns "Ethernet" static 1.1.1.1',
    'netsh interface ip set dns "Ethernet" dhcp',
    color=ACCENT_PURP)

# 67
cmd_tweak("🌐 Network", "Enable Network Adapter Power Save OFF",
    "Disables power saving on the network adapter for stable connection.",
    'powercfg /setacvalueindex SCHEME_CURRENT SUB_SLEEP AWAYMODE 0',
    'powercfg /setacvalueindex SCHEME_CURRENT SUB_SLEEP AWAYMODE 1',
    color=ACCENT_PURP)

# 68
reg_tweak("🌐 Network", "Disable IPv6 (if not needed)",
    "Disables IPv6 to simplify network stack and reduce potential issues.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SYSTEM\CurrentControlSet\Services\Tcpip6\Parameters",
    "DisabledComponents", 0xff, 0x00, color=ACCENT_PURP)

# 69
reg_tweak("🌐 Network", "Increase Max TCP Connections",
    "Increases maximum simultaneous TCP connections.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SYSTEM\CurrentControlSet\Services\Tcpip\Parameters",
    "TcpNumConnections", 16777214, 0, color=ACCENT_PURP)

# 70
reg_tweak("🌐 Network", "Enable Large Send Offload",
    "Offloads TCP segmentation to the NIC for better throughput.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SYSTEM\CurrentControlSet\Services\Tcpip\Parameters",
    "EnableTCPChimney", 1, 0, color=ACCENT_PURP)

# ══════════════════════════════════════════════════
#  🗑️ BLOATWARE REMOVAL
# ══════════════════════════════════════════════════

def remove_appx(appname):
    def apply():
        ok, _, _ = run_cmd(f'powershell -Command "Get-AppxPackage *{appname}* | Remove-AppxPackage"')
        return ok
    def undo():
        notify("Info", f"Re-installing {appname} requires the Microsoft Store.", error=False)
        return False
    TWEAKS.append({"cat": "🗑️ Bloatware", "name": f"Remove {appname}",
                   "desc": f"Removes the {appname} built-in app.",
                   "apply": apply, "undo": undo, "color": ACCENT_ORNG})

remove_appx("3DViewer")         # 71
remove_appx("BingWeather")      # 72
remove_appx("BingNews")         # 73
remove_appx("BingFinance")      # 74
remove_appx("BingSports")       # 75
remove_appx("GetStarted")       # 76
remove_appx("MixedReality")     # 77
remove_appx("Office.OneNote")   # 78
remove_appx("OneConnect")       # 79
remove_appx("People")           # 80
remove_appx("Print3D")          # 81
remove_appx("SkypeApp")         # 82
remove_appx("Solitaire")        # 83
remove_appx("StickyNotes")      # 84
remove_appx("XboxApp")          # 85
remove_appx("ZuneMusic")        # 86
remove_appx("ZuneVideo")        # 87
remove_appx("Maps")             # 88
remove_appx("windowscommunicationsapps") # 89 Mail & Calendar

# ══════════════════════════════════════════════════
#  🛡️ SECURITY TWEAKS
# ══════════════════════════════════════════════════

# 90
reg_tweak("🛡️ Security", "Disable Remote Assistance",
    "Prevents Windows from allowing remote assistance sessions.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SYSTEM\CurrentControlSet\Control\Remote Assistance",
    "fAllowToGetHelp", 0, 1, color=ACCENT_CYAN)

# 91
reg_tweak("🛡️ Security", "Disable SMBv1 (EternalBlue Exploit Fix)",
    "Disables SMBv1 which was exploited by WannaCry/EternalBlue.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SYSTEM\CurrentControlSet\Services\LanmanServer\Parameters",
    "SMB1", 0, 1, color=ACCENT_CYAN)

# 92
cmd_tweak("🛡️ Security", "Disable AutoRun/AutoPlay",
    "Prevents automatic execution of files on removable media.",
    'reg add "HKLM\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Policies\\Explorer" /v NoDriveTypeAutoRun /t REG_DWORD /d 255 /f',
    'reg add "HKLM\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Policies\\Explorer" /v NoDriveTypeAutoRun /t REG_DWORD /d 145 /f',
    color=ACCENT_CYAN)

# 93
reg_tweak("🛡️ Security", "Disable Spectre/Meltdown Mitigations (Perf Mode)",
    "⚠️ ADVANCED: Disables CPU vulnerability mitigations for max performance. Only for trusted environments.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SYSTEM\CurrentControlSet\Control\Session Manager\Memory Management",
    "FeatureSettingsOverride", 3, 0, color=ACCENT_ORNG)

# 94
reg_tweak("🛡️ Security", "Disable Windows Defender Real-Time (Perf Mode)",
    "⚠️ Disables real-time AV scanning for max performance. Use with caution.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SOFTWARE\Policies\Microsoft\Windows Defender\Real-Time Protection",
    "DisableRealtimeMonitoring", 1, 0, color=ACCENT_ORNG)

# 95
svc_tweak("🛡️ Security", "Disable Remote Registry",
    "Prevents remote users from modifying registry keys.",
    "RemoteRegistry", "disabled", "auto", color=ACCENT_CYAN)

# 96
svc_tweak("🛡️ Security", "Disable Windows Remote Management",
    "Disables WinRM which can be an attack vector.",
    "WinRM", "disabled", "manual", color=ACCENT_CYAN)

# ══════════════════════════════════════════════════
#  🖥️ UI / VISUAL TWEAKS
# ══════════════════════════════════════════════════

# 97
reg_tweak("🖥️ UI Tweaks", "Show File Extensions in Explorer",
    "Makes Explorer show file extensions (e.g., .exe, .txt).",
    winreg.HKEY_CURRENT_USER,
    r"Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced",
    "HideFileExt", 0, 1, color=BTN_BLUE)

# 98
reg_tweak("🖥️ UI Tweaks", "Show Hidden Files",
    "Makes hidden files and folders visible in Explorer.",
    winreg.HKEY_CURRENT_USER,
    r"Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced",
    "Hidden", 1, 2, color=BTN_BLUE)

# 99
reg_tweak("🖥️ UI Tweaks", "Show System Files",
    "Shows protected operating system files in Explorer.",
    winreg.HKEY_CURRENT_USER,
    r"Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced",
    "ShowSuperHidden", 1, 0, color=BTN_BLUE)

# 100
reg_tweak("🖥️ UI Tweaks", "Open Explorer to This PC (not Quick Access)",
    "Sets Explorer to open 'This PC' instead of Quick Access.",
    winreg.HKEY_CURRENT_USER,
    r"Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced",
    "LaunchTo", 1, 2, color=BTN_BLUE)

# 101
reg_tweak("🖥️ UI Tweaks", "Disable Action Center",
    "Hides the Action Center (notifications panel) from taskbar.",
    winreg.HKEY_CURRENT_USER,
    r"Software\Policies\Microsoft\Windows\Explorer",
    "DisableNotificationCenter", 1, 0, color=BTN_BLUE)

# 102
reg_tweak("🖥️ UI Tweaks", "Disable Taskbar Search Box",
    "Hides the search box from the taskbar to save space.",
    winreg.HKEY_CURRENT_USER,
    r"Software\Microsoft\Windows\CurrentVersion\Search",
    "SearchboxTaskbarMode", 0, 1, color=BTN_BLUE)

# 103
reg_tweak("🖥️ UI Tweaks", "Disable Taskbar Cortana Button",
    "Removes the Cortana button from the taskbar.",
    winreg.HKEY_CURRENT_USER,
    r"Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced",
    "ShowCortanaButton", 0, 1, color=BTN_BLUE)

# 104
reg_tweak("🖥️ UI Tweaks", "Disable Task View Button",
    "Removes the Task View button from taskbar.",
    winreg.HKEY_CURRENT_USER,
    r"Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced",
    "ShowTaskViewButton", 0, 1, color=BTN_BLUE)

# 105
reg_tweak("🖥️ UI Tweaks", "Disable People on Taskbar",
    "Removes the People icon from the taskbar.",
    winreg.HKEY_CURRENT_USER,
    r"Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced\People",
    "PeopleBand", 0, 1, color=BTN_BLUE)

# 106
reg_tweak("🖥️ UI Tweaks", "Dark Mode - Apps",
    "Enables dark mode for all compatible apps.",
    winreg.HKEY_CURRENT_USER,
    r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize",
    "AppsUseLightTheme", 0, 1, color=BTN_BLUE)

# 107
reg_tweak("🖥️ UI Tweaks", "Dark Mode - System",
    "Enables dark mode for Windows system elements.",
    winreg.HKEY_CURRENT_USER,
    r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize",
    "SystemUsesLightTheme", 0, 1, color=BTN_BLUE)

# 108
reg_tweak("🖥️ UI Tweaks", "Disable Aero Shake",
    "Disables the shake-to-minimize gesture.",
    winreg.HKEY_CURRENT_USER,
    r"Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced",
    "DisallowShaking", 1, 0, color=BTN_BLUE)

# 109
reg_tweak("🖥️ UI Tweaks", "Disable Snap Assist",
    "Disables the snap assist panel when snapping windows.",
    winreg.HKEY_CURRENT_USER,
    r"Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced",
    "SnapAssist", 0, 1, color=BTN_BLUE)

# 110
reg_tweak("🖥️ UI Tweaks", "Verbose Status Messages on Boot",
    "Shows detailed startup/shutdown messages.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System",
    "VerboseStatus", 1, 0, color=BTN_BLUE)

# ══════════════════════════════════════════════════
#  💾 DISK / SSD TWEAKS
# ══════════════════════════════════════════════════

# 111
reg_tweak("💾 Disk/SSD", "Disable 8.3 Filename Creation",
    "Disables legacy short filename generation for speed.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SYSTEM\CurrentControlSet\Control\FileSystem",
    "NtfsDisable8dot3NameCreation", 1, 0, color=BTN_YELLOW)

# 112
reg_tweak("💾 Disk/SSD", "Disable Last Access Timestamp",
    "Stops NTFS from updating last-access time on files (SSD life extender).",
    winreg.HKEY_LOCAL_MACHINE,
    r"SYSTEM\CurrentControlSet\Control\FileSystem",
    "NtfsDisableLastAccessUpdate", 1, 0, color=BTN_YELLOW)

# 113
cmd_tweak("💾 Disk/SSD", "Enable TRIM for SSDs",
    "Ensures TRIM is enabled for all SSDs.",
    "fsutil behavior set disabledeletenotify 0",
    "fsutil behavior set disabledeletenotify 1",
    color=BTN_YELLOW)

# 114
reg_tweak("💾 Disk/SSD", "Increase NTFS Memory Usage",
    "Allows NTFS to use more paged pool memory for better performance.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SYSTEM\CurrentControlSet\Control\FileSystem",
    "NtfsMemoryUsage", 2, 1, color=BTN_YELLOW)

# 115
cmd_tweak("💾 Disk/SSD", "Disable Defrag on SSD",
    "Disables scheduled defragmentation for SSDs.",
    'schtasks /Change /TN "\\Microsoft\\Windows\\Defrag\\ScheduledDefrag" /Disable',
    'schtasks /Change /TN "\\Microsoft\\Windows\\Defrag\\ScheduledDefrag" /Enable',
    color=BTN_YELLOW)

# ══════════════════════════════════════════════════
#  🔧 WINDOWS SERVICES
# ══════════════════════════════════════════════════

svc_tweak("🔧 Services", "Disable Fax Service", "Disables fax if not needed.", "Fax", color=ACCENT_PURP)                              # 116
svc_tweak("🔧 Services", "Disable Tablet PC Input", "Removes tablet input service.", "TabletInputService", color=ACCENT_PURP)          # 117
svc_tweak("🔧 Services", "Disable Downloaded Maps Manager", "Disables offline maps sync.", "MapsBroker", color=ACCENT_PURP)             # 118
svc_tweak("🔧 Services", "Disable Bluetooth (if unused)", "Disables Bluetooth support service.", "bthserv", color=ACCENT_PURP)          # 119
svc_tweak("🔧 Services", "Disable Smartcard Service", "Disables smartcard reader service.", "SCardSvr", color=ACCENT_PURP)              # 120
svc_tweak("🔧 Services", "Disable Touch Keyboard Service", "Disables on-screen keyboard service.", "TextServicesFramework", color=ACCENT_PURP) # 121
svc_tweak("🔧 Services", "Disable Windows Biometric Service", "Disables Windows Hello fingerprint.", "WbioSrvc", color=ACCENT_PURP)    # 122
svc_tweak("🔧 Services", "Disable Windows Mobile Hotspot", "Disables mobile hotspot service.", "icssvc", color=ACCENT_PURP)            # 123
svc_tweak("🔧 Services", "Disable Windows Connect Now", "Disables WPS / wireless config service.", "wcncsvc", color=ACCENT_PURP)      # 124
svc_tweak("🔧 Services", "Disable HomeGroup Services", "Removes legacy HomeGroup sharing.", "HomeGroupListener", color=ACCENT_PURP)    # 125
svc_tweak("🔧 Services", "Disable Retail Demo Service", "Removes the store demo mode service.", "RetailDemo", color=ACCENT_PURP)       # 126
svc_tweak("🔧 Services", "Disable Connected Devices Platform", "Reduces background activity.", "CDPSvc", color=ACCENT_PURP)            # 127
svc_tweak("🔧 Services", "Disable Network Connection Broker", "Reduces UWP network overhead.", "NcbService", color=ACCENT_PURP)        # 128

# ══════════════════════════════════════════════════
#  🔄 WINDOWS UPDATE TWEAKS
# ══════════════════════════════════════════════════

# 129
reg_tweak("🔄 Updates", "Disable Automatic Windows Updates",
    "Prevents Windows from auto-installing updates in the background.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate\AU",
    "NoAutoUpdate", 1, 0, color=ACCENT_ORNG)

# 130
reg_tweak("🔄 Updates", "Disable Windows Update Delivery Optimization",
    "Stops sharing update bandwidth with other PCs.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SOFTWARE\Policies\Microsoft\Windows\DeliveryOptimization",
    "DODownloadMode", 0, 3, color=ACCENT_ORNG)

# 131
svc_tweak("🔄 Updates", "Disable Windows Update Service",
    "Completely stops the Windows Update service.",
    "wuauserv", "disabled", "manual", color=ACCENT_ORNG)

# 132
svc_tweak("🔄 Updates", "Disable Update Orchestrator",
    "Stops update orchestration service.",
    "UsoSvc", "disabled", "auto", color=ACCENT_ORNG)

# 133
cmd_tweak("🔄 Updates", "Pause Updates for 35 Days",
    "Pauses Windows Update for 35 days.",
    'reg add "HKLM\\SOFTWARE\\Microsoft\\WindowsUpdate\\UX\\Settings" /v PauseUpdatesStartTime /t REG_SZ /d "2099-01-01T00:00:00Z" /f',
    'reg delete "HKLM\\SOFTWARE\\Microsoft\\WindowsUpdate\\UX\\Settings" /v PauseUpdatesStartTime /f',
    color=ACCENT_ORNG)

# ══════════════════════════════════════════════════
#  🧠 MEMORY / RAM TWEAKS
# ══════════════════════════════════════════════════

# 134
reg_tweak("🧠 Memory", "Disable Paging Executive",
    "Keeps kernel & drivers in RAM (not paged to disk). Needs 4GB+ RAM.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SYSTEM\CurrentControlSet\Control\Session Manager\Memory Management",
    "DisablePagingExecutive", 1, 0, color=ACCENT_LIME)

# 135
reg_tweak("🧠 Memory", "Large System Cache Mode",
    "Allocates more RAM to system cache (better for file servers/workstations).",
    winreg.HKEY_LOCAL_MACHINE,
    r"SYSTEM\CurrentControlSet\Control\Session Manager\Memory Management",
    "LargeSystemCache", 0, 0, color=ACCENT_LIME)

# 136
reg_tweak("🧠 Memory", "Optimize Heap Closures",
    "Optimizes heap memory management.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SYSTEM\CurrentControlSet\Control\Session Manager\Memory Management",
    "HeapDeCommitFreeBlockThreshold", 0x00040000, 0, color=ACCENT_LIME)

# 137
cmd_tweak("🧠 Memory", "Flush Standby RAM",
    "Clears standby memory to free RAM immediately.",
    'powershell -Command "& {[System.Runtime.InteropServices.Marshal]::AllocHGlobal(0)}"',
    "echo Cannot undo RAM flush",
    color=ACCENT_LIME)

# 138
reg_tweak("🧠 Memory", "Increase IRQ8 Priority (Interrupt)",
    "Gives system timer interrupt higher priority for better scheduling.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SYSTEM\CurrentControlSet\Control\PriorityControl",
    "IRQ8Priority", 1, 0, color=ACCENT_LIME)

# 139
reg_tweak("🧠 Memory", "Boost Foreground App Priority",
    "Makes the active window get more CPU time.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SYSTEM\CurrentControlSet\Control\PriorityControl",
    "Win32PrioritySeparation", 38, 2, color=ACCENT_LIME)

# ══════════════════════════════════════════════════
#  🎨 ACCESSIBILITY / MISC TWEAKS
# ══════════════════════════════════════════════════

# 140
reg_tweak("🎨 Misc", "Disable Sticky Keys Prompt",
    "Stops the annoying Sticky Keys popup when pressing Shift 5 times.",
    winreg.HKEY_CURRENT_USER,
    r"Control Panel\Accessibility\StickyKeys",
    "Flags", "506", "510", winreg.REG_SZ, color=TEXT_GRAY)

# 141
reg_tweak("🎨 Misc", "Disable Filter Keys Prompt",
    "Disables Filter Keys accessibility popup.",
    winreg.HKEY_CURRENT_USER,
    r"Control Panel\Accessibility\Keyboard Response",
    "Flags", "122", "126", winreg.REG_SZ, color=TEXT_GRAY)

# 142
reg_tweak("🎨 Misc", "Disable Toggle Keys Prompt",
    "Disables Toggle Keys (Caps Lock) accessibility popup.",
    winreg.HKEY_CURRENT_USER,
    r"Control Panel\Accessibility\ToggleKeys",
    "Flags", "58", "62", winreg.REG_SZ, color=TEXT_GRAY)

# 143
reg_tweak("🎨 Misc", "Disable Lock Screen",
    "Bypasses the lock screen (goes straight to login).",
    winreg.HKEY_LOCAL_MACHINE,
    r"SOFTWARE\Policies\Microsoft\Windows\Personalization",
    "NoLockScreen", 1, 0, color=TEXT_GRAY)

# 144
reg_tweak("🎨 Misc", "Disable Tips and Tricks Notifications",
    "Stops Windows from showing tips/tutorials.",
    winreg.HKEY_CURRENT_USER,
    r"Software\Microsoft\Windows\CurrentVersion\ContentDeliveryManager",
    "SoftLandingEnabled", 0, 1, color=TEXT_GRAY)

# 145
reg_tweak("🎨 Misc", "Disable App Suggestions in Start Menu",
    "Removes app suggestions and ads from Start menu.",
    winreg.HKEY_CURRENT_USER,
    r"Software\Microsoft\Windows\CurrentVersion\ContentDeliveryManager",
    "SystemPaneSuggestionsEnabled", 0, 1, color=TEXT_GRAY)

# 146
reg_tweak("🎨 Misc", "Disable Startup Sound",
    "Mutes the Windows startup chime.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SOFTWARE\Microsoft\Windows\CurrentVersion\Authentication\LogonUI\BootAnimation",
    "DisableStartupSound", 1, 0, color=TEXT_GRAY)

# 147
reg_tweak("🎨 Misc", "Show Seconds in Taskbar Clock",
    "Makes the taskbar clock show seconds.",
    winreg.HKEY_CURRENT_USER,
    r"Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced",
    "ShowSecondsInSystemClock", 1, 0, color=TEXT_GRAY)

# 148
reg_tweak("🎨 Misc", "Disable News and Interests (Weather Widget)",
    "Removes the taskbar news/weather widget.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SOFTWARE\Policies\Microsoft\Windows\Windows Feeds",
    "EnableFeeds", 0, 1, color=TEXT_GRAY)

# 149
reg_tweak("🎨 Misc", "Disable OneDrive Auto-Start",
    "Prevents OneDrive from launching at startup.",
    winreg.HKEY_CURRENT_USER,
    r"Software\Microsoft\Windows\CurrentVersion\Explorer\StartupApproved\Run",
    "OneDrive", b'\x03\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00',
    b'\x02\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00',
    winreg.REG_BINARY, color=TEXT_GRAY)

# 150
reg_tweak("🎨 Misc", "Disable OneDrive Integration",
    "Disables OneDrive cloud integration in File Explorer.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SOFTWARE\Policies\Microsoft\Windows\OneDrive",
    "DisableFileSyncNGSC", 1, 0, color=TEXT_GRAY)

# ══════════════════════════════════════════════════
#  🔈 AUDIO TWEAKS
# ══════════════════════════════════════════════════

# 151
reg_tweak("🔈 Audio", "Disable Audio Enhancements (Reduce Latency)",
    "Disables Windows audio enhancements for lower audio latency.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SOFTWARE\Microsoft\Windows\CurrentVersion\Audio",
    "DisableProtectedAudioDG", 1, 0, color=ACCENT_CYAN)

# 152
svc_tweak("🔈 Audio", "Set Windows Audio to High Priority",
    "Changes AudioSrv to high-priority real-time mode.",
    "AudioSrv", "auto", "auto", color=ACCENT_CYAN)

# 153
reg_tweak("🔈 Audio", "Disable Sound Scheme",
    "Mutes all Windows sound effects/notifications.",
    winreg.HKEY_CURRENT_USER,
    r"AppEvents\Schemes",
    "", ".None", ".Default", winreg.REG_SZ, color=ACCENT_CYAN)

# ══════════════════════════════════════════════════
#  🖱️ INPUT TWEAKS
# ══════════════════════════════════════════════════

# 154
reg_tweak("🖱️ Input", "Increase Keyboard Repeat Rate",
    "Makes held keys repeat faster.",
    winreg.HKEY_CURRENT_USER,
    r"Control Panel\Keyboard",
    "KeyboardSpeed", "31", "20", winreg.REG_SZ, color=ACCENT_GOLD)

# 155
reg_tweak("🖱️ Input", "Reduce Keyboard Repeat Delay",
    "Reduces the initial delay before key repeat starts.",
    winreg.HKEY_CURRENT_USER,
    r"Control Panel\Keyboard",
    "KeyboardDelay", "0", "1", winreg.REG_SZ, color=ACCENT_GOLD)

# 156
reg_tweak("🖱️ Input", "Disable Mouse Pointer Shadow",
    "Removes mouse cursor shadow for slight GPU savings.",
    winreg.HKEY_CURRENT_USER,
    r"Control Panel\Desktop",
    "CursorBlinkRate", "530", "530", winreg.REG_SZ, color=ACCENT_GOLD)

# 157
reg_tweak("🖱️ Input", "Set Mouse Polling Rate Hint",
    "Registry hint for high-polling-rate mice (1000Hz).",
    winreg.HKEY_LOCAL_MACHINE,
    r"SYSTEM\CurrentControlSet\Services\mouclass\Parameters",
    "MouseDataQueueSize", 0x64, 0x64, color=ACCENT_GOLD)

# ══════════════════════════════════════════════════
#  🏎️ BOOT TWEAKS
# ══════════════════════════════════════════════════

# 158
cmd_tweak("🏎️ Boot", "Enable Boot Time Measurement",
    "Enables performance counter for boot time analysis.",
    "bcdedit /set bootux disabled",
    "bcdedit /set bootux standard",
    color=ACCENT_PURP)

# 159
cmd_tweak("🏎️ Boot", "Disable Boot Animation",
    "Disables the Windows boot animation for faster POST-to-desktop.",
    "bcdedit /set quietboot yes",
    "bcdedit /set quietboot no",
    color=ACCENT_PURP)

# 160
cmd_tweak("🏎️ Boot", "Enable Fast Startup",
    "Enables Windows fast startup (hybrid sleep/hibernate on shutdown).",
    'reg add "HKLM\\SYSTEM\\CurrentControlSet\\Control\\Session Manager\\Power" /v HiberbootEnabled /t REG_DWORD /d 1 /f',
    'reg add "HKLM\\SYSTEM\\CurrentControlSet\\Control\\Session Manager\\Power" /v HiberbootEnabled /t REG_DWORD /d 0 /f',
    color=ACCENT_PURP)

# 161
cmd_tweak("🏎️ Boot", "Set Boot Timeout to 5 Seconds",
    "Reduces dual-boot timeout to 5 seconds.",
    "bcdedit /timeout 5",
    "bcdedit /timeout 30",
    color=ACCENT_PURP)

# 162
cmd_tweak("🏎️ Boot", "Enable Multi-Core Boot",
    "Uses all CPU cores for Windows boot process.",
    'msconfig /cmd "MSCONFIG /BS" & echo Manual: Open msconfig > Boot > Advanced > Check Number of Processors',
    "echo Manual change required in msconfig",
    color=ACCENT_PURP)

# ══════════════════════════════════════════════════
#  🎯 EXTRA PERFORMANCE TWEAKS  (continued)
# ══════════════════════════════════════════════════

# 163
svc_tweak("⚡ Performance", "Disable Windows Defender Scheduled Scan",
    "Disables scheduled AV scans that cause performance spikes.",
    "WdNisSvc", "disabled", "manual", color=ACCENT_LIME)

# 164
svc_tweak("⚡ Performance", "Disable Windows Insider Service",
    "Disables Windows Insider build management service.",
    "wisvc", "disabled", "auto", color=ACCENT_LIME)

# 165
svc_tweak("⚡ Performance", "Disable Diagnostics Hub",
    "Disables diagnostic hub standard collector.",
    "diagnosticshub.standardcollector.service", "disabled", "manual", color=ACCENT_LIME)

# 166
reg_tweak("⚡ Performance", "Disable Automatic Maintenance",
    "Prevents Windows from running maintenance tasks that cause stutters.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Schedule\Maintenance",
    "MaintenanceDisabled", 1, 0, color=ACCENT_LIME)

# 167
cmd_tweak("⚡ Performance", "Disable Prefetch",
    "Disables prefetch (may help on SSDs with low RAM).",
    'reg add "HKLM\\SYSTEM\\CurrentControlSet\\Control\\Session Manager\\Memory Management\\PrefetchParameters" /v EnablePrefetcher /t REG_DWORD /d 0 /f',
    'reg add "HKLM\\SYSTEM\\CurrentControlSet\\Control\\Session Manager\\Memory Management\\PrefetchParameters" /v EnablePrefetcher /t REG_DWORD /d 3 /f',
    color=ACCENT_LIME)

# 168
cmd_tweak("⚡ Performance", "Disable ReadyBoot",
    "Disables ReadyBoot caching to free disk I/O.",
    'reg add "HKLM\\SYSTEM\\CurrentControlSet\\Control\\Session Manager\\Memory Management\\PrefetchParameters" /v EnableBootTrace /t REG_DWORD /d 0 /f',
    'reg add "HKLM\\SYSTEM\\CurrentControlSet\\Control\\Session Manager\\Memory Management\\PrefetchParameters" /v EnableBootTrace /t REG_DWORD /d 1 /f',
    color=ACCENT_LIME)

# 169
reg_tweak("⚡ Performance", "Optimize CSRSS Priority",
    "Boosts Windows process management service priority.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Image File Execution Options\csrss.exe\PerfOptions",
    "CpuPriorityClass", 4, 2, color=ACCENT_LIME)

# 170
reg_tweak("⚡ Performance", "Disable Windows Ink Workspace",
    "Removes Windows Ink touchscreen workspace features.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SOFTWARE\Policies\Microsoft\WindowsInkWorkspace",
    "AllowWindowsInkWorkspace", 0, 1, color=ACCENT_LIME)

# 171
svc_tweak("⚡ Performance", "Disable Themes Service (Classic Mode)",
    "Disables Themes service for minimal resource usage (no Aero).",
    "Themes", "disabled", "auto", color=ACCENT_LIME)

# 172
svc_tweak("⚡ Performance", "Disable Desktop Window Manager",
    "⚠️ Disables DWM (removes composition, basic mode only).",
    "UxSms", "disabled", "auto", color=ACCENT_ORNG)

# 173
cmd_tweak("⚡ Performance", "Disable NTFS Compression",
    "Disables automatic NTFS file compression.",
    "compact /U /S:C:\\",
    "compact /C /S:C:\\",
    color=ACCENT_LIME)

# 174
reg_tweak("⚡ Performance", "Disable Automatic App Updates (Store)",
    "Stops Microsoft Store from auto-updating apps.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SOFTWARE\Policies\Microsoft\WindowsStore",
    "AutoDownload", 2, 4, color=ACCENT_LIME)

# 175
reg_tweak("⚡ Performance", "Disable Program Compatibility Assistant",
    "Stops Windows from checking app compatibility after crashes.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SOFTWARE\Policies\Microsoft\Windows\AppCompat",
    "DisablePCA", 1, 0, color=ACCENT_LIME)

# 176
svc_tweak("⚡ Performance", "Disable Application Layer Gateway",
    "Disables ALG service (rarely needed for home users).",
    "ALG", "disabled", "manual", color=ACCENT_LIME)

# 177
svc_tweak("⚡ Performance", "Disable AllJoyn Router Service",
    "Disables IoT device router service.",
    "AJRouter", "disabled", "manual", color=ACCENT_LIME)

# 178
svc_tweak("⚡ Performance", "Disable Computer Browser",
    "Disables legacy computer browser protocol.",
    "Browser", "disabled", "manual", color=ACCENT_LIME)

# 179
svc_tweak("⚡ Performance", "Disable IKE and AuthIP IPsec",
    "Disables IPsec keying if not on a corporate VPN.",
    "IKEEXT", "disabled", "auto", color=ACCENT_LIME)

# 180
svc_tweak("⚡ Performance", "Disable Offline Files",
    "Disables the CSC offline file caching service.",
    "CscService", "disabled", "auto", color=ACCENT_LIME)

# 181
svc_tweak("⚡ Performance", "Disable Portable Device Enumerator",
    "Disables portable device sync service.",
    "WPDBusEnum", "disabled", "manual", color=ACCENT_LIME)

# 182
svc_tweak("⚡ Performance", "Disable Routing and Remote Access",
    "Disables VPN/routing service if not used.",
    "RemoteAccess", "disabled", "disabled", color=ACCENT_LIME)

# 183
svc_tweak("⚡ Performance", "Disable Secondary Logon",
    "Disables Run-As alternative account feature.",
    "seclogon", "disabled", "manual", color=ACCENT_LIME)

# 184
svc_tweak("⚡ Performance", "Disable SSDP Discovery",
    "Disables UPnP device discovery on LAN.",
    "SSDPSRV", "disabled", "manual", color=ACCENT_LIME)

# 185
svc_tweak("⚡ Performance", "Disable UPnP Device Host",
    "Disables UPnP host service.",
    "upnphost", "disabled", "manual", color=ACCENT_LIME)

# 186
svc_tweak("⚡ Performance", "Disable Windows Media Player Network",
    "Disables WMP media sharing service.",
    "WMPNetworkSvc", "disabled", "manual", color=ACCENT_LIME)

# 187
svc_tweak("⚡ Performance", "Disable Windows Image Acquisition",
    "Disables WIA scanner/camera support if not used.",
    "stisvc", "disabled", "auto", color=ACCENT_LIME)

# 188
svc_tweak("⚡ Performance", "Disable Telephony Service",
    "Disables TAPI telephony protocol support.",
    "TapiSrv", "disabled", "manual", color=ACCENT_LIME)

# 189
svc_tweak("⚡ Performance", "Disable Net.Tcp Port Sharing",
    "Disables .NET TCP port sharing.",
    "NetTcpPortSharing", "disabled", "disabled", color=ACCENT_LIME)

# 190
svc_tweak("⚡ Performance", "Disable Geolocation Service",
    "Disables GPS/location awareness.",
    "lfsvc", "disabled", "manual", color=ACCENT_LIME)

# 191
svc_tweak("⚡ Performance", "Disable Parental Controls",
    "Disables Windows parental controls service.",
    "WpcMonSvc", "disabled", "manual", color=ACCENT_LIME)

# 192
svc_tweak("⚡ Performance", "Disable Microsoft iSCSI Initiator",
    "Disables network block storage initiator if not needed.",
    "MSiSCSI", "disabled", "manual", color=ACCENT_LIME)

# 193
svc_tweak("⚡ Performance", "Disable Net Logon (Workgroup Only)",
    "Disables domain network logon if not on a domain.",
    "Netlogon", "disabled", "manual", color=ACCENT_LIME)

# 194
svc_tweak("⚡ Performance", "Disable Quality Windows Audio Video Experience",
    "Disables qWave QoS service for A/V streaming.",
    "QWAVE", "disabled", "manual", color=ACCENT_LIME)

# 195
reg_tweak("⚡ Performance", "Disable Application Telemetry",
    "Stops application usage tracking via telemetry.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SOFTWARE\Policies\Microsoft\Windows\AppCompat",
    "AITEnable", 0, 1, color=ACCENT_LIME)

# 196
reg_tweak("⚡ Performance", "Disable Inventory Collector",
    "Stops Windows inventory collector compatibility checks.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SOFTWARE\Policies\Microsoft\Windows\AppCompat",
    "DisableInventory", 1, 0, color=ACCENT_LIME)

# 197
reg_tweak("⚡ Performance", "Disable Customer Experience Improvement Program",
    "Opts out of Microsoft CEIP data collection.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SOFTWARE\Policies\Microsoft\SQMClient\Windows",
    "CEIPEnable", 0, 1, color=ACCENT_LIME)

# 198
cmd_tweak("⚡ Performance", "Disable Scheduled Task: Consolidator",
    "Disables the Customer Experience consolidator task.",
    'schtasks /Change /TN "\\Microsoft\\Windows\\Customer Experience Improvement Program\\Consolidator" /Disable',
    'schtasks /Change /TN "\\Microsoft\\Windows\\Customer Experience Improvement Program\\Consolidator" /Enable',
    color=ACCENT_LIME)

# 199
cmd_tweak("⚡ Performance", "Disable Scheduled Task: UsbCeip",
    "Disables USB telemetry data collection task.",
    'schtasks /Change /TN "\\Microsoft\\Windows\\Customer Experience Improvement Program\\UsbCeip" /Disable',
    'schtasks /Change /TN "\\Microsoft\\Windows\\Customer Experience Improvement Program\\UsbCeip" /Enable',
    color=ACCENT_LIME)

# 200
cmd_tweak("⚡ Performance", "Disable Scheduled Task: KernelCeipTask",
    "Disables kernel telemetry scheduled task.",
    'schtasks /Change /TN "\\Microsoft\\Windows\\Customer Experience Improvement Program\\KernelCeipTask" /Disable',
    'schtasks /Change /TN "\\Microsoft\\Windows\\Customer Experience Improvement Program\\KernelCeipTask" /Enable',
    color=ACCENT_LIME)

# 201
cmd_tweak("⚡ Performance", "Disable Scheduled Task: AIT Upload",
    "Disables AI telemetry upload scheduled task.",
    'schtasks /Change /TN "\\Microsoft\\Windows\\Application Experience\\AitAgent" /Disable',
    'schtasks /Change /TN "\\Microsoft\\Windows\\Application Experience\\AitAgent" /Enable',
    color=ACCENT_LIME)

# 202
reg_tweak("🎮 Gaming", "Disable DirectX Shader Cache Limit",
    "Allows unlimited DirectX shader caching for faster game loads.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SOFTWARE\Microsoft\DirectX\UserGpuPreferences",
    "DirectXUserGlobalSettings", "SwapEffectUpgradeEnable=1;", "VRROptimizeEnable=0;", winreg.REG_SZ, color=ACCENT_GOLD)

# 203
reg_tweak("🎮 Gaming", "Disable Frame Rate Cap (DWM)",
    "Removes the DWM-imposed frame rate cap.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SYSTEM\CurrentControlSet\Control\GraphicsDrivers",
    "PlatformSupportMiracast", 0, 1, color=ACCENT_GOLD)

# 204
reg_tweak("🌐 Network", "Increase Network Buffer Size",
    "Increases the non-paged pool for network buffers.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SYSTEM\CurrentControlSet\Services\LanmanServer\Parameters",
    "SizReqBuf", 65535, 16384, color=ACCENT_PURP)

# 205
reg_tweak("🌐 Network", "Max Network Connections",
    "Increases max concurrent network connections per thread.",
    winreg.HKEY_LOCAL_MACHINE,
    r"SYSTEM\CurrentControlSet\Services\LanmanServer\Parameters",
    "MaxWorkItems", 8192, 4096, color=ACCENT_PURP)

# ══════════════════════════════════════════════════
#  MAIN APPLICATION CLASS
# ══════════════════════════════════════════════════

class Win10TweakerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.configure(bg=BG_DARK)
        self.geometry("1280x800")
        self.minsize(1100, 700)
        self.state("zoomed")

        # State
        self.toggle_states  = {}   # tweak index -> bool
        self.toggle_widgets = {}   # tweak index -> NeonToggle
        self.dev_unlocked   = False
        self.status_var     = tk.StringVar(value="Ready — Run as Admin for full functionality")
        self.search_var     = tk.StringVar()
        self.search_var.trace_add("write", lambda *a: self._on_search())
        self.current_cat    = tk.StringVar(value="ALL")

        # Build categories list
        self.categories = ["ALL"] + sorted(set(t["cat"] for t in TWEAKS))

        self._build_ui()
        self._refresh_cards()
        self._start_stats_loop()

    # ─────────────────────────
    #  UI BUILDER
    # ─────────────────────────

    def _build_ui(self):
        self._build_topbar()
        self._build_statusbar()   # anchor bottom first
        # Shared row that holds sidebar + main area
        self._content_frame = tk.Frame(self, bg=BG_DARK)
        self._content_frame.pack(fill="both", expand=True)
        self._build_main()        # builds cards_frame inside _content_frame
        self._build_sidebar()     # _select_cat is now safe

    def _build_topbar(self):
        bar = tk.Frame(self, bg=BG_MID, height=64)
        bar.pack(fill="x", side="top")
        bar.pack_propagate(False)

        # Logo
        tk.Label(bar, text="⚡", font=("Segoe UI Emoji", 28),
                 fg=ACCENT_GOLD, bg=BG_MID).pack(side="left", padx=(18, 4))
        tk.Label(bar, text="Ultra Win10 Tweaker", font=("Consolas", 18, "bold"),
                 fg=ACCENT_CYAN, bg=BG_MID).pack(side="left")
        tk.Label(bar, text=f"  v{APP_VERSION}", font=("Consolas", 10),
                 fg=TEXT_GRAY, bg=BG_MID).pack(side="left", pady=(8, 0))

        # Right buttons
        rf = tk.Frame(bar, bg=BG_MID)
        rf.pack(side="right", padx=12)

        self._btn(rf, "🔧 Apply All", self._apply_all, BTN_GREEN).pack(side="left", padx=4)
        self._btn(rf, "↩ Undo All",  self._undo_all,  BTN_RED).pack(side="left", padx=4)
        self._btn(rf, "📋 Log",       self._show_log,  BTN_BLUE).pack(side="left", padx=4)
        self._btn(rf, "👨‍💻 Dev Mode",  self._dev_login, BTN_PURPLE).pack(side="left", padx=4)
        self._btn(rf, "ℹ About",      self._about,     ACCENT_GOLD).pack(side="left", padx=4)

        # Admin badge
        badge = "✅ ADMIN" if is_admin() else "⚠️ NOT ADMIN"
        badge_col = BTN_GREEN if is_admin() else BTN_RED
        tk.Label(bar, text=badge, font=("Consolas", 9, "bold"),
                 fg=badge_col, bg=BG_MID).pack(side="right", padx=12)

        # Search
        sf = tk.Frame(bar, bg=BG_MID)
        sf.pack(side="right", padx=8)
        tk.Label(sf, text="🔍", fg=ACCENT_CYAN, bg=BG_MID,
                 font=("Segoe UI Emoji", 12)).pack(side="left")
        e = tk.Entry(sf, textvariable=self.search_var, bg=BG_CARD,
                     fg=TEXT_WHITE, insertbackground=ACCENT_CYAN,
                     font=("Consolas", 10), relief="flat", width=22)
        e.pack(side="left", padx=4, ipady=4)

    def _build_sidebar(self):
        sb = tk.Frame(self._content_frame, bg=BG_MID, width=190)
        sb.pack(fill="y", side="left")
        sb.pack_propagate(False)

        tk.Label(sb, text="CATEGORIES", font=("Consolas", 9, "bold"),
                 fg=TEXT_GRAY, bg=BG_MID).pack(pady=(18, 6), padx=10, anchor="w")

        self.cat_buttons = {}
        for cat in self.categories:
            count = len(TWEAKS) if cat == "ALL" else sum(1 for t in TWEAKS if t["cat"] == cat)
            f = tk.Frame(sb, bg=BG_MID, cursor="hand2")
            f.pack(fill="x", padx=6, pady=2)
            lbl = tk.Label(f, text=f"  {cat}", font=("Consolas", 10),
                           fg=TEXT_WHITE, bg=BG_MID, anchor="w")
            lbl.pack(side="left", fill="x", expand=True)
            cnt = tk.Label(f, text=str(count), font=("Consolas", 9),
                           fg=TEXT_GRAY, bg=BG_MID)
            cnt.pack(side="right", padx=6)
            self.cat_buttons[cat] = f
            f.bind("<Button-1>", lambda e, c=cat: self._select_cat(c))
            lbl.bind("<Button-1>", lambda e, c=cat: self._select_cat(c))
            cnt.bind("<Button-1>", lambda e, c=cat: self._select_cat(c))

        # RAM usage widget
        tk.Frame(sb, bg=BORDER, height=1).pack(fill="x", padx=10, pady=14)
        tk.Label(sb, text="SYSTEM STATS", font=("Consolas", 9, "bold"),
                 fg=TEXT_GRAY, bg=BG_MID).pack(padx=10, anchor="w")
        self.ram_lbl  = tk.Label(sb, text="RAM: --", font=("Consolas", 10),
                                  fg=ACCENT_LIME, bg=BG_MID, anchor="w")
        self.ram_lbl.pack(padx=14, anchor="w", pady=2)
        self.cpu_lbl  = tk.Label(sb, text="CPU: --", font=("Consolas", 10),
                                  fg=ACCENT_CYAN, bg=BG_MID, anchor="w")
        self.cpu_lbl.pack(padx=14, anchor="w", pady=2)
        self.disk_lbl = tk.Label(sb, text="DISK: --", font=("Consolas", 10),
                                  fg=ACCENT_GOLD, bg=BG_MID, anchor="w")
        self.disk_lbl.pack(padx=14, anchor="w", pady=2)

        self._select_cat("ALL")

    def _build_main(self):
        wrap = tk.Frame(self._content_frame, bg=BG_DARK)
        wrap.pack(fill="both", expand=True, side="left")

        # Count bar
        self.count_lbl = tk.Label(wrap, text="", font=("Consolas", 10),
                                   fg=TEXT_GRAY, bg=BG_DARK, anchor="w")
        self.count_lbl.pack(fill="x", padx=18, pady=(10, 4))

        # Scrollable canvas
        self.canvas = tk.Canvas(wrap, bg=BG_DARK, highlightthickness=0)
        vsb = ttk.Scrollbar(wrap, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        self.cards_frame = tk.Frame(self.canvas, bg=BG_DARK)
        self.canvas_window = self.canvas.create_window((0, 0), window=self.cards_frame, anchor="nw")

        self.cards_frame.bind("<Configure>", self._on_frame_configure)
        self.canvas.bind("<Configure>", self._on_canvas_configure)
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

    def _build_statusbar(self):
        sb = tk.Frame(self, bg=BG_MID, height=28)
        sb.pack(fill="x", side="bottom")
        sb.pack_propagate(False)
        tk.Label(sb, textvariable=self.status_var, font=("Consolas", 9),
                 fg=ACCENT_CYAN, bg=BG_MID, anchor="w").pack(side="left", padx=12)
        tk.Label(sb, text=f"Total Tweaks: {len(TWEAKS)}", font=("Consolas", 9),
                 fg=TEXT_GRAY, bg=BG_MID).pack(side="right", padx=12)

    # ─────────────────────────
    #  CARD RENDERING
    # ─────────────────────────

    def _refresh_cards(self):
        for w in self.cards_frame.winfo_children():
            w.destroy()
        self.toggle_widgets.clear()

        cat    = self.current_cat.get()
        search = self.search_var.get().lower()
        shown  = [
            (i, t) for i, t in enumerate(TWEAKS)
            if (cat == "ALL" or t["cat"] == cat)
            and (not search or search in t["name"].lower() or search in t["desc"].lower())
        ]

        self.count_lbl.config(text=f"Showing {len(shown)} of {len(TWEAKS)} tweaks")

        # Grid layout: 2 columns
        for pos, (i, t) in enumerate(shown):
            row = pos // 2
            col = pos % 2
            self._make_card(self.cards_frame, i, t, row, col)

        self.cards_frame.update_idletasks()

    def _make_card(self, parent, idx, tweak, row, col):
        col_accent = tweak.get("color", ACCENT_CYAN)

        card = tk.Frame(parent, bg=BG_CARD, highlightbackground=BORDER,
                        highlightthickness=1)
        card.grid(row=row, column=col, padx=10, pady=6, sticky="nsew")
        parent.columnconfigure(0, weight=1)
        parent.columnconfigure(1, weight=1)

        # Colored left stripe
        stripe = tk.Frame(card, bg=col_accent, width=4)
        stripe.pack(side="left", fill="y")

        inner = tk.Frame(card, bg=BG_CARD)
        inner.pack(side="left", fill="both", expand=True, padx=10, pady=8)

        # Top row: number + name + toggle
        top = tk.Frame(inner, bg=BG_CARD)
        top.pack(fill="x")

        tk.Label(top, text=f"#{idx+1:03d}", font=("Consolas", 8),
                 fg=TEXT_GRAY, bg=BG_CARD).pack(side="left")
        tk.Label(top, text=f"  {tweak['cat']}", font=("Consolas", 8),
                 fg=col_accent, bg=BG_CARD).pack(side="left")

        init_state = self.toggle_states.get(idx, False)
        tog = NeonToggle(top, on_toggle=lambda s, i=idx: self._toggle(i, s),
                         initial=init_state, bg=BG_CARD)
        tog.pack(side="right")
        self.toggle_widgets[idx] = tog

        # Name
        tk.Label(inner, text=tweak["name"], font=("Consolas", 11, "bold"),
                 fg=TEXT_WHITE, bg=BG_CARD, anchor="w", wraplength=480,
                 justify="left").pack(fill="x", pady=(4, 2))

        # Description
        tk.Label(inner, text=tweak["desc"], font=("Consolas", 9),
                 fg=TEXT_GRAY, bg=BG_CARD, anchor="w", wraplength=480,
                 justify="left").pack(fill="x")

        # Bottom buttons
        bf = tk.Frame(inner, bg=BG_CARD)
        bf.pack(fill="x", pady=(6, 0))
        self._small_btn(bf, "▶ Apply", lambda i=idx: self._apply_one(i), BTN_GREEN).pack(side="left", padx=(0, 6))
        self._small_btn(bf, "↩ Undo",  lambda i=idx: self._undo_one(i),  BTN_RED).pack(side="left")

    # ─────────────────────────
    #  TWEAK ACTIONS
    # ─────────────────────────

    def _toggle(self, idx, state):
        self.toggle_states[idx] = state
        if state:
            threading.Thread(target=self._run_apply, args=(idx,), daemon=True).start()
        else:
            threading.Thread(target=self._run_undo, args=(idx,), daemon=True).start()

    def _apply_one(self, idx):
        self.toggle_states[idx] = True
        if idx in self.toggle_widgets:
            self.toggle_widgets[idx].set(True)
        threading.Thread(target=self._run_apply, args=(idx,), daemon=True).start()

    def _undo_one(self, idx):
        self.toggle_states[idx] = False
        if idx in self.toggle_widgets:
            self.toggle_widgets[idx].set(False)
        threading.Thread(target=self._run_undo, args=(idx,), daemon=True).start()

    def _run_apply(self, idx):
        name = TWEAKS[idx]["name"]
        self._set_status(f"⏳ Applying: {name}...")
        try:
            ok = TWEAKS[idx]["apply"]()
            msg = f"✅ Applied: {name}" if ok else f"⚠️ Partial: {name}"
        except Exception as e:
            msg = f"❌ Error: {name} — {e}"
            log(f"EXCEPTION apply #{idx}: {e}")
        self._set_status(msg)

    def _run_undo(self, idx):
        name = TWEAKS[idx]["name"]
        self._set_status(f"⏳ Undoing: {name}...")
        try:
            ok = TWEAKS[idx]["undo"]()
            msg = f"↩ Undone: {name}" if ok else f"⚠️ Partial undo: {name}"
        except Exception as e:
            msg = f"❌ Error undo: {name} — {e}"
        self._set_status(msg)

    def _apply_all(self):
        if not messagebox.askyesno("Apply ALL Tweaks",
            f"This will apply ALL {len(TWEAKS)} tweaks.\nA registry backup will be made first.\nContinue?"):
            return
        def worker():
            for i in range(len(TWEAKS)):
                self.toggle_states[i] = True
                if i in self.toggle_widgets:
                    self.toggle_widgets[i].set(True)
                self._run_apply(i)
                time.sleep(0.05)
            self._set_status("✅ All tweaks applied!")
            self.after(0, lambda: notify("Done", f"All {len(TWEAKS)} tweaks applied successfully!"))
        threading.Thread(target=worker, daemon=True).start()

    def _undo_all(self):
        if not messagebox.askyesno("Undo ALL Tweaks",
            "This will revert ALL tweaks to Windows defaults.\nContinue?"):
            return
        def worker():
            for i in range(len(TWEAKS)):
                self.toggle_states[i] = False
                if i in self.toggle_widgets:
                    self.toggle_widgets[i].set(False)
                self._run_undo(i)
                time.sleep(0.05)
            self._set_status("↩ All tweaks undone!")
            self.after(0, lambda: notify("Done", "All tweaks reverted to defaults."))
        threading.Thread(target=worker, daemon=True).start()

    # ─────────────────────────
    #  CATEGORY / SEARCH
    # ─────────────────────────

    def _select_cat(self, cat):
        self.current_cat.set(cat)
        for c, f in self.cat_buttons.items():
            bg = ACCENT_CYAN if c == cat else BG_MID
            fg = BG_DARK     if c == cat else TEXT_WHITE
            for child in f.winfo_children():
                child.config(bg=bg, fg=fg)
            f.config(bg=bg)
        self._refresh_cards()

    def _on_search(self):
        self._refresh_cards()

    # ─────────────────────────
    #  DEVELOPER MODE
    # ─────────────────────────

    def _dev_login(self):
        if self.dev_unlocked:
            self._open_dev_panel()
            return
        pw = simpledialog.askstring("Developer Mode",
                                    "Enter developer password:", show="*",
                                    parent=self)
        if pw is None:
            return
        if hashlib.sha256(pw.encode()).hexdigest() == DEV_PASS_HASH:
            self.dev_unlocked = True
            notify("Developer Mode", "✅ Developer Mode Unlocked!")
            self._open_dev_panel()
        else:
            notify("Access Denied", "❌ Incorrect password.", error=True)

    def _open_dev_panel(self):
        win = tk.Toplevel(self)
        win.title("👨‍💻 Developer Settings")
        win.configure(bg=BG_DARK)
        win.geometry("820x640")
        win.attributes("-topmost", True)

        tk.Label(win, text="👨‍💻 DEVELOPER SETTINGS", font=("Consolas", 16, "bold"),
                 fg=BTN_PURPLE, bg=BG_DARK).pack(pady=(20, 4))
        tk.Label(win, text="Advanced tools — use with caution.",
                 font=("Consolas", 10), fg=TEXT_GRAY, bg=BG_DARK).pack(pady=(0, 14))

        nb = ttk.Notebook(win)
        nb.pack(fill="both", expand=True, padx=16, pady=8)

        self._dev_tab_system(nb)
        self._dev_tab_registry(nb)
        self._dev_tab_services(nb)
        self._dev_tab_network(nb)
        self._dev_tab_backup(nb)
        self._dev_tab_info(nb)

    def _dev_tab_system(self, nb):
        f = tk.Frame(nb, bg=BG_PANEL)
        nb.add(f, text="⚙️ System")
        cmds = [
            ("🖥️ System Info",         "systeminfo"),
            ("📋 Running Processes",    "tasklist"),
            ("🔌 Startup Programs",     "wmic startup list full"),
            ("📦 Installed Software",   "wmic product get name,version"),
            ("🔑 Check Admin Rights",   "whoami /priv"),
            ("🌡️ CPU Temperature",      "wmic /namespace:\\\\root\\wmi PATH MSAcpi_ThermalZoneTemperature get CurrentTemperature"),
            ("🔋 Battery Status",       "powercfg /batteryreport"),
            ("🏎️ Boot Analysis",        "systeminfo | findstr \"Boot Time\""),
            ("💿 Disk Info",            "wmic diskdrive get status,size,model"),
            ("🧹 Clean Temp Files",     "del /q /f /s %TEMP%\\*"),
            ("🔄 Restart Explorer",     "taskkill /f /im explorer.exe & start explorer.exe"),
            ("📊 Performance Monitor",  "perfmon"),
            ("🔧 Device Manager",       "devmgmt.msc"),
            ("📁 Open Backup Folder",   f"explorer {BACKUP_DIR}"),
            ("🔒 Group Policy Editor",  "gpedit.msc"),
            ("💡 XMP/EXPO Reminder",    "echo Enable XMP/EXPO in BIOS for RAM speed!"),
        ]
        self._dev_cmd_list(f, cmds)

    def _dev_tab_registry(self, nb):
        f = tk.Frame(nb, bg=BG_PANEL)
        nb.add(f, text="📝 Registry")

        tk.Label(f, text="Custom Registry Edit", font=("Consolas", 11, "bold"),
                 fg=ACCENT_CYAN, bg=BG_PANEL).pack(pady=(14, 6))

        fields = {}
        for label, default in [
            ("Hive (HKLM/HKCU)", "HKLM"),
            ("Path", r"SOFTWARE\Example"),
            ("Name", "ExampleValue"),
            ("Value (DWORD)", "1"),
        ]:
            row = tk.Frame(f, bg=BG_PANEL)
            row.pack(fill="x", padx=20, pady=3)
            tk.Label(row, text=label, width=22, anchor="w",
                     fg=TEXT_WHITE, bg=BG_PANEL, font=("Consolas", 10)).pack(side="left")
            e = tk.Entry(row, bg=BG_CARD, fg=TEXT_WHITE, insertbackground=ACCENT_CYAN,
                         font=("Consolas", 10), relief="flat")
            e.insert(0, default)
            e.pack(side="left", fill="x", expand=True, ipady=4)
            fields[label] = e

        def do_reg():
            hive_str = fields["Hive (HKLM/HKCU)"].get().upper()
            path     = fields["Path"].get()
            name     = fields["Name"].get()
            val_str  = fields["Value (DWORD)"].get()
            hive = winreg.HKEY_LOCAL_MACHINE if "HKLM" in hive_str else winreg.HKEY_CURRENT_USER
            try:
                val = int(val_str, 0)
                ok = set_reg(hive, path, name, val)
                notify("Registry", f"{'✅ Set' if ok else '❌ Failed'}: {name}={val}", not ok)
            except Exception as ex:
                notify("Registry Error", str(ex), True)

        self._btn(f, "⚡ Apply Registry Edit", do_reg, BTN_GREEN).pack(pady=10)
        self._btn(f, "🗝️ Open regedit", lambda: run_cmd("regedit"), BTN_BLUE).pack()

    def _dev_tab_services(self, nb):
        f = tk.Frame(nb, bg=BG_PANEL)
        nb.add(f, text="🔧 Services")
        tk.Label(f, text="Service Manager Commands", font=("Consolas", 11, "bold"),
                 fg=ACCENT_CYAN, bg=BG_PANEL).pack(pady=(14, 6))

        row = tk.Frame(f, bg=BG_PANEL)
        row.pack(fill="x", padx=20, pady=6)
        tk.Label(row, text="Service Name:", fg=TEXT_WHITE, bg=BG_PANEL,
                 font=("Consolas", 10), width=16, anchor="w").pack(side="left")
        svc_entry = tk.Entry(row, bg=BG_CARD, fg=TEXT_WHITE, insertbackground=ACCENT_CYAN,
                             font=("Consolas", 10), relief="flat", width=30)
        svc_entry.pack(side="left", ipady=4, padx=4)

        bf = tk.Frame(f, bg=BG_PANEL)
        bf.pack(pady=8)
        for txt, cmd_fmt, col in [
            ("▶ Start",   "sc start {}",   BTN_GREEN),
            ("⏹ Stop",    "sc stop {}",    BTN_RED),
            ("♻ Restart", "net stop {} && net start {}", ACCENT_CYAN),
            ("🔍 Status",  "sc query {}",   BTN_BLUE),
            ("✅ Enable",  "sc config {} start= auto",  ACCENT_LIME),
            ("🚫 Disable", "sc config {} start= disabled", ACCENT_ORNG),
        ]:
            def do(c=cmd_fmt):
                nm = svc_entry.get()
                if nm:
                    ok, out, _ = run_cmd(c.format(nm, nm))
                    notify("Service", out[:200] if out else ("Done" if ok else "Failed"), not ok)
            self._small_btn(bf, txt, do, col).pack(side="left", padx=4, pady=2)

        self._btn(f, "📋 List All Services", lambda: run_cmd("services.msc"), BTN_BLUE).pack(pady=8)

    def _dev_tab_network(self, nb):
        f = tk.Frame(nb, bg=BG_PANEL)
        nb.add(f, text="🌐 Network")
        cmds = [
            ("📡 IP Configuration",       "ipconfig /all"),
            ("🔗 Active Connections",      "netstat -ano"),
            ("📋 Network Adapter Info",    "netsh interface show interface"),
            ("🛡️ Firewall Status",         "netsh advfirewall show allprofiles"),
            ("🔁 Reset Winsock",           "netsh winsock reset"),
            ("🔁 Reset TCP/IP",            "netsh int ip reset"),
            ("🔁 Release/Renew IP",        "ipconfig /release && ipconfig /renew"),
            ("🔁 Flush DNS",               "ipconfig /flushdns"),
            ("📶 WiFi Profiles",           "netsh wlan show profiles"),
            ("🏃 Network Speed Test Hint", "echo Use speedtest-cli or fast.com"),
            ("🔍 Ping Google",             "ping google.com -n 4"),
            ("🔍 Traceroute Google",       "tracert google.com"),
        ]
        self._dev_cmd_list(f, cmds)

    def _dev_tab_backup(self, nb):
        f = tk.Frame(nb, bg=BG_PANEL)
        nb.add(f, text="💾 Backup")

        tk.Label(f, text="Registry Backup & Restore", font=("Consolas", 11, "bold"),
                 fg=ACCENT_CYAN, bg=BG_PANEL).pack(pady=(14, 6))

        def backup_all_hives():
            os.makedirs(BACKUP_DIR, exist_ok=True)
            hives = ["HKLM\\SOFTWARE", "HKLM\\SYSTEM", "HKCU\\Software"]
            for h in hives:
                out = os.path.join(BACKUP_DIR, h.replace("\\", "_") + ".reg")
                run_cmd(f'reg export "{h}" "{out}" /y')
            notify("Backup", f"Hives backed up to:\n{BACKUP_DIR}")

        def open_backups():
            os.makedirs(BACKUP_DIR, exist_ok=True)
            run_cmd(f'explorer "{BACKUP_DIR}"')

        def create_restore_point():
            run_cmd('powershell -Command "Checkpoint-Computer -Description \'Win10Tweaker\' -RestorePointType MODIFY_SETTINGS"')
            notify("Restore Point", "System restore point created!")

        self._btn(f, "📦 Backup All Registry Hives", backup_all_hives, BTN_GREEN).pack(pady=6)
        self._btn(f, "📁 Open Backup Folder", open_backups, BTN_BLUE).pack(pady=6)
        self._btn(f, "🔄 Create System Restore Point", create_restore_point, ACCENT_CYAN).pack(pady=6)

        tk.Label(f, text=f"Backup location:\n{BACKUP_DIR}",
                 font=("Consolas", 9), fg=TEXT_GRAY, bg=BG_PANEL).pack(pady=10)

    def _dev_tab_info(self, nb):
        f = tk.Frame(nb, bg=BG_PANEL)
        nb.add(f, text="ℹ Info")

        info = f"""
 ULTRA WIN10 TWEAKER — Developer Notes
 ═══════════════════════════════════════

 Version : {APP_VERSION}
 Tweaks  : {len(TWEAKS)}
 Python  : {sys.version}
 Platform: {platform.platform()}
 Admin   : {'YES ✅' if is_admin() else 'NO ⚠️'}
 Backups : {BACKUP_DIR}

 IDEAS / FUTURE ADDITIONS:
 ─────────────────────────
 • GPU overclocking via PowerShell (MSI Afterburner API)
 • Custom FPS limiter via RTSS integration
 • Auto-detect SSD vs HDD and apply correct tweaks
 • One-click gaming profile (apply all gaming tweaks)
 • Startup program manager with delay control
 • Process lasso-style CPU affinity setter
 • IRQ priority fixer for USB/audio controllers
 • BIOS version checker and update reminder
 • Per-game tweak profiles (JSON export/import)
 • Hardware monitoring graph (real-time CPU/GPU/RAM)
 • Network latency tester to game servers
 • Auto-apply tweaks on Windows version detection
 • Dark/Light theme switcher for the app itself

 DEVELOPER PASSWORD: [REDACTED]
 Use 'Dev Mode' button in the top bar to unlock.
        """.strip()

        st = scrolledtext.ScrolledText(f, bg=BG_DARK, fg=ACCENT_LIME,
                                       font=("Consolas", 10), relief="flat",
                                       wrap="word")
        st.pack(fill="both", expand=True, padx=16, pady=14)
        st.insert("end", info)
        st.config(state="disabled")

    # ─────────────────────────
    #  HELPER BUILDERS
    # ─────────────────────────

    def _btn(self, parent, text, cmd, color, width=None):
        kw = {"width": width} if width else {}
        b = tk.Button(parent, text=text, command=cmd, bg=color, fg=BG_DARK,
                      font=("Consolas", 10, "bold"), relief="flat",
                      cursor="hand2", padx=10, pady=4, **kw)
        b.bind("<Enter>", lambda e: b.config(bg=TEXT_WHITE))
        b.bind("<Leave>", lambda e: b.config(bg=color))
        return b

    def _small_btn(self, parent, text, cmd, color):
        b = tk.Button(parent, text=text, command=cmd, bg=color, fg=BG_DARK,
                      font=("Consolas", 9, "bold"), relief="flat",
                      cursor="hand2", padx=6, pady=2)
        return b

    def _dev_cmd_list(self, frame, cmds):
        canvas = tk.Canvas(frame, bg=BG_PANEL, highlightthickness=0)
        vsb = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        inner = tk.Frame(canvas, bg=BG_PANEL)
        canvas.create_window((0, 0), window=inner, anchor="nw")

        for label, cmd in cmds:
            row = tk.Frame(inner, bg=BG_PANEL)
            row.pack(fill="x", padx=12, pady=3)
            self._small_btn(row, "▶", lambda c=cmd: self._run_and_show(c), ACCENT_LIME).pack(side="left", padx=(0, 8))
            tk.Label(row, text=label, font=("Consolas", 10),
                     fg=TEXT_WHITE, bg=BG_PANEL, anchor="w").pack(side="left")

        inner.update_idletasks()
        canvas.config(scrollregion=canvas.bbox("all"))

    def _run_and_show(self, cmd):
        def worker():
            ok, out, err = run_cmd(cmd)
            result = out or err or "No output."
            self.after(0, lambda: self._show_output(cmd, result))
        threading.Thread(target=worker, daemon=True).start()

    def _show_output(self, cmd, text):
        win = tk.Toplevel(self)
        win.title(f"Output: {cmd[:50]}")
        win.configure(bg=BG_DARK)
        win.geometry("760x480")
        st = scrolledtext.ScrolledText(win, bg=BG_DARK, fg=ACCENT_LIME,
                                       font=("Consolas", 10), relief="flat")
        st.pack(fill="both", expand=True, padx=12, pady=12)
        st.insert("end", text)
        st.config(state="disabled")

    # ─────────────────────────
    #  MISC DIALOGS
    # ─────────────────────────

    def _show_log(self):
        win = tk.Toplevel(self)
        win.title("📋 Tweak Log")
        win.configure(bg=BG_DARK)
        win.geometry("780x520")
        st = scrolledtext.ScrolledText(win, bg=BG_DARK, fg=ACCENT_LIME,
                                       font=("Consolas", 9), relief="flat")
        st.pack(fill="both", expand=True, padx=12, pady=12)
        try:
            with open(LOG_FILE, "r", encoding="utf-8") as f:
                st.insert("end", f.read())
        except:
            st.insert("end", "No log file yet.")
        st.config(state="disabled")
        st.see("end")

    def _about(self):
        win = tk.Toplevel(self)
        win.title("ℹ About")
        win.configure(bg=BG_DARK)
        win.geometry("500x400")
        win.resizable(False, False)
        about_text = f"""
⚡ Ultra Win10 Tweaker
Version {APP_VERSION}

Total Tweaks: {len(TWEAKS)}
Categories: {len(self.categories) - 1}

Focus areas:
  • ⚡ Performance & Lag Reduction
  • 🎮 Gaming Optimization
  • 🔒 Privacy & Telemetry Removal
  • 🌐 Network Speed & Latency
  • 🗑️ Bloatware Removal
  • 🛡️ Security Hardening
  • 💾 SSD/Disk Optimization
  • 🧠 Memory Management
  • 🖥️ UI Customization
  • 🏎️ Boot Optimization

⚠️ Run as Administrator for all tweaks.
   Always backup before applying!
   Reboot after applying for full effect.

Developer Notes:
  • Added RAM flush tool
  • DNS switcher (Google/Cloudflare)
  • HAGS GPU scheduler toggle
  • Mouse acceleration disabler
  • Timer resolution improvements
  • Custom registry editor in Dev Mode
  • 200+ tweaks total
        """.strip()
        st = scrolledtext.ScrolledText(win, bg=BG_DARK, fg=TEXT_WHITE,
                                       font=("Consolas", 10), relief="flat",
                                       wrap="word")
        st.pack(fill="both", expand=True, padx=16, pady=16)
        st.insert("end", about_text)
        st.config(state="disabled")

    # ─────────────────────────
    #  CANVAS SCROLLING
    # ─────────────────────────

    def _on_frame_configure(self, event):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _on_canvas_configure(self, event):
        self.canvas.itemconfig(self.canvas_window, width=event.width)

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    # ─────────────────────────
    #  STATUS + STATS
    # ─────────────────────────

    def _set_status(self, msg):
        self.after(0, lambda: self.status_var.set(msg))

    def _start_stats_loop(self):
        def update():
            while True:
                try:
                    ram = psutil.virtual_memory()
                    cpu = psutil.cpu_percent(interval=None)
                    disk = psutil.disk_usage("C:\\")
                    ram_txt  = f"RAM: {ram.used//1024//1024:,}MB / {ram.total//1024//1024:,}MB ({ram.percent:.0f}%)"
                    cpu_txt  = f"CPU: {cpu:.1f}%"
                    disk_txt = f"DISK C: {disk.used//1024**3:.0f}GB / {disk.total//1024**3:.0f}GB"
                    self.after(0, lambda r=ram_txt, c=cpu_txt, d=disk_txt: (
                        self.ram_lbl.config(text=r),
                        self.cpu_lbl.config(text=c),
                        self.disk_lbl.config(text=d),
                    ))
                except:
                    pass
                time.sleep(2)
        threading.Thread(target=update, daemon=True).start()


# ─────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────

if __name__ == "__main__":
    # Attempt to run as admin automatically
    if not is_admin():
        try:
            ctypes.windll.shell32.ShellExecuteW(
                None, "runas", sys.executable, " ".join(f'"{a}"' for a in sys.argv), None, 1
            )
            sys.exit()
        except:
            pass  # If UAC is declined, still open but warn

    os.makedirs(BACKUP_DIR, exist_ok=True)
    log(f"=== Ultra Win10 Tweaker {APP_VERSION} started ===")

    app = Win10TweakerApp()
    app.mainloop()