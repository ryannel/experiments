#!/usr/bin/env python3
"""Start the project's Blender only when macOS exposes its Metal device."""
import ctypes
import os
import sys

def main():
    if sys.platform == "darwin":
        metal = ctypes.CDLL("/System/Library/Frameworks/Metal.framework/Metal")
        default_device = metal.MTLCreateSystemDefaultDevice
        default_device.argtypes = []
        default_device.restype = ctypes.c_void_p
        if not default_device():
            print("Blender was not started. This process has no default Metal device. "
                  "Run the same command from a GPU-enabled macOS session.", file=sys.stderr)
            return 69
    if sys.argv[1:] == ["--check-device"]:
        return 0
    executable = os.environ.get("BLENDER") or "blender"
    os.execvp(executable, [executable, *sys.argv[1:]])

if __name__ == "__main__":
    sys.exit(main())
