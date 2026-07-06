"""
main.py
=======
Entry point for the Smart E-Waste Segregation System.

Run from VS Code (or a terminal) with:

    python main.py

This file only creates the themed window and launches the GUI controller
defined in gui.py. All real logic lives in the other modules.

Note on the window:
    We build the GUI on a plain `tkinter.Tk()` root and then apply the
    ttkbootstrap theme with `ttkb.Style(...)`. This is done instead of using
    `ttkb.Window(...)` because `ttkb.Window` loads a PNG application icon, and
    the older Tk that ships with Apple's system Python 3.9 cannot read PNG
    images (it raises "couldn't recognize image data"). The Style-based
    approach gives the exact same modern look and works on every Tk version.
"""

import sys


def _fail(message: str) -> None:
    """Print a friendly message and exit when a dependency is missing."""
    print("=" * 64)
    print("Smart E-Waste Segregation System could not start.")
    print(message)
    print("Install the requirements with:")
    print("    pip install -r requirements.txt")
    print("=" * 64)
    sys.exit(1)


def main() -> None:
    # Import here so a missing dependency produces a clear message
    # instead of a raw traceback.
    try:
        import tkinter as tk
    except ImportError:
        _fail("Missing dependency: tkinter (on Linux run: sudo apt install python3-tk)")
    try:
        import ttkbootstrap as ttkb
    except ImportError:
        _fail("Missing dependency: ttkbootstrap")
    try:
        import matplotlib  # noqa: F401
    except ImportError:
        _fail("Missing dependency: matplotlib")

    from gui import EWasteApp

    # Create a plain Tk window, then theme it with ttkbootstrap.
    # "litera" is a clean, light, professional theme. Try also:
    # "flatly", "cosmo", "minty", "darkly", "superhero" (dark).
    root = tk.Tk()
    ttkb.Style(theme="litera")

    EWasteApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()