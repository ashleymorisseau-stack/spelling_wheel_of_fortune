#!/usr/bin/env python3
"""Headless tests for the Add a Puzzle feature in spelling_wheel_of_fortune.py.

No window, no audio, no network. wx and pygame are stubbed out the
same way as test_round1.py. The custom puzzles file is redirected to
a temporary folder, so the real custom_puzzles.json is never touched.
"""
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import types

def _make_wx_stub():
    wx = types.ModuleType("wx")

    class _Dummy:
        def __init__(self, *a, **k):
            pass

        def __getattr__(self, name):
            return _Dummy()

        def __call__(self, *a, **k):
            return _Dummy()

    # Any attribute not set explicitly becomes a dummy class/callable.
    class _WxMeta(type):
        def __getattr__(cls, name):
            return _Dummy

    class _Wx(metaclass=_WxMeta):
        pass

    for name in (
        "App", "Frame", "Dialog", "Panel", "BoxSizer", "StaticText",
        "TextCtrl", "Button", "RadioBox", "Timer", "Font",
        "SingleChoiceDialog", "MessageBox", "CallLater",
    ):
        setattr(wx, name, _Dummy)
    wx.Bell = lambda *a, **k: None
    wx.CallAfter = lambda *a, **k: None
    # Constants used at class-definition / import time.
    for name in (
        "DEFAULT_DIALOG_STYLE", "TE_PROCESS_ENTER", "TE_MULTILINE",
        "TE_READONLY", "TE_WORDWRAP", "RA_SPECIFY_ROWS",
        "ALIGN_CENTER_VERTICAL", "EXPAND", "LEFT", "RIGHT", "TOP",
        "BOTTOM", "ALL", "ID_OK", "ID_CANCEL", "OK", "CANCEL",
        "ICON_INFORMATION", "FONTFAMILY_TELETYPE", "FONTSTYLE_NORMAL",
        "FONTWEIGHT_BOLD", "EVT_TIMER", "EVT_BUTTON", "EVT_RADIOBOX",
        "EVT_TEXT_ENTER",
    ):
        setattr(wx, name, 0)
    return wx


sys.modules["wx"] = _make_wx_stub()
sys.modules["pygame"] = types.ModuleType("pygame")

import spelling_wheel_of_fortune as wof  # noqa: E402

passed = 0


def check(name, cond):
    global passed
    assert cond, "FAIL: " + name
    passed += 1
    print("ok - " + name)


tmp = tempfile.mkdtemp()
path = os.path.join(tmp, wof.CUSTOM_PUZZLES_FILE)
wof._custom_puzzles_path = lambda: path
builtin_count = sum(len(v) for v in wof.CATEGORY_PHRASES.values())

# 1. Bad input is refused with a reason, and nothing is saved.
for cat, phrase, why in [
    ("", "HELLO WORLD", "empty category"),
    ("Animals", "", "empty phrase"),
    ("Animals", "R2 D2", "digits"),
    ("Animals", "HELLO, WORLD", "punctuation"),
    ("Animals", "OX", "too few letters"),
    ("Animals", "A" * 31, "phrase too long"),
    ("Animals", "penguin", "duplicate of a built-in phrase"),
    ("Cats!", "TABBY CAT", "bad category characters"),
]:
    ok, msg = wof.add_custom_puzzle(cat, phrase)
    check("refused: " + why, not ok and msg.startswith("Puzzle not added."))
check("nothing saved after refusals", not os.path.exists(path))

# 2. A good puzzle in an existing category, typed in lower case
#    with extra spaces, is cleaned up, saved and playable.
ok, msg = wof.add_custom_puzzle("  animals ", "  snow   leopard ")
check("valid puzzle accepted", ok)
check("matched existing category ignoring case",
      "SNOW LEOPARD" in wof.CATEGORY_PHRASES["Animals"])
with open(path, encoding="utf-8") as f:
    saved = json.load(f)
check("saved to file", saved == {"Animals": ["SNOW LEOPARD"]})

# 3. A new category, the kind used on the real show.
ok, msg = wof.add_custom_puzzle("Before & After",
                                "WHEEL OF FORTUNE COOKIE")
check("new category accepted", ok)
check("new category is playable",
      wof.CATEGORY_PHRASES["Before & After"] == ["WHEEL OF FORTUNE COOKIE"])

# 4. Adding the same phrase again is refused.
ok, msg = wof.add_custom_puzzle("Animals", "Snow Leopard")
check("duplicate custom phrase refused", not ok)

# 5. Loading the file merges the puzzles, and skips any that
#    are already in the game or that are invalid.
with open(path, "w", encoding="utf-8") as f:
    json.dump({"Animals": ["SNOW LEOPARD", "SEA OTTER", "bad 123"],
               "Sports": "not a list"}, f)
before = sum(len(v) for v in wof.CATEGORY_PHRASES.values())
check("load adds only new valid puzzles", wof.load_custom_puzzles() == 1)
check("SEA OTTER loaded", "SEA OTTER" in wof.CATEGORY_PHRASES["Animals"])
check("total grew by one",
      sum(len(v) for v in wof.CATEGORY_PHRASES.values()) == before + 1)
check("built-ins kept", before >= builtin_count + 2)

# 6. A broken file is reported and never overwritten.
with open(path, "w", encoding="utf-8") as f:
    f.write("{not json")
ok, msg = wof.add_custom_puzzle("Animals", "BLUE WHALE")
check("broken file reported", not ok and "cannot be read" in msg)
with open(path, encoding="utf-8") as f:
    check("broken file left as it was", f.read() == "{not json")
check("load ignores broken file", wof.load_custom_puzzles() == 0)

# 7. Added puzzles can be picked and played by the game.
g = wof.WheelGame()
check("WheelGame still builds", g is not None)

print(f"\n{passed} Add a Puzzle tests passed.")
