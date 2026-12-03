#!/usr/bin/env python3
"""Wake the Q6A DSI panel from a physical touch at the GDM login screen."""

import argparse
import os
from pathlib import Path
import pwd
import select
import struct
import subprocess
import sys
import time


TOUCH = Path("/dev/input/by-path/platform-a94000.i2c-event")
INPUT_EVENT = struct.Struct("@llHHi")
DISPLAY = "org.gnome.Mutter.DisplayConfig"
DISPLAY_PATH = "/org/gnome/Mutter/DisplayConfig"


def command(*args, **identity):
    return subprocess.check_output(args, timeout=6, text=True, **identity).strip()


def active_greeter():
    session = command("/usr/bin/loginctl", "show-seat", "seat0", "-p", "ActiveSession", "--value")
    if not session:
        return None
    fields = dict(line.split("=", 1) for line in command(
        "/usr/bin/loginctl", "show-session", session, "-p", "Class", "-p", "Type", "-p", "User"
    ).splitlines())
    if fields["Class"] != "greeter" or fields["Type"] != "wayland":
        return None
    return pwd.getpwuid(int(fields["User"]))


def greeter_bus(user):
    for pid in Path("/proc").iterdir():
        if not pid.name.isdecimal():
            continue
        try:
            if pid.stat().st_uid != user.pw_uid or (pid / "comm").read_text().strip() != "gnome-shell":
                continue
            for entry in (pid / "environ").read_bytes().split(b"\0"):
                if entry.startswith(b"DBUS_SESSION_BUS_ADDRESS=unix:"):
                    return entry.split(b"=", 1)[1].decode()
        except (FileNotFoundError, ProcessLookupError, PermissionError):
            continue
    raise RuntimeError("The active GDM shell has no local session bus")


def set_panel_power(user, mode):
    command(
        "/usr/bin/gdbus", "call", "--address", greeter_bus(user), "--timeout", "4",
        "--dest", DISPLAY, "--object-path", DISPLAY_PATH, "--method",
        "org.freedesktop.DBus.Properties.Set", DISPLAY, "PowerSaveMode", f"<int32 {mode}>",
        user=user.pw_uid, group=user.pw_gid, extra_groups=[],
    )


def panel_state():
    displays = [path for path in Path("/sys/class/drm").glob("card*-DSI-*")
                if (path / "status").read_text().strip() == "connected"]
    if len(displays) != 1:
        raise RuntimeError("Expected one connected DSI panel")
    return displays[0] / "dpms"


def touch_node():
    event = Path("/sys/class/input") / TOUCH.resolve(strict=True).name
    if "/13-0038/input/" not in str(event.resolve(strict=True)) or (
        "ft5x06" not in (event / "device/name").read_text().lower()
    ):
        raise RuntimeError("The Q6A input device is not the TFT50 touchscreen")
    return TOUCH


def touch_pressed(data):
    for _, _, kind, code, value in INPUT_EVENT.iter_unpack(data):
        if (kind == 1 and code == 330 and value == 1) or (kind == 3 and code == 57 and value >= 0):
            return True
    return False


def watch(dpms, node):
    while True:
        if dpms.read_text().strip() != "Off" or not active_greeter():
            time.sleep(0.5)
            continue
        fd = os.open(node, os.O_RDONLY | os.O_NONBLOCK | os.O_CLOEXEC)
        try:
            while dpms.read_text().strip() == "Off":
                if not select.select([fd], [], [], 0.5)[0]:
                    continue
                data = os.read(fd, INPUT_EVENT.size * 64)
                if not data:
                    raise RuntimeError("Touchscreen disconnected")
                if not touch_pressed(data):
                    continue
                user = active_greeter()
                if user and dpms.read_text().strip() == "Off":
                    set_panel_power(user, 0)
                    print("TFT50 wake requested after a tap at the GDM login screen.", flush=True)
                break
        finally:
            os.close(fd)
        time.sleep(0.5)


def wait_for_state(dpms, state, timeout):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if dpms.read_text().strip() == state:
            return True
        time.sleep(0.1)
    return False


def verify(dpms):
    user = active_greeter()
    if not user:
        raise RuntimeError("Return to the GDM login screen to verify touch wake")
    try:
        set_panel_power(user, 3)
        if not wait_for_state(dpms, "Off", 5):
            raise RuntimeError("Mutter did not blank the DSI panel")
        print("TAP THE DARK SCREEN NOW (25 seconds).", flush=True)
        if not wait_for_state(dpms, "On", 25):
            raise RuntimeError("The display stayed off after the tap test")
        print("PASS: the DSI panel returned to On.", flush=True)
    finally:
        if dpms.read_text().strip() == "Off" and active_greeter() == user:
            set_panel_power(user, 0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true", help="Blank the greeter briefly and verify wake")
    args = parser.parse_args()
    dpms = panel_state()
    if args.verify:
        verify(dpms)
    else:
        watch(dpms, touch_node())


if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError, subprocess.SubprocessError) as error:
        sys.exit(str(error))
