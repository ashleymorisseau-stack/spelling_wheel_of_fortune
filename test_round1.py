#!/usr/bin/env python3
"""Headless logic tests for Round 1 of spelling_wheel_of_fortune.py.

No audio playback, no window, no network. wx and pygame are
stubbed out before import, so only the pure game logic
(WheelGame, describe_board, WHEEL_SPACES, INTRO_STEPS)
is exercised.
"""
import sys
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

import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import spelling_wheel_of_fortune as wof  # noqa: E402

passed = 0


def check(name, cond):
    global passed
    assert cond, "FAIL: " + name
    passed += 1
    print("ok - " + name)


# 1. Intro order: chant, theme, announcer, clapping, Pat.
#    The announcer speaks while the theme plays, then the
#    audience claps, as in the real show's opening.
steps = [f for _d, f in wof.INTRO_STEPS]
check("intro order is chant/theme/announcer/clapping/Pat",
      steps == ["chant.mp3", "Theme Song 30 Seconds.mp3",
                "Announcer Opening.mp3", "Clapping.mp3",
                "Host Pat Sajak Welcome.mp3"])

# 2. Round 1 wheel values: 24 wedges, mostly $500-$900, top $2,500.
dollars = [s for s in wof.WHEEL_SPACES if isinstance(s, int)]
specials = [s for s in wof.WHEEL_SPACES if isinstance(s, str)]
check("wheel has 24 wedges", len(wof.WHEEL_SPACES) == 24)
check("wheel has 22 dollar wedges", len(dollars) == 22)
check("wheel top value is $2,500", max(dollars) == 2500)
check("wheel dollars are $500-$900 except the $2,500 top",
      all(500 <= d <= 900 or d == 2500 for d in dollars))
check("wheel has BANKRUPT and BANKRUPTCY",
      set(specials) == {"BANKRUPT", "BANKRUPTCY"})

# 3. Toss-up winner starts Round 1, as Round 1.
g = wof.WheelGame()
g.start_game(["Ashley", "Player 2", "Player 3"])
check("game starts in toss-up", g.tossup_active)
check("no round before toss-up ends", g.round_number == 0)
# Solve the toss-up as player 1 (index 1).
assert g.solve_tossup(g.tossup_phrase, 1)
check("toss-up winner gets $1,000", g.players[1]["bank"] == 1000)
g.start_main_phrase()
check("Round 1 starts after toss-up", g.round_number == 1)
check("Round 1 is not over at start", not g.round_over)
check("toss-up winner starts Round 1", g.current == 1)
check("Round 1 phrase is set", bool(g.phrase))
check("Round 1 state is not_spun", g.state() == "not_spun")

# 4. Spin works in Round 1, values are Round 1 values. Real
# show: the spin pays nothing yet; it waits for the consonant.
bank_before = g.players[1]["bank"]
kind, value = g.spin()
check("spin returns dollars or special", kind in ("dollars", "special"))
if kind == "dollars":
    check("spin dollar value is a Round 1 wedge",
          value in dollars)
    check("spin pays nothing until the consonant call",
          g.players[1]["bank"] == bank_before)
    check("spin value waits for its consonant call",
          g.spin_value == value)
    check("state is spun while the call waits", g.state() == "spun")
    check("spin refused while the call waits",
          g.spin() == ("none", 0))
    check("vowel refused while the call waits",
          g.buy_vowel("A") is None)
else:
    check("special spin wipes the bank",
          g.players[1]["bank"] == 0)
    check("special spin forces a pass", g.must_pass)
    g.pass_turn()
    check("pass moves to next player", g.current == 2)
g.current = 1
g.must_pass = False
g.spun = False
g.spin_value = 0


def _force_spin(game, wedge):
    """Force the next spin to land on one wedge."""
    orig = wof.random.choice
    wof.random.choice = lambda seq: wedge
    try:
        return game.spin()
    finally:
        wof.random.choice = orig


present_consonant = next(ch for ch in g.phrase
                         if ch != " " and ch not in wof.VOWELS)
absent_consonant = next(ch for ch in "BCDFGHJKLMNPQRSTVWXYZ"
                        if ch not in g.phrase)

# 5. Real-show prices: a consonant needs a spin, a vowel is $250.
g.players[g.current]["bank"] = 200
check("consonant refused with no spin waiting",
      g.buy_consonant(present_consonant) is None)
check("vowel refused under $250",
      g.buy_vowel("A") is None)
check("bank unchanged after refused letters",
      g.players[g.current]["bank"] == 200)

# 6. Spin $600, call a consonant that is there: free, and it
# pays $600 for each time it appears. Then spin again.
g.players[g.current]["bank"] = 0
_force_spin(g, 600)
hidden = sum(1 for ch, rev in zip(g.phrase, g.positions_revealed)
             if ch == present_consonant and not rev)
count = g.buy_consonant(present_consonant)
check("present consonant reveals every copy", count == hidden)
check("consonant call pays the spin value per letter",
      g.players[g.current]["bank"] == 600 * count)
check("consonant call ends the spin", g.spin_value == 0)
check("after a good call, the turn goes on", not g.must_pass)
check("after a good call, state is back to not_spun",
      g.state() == "not_spun")

# 7. A consonant already called loses the turn, pays nothing.
bank_before = g.players[g.current]["bank"]
_force_spin(g, 900)
check("already-called consonant reveals none",
      g.buy_consonant(present_consonant) == 0)
check("already-called consonant is flagged",
      g.last_call_repeated)
check("already-called consonant loses the turn", g.must_pass)
check("already-called consonant pays nothing",
      g.players[g.current]["bank"] == bank_before)
g.pass_turn()
g.current = 1

# 8. A consonant that is not there loses the turn, pays nothing.
bank_before = g.players[g.current]["bank"]
_force_spin(g, 700)
check("absent consonant reveals none",
      g.buy_consonant(absent_consonant) == 0)
check("absent consonant loses the turn", g.must_pass)
check("absent consonant pays nothing",
      g.players[g.current]["bank"] == bank_before)
check("spin refused once the turn is lost", g.spin() == ("none", 0))
g.pass_turn()
g.current = 1

# 9. Vowels cost $250 and need no spin; a missing vowel still
# costs $250 and loses the turn.
g.players[g.current]["bank"] = 1000
absent_vowel = next((v for v in "AEIOU" if v not in g.phrase), None)
present_vowel = next((v for v in "AEIOU"
                      if v in g.phrase and v not in g.letters_on_board),
                     None)
if present_vowel is not None:
    check("present vowel reveals at least one",
          g.buy_vowel(present_vowel) >= 1)
    check("vowel costs $250", g.players[g.current]["bank"] == 750)
    check("good vowel keeps the turn", not g.must_pass)
if absent_vowel is not None:
    before = g.players[g.current]["bank"]
    check("absent vowel reveals none", g.buy_vowel(absent_vowel) == 0)
    check("absent vowel still costs $250",
          g.players[g.current]["bank"] == before - 250)
    check("absent vowel loses the turn", g.must_pass)
    g.pass_turn()
    g.current = 1

# 7. Pat's board text never contains hidden letters.
speech = wof.describe_board(g.category, g.phrase,
                            g.positions_revealed)
check("board speech never gives the full phrase away",
      g.phrase not in speech)
check("board speech marks hidden letters as blank",
      "blank" in speech)

# 8. Solving ends Round 1 cleanly, not the whole game.
assert g.attempt_solve(g.phrase)
check("solving sets round_over", g.round_over)
check("solving sets round_winner", g.round_winner == g.current)
check("solving Round 1 does NOT set game_over", not g.game_over)
check("state after Round 1 solve is round_over",
      g.state() == "round_over")

# 9. Nothing changes after Round 1 is over.
bank_after = g.players[g.current]["bank"]
check("spin refused after Round 1", g.spin() == ("none", 0))
check("buy refused after Round 1",
      g.buy_consonant("Z") is None)
check("solve refused after Round 1",
      not g.attempt_solve(g.phrase))
check("bank unchanged after Round 1",
      g.players[g.current]["bank"] == bank_after)
g.pass_turn()
check("pass does nothing after Round 1", g.current == g.round_winner)

print(f"\n{passed} Round 1 logic tests passed.")
