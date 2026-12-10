#!/usr/bin/env python3
"""
NVDA-Friendly Spelling Wheel of Fortune -- wxPython GUI version.

Run it with:
    python3 spelling_wheel_of_fortune.py
or, on Windows, double-click run_wheel.bat.

This is a full Wheel of Fortune game designed for audio and screen-reader
use. It follows the same NVDA-first design as spelling_test.py:

- Only native wx controls: radio box, buttons, text boxes, static text.
  No custom-drawn controls, no image-only buttons, no colour-only feedback.
- Every control has a visible label and an accessible name (SetName).
- Controls are created in logical tab order.
- All feedback is plain text in the feedback area. Sound effects are
  extra only; everything they say is also written as text.
- Focus moves only to the next sensible place (Spin, Pass Turn, New
  Game). Focus is never stolen while you are typing, and the program
  never auto-advances: after a Bankrupt, a Bankruptcy or a wrong
  solve you must press Give Up to pass the turn yourself.
- Sounds are generated programmatically (no audio files needed),
  except for one: the theme song. When the window opens, the
  30-second theme song in Sounds/Theme Song 30 Seconds.mp3 plays
  once (a trim taken from the start of Sounds/Theme Song.mp3,
  which is about 3 minutes 5 seconds and is kept untouched).
  It plays in the background and never blocks the window, never
  steals focus, and never auto-advances the game. If pygame or
  the file is missing, the game just starts silently.
  The game sounds are: tick-tick-tick while the wheel spins and slows, a cash jingle for a
  money amount, a sad slide for Bankrupt/Bankruptcy, a ding for a
  letter found, a low boop for a letter not found, and a fanfare for
  a win. If pygame is not installed, the program falls back to the
  system beep (the spin ticks stay silent).
  Intro order, when the window opens, exactly like the
  real Wheel of Fortune show opens: the audience chant
  first (the audience chants "WHEEL... FORTUNE!"), then
  the theme song starts, then the announcer's opening line
  while the theme plays, then the audience clapping, then
  the host Pat Sajak says welcome, then the game waits for
  Start Game. This is the order the real show opens in, as
  in the opening of the very first Wheel of Fortune
  (September 19, 1983): audience chant, then the theme
  song, then the announcer, then applause, then the host.
  The audience chant is Sounds/chant.mp3 (3.4 seconds).
  The game does NOT auto-start after the intro; Ashley, the
  contestant, presses Start Game herself.
  The Next Scene Groove was removed at Ashley's request
  and does not play anywhere in the game. The real show's
  next-scene sound, Sounds/Next scene.mp3, plays after
  Rounds 1 to 4 are solved, once End Credits is done. Buying a vowel plays a soft bell, then a
  cash-register cha-ching. A vowel costs $100; a consonant
  costs $250. Solving plays Sounds/Solve Music.mp3
  (23 seconds) when the Solve the Phrase dialog opens.
  Sounds/Puzzle.mp3 (1.6 seconds) plays when the puzzle
  is in play: once when Start Game puts the puzzle board
  up, as the cue that the puzzle is up for play. It is
  not used for solving (that is Solve Music). Spinning the wheel
  plays Sounds/wheel.mp3 (6.49 seconds, the same length
  as the ~6.5 second spin) when Spin the Wheel is pressed;
  the generated tick sounds are kept only as a fallback
  if that file fails to play. Sounds/Wheel2.mp3 is in
  Sounds/ but is not wired to anything here; it is an
  alternate wheel sound, and no use for it is guessed.
  File sounds (clapping, chant, announcer, host, next scene,
  buy-a-vowel, solve music, puzzle, wheel) are played as
  WAV files when a WAV copy sits
  next to the MP3 in Sounds/ (for example Clapping.wav next
  to Clapping.mp3). WAV is the format pygame.mixer.Sound
  supports reliably on Windows; MP3 through mixer.Sound is
  only supported on some pygame builds, while MP3 through
  mixer.music (the theme) works. That split is why Ashley
  heard the theme but not the clapping or announcer: the
  theme uses mixer.music, the others used mixer.Sound with
  MP3s, and a failed Sound load was swallowed silently.
  The game now tries the WAV first, then the MP3, and if a
  sound still fails it says so in the feedback area instead
  of staying silent about it.
  The Solve the Phrase dialog shows the category and the
  board (revealed letters, underscores for hidden letters)
  and has a "Hear the board" button. That button first tries
  Pat Sajak's Fish Audio voice: it sends the board text to
  Fish Audio and plays Pat reading it. That needs a Fish
  Audio key, read only from a local file called
  fish_audio_key.txt in the game folder, or from the
  FISH_AUDIO_API_KEY environment variable. The key is never
  written into the game, never logged, and never pushed to
  GitHub (fish_audio_key.txt is in .gitignore). If the key
  file is missing, or there is no internet, or Fish Audio
  does not answer, the button falls back to the built-in
  Windows voice (System.Speech, no API key, no network),
  and says so in the feedback area. The board reading never
  says the hidden letters, so it never gives the answer away.
  Both Fish Audio voices are used in the game, like the
  real show: the announcer opens the game (the toss-up)
  and declares the winner, and Pat Sajak announces every
  spin result out loud ("You got 750 dollars.",
  "BANKRUPT!"), then reads the board. The announcer voice
  id is in Sounds/"Charlie Sheen Refference Id.txt", the
  Pat Sajak voice id is in Sounds/"Pat Sajak Reference
  Id.txt". When Fish Audio is not available (no key file,
  no internet, no sound), the Windows voice says the same
  lines, in the same order, and the feedback area says so.

How to play (classic rules, simplified for audio):
- 1 to 3 players. Start Game begins with Toss-Up 1 for
  $1,000, then Toss-Up 2 for $1,000: letters appear one at
  a time, buzz in when you know it, type the whole phrase.
  A correct toss-up wins $1,000. A wrong toss-up locks that
  player out of that toss-up only. The winner of Toss-Up 2
  starts Round 1 (if nobody solves Toss-Up 2, the Toss-Up 1
  winner starts Round 1, or player 1 if nobody solved
  either toss-up).
- Then Round 1 begins: a category and a phrase are chosen.
  Round 1 is a proper separate round (round_number = 1,
  round_over, round_winner). It starts with the toss-up
  winner. Solving the phrase ends Round 1 cleanly; it does
  NOT end the whole game. Round 2 then begins, as below.
  Pat reads the board out loud automatically whenever it
  changes, so you do not have to ask him. The Hear the Board
  button is still there if you want him to read it again.
- Then Round 2 begins: a fresh category and phrase, started
  by the Round 1 winner. Round 2 is a proper separate round
  (round_number = 2, round_over, round_winner). Its wheel
  is mostly $500 to $900 with a top wedge of $3,500, and it
  adds two Mystery wedges: one hides $10,000, one hides
  Bankrupt. Land on a Mystery wedge and guess a correct
  letter (that guess is free), and you can take $1,000 for
  each time the letter appears, or turn the wedge over to
  reveal what is underneath. Solving the phrase ends Round 2
  cleanly; it does NOT end the whole game. Round 3 then
  begins, then Round 4, then the Bonus Round, in that order.
  Between Round 3 and Round 4 is the Triple Toss-Up: three
  quick toss-ups in a row, each $2,000, same buzz-in /
  reveal / lockout rules. The winner of the third Triple
  Toss-Up starts Round 4 (if nobody solves a Triple
  Toss-Up, play moves to the next one; if nobody solves
  the third, Round 4 starts with the Round 3 winner).
  Round 2 spins play Sounds/Wheel2.mp3 (in Sounds/ on
  GitHub, 155,708 bytes; there is no WAV copy of it, so
  it plays through mixer.Sound as an MP3, with the
  generated ticks as fallback if that fails). Clock1.mp3
  and Clock2.mp3 are also in Sounds/ on GitHub, but they
  are NOT wired into Round 2: Round 2 has no timed part,
  so there is no clear purpose for a clock sound here.
  A clock sound fits a timed round better, such as the
  Bonus Round's 10-second solve, so they are left for
  that, not guessed into Round 2.
- On your turn you may: Spin the Wheel, Solve the Phrase, or
  Give Up (pass the turn).
- A money spin adds dollars to your bank. After a money spin you may
  also: Buy a Consonant ($250), Buy a Vowel ($100), spin again, solve
  or give up. Buying a letter you cannot afford is refused
  in the game logic and never takes the bank below $0.
- Bankrupt or Bankruptcy wipes your bank, and you must pass the turn.
- A wrong guess at the phrase passes your turn; you keep your money.
- Solving the phrase correctly wins Round 1; you keep your bank.
- When every letter is revealed, you can only Solve or Give Up.

Round 1 spin values -- CHANGED in this build, as Ashley
agreed: the show's Round 1 wheel, mostly $500 to $900 with
a top value of $2,500. WHEEL_SPACES below is now the Round 1
wheel: 22 dollar wedges from $500 to $900 plus one $2,500
top wedge, one BANKRUPT and one BANKRUPTCY (Lose a Turn).
The old values were $100 to $950 with no $2,500 wedge.

Round 2 -- BUILT in this build, as Ashley agreed: most
wedges still $500 to $900, top value rises to $3,500 in
Rounds 2 and 3, and Round 2 adds the two Mystery wedges
(one hides $10,000, one hides Bankrupt). Wheel2.mp3 is
the second-round spin sound, verified in Sounds/ on
GitHub at head b7612f6. Clock1.mp3 and Clock2.mp3 are
also in Sounds/ on GitHub, but are NOT wired into
Round 2 (no timed part in Round 2; see above).

Round 3 -- BUILT in this build, as Ashley agreed: most
wedges $500 to $900, top value $3,500 (same top as
Round 2), it is the Prize Puzzle round (the winner
wins a prize), and the Express wedge is added in
Round 3. Land on Express and guess a correct letter,
and you can play Express -- $1,000 per letter without
spinning, but a wrong letter in Express mode is
Bankrupt -- or continue normally. Report back before
starting Round 4.
Round 4 -- BUILT in this build, as Ashley agreed: the
speed-up round, top value $5,000. The host spins, then
players take turns guessing letters for free, each
correct letter worth the host's spin value; a wrong
guess passes the turn. Solving ends Round 4 only, and
the player with the most money goes to the Bonus Round.
Bonus Round -- BUILT in this build, as Ashley agreed:
the winner alone, R, S, T, L, N, E already filled in,
pick 3 more consonants and 1 vowel, then 10 seconds
to solve. Clock1.mp3 plays for the 10-second solve.
Solving wins the $25,000 bonus prize; failing ends
the game cleanly with a total. The Triple Toss-Up
(between Round 3 and Round 4 on the show) IS built:
three $2,000 toss-ups in a row, and the winner of
the third one starts Round 4. Toss-Up 2 IS built:
two $1,000 toss-ups open the game, and the winner
of Toss-Up 2 starts Round 1.

Categories: every puzzle in the game has a category
from CATEGORY_PHRASES (12 categories, 10 phrases each):
Toss-Up 1, Toss-Up 2, each Triple Toss-Up, Rounds 1-4
and the Bonus Round each pick a fresh category and
phrase. Pat announces / reads the category out loud
before the puzzle starts (describe_board starts with
"Category: ..." and _auto_read_board speaks it), and
the category is shown in the game text for NVDA
(the Category label, the feedback text, and the Solve
dialog all show it). No new phrases were invented.
"""

import datetime
import io
import json
import math
import os
import queue
import random
import re
import struct
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request

try:
    import wx
except ImportError:
    print("Error: wxPython is not installed.", file=sys.stderr)
    print("Install it with: pip install wxPython", file=sys.stderr)
    print("Or run: pip install -r requirements.txt", file=sys.stderr)
    sys.exit(1)

# Try to import pygame for sound, fallback to system beep if not available.
try:
    import pygame
    pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
    # 16 channels, not pygame's default 8: long file sounds
    # (announcer 32 s, host 66 s, solve music 23 s) stay
    # playing while later sounds start, so a later sound
    # must not be dropped for "no free mixer channel".
    pygame.mixer.set_num_channels(16)
    SOUND_AVAILABLE = True
except Exception:
    SOUND_AVAILABLE = False


SAMPLE_RATE = 22050

# 24 spaces: 22 dollar amounts, one BANKRUPT and one BANKRUPTCY.
# Round 1 wheel, as Ashley agreed (show values): mostly
# $500 to $900, top wedge $2,500. Later rounds use their
# own wheels (see wheel_spaces_for_round).
WHEEL_SPACES = [
    500, 550, 600, 650, 700, 750, 800, 850, 900,
    500, 600, 700, 800, 900,
    550, 650, 750, 850, 500, 900, 600,
    2500, "BANKRUPT", "BANKRUPTCY",
]

# Round 2 wheel, as Ashley agreed (show values): mostly
# $500 to $900, top wedge $3,500, plus two Mystery wedges.
# 24 wedges total: 20 dollar wedges, MYSTERY_10000 (hides
# $10,000), MYSTERY_BANKRUPT (hides Bankrupt), BANKRUPT
# and BANKRUPTCY (Lose a Turn). A Mystery wedge is NOT a
# normal special: landing on one does not wipe the bank
# and does not pass the turn by itself. It waits for the
# next letter guess (see WheelGame.mystery_pending).
WHEEL_SPACES_ROUND2 = [
    500, 550, 600, 650, 700, 750, 800, 850, 900,
    500, 600, 700, 800, 900,
    550, 650, 750, 850, 500,
    3500,
    "MYSTERY_10000", "MYSTERY_BANKRUPT", "BANKRUPT", "BANKRUPTCY",
]


def wheel_spaces_for_round(round_number):
    """The wheel for a round: Round 2's, Round 3's or
    Round 4's wheel, else Round 1's."""
    if round_number == 2:
        return WHEEL_SPACES_ROUND2
    if round_number == 3:
        return WHEEL_SPACES_ROUND3
    if round_number == 4:
        return WHEEL_SPACES_ROUND4
    return WHEEL_SPACES


_SPECIAL_WEDGE_WORDS = {
    "BANKRUPT": "Bankrupt",
    "BANKRUPTCY": "Bankruptcy, which also loses your turn",
    "MYSTERY_10000": "A Mystery wedge hiding 10,000 dollars",
    "MYSTERY_BANKRUPT": "A Mystery wedge hiding Bankrupt",
    "EXPRESS": "The Express wedge",
}


def describe_wheel(round_number):
    """Speech-friendly list of the wedges on a round's wheel.

    Example: "The Round 1 wheel has 24 wedges. Dollar wedges:
    500 dollars, 2 wedges. ... Top wedge: 2,500 dollars.
    Special wedges: Bankrupt. Bankruptcy, which also loses
    your turn." The wheel does not change as the round goes
    on, so this is the same list all round.
    """
    spaces = wheel_spaces_for_round(round_number)
    counts = {}
    for s in spaces:
        if not isinstance(s, str):
            counts[s] = counts.get(s, 0) + 1
    shown_round = round_number if round_number in (2, 3, 4) else 1
    parts = [f"The Round {shown_round} wheel has {len(spaces)} wedges."]
    values = []
    for amount in sorted(counts):
        n = counts[amount]
        wedge_word = "wedge" if n == 1 else "wedges"
        values.append(f"{amount} dollars, {n} {wedge_word}")
    parts.append("Dollar wedges: " + "; ".join(values) + ".")
    parts.append(f"Top wedge: {max(counts):,} dollars.")
    specials = [_SPECIAL_WEDGE_WORDS.get(s, s.title())
                for s in spaces if isinstance(s, str)]
    if specials:
        parts.append("Special wedges: " + ". ".join(specials) + ".")
    if shown_round == 4:
        parts.append("In Round 4 the host spins for you.")
    return " ".join(parts)

# Round 3 wheel, as Ashley agreed (show values): mostly
# $500 to $900, top wedge $3,500 (same top as Round 2),
# plus one Express wedge. 24 wedges total: 21 dollar
# wedges, EXPRESS, BANKRUPT and BANKRUPTCY (Lose a Turn).
# Round 3 is the Prize Puzzle round: the winner wins a
# prize as well as keeping the bank.
WHEEL_SPACES_ROUND3 = [
    500, 550, 600, 650, 700, 750, 800, 850, 900,
    500, 600, 700, 800, 900,
    550, 650, 750, 850, 500, 900,
    3500,
    "EXPRESS", "BANKRUPT", "BANKRUPTCY",
]

# Round 4 wheel, as Ashley agreed (show values): mostly
# $500 to $900, top wedge $5,000. 24 wedges total: 22
# dollar wedges, BANKRUPT and BANKRUPTCY. Round 4 is
# the speed-up round: the host spins, then players take
# turns guessing letters for free, each correct letter
# worth the host's spin value.
WHEEL_SPACES_ROUND4 = [
    500, 550, 600, 650, 700, 750, 800, 850, 900,
    500, 600, 700, 800, 900,
    550, 650, 750, 850, 500, 900, 600,
    5000, "BANKRUPT", "BANKRUPTCY",
]

VOWELS = set("AEIOU")

# 12 categories x 10 phrases = 120 phrases.
CATEGORY_PHRASES = {
    "Around the House": [
        "LIVING ROOM", "BEDROOM", "BATH TUB", "FRONT DOOR", "KITCHEN SINK",
        "WASHING MACHINE", "DUST BUNNY", "STAIRCASE", "GARDEN HOSE",
        "CURTAIN ROD",
    ],
    "In the Kitchen": [
        "WOODEN SPOON", "COFFEE MAKER", "SALT SHAKER", "RICE BOWL",
        "TOASTED BAGELS", "BUTTER KNIFE", "ONION SLICER", "PIE TIN",
        "KITCHEN TOWEL", "ELECTRIC KETTLE",
    ],
    "Things You Wear": [
        "SWIMMING CAP", "SUNGLASSES", "WOOLEN SCARF", "RAIN BOOTS", "HEADBAND",
        "BOW TIE", "ANKLE SOCKS", "SANDALS", "GLOVES", "BERET",
    ],
    "At the Beach": [
        "SAND CASTLE", "LIFEGUARD TOWER", "SURFBOARD", "SUNBURN", "TIDE POOL",
        "SHELL COLLECTION", "SUNSCREEN", "BEACH UMBRELLA", "SEASHELL",
        "BEACH TOWEL",
    ],
    "Sayings": [
        "BITE THE BULLET", "HIT THE ROAD", "OVER THE MOON", "BREAK THE ICE",
        "PIECE OF CAKE", "RAIN CHECK", "NICE AND EASY", "CROSS YOUR FINGERS",
        "TONGUE TIED", "EAR TO THE GROUND",
    ],
    "Occupations": [
        "CLOCK MAKER", "CARPENTER", "PHARMACIST", "LIFEGUARD", "LIBRARIAN",
        "FIRE FIGHTER", "BAKER", "DENTIST", "TRAFFIC COP", "YOGA TEACHER",
    ],
    "Animals": [
        "GOLDEN RETRIEVER", "PANDA BEAR", "OCTOPUS", "PENGUIN", "GIRAFFE",
        "ROOSTER", "DOVE", "BUTTERFLY", "MOOSE", "CHAMELEON",
    ],
    "Places You Visit": [
        "PUBLIC LIBRARY", "POST OFFICE", "AIRPORT", "PHARMACY", "ZOO",
        "CIRCUS", "STADIUM", "BAKERY", "MUSEUM", "FIRE STATION",
    ],
    "On the Farm": [
        "COW PEN", "GRAIN BARN", "RED ROOSTER", "HORSE SHOE", "SILO",
        "TRACTOR", "CHICKEN COOP", "FEED BAG", "HORSE STABLE", "MILK BUCKET",
    ],
    "In Space": [
        "SATELLITE", "LUNAR LANDER", "ASTEROID BELT", "ROCKET FUEL",
        "BLACK HOLE", "MOON BEAM", "TELESCOPE", "SHOOTING STAR", "COMET",
        "NEBULA",
    ],
    "Food and Drink": [
        "CHOCOLATE MILKSHAKE", "ORANGE JUICE", "PEPPERONI PIZZA", "GRAPEFRUIT",
        "STRAWBERRY SHORTCAKE", "CHICKEN NOODLE SOUP", "SOY SAUCE",
        "VANILLA ICE CREAM", "HOT DOG", "BURRITO",
    ],
    "Sports": [
        "BASEBALL GLOVE", "TENNIS RACKET", "CHEERLEADER", "GOLFER",
        "SWIMMING POOL", "HOCKEY STICK", "TRACK MEET", "WEIGHT LIFTER",
        "BOWLING ALLEY", "SURFER",
    ],
}


def normalize_phrase(text):
    """Uppercase and collapse all whitespace to single spaces."""
    return re.sub(r"\s+", " ", text.strip()).upper()


def spell_out(text):
    """Spell text for speech: "HOT DOG" -> "H, O, T, space, D, O, G".

    Letters are spoken one by one with commas between them, so
    NVDA and the voices pause on each letter; spaces between
    words are said as "space". Anything else is skipped.
    """
    parts = []
    for ch in (text or "").strip().upper():
        if ch.isalpha():
            parts.append(ch)
        elif ch == " " and parts and parts[-1] != "space":
            parts.append("space")
    return ", ".join(parts)


def answer_matches(text, phrase):
    """True when the typed text is the answer, or a full sentence
    that has the answer in it as whole words.

    "hot dog", "I'd like to solve: hot dog!" and "Is it HOT DOG"
    all match HOT DOG; "hot dogs" and "a shot dog" do not.
    Punctuation and extra spaces are ignored.
    """
    def clean(value):
        return re.sub(r"[^A-Z]+", " ", (value or "").upper()).strip()
    typed, answer = clean(text), clean(phrase)
    if not answer:
        return False
    return typed == answer or f" {answer} " in f" {typed} "


def describe_board(category, phrase, positions_revealed):
    """Speech-friendly text for the board, for the Solve dialog.

    Only revealed letters are named; hidden letters are called
    "blank". The hidden answer is NEVER included, so reading
    the board cannot give the game away.
    Example: phrase "GOLDEN RETRIEVER" with G, O, D, E, N
    revealed in word 1 gives "Category: Animals. The phrase
    has 2 words. Word 1: G, O, blank, D, E, N. Word 2: blank,
    blank, blank, blank, blank, blank, blank, blank, blank.
    9 letters still hidden."
    """
    words = []
    current = []
    for ch, rev in zip(phrase, positions_revealed):
        if ch == " ":
            if current:
                words.append(current)
                current = []
        else:
            current.append(ch if rev else "blank")
    if current:
        words.append(current)
    word_word = "word" if len(words) == 1 else "words"
    parts = [f"Category: {category}.",
             f"The phrase has {len(words)} {word_word}."]
    for i, word in enumerate(words, 1):
        parts.append(f"Word {i}: " + ", ".join(word) + ".")
    hidden = sum(1 for ch, rev in zip(phrase, positions_revealed)
                 if ch != " " and not rev)
    letter_word = "letter" if hidden == 1 else "letters"
    parts.append(f"{hidden} {letter_word} still hidden.")
    return " ".join(parts)


CLUE_LAST_LEVEL = 4


def phrase_clue(category, phrase, level):
    """Pat's spoken hint for the current puzzle.

    The hints get stronger each time the player asks:
      1. the category, the word count and the letters per word
      2. the first letter of every word
      3. the first word (or, for a one-word phrase, its
         first half)
      4. the whole phrase, ready to type in Solve the Phrase
    A level above 4 gives the whole phrase again.
    """
    words = phrase.split()
    if not words:
        return ""
    if level <= 1:
        word_word = "word" if len(words) == 1 else "words"
        counts = ", ".join(str(len(w)) for w in words)
        return (f"Here's a little help. The category is {category}. "
                f"The phrase has {len(words)} {word_word}, with this "
                f"many letters in each: {counts}.")
    if level == 2:
        firsts = ". ".join(
            f"Word {i} starts with {w[0]}" for i, w in enumerate(words, 1))
        return f"Here's another hint. {firsts}."
    if level == 3:
        if len(words) == 1:
            half = words[0][:max(1, (len(words[0]) + 1) // 2)]
            return ("One more hint. The word starts with "
                    f"{', '.join(half)}.")
        return f"One more hint. The first word is {words[0]}."
    return (f"All right, I'll tell you. The phrase is: {phrase}. "
            "Press Solve the Phrase and type it in.")


# ---------------------------------------------------------------------------
# One speech line for every voice. Pat, the announcer, Vanna, the
# NPCs and the Windows voice all wait their turn here, so two
# voices (for example two Pat lines) never talk at the same time.
# Lines are spoken in the order they were asked for. A line whose
# exact text is already waiting is not queued a second time.
# ---------------------------------------------------------------------------
_speech_queue = queue.Queue()
_speech_waiting = set()
_speech_lock = threading.Lock()
_speech_worker_started = False
_speech_pending = 0   # lines and sounds waiting or playing


def _speech_line_idle():
    """True when nothing is waiting or playing on the speech line."""
    return _speech_pending <= 0


def _speech_worker():
    global _speech_pending
    while True:
        job, key = _speech_queue.get()
        with _speech_lock:
            _speech_waiting.discard(key)
        try:
            job()
        except Exception:
            pass
        finally:
            with _speech_lock:
                _speech_pending -= 1


def _enqueue_speech(job, key):
    """Queue job (a function that speaks and waits until done).

    Returns True when it is queued, or when the same line (key)
    is already waiting. Never raises.
    """
    global _speech_worker_started, _speech_pending
    try:
        with _speech_lock:
            if key in _speech_waiting:
                return True
            _speech_waiting.add(key)
            _speech_pending += 1
            if not _speech_worker_started:
                threading.Thread(target=_speech_worker,
                                 daemon=True).start()
                _speech_worker_started = True
        _speech_queue.put((job, key))
        return True
    except Exception:
        return False


_nvda_dll = None


def nvda_say(text):
    """Have NVDA say text right away, through nvdaControllerClient.dll.

    For the facts Ashley must hear at once (which letter was
    shown, how many), without waiting for a Fish Audio voice
    to have its turn on the speech line. Returns True if NVDA
    took it. Does nothing (False) when NVDA is not running or
    the DLL is not in the game folder. Never raises.
    """
    global _nvda_dll
    if sys.platform != "win32" or not text or _nvda_dll is False:
        return False
    try:
        if _nvda_dll is None:
            import ctypes
            path = os.path.join(_game_folder(), "nvdaControllerClient.dll")
            if not os.path.isfile(path):
                _nvda_dll = False
                return False
            _nvda_dll = ctypes.windll.LoadLibrary(path)
            _nvda_dll.nvdaController_speakText.argtypes = [ctypes.c_wchar_p]
        if _nvda_dll.nvdaController_testIfRunning() != 0:
            return False
        return _nvda_dll.nvdaController_speakText(text) == 0
    except Exception:
        _nvda_dll = False
        return False


def speak_text_windows(text):
    """Speak text with the built-in Windows voice, if on Windows.

    Uses System.Speech (part of Windows/.NET) through PowerShell:
    no API key, no network, no new library to install. Runs in a
    background thread so the game window never blocks or waits.
    Returns True if speech was started, False otherwise (not on
    Windows, empty text, or PowerShell/SAPI unavailable). The
    caller should then fall back to letting NVDA read the text.

    Honest voice note: this is the Windows system voice (the
    PC's default voice, for example Microsoft David or Zira).
    It is the fallback for "Hear the board": the button tries
    Pat Sajak's Fish Audio voice first (speak_text_pat),
    and only uses this Windows voice when Pat is not
    available -- no key file, no internet, Fish Audio does
    not answer, or the Pat audio will not play. So the board
    is presented as Pat's lines, in the dialog, and spoken
    aloud by Pat when possible, by the Windows voice when
    not (or read by NVDA if that is unavailable too).
    """
    if sys.platform != "win32" or not text:
        return False
    return _enqueue_speech(lambda: _speak_windows_blocking(text),
                           ("windows", text))


def _speak_windows_blocking(text):
    """Speak text with the Windows voice, and wait until it is done.

    The same speech call as speak_text_windows, but blocking,
    so a caller in a background thread can keep a sequence of
    lines in order (see WheelFrame._speak_sequence). The text
    is escaped for a single-quoted PowerShell string, so
    apostrophes in the speech (for example "Ashley's bank")
    are safe.
    """
    if sys.platform != "win32" or not text:
        return
    safe = text.replace("'", "''")
    ps_command = (
        "Add-Type -AssemblyName System.Speech; "
        "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
        f"$s.Speak('{safe}');"
    )
    try:
        subprocess.run(
            ["powershell", "-NoProfile", "-Command", ps_command],
            timeout=60,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except Exception:
        pass


# ---------------------------------------------------------------------------
# The two Fish Audio voices: the announcer and Pat Sajak.
#
# The game has the same two voices as the real Wheel of
# Fortune show. Pat's voice in this game is the Fish Audio
# voice titled "patric say jack". Its reference id is
# stored in Sounds/"Pat Sajak Reference Id.txt" (one id, on
# one line). The announcer voice's reference id is stored
# in Sounds/"Charlie Sheen Refference Id.txt" (one id, one
# line).
# The id is not a secret, but the Fish Audio API key IS:
# the key is NEVER written into this file, NEVER logged, and
# NEVER pushed to GitHub. At run time it is read only from
# a local file called fish_audio_key.txt in the game folder
# (the same folder as this file), or from the
# FISH_AUDIO_API_KEY environment variable. The file is in
# .gitignore so it can never be pushed by accident.
# One-time setup on the PC: create fish_audio_key.txt in the
# spelling_test_program folder and put the Fish Audio API
# key on one line in it. Do NOT push that file.
# If the key file is missing or empty, or there is no
# internet, or Fish Audio does not answer, or the spoken
# board will not play, "Hear the board" falls back to the
# Windows voice above (speak_text_windows), and says so in
# the feedback area in plain words -- never with the key.
# ---------------------------------------------------------------------------

PAT_REFERENCE_ID_FALLBACK = "b5d8000d37ef4e6aa64306f4152379b5"
PAT_REFERENCE_ID_FILE = "Pat Sajak Reference Id.txt"

# ---------------------------------------------------------------------------
# NPC competitors (Ashley approved, hear-first, 2026-12-01).
#
# Ashley is the human player. The three NPCs play alongside
# her: Christina (girl), Clyde McBride (young male) and
# Arnold. Each NPC speaks in its own Fish Audio voice, with
# the voice ids below -- the same key / fallback pattern as
# Pat (speak_text_npc / _fish_audio_tts_bytes, key from
# fish_audio_key.txt or FISH_AUDIO_API_KEY, Windows voice
# fallback, key never logged). The NPCs do not peek at the
# hidden phrase: they guess letters in frequency order and
# only solve when almost every letter is already revealed.
#
# The announcer is NOT an NPC and is NOT changed here.
# The intro announcer is the file Sounds/Announcer
# Opening.mp3, played at 8 seconds into the intro while
# the theme and the clapping play, before Pat's welcome
# (see INTRO_STEPS and ANNOUNCER_FILE, untouched). Its
# Fish Audio voice is Charlie Sheen, reference id
# ANNOUNCER_REFERENCE_ID below, used only to record
# which voice that file was made with -- the intro still
# plays the file, it does not call Fish Audio for it.
# ---------------------------------------------------------------------------
ANNOUNCER_REFERENCE_ID = "d7ebcc271a2242bdb63a18a6bd6aa83f"
NPC_VOICES = {
    "Christina": "03f3d46500014d31b9c87eea2bbe460e",
    "Clyde McBride": "4e3d811cbecb43d2ad5efc90cd20102c",
    "Arnold": "d78b1d40b8a04394b292588cefd760ac",
}
NPC_NAMES = ["Christina", "Clyde McBride", "Arnold"]

# ---------------------------------------------------------------------------
# Vanna White (Ashley chose Miranda Cosgrove, 2026-12-01 evening).
#
# Vanna is NOT a contestant and NOT an NPC: she is not in
# NPC_VOICES or NPC_NAMES, she has no bank, no turn and no
# place in the Bonus Round. Her job is the one she has on
# the show -- she shows the letters on the board. When a
# letter is revealed (a toss-up letter, a bought letter,
# or an NPC's letter), Vanna says so in her own voice.
# Her voice is the public Fish Audio model "Miranda
# Cosgrove (2003-2004)", id faa5af225825440b872fdbec54e9d6f6
# (public, trained, English, tags neutral/young, verified
# 2026-12-01 with the Fish Audio helper via get-model;
# it is NOT one of Ashley's own voices), display name
# Vanna. Hear-first sample:
# ~/workspace/miranda-cosgrove-vanna-wheel-sample.mp3
# ("Hi, I'm Vanna! I'm ready to play Wheel of Fortune.
# I hope I get to show the letters on the board!").
# Ram was tried as Vanna first and Ashley said she was a
# little bit too young; Rooth was also sampled as Vanna,
# but Rooth is saved for Ashley's other projects, NOT
# this game -- do not use Rooth as Vanna here. Same key /
# fallback pattern as Pat and the NPCs: key from
# fish_audio_key.txt or FISH_AUDIO_API_KEY, Windows voice
# fallback, key never logged. speak_text_vanna() is the
# thin wrapper, and WheelGame.vanna_reveal_text() /
# vanna_tossup_text() build her lines so the GUI only
# has to speak them.
# ---------------------------------------------------------------------------
VANNA_NAME = "Vanna"
VANNA_VOICE_ID = "faa5af225825440b872fdbec54e9d6f6"  # Miranda Cosgrove (2003-2004)
VANNA_SAMPLE_FILE = "miranda-cosgrove-vanna-wheel-sample.mp3"
# Letter frequency order for NPC guesses (most common first).
# Consonants and vowels are kept separate so an NPC can buy
# the right kind of letter for the money it has.
NPC_CONSONANT_ORDER = "RSTLNC DPMHGBFYWKVXZJQ".replace(" ", "")

# Real-show prices: calling a consonant after a money spin is
# free (it wins the spin amount for each time the letter
# appears); a vowel costs $250 and needs no spin.
VOWEL_COST = 250

# Real show: a lost turn passes by itself. Wait this long (ms)
# first, so the reason is heard before the next turn starts.
AUTO_PASS_DELAY_MS = 2500

# When Ashley is out of a toss-up, a new toss-up letter turns over
# by itself this often (ms), until an NPC solves it.
TOSSUP_AUTOREVEAL_MS = 2500
NPC_VOWEL_ORDER = "EAOIU"
FISH_AUDIO_KEY_FILE = "fish_audio_key.txt"
FISH_AUDIO_TTS_URL = "https://api.fish.audio/v1/tts"
FISH_AUDIO_TTS_MODEL = "s2.1-pro-free"  # free model, not paid s2.1-pro


def _game_folder():
    return os.path.dirname(os.path.abspath(__file__))


# ---------- Add Puzzle: puzzles you add yourself ----------
# Added puzzles are saved in custom_puzzles.json next to the
# game, as {"Category": ["PHRASE", ...]}. They are merged into
# CATEGORY_PHRASES every time the game starts, so every round
# can pick them. The built-in puzzles are never changed.
CUSTOM_PUZZLES_FILE = "custom_puzzles.json"
MAX_PUZZLE_PHRASE = 30
MAX_PUZZLE_CATEGORY = 30
MIN_PUZZLE_LETTERS = 3


def _custom_puzzles_path():
    return os.path.join(_game_folder(), CUSTOM_PUZZLES_FILE)


def _read_custom_puzzles():
    """Return (data, error). data is {} when there is no file.
    error is None, or plain words saying why the file cannot be
    used. A bad file is never overwritten."""
    path = _custom_puzzles_path()
    if not os.path.exists(path):
        return {}, None
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return {}, (CUSTOM_PUZZLES_FILE + " cannot be read. Fix it or "
                    "delete it, then try again.")
    if not isinstance(data, dict):
        return {}, (CUSTOM_PUZZLES_FILE + " is not in the expected "
                    "format. Fix it or delete it, then try again.")
    return data, None


def check_new_puzzle(category, phrase):
    """Check a puzzle before it is added.

    Returns (ok, message, category, phrase). When ok is False,
    message says what to fix. When ok is True, category and
    phrase are the cleaned-up values to save: the phrase is
    upper case with single spaces, and an existing category
    is matched ignoring case so no near-duplicate is made."""
    category = re.sub(r"\s+", " ", (category or "").strip())
    phrase = normalize_phrase(phrase or "")
    if not category:
        return False, "Type or choose a category.", category, phrase
    if len(category) > MAX_PUZZLE_CATEGORY:
        return (False, f"The category is too long. Use at most "
                f"{MAX_PUZZLE_CATEGORY} characters.", category, phrase)
    if not re.fullmatch(r"[A-Za-z][A-Za-z '&-]*", category):
        return (False, "The category may use letters, spaces, "
                "apostrophes, hyphens and the & sign only.",
                category, phrase)
    for existing in CATEGORY_PHRASES:
        if existing.lower() == category.lower():
            category = existing
            break
    if not phrase:
        return False, "Type the phrase.", category, phrase
    if len(phrase) > MAX_PUZZLE_PHRASE:
        return (False, f"The phrase is too long. Use at most "
                f"{MAX_PUZZLE_PHRASE} characters.", category, phrase)
    if not re.fullmatch(r"[A-Z ]+", phrase):
        return (False, "The phrase may use letters and spaces only. "
                "Spell out numbers and leave out punctuation.",
                category, phrase)
    if sum(ch.isalpha() for ch in phrase) < MIN_PUZZLE_LETTERS:
        return (False, f"The phrase needs at least "
                f"{MIN_PUZZLE_LETTERS} letters.", category, phrase)
    for phrases in CATEGORY_PHRASES.values():
        if phrase in phrases:
            return (False, "That phrase is already in the game.",
                    category, phrase)
    return True, "", category, phrase


def add_custom_puzzle(category, phrase):
    """Check, save and add one puzzle. Returns (ok, message).
    The message is plain text for the feedback area."""
    ok, message, category, phrase = check_new_puzzle(category, phrase)
    if not ok:
        return False, "Puzzle not added. " + message
    data, error = _read_custom_puzzles()
    if error:
        return False, "Puzzle not added. " + error
    data.setdefault(category, []).append(phrase)
    path = _custom_puzzles_path()
    temp = path + ".tmp"
    try:
        with open(temp, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        os.replace(temp, path)
    except OSError as exc:
        return False, f"Puzzle not added. It could not be saved: {exc}"
    CATEGORY_PHRASES.setdefault(category, []).append(phrase)
    return True, (f"Puzzle added. Category: {category}. "
                  f"Phrase: {phrase}. It can now come up in any round.")


def load_custom_puzzles():
    """Merge the saved custom puzzles into CATEGORY_PHRASES.
    Anything invalid or already present is skipped, so a
    hand-edited file can never stop the game from starting.
    Returns the number of puzzles loaded."""
    data, error = _read_custom_puzzles()
    if error:
        return 0
    added = 0
    for category, phrases in data.items():
        if not isinstance(category, str) or not isinstance(phrases, list):
            continue
        for phrase in phrases:
            if not isinstance(phrase, str):
                continue
            ok, _msg, cat, clean = check_new_puzzle(category, phrase)
            if ok:
                CATEGORY_PHRASES.setdefault(cat, []).append(clean)
                added += 1
    return added


load_custom_puzzles()


def _load_pat_reference_id():
    """Pat's Fish Audio reference id, from Sounds/ if present.

    Reads Sounds/"Pat Sajak Reference Id.txt" (one id, one
    line). If that file is missing or empty, uses the id
    this game was built with, so the button still works.
    """
    try:
        path = os.path.join(_game_folder(), "Sounds",
                            PAT_REFERENCE_ID_FILE)
        with open(path, "r", encoding="utf-8") as f:
            value = f.read().strip()
        if value:
            return value
    except Exception:
        pass
    return PAT_REFERENCE_ID_FALLBACK


# The announcer's Fish Audio voice, the second of the two
# voices in this game (the other is Pat Sajak, above).
ANNOUNCER_REFERENCE_ID_FALLBACK = "d7ebcc271a2242bdb63a18a6bd6aa83f"
ANNOUNCER_REFERENCE_ID_FILE = "Charlie Sheen Refference Id.txt"


def _load_announcer_reference_id():
    """The announcer's Fish Audio reference id, from Sounds/.

    Reads Sounds/"Charlie Sheen Refference Id.txt" (one id,
    one line), the same pattern as Pat's id file. If that
    file is missing or empty, uses the id this game was
    built with, so the announcer still speaks.
    """
    try:
        path = os.path.join(_game_folder(), "Sounds",
                            ANNOUNCER_REFERENCE_ID_FILE)
        with open(path, "r", encoding="utf-8") as f:
            value = f.read().strip()
        if value:
            return value
    except Exception:
        pass
    return ANNOUNCER_REFERENCE_ID_FALLBACK


def _load_fish_audio_key():
    """The Fish Audio API key, from the environment or a file.

    The environment variable FISH_AUDIO_API_KEY wins; otherwise
    fish_audio_key.txt in the game folder is read. The value
    is stripped of whitespace. Returns "" when there is no
    key. The key is NEVER printed, logged, or written anywhere.
    """
    value = os.environ.get("FISH_AUDIO_API_KEY", "")
    if value and value.strip():
        return value.strip()
    try:
        path = os.path.join(_game_folder(), FISH_AUDIO_KEY_FILE)
        with open(path, "r", encoding="utf-8") as f:
            value = f.read().strip()
        if value:
            return value
    except Exception:
        pass
    return ""


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """Refuse redirects, like the Fish Audio helper does."""

    def redirect_request(self, *args):
        raise RuntimeError("redirect refused, verify the endpoint")


def _fish_audio_tts_bytes(text, api_key, reference_id, _opener=None):
    """Ask Fish Audio to speak text, return the MP3 bytes.

    Same call shape as the Fish Audio helper
    (custom.fish-audio/bin/fish_audio.py tts): POST
    /v1/tts with {"text", "format": "mp3", "chunk_length":
    200, "normalize": true, "reference_id", "language":
    "en"}, Bearer key, model header s2.1-pro-free.
    _opener is a test hook only: a fake opener the tests
    pass in so no real request is ever made in tests.
    Raises RuntimeError with a plain-word reason (never
    containing the key) when Fish Audio does not answer.
    """
    body = {
        "text": text,
        "format": "mp3",
        "chunk_length": 200,
        "normalize": True,
        "reference_id": reference_id,
        "language": "en",
    }
    request = urllib.request.Request(
        FISH_AUDIO_TTS_URL,
        data=json.dumps(body).encode("utf-8"),
        method="POST",
        headers={
            "Accept": "application/json",
            "Content-Type": "application/json",
            "Authorization": "Bearer " + api_key,
            "model": FISH_AUDIO_TTS_MODEL,
        },
    )
    opener = _opener or urllib.request.build_opener(_NoRedirect())
    try:
        with opener.open(request, timeout=60) as response:
            status = response.status
            headers = response.headers
            audio = response.read()
    except urllib.error.HTTPError as exc:
        raise RuntimeError(
            "Fish Audio did not answer (status %s) - using the "
            "Windows voice for now" % exc.code)
    except urllib.error.URLError:
        raise RuntimeError(
            "There is no internet connection to Fish Audio right "
            "now - using the Windows voice for now")
    except Exception:
        raise RuntimeError(
            "Fish Audio did not answer - using the Windows voice "
            "for now")
    content_type = ""
    try:
        content_type = headers.get_content_type() if headers else ""
    except Exception:
        pass
    if status != 200 or "json" in content_type:
        raise RuntimeError(
            "Fish Audio did not answer (status %s) - using the "
            "Windows voice for now" % status)
    return audio


def _play_pat_mp3_bytes(audio_bytes):
    """Play Fish Audio MP3 bytes, then delete the temp file.

    The bytes are written to a temp .mp3 file, played
    through pygame, and the file is deleted after playback
    finishes. MP3 through mixer.Sound is only supported on
    some pygame builds, so if Sound will not play it, the
    music stream is tried -- but only when it is not busy,
    so it never cuts off Solve Music or the theme. Returns
    True if it played, False otherwise.
    """
    if not SOUND_AVAILABLE or not audio_bytes:
        return False
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(
                suffix=".mp3", prefix="pat_board_",
                delete=False) as tmp:
            tmp.write(audio_bytes)
            tmp_path = tmp.name
        try:
            sound = pygame.mixer.Sound(tmp_path)
        except Exception:
            sound = None
        if sound is not None:
            channel = sound.play()
            if channel is None:
                return False
            while channel.get_busy():
                time.sleep(0.1)
            return True
        try:
            if pygame.mixer.music.get_busy():
                return False
            pygame.mixer.music.load(tmp_path)
            pygame.mixer.music.play(loops=0)
            while pygame.mixer.music.get_busy():
                time.sleep(0.1)
            return True
        except Exception:
            return False
    except Exception:
        return False
    finally:
        if tmp_path:
            try:
                os.unlink(tmp_path)
            except Exception:
                pass


def _fish_speak(text, reference_id, voice_name, on_failed=None,
                on_done=None, _opener=None, _play=None):
    """Speak text in a Fish Audio voice, if possible.

    voice_name is plain words ("Pat", "the announcer",
    "Christina", "Vanna"), used in the reason strings; the
    reason never contains the key or the id. Runs in a
    background thread so the game window never freezes.
    Returns (True, None) when a speak attempt has started, or
    (False, reason) when the voice is not available right now
    -- for example the key file is missing -- and the caller
    should fall back to the Windows voice. If the attempt
    starts but Fish Audio or playback then fails,
    on_failed(reason) is called from the background thread, so
    the caller can fall back to the Windows voice (use
    wx.CallAfter to run that fallback on the main thread).
    on_done(played) is called after the audio has finished
    playing (or after a failure), so a caller can sequence the
    next line after this one. _opener / _play are test hooks
    only.
    """
    if not text:
        return (False, "There is no text to read.")
    api_key = _load_fish_audio_key()
    if not api_key:
        return (False, voice_name + "'s voice needs the Fish Audio "
                           "key file - using the Windows voice for now")
    if not SOUND_AVAILABLE:
        return (False, voice_name + "'s voice needs sound on this PC - "
                           "using the Windows voice for now")
    play = _play or _play_pat_mp3_bytes

    def _run():
        played = False
        try:
            audio = _fish_audio_tts_bytes(
                text, api_key, reference_id, _opener=_opener)
        except Exception as exc:
            if on_failed:
                on_failed(str(exc))
        else:
            try:
                played = play(audio)
            except Exception:
                played = False
            if not played and on_failed:
                on_failed(voice_name + "'s voice file could not play "
                           "on this PC - using the Windows voice "
                           "for now")
        if on_done:
            try:
                on_done(played)
            except Exception:
                pass

    if _enqueue_speech(_run, ("fish", reference_id, text)):
        return (True, None)
    return (False, voice_name + "'s voice could not start - using "
                       "the Windows voice for now")


def speak_text_fish(text, reference_id, on_failed=None, on_done=None,
                    _opener=None, _play=None, voice_name="This character"):
    """Speak text in any Fish Audio voice, if possible.

    Generic version of speak_text_pat: same key, same
    fallback, same background thread, only the voice id
    changes. See _fish_speak for the return value and the
    callbacks.
    """
    return _fish_speak(text, reference_id, voice_name,
                       on_failed, on_done, _opener, _play)


def speak_text_pat(text, on_failed=None, on_done=None,
                   _opener=None, _play=None):
    """Speak text in Pat Sajak's Fish Audio voice, if possible.

    Pat reads the board, and announces each spin result out
    loud, like the real show. See _fish_speak for the return
    value and the callbacks.
    """
    return _fish_speak(text, _load_pat_reference_id(), "Pat",
                       on_failed, on_done, _opener, _play)


def speak_text_announcer(text, on_failed=None, on_done=None,
                         _opener=None, _play=None):
    """Speak text in the announcer's Fish Audio voice, if possible.

    The announcer opens the game and declares the winner,
    like the real show. See _fish_speak for the return value
    and the callbacks.
    """
    return _fish_speak(text, _load_announcer_reference_id(),
                       "the announcer", on_failed, on_done,
                       _opener, _play)


def speak_text_npc(text, npc_name, on_failed=None, on_done=None,
                   _opener=None, _play=None):
    """Speak text in one NPC's Fish Audio voice, if possible.

    npc_name is "Christina", "Clyde McBride" or "Arnold".
    Returns (True, None) when an attempt has started, or
    (False, reason) when that NPC's voice is not available
    right now -- unknown name, no key file, no sound, no
    internet -- and the caller should fall back to the
    Windows voice. The reason never contains the key.
    """
    reference_id = NPC_VOICES.get(npc_name or "")
    if not reference_id:
        return (False, "There is no voice for that NPC - "
                       "using the Windows voice for now")
    return _fish_speak(text, reference_id, npc_name,
                       on_failed, on_done, _opener, _play)


def speak_text_vanna(text, on_failed=None, on_done=None,
                     _opener=None, _play=None):
    """Speak text in Vanna's Fish Audio voice, if possible.

    Vanna is Miranda Cosgrove (2003-2004), voice id
    VANNA_VOICE_ID -- she is the board, not a contestant,
    so she is not looked up in NPC_VOICES. Same behaviour
    as speak_text_npc otherwise. The reason never contains
    the key.
    """
    return _fish_speak(text, VANNA_VOICE_ID, "Vanna",
                       on_failed, on_done, _opener, _play)


# ---------------------------------------------------------------------------
# Sound generation. All sounds are built programmatically as in-memory WAV
# bytes, so no audio files are needed in the repo.
# ---------------------------------------------------------------------------

def _tone(freq, duration, volume=0.3, decay=1.5):
    """A decaying sine tone."""
    n = int(SAMPLE_RATE * duration)
    samples = []
    for i in range(n):
        t = i / SAMPLE_RATE
        env = (1 - t / duration) ** decay
        samples.append(int(volume * 32767 * env * math.sin(2 * math.pi * freq * t)))
    return samples


def _slide(f0, f1, duration, volume=0.3):
    """A sine tone whose frequency slides from f0 to f1."""
    n = int(SAMPLE_RATE * duration)
    samples = []
    phase = 0.0
    for i in range(n):
        t = i / SAMPLE_RATE
        f = f0 + (f1 - f0) * (t / duration)
        phase += 2 * math.pi * f / SAMPLE_RATE
        env = 0.6 + 0.4 * (1 - t / duration)
        samples.append(int(volume * 32767 * env * math.sin(phase)))
    return samples


def _silence(duration):
    return [0] * int(SAMPLE_RATE * duration)


def _concat(*chunks):
    out = []
    for chunk in chunks:
        out.extend(chunk)
    return out


def _wav_bytes(samples):
    """Encode mono 16-bit PCM samples as WAV bytes."""
    buffer = io.BytesIO()
    buffer.write(b"RIFF")
    buffer.write(struct.pack("<I", 36 + len(samples) * 2))
    buffer.write(b"WAVE")
    buffer.write(b"fmt ")
    buffer.write(struct.pack("<I", 16))   # PCM format chunk size
    buffer.write(struct.pack("<H", 1))    # PCM format
    buffer.write(struct.pack("<H", 1))    # Mono
    buffer.write(struct.pack("<I", SAMPLE_RATE))
    buffer.write(struct.pack("<I", SAMPLE_RATE * 2))
    buffer.write(struct.pack("<H", 2))    # Block align
    buffer.write(struct.pack("<H", 16))   # Bits per sample
    buffer.write(b"data")
    buffer.write(struct.pack("<I", len(samples) * 2))
    for sample in samples:
        buffer.write(struct.pack("<h", sample))
    return buffer.getvalue()


def _tick_samples():
    """A short high-pitched click for the wheel."""
    duration = 0.06
    n = int(SAMPLE_RATE * duration)
    samples = []
    for i in range(n):
        t = i / SAMPLE_RATE
        env = math.exp(-t * 90)
        s = 0.25 * 32767 * env * (
            math.sin(2 * math.pi * 1800 * t)
            + 0.5 * math.sin(2 * math.pi * 2600 * t)
        )
        samples.append(int(s))
    return samples


class SoundBank:
    """All wheel-game sounds, generated once at start-up."""

    def __init__(self):
        self.sounds = {
            "tick": _wav_bytes(_tick_samples()),
            "cash": _wav_bytes(_concat(
                _tone(659.25, 0.12),   # E5
                _tone(783.99, 0.12),   # G5
                _tone(1046.5, 0.3),    # C6
            )),
            "bankrupt": _wav_bytes(_concat(
                _slide(600, 150, 0.9),
                _silence(0.05),
                _tone(110, 0.5, volume=0.25),
            )),
            "win": _wav_bytes(_concat(
                _tone(523.25, 0.16),   # C5
                _tone(659.25, 0.16),   # E5
                _tone(783.99, 0.16),   # G5
                _tone(1046.5, 0.5),    # C6
            )),
            "ding": _wav_bytes(_tone(880, 0.1)),
            "boop": _wav_bytes(_tone(220, 0.12, volume=0.25)),
            "turn": _wav_bytes(_concat(
                _tone(440, 0.08, volume=0.25),
                _tone(392, 0.12, volume=0.25),
            )),
        }

    def play(self, name, bell=True):
        """Play a sound; fall back to the system bell if no pygame."""
        if not SOUND_AVAILABLE:
            if bell:
                wx.Bell()
            return
        try:
            sound = pygame.mixer.Sound(io.BytesIO(self.sounds[name]))
            sound.play()
        except Exception:
            if bell:
                wx.Bell()


# ---------------------------------------------------------------------------
# Startup theme song. The one audio file the game plays from disk.
# Sounds/Theme Song 30 Seconds.mp3 is a 30-second trim taken from the
# start of Sounds/Theme Song.mp3 (about 3 minutes 5 seconds). The full
# song is kept in the repo untouched; the game only plays the trim.
# ---------------------------------------------------------------------------

THEME_SONG_FILE = "Theme Song 30 Seconds.mp3"
# Approved voice/music files in Sounds/ (copied in from Ashley's
# hear-first files). Clapping.mp3 and the 30-second theme were
# already in Sounds/.
ANNOUNCER_FILE = "Announcer Opening.mp3"
HOST_FILE = "Host Pat Sajak Welcome.mp3"
# Next Scene Groove was removed at Ashley's request
# 2026-11-30: it does not play anywhere in the game now.
# Next scene, 2026-12-07: Ashley's real Wheel of Fortune
# next-scene sound (2.5 seconds). It plays after Rounds 1
# to 4 are solved, once End Credits (5.2 seconds) is done.
NEXT_SCENE_FILE = "Next scene.mp3"
END_CREDITS_MS = 5300
BUY_VOWEL_BELL_FILE = "Buy Vowel Bell.mp3"
BUY_VOWEL_CHA_CHING_FILE = "Buy Vowel Cha Ching.mp3"
CLAPPING_FILE = "Clapping.mp3"
CHANT_FILE = "chant.mp3"
# Chant volume, 2026-12-01 evening: Ashley asked for the
# chant turned up so she can hear it before she plays.
# 1.0 is full volume, the loudest pygame Sound volume
# allows, and the chant plays first, alone, so nothing
# else is playing over it or ducking it down.
CHANT_VOLUME = 1.0
SOLVE_MUSIC_FILE = "Solve Music.mp3"
# Puzzle sound: plays once when Start Game puts the puzzle
# board up, as the cue that the puzzle is in play. Not for
# solving (Solve Music) and not for next scene (Next Scene
# Groove).
PUZZLE_FILE = "Puzzle.mp3"
# Spin sound: wheel.mp3 (6.49 sec) matches the ~6.5 second
# spin, so it is the spin sound in on_spin.
SPIN_WHEEL_FILE = "wheel.mp3"
# Second-round spin sound: Wheel2.mp3, verified in Sounds/
# on GitHub at head b7612f6 (155,708 bytes). There is no
# WAV copy of it, so it plays as an MP3 through
# mixer.Sound, with the generated ticks as fallback if
# that fails. Used for Round 2 spins only.
SPIN_WHEEL_FILE2 = "Wheel2.mp3"
# Clock sounds: Clock1.mp3 and Clock2.mp3 are in Sounds/
# on GitHub (152,972 / 178,892 bytes). Clock1.mp3 plays
# for the Bonus Round's 10-second solve (see
# on_bonus_solve). Clock2.mp3 is not wired in; it is an
# alternate clock sound, and no use for it is guessed.
CLOCK1_FILE = "Clock1.mp3"
CLOCK2_FILE = "Clock2.mp3"
# Bonus Round prize: $25,000, the lowest envelope prize
# on the show's bonus wheel.
BONUS_PRIZE = 25000
# Every other file sound in Sounds/, wired in below.
# Next Scene Groove: removed at Ashley's request, not
# played anywhere. The file stays in Sounds/.
BANKRUPT_FILE = "Bankrupt.mp3"
BELL_FILE = "Bell for right answer.mp3"
WRONG_FILE = "Wrong Answer.mp3"
END_CREDITS_FILE = "End Credits.mp3"
# Sounds/Wheel2.mp3 is wired in for Round 2 spins
# (SPIN_WHEEL_FILE2 above). Clock1.mp3 is wired in for
# the Bonus Round's 10-second solve; Clock2.mp3 is an
# alternate clock sound and is not wired in.
_THEME_PLAYED = False
_THEME_ERROR = ""


def _wav_sibling(filename):
    """WAV copy of an MP3 file sound, if one sits next to it.

    For example "Clapping.mp3" -> "Clapping.wav" in Sounds/.
    pygame.mixer.Sound supports WAV reliably on Windows; MP3
    through mixer.Sound is only supported on some pygame
    builds, while MP3 through mixer.music works. So file
    sounds are shipped as WAV as well as MP3, and the WAV
    is tried first. Returns the WAV path, or None.
    """
    if not filename.lower().endswith(".mp3"):
        return None
    wav_name = filename[:-4] + ".wav"
    wav_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "Sounds", wav_name)
    return wav_path if os.path.isfile(wav_path) else None


def play_startup_theme():
    """Play the 30-second theme song once, when the window opens.

    Non-blocking, and it never stops the game starting: if pygame
    is missing, the mixer failed, or the file is missing, it just
    returns False (and records the reason in _THEME_ERROR) and
    the game opens with no theme. It plays on pygame.mixer.music
    (its own stream), so it does not clash with the generated
    sound effects, which use mixer.Sound. It plays once per run,
    does not loop, does not move focus, and does not
    auto-advance anything. Returns True if it started.
    """
    global _THEME_PLAYED, _THEME_ERROR
    if _THEME_PLAYED:
        return True
    _THEME_PLAYED = True
    if not SOUND_AVAILABLE:
        _THEME_ERROR = "pygame is not available, so no theme played."
        print("Theme song: " + _THEME_ERROR, file=sys.stderr)
        return False
    try:
        theme_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "Sounds", THEME_SONG_FILE)
        if not os.path.isfile(theme_path):
            _THEME_ERROR = "Theme file missing: Sounds/" + THEME_SONG_FILE
            print("Theme song: " + _THEME_ERROR, file=sys.stderr)
            return False
        pygame.mixer.music.load(theme_path)
        # Theme at half volume, not full blast: the announcer
        # has to speak over this music and be heard clearly.
        pygame.mixer.music.set_volume(0.5)
        pygame.mixer.music.play(loops=0)
        return True
    except Exception as exc:
        _THEME_ERROR = f"Theme song failed to play: {exc}"
        print("Theme song: " + _THEME_ERROR, file=sys.stderr)
        try:
            pygame.mixer.music.stop()
        except Exception:
            pass
        return False


# ---------------------------------------------------------------------------
# Intro sequencer and file sounds (chant, announcer, host, next scene,
# clapping, buy-a-vowel bell + cha-ching, solve music). These are
# methods on WheelFrame below, because the pygame.mixer.Sound
# objects must be kept alive in self._file_sounds while they play,
# and the intro timing uses a wx.Timer so nothing blocks the
# window. Timeline, from window open, in the exact order the
# real Wheel of Fortune show opens: chant, theme,
# announcer, clapping, Pat:
#   0.0 s  chant (3.41 s) -- the audience chants first, alone
#   4.0 s  theme song starts, 30 seconds
#   6.0 s  announcer (32.18 s), while the theme plays
#  38.7 s  clapping (7.52 s), just after the announcer
#  46.7 s  host Pat Sajak says welcome (65.75 s), alone
# After that the game waits: it never auto-starts, and Start Game
# is still pressed by hand. The Next Scene Groove was removed
# and plays nowhere. Solve Music
# plays when the Solve the Phrase dialog opens. The buy-a-vowel
# bell then cha-ching plays in _on_buy_letter for a vowel.
# If a file sound fails, _play_file_sound writes the reason to
# the feedback area instead of skipping silently.
# Delays in INTRO_STEPS are the wait after the previous step.
# ---------------------------------------------------------------------------

# Intro in the exact order the real Wheel of Fortune
# show opens, as Ashley asked on 2026-11-30: chant,
# theme, announcer, clapping, Pat Sajak. That is the
# order the real show opens in: the audience chants
# "WHEEL... FORTUNE!" first, then the theme song
# starts, then the announcer's opening line while the
# theme plays, then the audience clapping, then the
# host Pat Sajak says welcome. (As in the opening of
# the very first Wheel of Fortune, September 19,
# 1983: audience chant, then the theme song, then the
# announcer, then applause, then the host.) The theme
# is on pygame.mixer.music and the other sounds are on
# mixer.Sound channels, so they can play together.
INTRO_STEPS = [
    (0, CHANT_FILE),           # 1. chant first, alone, 3.41 s
    (4000, THEME_SONG_FILE),   # 2. theme starts, 30.0 s
    (2000, ANNOUNCER_FILE),    # 3. announcer, 2 s into the theme, 32.18 s
    (32700, CLAPPING_FILE),    # 4. clapping, just after the announcer, 7.52 s
    (8000, HOST_FILE),         # 5. Pat Sajak, just after the clapping, 65.75 s
]
# The first number in INTRO_STEPS is the wait after
# the previous step, in ms.


# ---------------------------------------------------------------------------
# Game logic. No wx, no sound: pure state, driven by the GUI frame.
# ---------------------------------------------------------------------------

TOSSUP_PRIZE = 1000
TRIPLE_TOSSUP_PRIZE = 2000

# Spelling practice, 2026-12-08 (Ashley's request): the game is
# for learning to spell easy words.
# - The two opening toss-ups are replaced by two spelling words,
#   $1,000 each (see WheelGame.start_spelling_word).
# - With easy_words on, every Wheel puzzle (Rounds 1-4, the
#   Triple Toss-Up and the Bonus Round) is one 2-letter word.
#   The long puzzles in CATEGORY_PHRASES (and Add a Puzzle
#   puzzles) are kept, so switching back is just
#   EASY_WORDS_MODE = False.
EASY_WORDS_MODE = True
EASY_WORDS_CATEGORY = "Little Words"
# Grade levels, 2026-12-08 (Ashley's request), Kindergarten to
# Grade 7; which grade each part uses depends on the
# Difficulty (see DIFFICULTIES below). The words get
# harder as the show goes on, Kindergarten up to Grade 6, all
# easy words. Each new scene moves up one level:
# spelling words = Kindergarten, Round 1 = Grade 1, Round 2 =
# Grade 2, Round 3 = Grade 3, Triple Toss-Up = Kindergarten
# spelling words (Grade 4 only with easy words off),
# Round 4 = Grade 5, Bonus Round = Grade 6.
LEVELS = [
    ("Kindergarten", [
        "AT", "BE", "BY", "WE", "OR", "GO", "UP", "ME", "MY", "NO",
        "SO", "DO", "HE", "IN", "IS", "IT", "ON", "US"]),
    ("Grade 1", [
        "CAT", "DOG", "SUN", "RED", "BIG", "HOT", "BED", "RUN",
        "SIT", "HAT", "CUP", "PEN", "BUS", "BOX", "FOX"]),
    ("Grade 2", [
        "PLAY", "BOOK", "TREE", "FISH", "CAKE", "JUMP", "HOME",
        "MOON", "FROG", "BIRD", "SNOW", "RAIN"]),
    ("Grade 3", [
        "APPLE", "CHAIR", "HOUSE", "WATER", "GREEN", "HAPPY",
        "TABLE", "MOUSE", "PLANT", "SMILE"]),
    ("Grade 4", [
        "FRIEND", "SCHOOL", "WINDOW", "ORANGE", "ANIMAL", "FAMILY",
        "SUMMER", "FLOWER"]),
    ("Grade 5", [
        "BECAUSE", "MORNING", "KITCHEN", "TEACHER", "PICTURE",
        "BROTHER", "HOLIDAY"]),
    ("Grade 6", [
        "DIFFERENT", "FAVORITE", "LIBRARY", "BETWEEN", "THOUGHT",
        "SANDWICH", "BIRTHDAY", "WEATHER"]),
    ("Grade 7", [
        "BEAUTIFUL", "TOMORROW", "ELEPHANT", "IMPORTANT", "CHOCOLATE",
        "VEGETABLE", "ADVENTURE", "DINOSAUR"]),
]

# Difficulty (Ashley, 2026-12-09): which grade each part of the
# show uses. The numbers are places in LEVELS: 0 = Kindergarten,
# 1 = Grade 1, ... 7 = Grade 7. "spelling" is the spelling words at
# the start and the Triple Toss-Up words.
DIFFICULTIES = {
    "Easy":   {"spelling": 0, 1: 0, 2: 1, 3: 2, 4: 3, "bonus": 4},
    "Medium": {"spelling": 0, 1: 1, 2: 2, 3: 3, 4: 5, "bonus": 6},
    "Hard":   {"spelling": 1, 1: 3, 2: 4, 3: 5, 4: 6, "bonus": 7},
}
DIFFICULTY_NAMES = ["Easy", "Medium", "Hard"]
DEFAULT_DIFFICULTY = "Medium"
EASY_TWO_LETTER_WORDS = LEVELS[0][1]
SPELLING_PRIZE = 1000
SPELLING_WORDS = 2
# Triple Toss-Up with easy words on: three spelling words, the
# easiest (Kindergarten) words, $2,000 each.
TRIPLE_SPELLING_WORDS = 3
# Spelling rounds (easy words on, Rounds 1-4): each turn is one
# spin, then the next letter of the word, which Vanna calls out.
# The computer players get their letter right this often.
NPC_SPELL_RIGHT = 0.85
# Clapping after the bell for every right word (Ashley,
# 2026-12-09): the first 3 seconds of Clapping.mp3, faded out.
CLAP_AFTER_BELL_MS = 3000
# The audience says "aww" after every wrong answer (Ashley's
# file, 2026-12-09), right after the wrong-answer sound.
AWW_FILE = "aww.MP3.mp3"
_PRIZE_WORDS = {1000: "one thousand dollars", 2000: "two thousand dollars"}
# A short sentence for each spelling word, so a 2-letter word is
# easy to hear clearly: "my, as in: This is my dog."
SPELLING_EXAMPLES = {
    "AT": "Look at the cat.", "BE": "Be kind.",
    "BY": "Sit by me.", "WE": "We can play.",
    "OR": "Tea or milk.", "GO": "Let us go.",
    "UP": "Look up.", "ME": "Give it to me.",
    "MY": "This is my dog.", "NO": "No, thank you.",
    "SO": "I am so happy.", "DO": "I can do it.",
    "HE": "He is my dad.", "IN": "The cat is in the box.",
    "IS": "The sun is hot.", "IT": "I like it.",
    "ON": "The cup is on the table.", "US": "Come with us.",
}


class WheelGame:
    def __init__(self):
        self.players = []           # [{"name": str, "bank": int}, ...]
        self.current = 0
        self.spun = False           # has the current player spun this turn
        self.must_pass = False      # bankrupt / bankruptcy / wrong solve
        # Real-show turn: the money spin waiting for its free
        # consonant call (0 = none waiting). See spin() and
        # buy_consonant().
        self.spin_value = 0
        self.last_call_repeated = False
        self.game_over = False
        self.winner = None          # player index, or None
        # Round 1 tracking: Round 1 is a proper separate round.
        # round_over / round_winner end Round 1 only; they do
        # not end the whole game and do not start Round 2
        # (Round 2 is started by hand, with its Start button).
        self.round_number = 0       # 0 = no round started, 1 = Round 1
        self.round_over = False
        self.round_winner = None    # player index, or None
        self.round_start_banks = []
        # Mystery wedge (Round 2 only): the wedge landed on,
        # or None. Set by spin(), cleared by a wrong letter,
        # by resolve_mystery(), by solving, or by passing.
        # mystery_letter_count is how many times the guessed
        # letter appeared, for the "$1,000 per letter" choice.
        self.mystery_pending = None  # "MYSTERY_10000" / "MYSTERY_BANKRUPT"
        self.mystery_letter = None
        self.mystery_letter_count = 0
        # Express wedge (Round 3 only): True after landing on
        # EXPRESS, until the next letter guess decides it.
        # express_letter / express_letter_count are the
        # guessed letter and how many times it appeared, for
        # the "$1,000 per letter" Express choice. express_active
        # is True while Express mode is on: letters are then
        # $1,000 per letter without spinning, and a wrong
        # letter in Express mode is Bankrupt.
        self.express_pending = False
        self.express_letter = None
        self.express_letter_count = 0
        self.express_active = False
        # Prize Puzzle (Round 3): True when the Round 3
        # winner has won the prize as well as the bank.
        self.prize_won = False
        # Speed-up (Round 4 only): the host spins, then
        # players guess letters for free. speedup_value is
        # the host's spin value; a correct letter adds that
        # value for each time it appears, a wrong letter
        # passes the turn.
        self.speedup_active = False
        self.speedup_value = 0
        # Bonus Round: bonus_active while the bonus puzzle
        # is in play, bonus_player is the player playing it
        # (most money after Round 4), bonus_won is True
        # when the bonus puzzle is solved in time.
        # bonus_consonants / bonus_vowel are the picks:
        # 3 consonants and 1 vowel, then 10 seconds to solve.
        self.bonus_active = False
        self.bonus_player = None
        self.bonus_won = False
        self.bonus_consonants = []
        self.bonus_vowel = None
        self.bonus_seconds_left = 10
        self.category = ""
        self.phrase = ""            # uppercase, single spaces
        self.positions_revealed = []  # one bool per character (spaces: True)
        self.letters_on_board = set()  # letters currently visible
        self.spins = 0
        self.letters_bought = 0
        self.solves_attempted = 0
        # Letters already guessed in the current phrase
        # (right or wrong), so an NPC never guesses the
        # same letter twice in one phrase. Cleared whenever
        # a new phrase starts (see _new_phrase).
        self.guessed_letters = set()
        # Toss-up: a short puzzle before the main game, like
        # Wheel of Fortune. Letters are revealed one at a time,
        # a player buzzes in and types the whole phrase. A
        # correct toss-up wins $1,000 and that player starts
        # the main game. A wrong toss-up locks that player out
        # of this toss-up only.
        self.tossup_active = False
        self.tossup_category = ""
        self.tossup_phrase = ""
        self.tossup_revealed = []
        self.tossup_out = set()
        self.tossup_winner = None
        self.tossup_buzzer = None
        # Spelling words (in place of the opening toss-ups).
        # easy_words is off by default so the logic tests keep
        # their long puzzles; the window turns it on with
        # EASY_WORDS_MODE. spelling_segment is True from the
        # first spelling word until Round 1 starts;
        # spelling_active is True only while a word is being
        # typed.
        self.easy_words = False
        self.used_easy_words = set()
        self.spelling_segment = False
        self.spelling_active = False
        self.spelling_number = 0
        self.spelling_word = ""
        self.spelling_typed = ""
        self.spelling_player = 0
        self.spelling_kind = "opening"
        self.spelling_prize = SPELLING_PRIZE
        self.difficulty = DEFAULT_DIFFICULTY
        # Spelling rounds: True while the player who spun must
        # call the next letter; spell_value is that spin's money.
        self.spell_waiting = False
        self.spell_value = 0
        # Which toss-up is running: number 1 or 2 for the
        # opening toss-ups, 1-3 for the Triple Toss-Up.
        # tossup_kind is "opening" or "triple"; tossup_prize
        # is $1,000 for the opening toss-ups, $2,000 for
        # each Triple Toss-Up. tossup1_winner / tossup2_winner
        # remember the opening winners, so Toss-Up 2 can fall
        # back to the Toss-Up 1 winner if nobody solves it.
        # triple_index is 0-2 for the three Triple Toss-Ups,
        # triple_winners lists their winners in order,
        # triple_done is True once all three are finished.
        self.tossup_number = 1
        self.tossup_kind = "opening"
        self.tossup_prize = TOSSUP_PRIZE
        self.tossup1_winner = None
        self.tossup2_winner = None
        self.triple_index = 0
        self.triple_winners = []
        self.triple_started = False
        self.triple_done = False

    def tossup_label(self):
        """Plain name for the toss-up now running, for
        NVDA / feedback: "Toss-Up 1", "Toss-Up 2", or
        "Triple Toss-Up 1 of 3" (and 2 / 3 of 3)."""
        if self.tossup_kind == "triple":
            return ("Triple Toss-Up "
                    f"{self.triple_index + 1} of 3")
        return f"Toss-Up {self.tossup_number}"

    def in_game(self):
        return bool(self.players)

    def _new_phrase(self):
        """Clear the guessed-letter list for a new phrase."""
        self.guessed_letters = set()
        self.spell_waiting = False
        self.spell_value = 0
        # Real-show turn: the amount the last money spin landed
        # on, waiting for its consonant call (0 when no call is
        # waiting), and whether the last call was a letter that
        # had already been called (which loses the turn).
        self.spin_value = 0
        self.last_call_repeated = False

    def start_game(self, names):
        # Start Game now starts a toss-up first, then the
        # main phrase. See start_tossup / start_main_phrase.
        self.players = [{"name": n, "bank": 0, "is_npc": False,
                         "voice_id": None} for n in names]
        self.guessed_letters = set()
        self.current = 0
        self.spun = False
        self.must_pass = False
        self.game_over = False
        self.winner = None
        self.round_number = 0
        self.round_over = False
        self.round_winner = None
        self.round_start_banks = []
        self.mystery_pending = None
        self.mystery_letter = None
        self.mystery_letter_count = 0
        self.express_pending = False
        self.express_letter = None
        self.express_letter_count = 0
        self.express_active = False
        self.prize_won = False
        self.speedup_active = False
        self.speedup_value = 0
        self.bonus_active = False
        self.bonus_player = None
        self.bonus_won = False
        self.bonus_consonants = []
        self.bonus_vowel = None
        self.bonus_seconds_left = 10
        self.category = ""
        self.phrase = ""
        self.positions_revealed = []
        self.letters_on_board = set()
        self.spins = 0
        self.letters_bought = 0
        self.solves_attempted = 0
        self.tossup_number = 1
        self.tossup_kind = "opening"
        self.tossup_prize = TOSSUP_PRIZE
        self.tossup1_winner = None
        self.tossup2_winner = None
        self.triple_index = 0
        self.triple_winners = []
        self.triple_started = False
        self.triple_done = False
        self.used_easy_words = set()
        self.spelling_segment = False
        self.spelling_active = False
        self.start_tossup()

    # ----- NPC competitors: Christina, Clyde McBride, Arnold -----
    # Ashley is the human player (player 0). The three NPCs
    # are players 1-3, each with its own Fish Audio voice
    # (see NPC_VOICES). They play the same game, with the
    # same banks, turns and lockouts as a human player.
    # They do NOT peek at the hidden phrase: they guess
    # letters in frequency order (npc_next_letter) and only
    # solve when almost every letter is already revealed
    # (npc_should_solve). npc_take_turn does ONE step at a
    # time -- spin, buy, solve, pass, buzz, or wait -- so
    # the GUI can narrate each step and Pat can read the
    # board between steps, instead of the whole NPC turn
    # happening silently in one go.

    def is_npc(self, player_index):
        """True when that player is an NPC, not Ashley."""
        try:
            return bool(self.players[player_index].get("is_npc"))
        except Exception:
            return False

    def npc_voice_id(self, player_index):
        """That NPC's Fish Audio voice id, or None."""
        try:
            player = self.players[player_index]
        except Exception:
            return None
        if player.get("voice_id"):
            return player["voice_id"]
        return NPC_VOICES.get(player.get("name", ""))

    def _pick_easy_word(self, level=0):
        """A word of this grade level not used yet this game
        (repeats only once the level's words are all used)."""
        level = max(0, min(level, len(LEVELS) - 1))
        words = LEVELS[level][1]
        choices = [w for w in words if w not in self.used_easy_words]
        if not choices:
            self.used_easy_words -= set(words)
            choices = list(words)
        word = random.choice(choices)
        self.used_easy_words.add(word)
        return word

    def _level_for(self, scene):
        """The grade level (place in LEVELS) for a part of the show,
        at this game's difficulty."""
        table = DIFFICULTIES.get(self.difficulty,
                                 DIFFICULTIES[DEFAULT_DIFFICULTY])
        return table.get(scene, 0)

    def _pick_puzzle(self, level=0):
        """(category, phrase) for a new puzzle.

        With easy_words on: one word of the given grade level,
        category "Grade 2 Words" and so on. Otherwise a random
        category and phrase from CATEGORY_PHRASES, as before.
        """
        if self.easy_words:
            level = max(0, min(level, len(LEVELS) - 1))
            return (LEVELS[level][0] + " Words",
                    self._pick_easy_word(level))
        category = random.choice(list(CATEGORY_PHRASES))
        return category, random.choice(CATEGORY_PHRASES[category])

    def start_spelling_word(self, number, kind="opening"):
        """Start spelling word number, in place of a toss-up.

        kind "opening": the two words at the start of the game,
        $1,000 each. kind "triple": the three Triple Toss-Up
        words after Round 3, $2,000 each. Both use the easiest
        (Kindergarten) words. Returns the word.

        The word goes to a human player: Ashley in an NPC
        game; in a humans-only game, the human players take
        turns (or the first one plays them all for one player).
        """
        self.tossup_active = False
        self.spelling_segment = True
        self.spelling_active = True
        self.spelling_kind = kind
        self.spelling_prize = (TRIPLE_TOSSUP_PRIZE if kind == "triple"
                               else SPELLING_PRIZE)
        if kind == "triple":
            if number == 1:
                self.triple_started = True
                self.triple_done = False
                self.triple_winners = []
            self.triple_index = number - 1
        self.spelling_number = number
        self.spelling_word = self._pick_easy_word(
            self._level_for("spelling"))
        self.spelling_typed = ""
        humans = [i for i, p in enumerate(self.players)
                  if not p.get("is_npc")] or [0]
        self.spelling_player = humans[(number - 1) % len(humans)]
        self.current = self.spelling_player
        return self.spelling_word

    def spell_letter(self, letter):
        """Check one typed letter of the spelling word.

        Returns (result, letter):
          ("correct", next_letter) - right, more letters to go
          ("done", last_letter)    - right, word finished,
                                     $1,000 added to the bank
          ("wrong", right_letter)  - wrong, the word ends with
                                     no money
          ("none", "")             - no spelling word running
        """
        if not self.spelling_active:
            return ("none", "")
        letter = (letter or "").strip().upper()[:1]
        expected = self.spelling_word[len(self.spelling_typed)]
        if letter != expected:
            self.spelling_active = False
            return ("wrong", expected)
        self.spelling_typed += letter
        if self.spelling_typed == self.spelling_word:
            self.spelling_active = False
            self.players[self.spelling_player]["bank"] += self.spelling_prize
            if self.spelling_kind == "triple":
                # The last Triple Toss-Up winner starts Round 4.
                self.triple_winners.append(self.spelling_player)
                return ("done", expected)
            # The last word's winner starts Round 1, like the
            # Toss-Up 2 winner did (see start_round_1).
            if self.spelling_number >= SPELLING_WORDS:
                self.tossup2_winner = self.spelling_player
            else:
                self.tossup1_winner = self.spelling_player
            return ("done", expected)
        return ("correct", self.spelling_word[len(self.spelling_typed)])

    def start_game_with_npcs(self, human_name="Ashley"):
        """Start a game: Ashley plus the three NPCs.

        Player 0 is Ashley (human). Players 1-3 are
        Christina, Clyde McBride and Arnold, in that
        order, each with its own voice id. Then Toss-Up 1
        starts, as in start_game. Returns the players.
        """
        name = (human_name or "Ashley").strip() or "Ashley"
        self.start_game([name] + NPC_NAMES)
        for i, npc_name in enumerate(NPC_NAMES, start=1):
            self.players[i]["is_npc"] = True
            self.players[i]["voice_id"] = NPC_VOICES[npc_name]
        return self.players

    # ----- Vanna: the board, not a contestant -----
    # Vanna never appears in self.players. These two
    # methods only build her spoken lines; the GUI speaks
    # them in her voice (speak_text_vanna). count is how
    # many times the letter appears on the board.

    def vanna_reveal_text(self, letter, count):
        """Vanna's line when a letter is guessed / bought.

        One letter: "Vanna shows the letter R. There is 1
        R on the board." Several: "There are 3 Rs on the
        board." None: "Vanna shows the board. There is no
        R on the board." Empty letter or a bad count gives
        "" so nothing is spoken.
        """
        try:
            letter = (letter or "").strip().upper()
            count = int(count)
        except Exception:
            return ""
        if not letter or count < 0:
            return ""
        if count == 0:
            return ("Vanna shows the board. There is no "
                    + letter + " on the board.")
        if count == 1:
            return ("Vanna shows the letter " + letter
                    + ". There is 1 " + letter
                    + " on the board.")
        return ("Vanna shows the letter " + letter
                + ". There are " + str(count) + " "
                + letter + "s on the board.")

    def vanna_tossup_text(self, letter):
        """Vanna's line when a toss-up letter is revealed."""
        letter = (letter or "").strip().upper()
        if not letter:
            return ""
        return "Vanna shows the letter " + letter + "."

    def npc_next_letter(self):
        """The next letter an NPC should guess, by frequency.

        Most common English letters first, skipping letters
        already on the board and letters already guessed in
        this phrase. Returns None when every letter has
        been tried.
        """
        order = "ETAOINSHRDLUCMWFGYPBVKJXQZ"
        for letter in order:
            if letter not in self.letters_on_board \
                    and letter not in self.guessed_letters:
                return letter
        return None

    def npc_should_solve(self):
        """True when an NPC should try to solve the phrase.

        Only when 2 or fewer letters are still hidden, so
        the NPC is solving from a nearly full board, not
        guessing blind. Returns False with no phrase in play.
        """
        if not self.phrase or self.tossup_active:
            return False
        hidden = sum(
            1 for ch, rev in zip(self.phrase,
                                 self.positions_revealed)
            if ch != " " and not rev)
        return hidden <= 2

    def npc_tossup_should_buzz(self):
        """True when an NPC should buzz in on a toss-up.

        Only once at least 3 letters are revealed and at
        least half the toss-up phrase is showing, so the
        NPC is buzzing because it can read most of the
        phrase, not at random.
        """
        if not self.tossup_active:
            return False
        total = sum(1 for ch in self.tossup_phrase if ch != " ")
        revealed = sum(
            1 for ch, rev in zip(self.tossup_phrase,
                                 self.tossup_revealed)
            if ch != " " and rev)
        return revealed >= 3 and revealed * 2 >= total

    def npc_bonus_choose_letters(self):
        """An NPC's Bonus Round picks: 3 consonants, 1 vowel.

        Picks by frequency, skipping R, S, T, L, N, E and
        any letter already on the board. Returns
        (consonants, vowel) -- the vowel may be None if
        every vowel is already on the board.
        """
        consonants = []
        for letter in NPC_CONSONANT_ORDER:
            if len(consonants) >= 3:
                break
            if letter in self.letters_on_board:
                continue
            count = self.bonus_pick_consonant(letter)
            if count is not None:
                consonants.append(letter)
        vowel = None
        for letter in NPC_VOWEL_ORDER:
            if letter in self.letters_on_board:
                continue
            count = self.bonus_pick_vowel(letter)
            if count is not None:
                vowel = letter
                break
        return consonants, vowel

    def npc_take_turn(self):
        """Take ONE automated step for the current NPC.

        Returns a plain dict describing what happened, so
        the GUI can say it out loud in that NPC's voice:
        {"action": "spin"/"buy"/"solve"/"pass"/"buzz"/
        "wait"/"mystery"/"express"/"bonus_picks"/
        "bonus_solve"/"locked_out"/"not_npc"/"none",
        "player": index, "name": str, ...}. The GUI calls
        this again after each step until the turn passes
        to Ashley, the round ends, or the NPC waits (in a
        toss-up, until more letters are revealed).
        """
        if not self.in_game():
            return {"action": "none", "player": self.current,
                    "name": ""}
        player_index = self.current
        name = self.players[player_index]["name"]
        if not self.is_npc(player_index):
            return {"action": "not_npc", "player": player_index,
                    "name": name}
        if self.game_over or self.round_over:
            return {"action": "none", "player": player_index,
                    "name": name}
        # --- Toss-up: buzz when enough is showing, else wait.
        if self.tossup_active:
            if player_index in self.tossup_out:
                return {"action": "locked_out",
                        "player": player_index, "name": name}
            if not self.npc_tossup_should_buzz():
                return {"action": "wait", "player": player_index,
                        "name": name}
            solved = self.solve_tossup(self.tossup_phrase,
                                       player_index)
            return {"action": "buzz", "player": player_index,
                    "name": name, "solved": solved,
                    "prize": self.tossup_prize}
        # --- Bonus Round: only the richest player plays, alone.
        if self.bonus_active:
            if self.bonus_player != player_index:
                return {"action": "none", "player": player_index,
                        "name": name}
            if not self.bonus_ready_to_solve():
                consonants, vowel = \
                    self.npc_bonus_choose_letters()
                return {"action": "bonus_picks",
                        "player": player_index, "name": name,
                        "consonants": consonants, "vowel": vowel}
            solved = self.bonus_solve(self.phrase,
                                      elapsed_seconds=5)
            return {"action": "bonus_solve",
                    "player": player_index, "name": name,
                    "solved": solved}
        # --- Must pass (Bankrupt, wrong solve, and so on).
        if self.must_pass:
            self.pass_turn()
            return {"action": "pass", "player": player_index,
                    "name": name, "reason": "must_pass"}
        # --- Mystery wedge waiting: guess a free letter, take
        # the safe $1,000 per letter (never turn it over).
        if self.mystery_pending:
            letter = self.npc_next_letter()
            if letter is None:
                self.pass_turn()
                return {"action": "pass", "player": player_index,
                        "name": name, "reason": "no_letter"}
            count = (self.buy_vowel(letter)
                     if letter in VOWELS
                     else self.buy_consonant(letter))
            if count is None:
                count = 0
            result = None
            if count > 0:
                result = self.resolve_mystery("take")
            return {"action": "mystery", "player": player_index,
                    "name": name, "letter": letter,
                    "count": count, "result": result}
        # --- Express wedge waiting: guess a free letter,
        # then continue normally (never risk Express mode).
        if self.express_pending:
            letter = self.npc_next_letter()
            if letter is None:
                self.pass_turn()
                return {"action": "pass", "player": player_index,
                        "name": name, "reason": "no_letter"}
            count = (self.buy_vowel(letter)
                     if letter in VOWELS
                     else self.buy_consonant(letter))
            if count is None:
                count = 0
            result = None
            if count > 0:
                result = self.resolve_express("normal")
            return {"action": "express", "player": player_index,
                    "name": name, "letter": letter,
                    "count": count, "result": result}
        # --- Express mode on: guess letters at $1,000 each.
        if self.express_active:
            letter = self.npc_next_letter()
            if letter is None:
                self.pass_turn()
                return {"action": "pass", "player": player_index,
                        "name": name, "reason": "no_letter"}
            count = (self.buy_vowel(letter)
                     if letter in VOWELS
                     else self.buy_consonant(letter))
            return {"action": "buy", "player": player_index,
                    "name": name, "letter": letter,
                    "count": 0 if count is None else count,
                    "bank": self.players[player_index]["bank"],
                    "express_active": True}
        # --- Round 4 speed-up: host spins, then free guesses.
        if self.round_number == 4 and self.speedup_active:
            if not self.spun:
                kind, value = self.spin()
                return {"action": "spin", "player": player_index,
                        "name": name, "kind": kind, "value": value}
            if self.speedup_value <= 0:
                self.pass_turn()
                return {"action": "pass", "player": player_index,
                        "name": name, "reason": "must_pass"}
            letter = self.npc_next_letter()
            if letter is None:
                self.pass_turn()
                return {"action": "pass", "player": player_index,
                        "name": name, "reason": "no_letter"}
            count = (self.buy_vowel(letter)
                     if letter in VOWELS
                     else self.buy_consonant(letter))
            return {"action": "buy", "player": player_index,
                    "name": name, "letter": letter,
                    "count": 0 if count is None else count,
                    "bank": self.players[player_index]["bank"],
                    "speedup": True}
        # --- Real-show normal turn. A money spin waiting for
        # its call: call the most likely consonant (free).
        if self.spin_value > 0:
            letter = self.npc_next_consonant()
            if letter is None:
                self.pass_turn()
                return {"action": "pass", "player": player_index,
                        "name": name, "reason": "no_letter"}
            count = self.buy_consonant(letter)
            return {"action": "buy", "player": player_index,
                    "name": name, "letter": letter,
                    "count": 0 if count is None else count,
                    "bank": self.players[player_index]["bank"]}
        # --- Almost solved: solve from a nearly full board.
        if self.npc_should_solve():
            solved = self.attempt_solve(self.phrase)
            return {"action": "solve", "player": player_index,
                    "name": name, "solved": solved}
        consonants_left, vowels_left = self.hidden_counts()
        bank = self.players[player_index]["bank"]
        # --- No consonants left: buy a vowel, or solve.
        if consonants_left == 0:
            vowel = self.npc_next_vowel()
            if vowels_left > 0 and vowel is not None \
                    and bank >= VOWEL_COST:
                count = self.buy_vowel(vowel)
                return {"action": "buy", "player": player_index,
                        "name": name, "letter": vowel,
                        "count": 0 if count is None else count,
                        "bank": self.players[player_index]["bank"]}
            solved = self.attempt_solve(self.phrase)
            return {"action": "solve", "player": player_index,
                    "name": name, "solved": solved}
        # --- Otherwise spin; the consonant call is the next step.
        kind, value = self.spin()
        if kind == "none":
            self.pass_turn()
            return {"action": "pass", "player": player_index,
                    "name": name, "reason": "must_pass"}
        return {"action": "spin", "player": player_index,
                "name": name, "kind": kind, "value": value}

    def npc_next_consonant(self):
        """The next consonant an NPC should call, by frequency,
        skipping letters already called. None if all are called."""
        for letter in "TNSHRDLCMWFGYPBVKJXQZ":
            if letter not in self.letters_on_board \
                    and letter not in self.guessed_letters:
                return letter
        return None

    def npc_next_vowel(self):
        """The next vowel an NPC should buy, skipping ones called."""
        for letter in NPC_VOWEL_ORDER:
            if letter not in self.letters_on_board \
                    and letter not in self.guessed_letters:
                return letter
        return None

    def start_tossup(self, number=1, kind="opening"):
        """Pick a toss-up phrase and start the toss-up.

        number is 1 or 2 for the opening toss-ups, 1-3 for
        the Triple Toss-Up. kind is "opening" ($1,000) or
        "triple" ($2,000). Every toss-up picks a fresh
        category and phrase from CATEGORY_PHRASES, so
        every toss-up has a category for Pat to announce
        and for NVDA to show. Called with no arguments
        it starts Toss-Up 1, as before.
        """
        category, phrase = self._pick_puzzle(4 if kind == "triple" else 0)
        self.tossup_category = category
        self.tossup_phrase = phrase
        self.tossup_revealed = [ch == " " for ch in phrase]
        self.tossup_out = set()
        self.tossup_winner = None
        self.tossup_buzzer = None
        self.tossup_number = number
        self.tossup_kind = kind
        self.tossup_prize = (TRIPLE_TOSSUP_PRIZE
                             if kind == "triple" else TOSSUP_PRIZE)
        self.tossup_active = True
        self._new_phrase()

    def start_tossup_2(self):
        """Start Toss-Up 2, after Toss-Up 1 ends.

        Remembers the Toss-Up 1 winner first, so Round 1
        can fall back to them if nobody solves Toss-Up 2.
        """
        self.tossup1_winner = self.tossup_winner
        self.start_tossup(number=2, kind="opening")

    def start_triple_tossup(self):
        """Start the Triple Toss-Up, after Round 3 is solved.

        Three $2,000 toss-ups in a row, each with a fresh
        category and phrase. The first one starts here.
        """
        self.triple_started = True
        self.triple_done = False
        self.triple_index = 0
        self.triple_winners = []
        self.start_tossup(number=1, kind="triple")

    def start_next_triple_tossup(self):
        """Start the next Triple Toss-Up, or finish.

        Returns True if another Triple Toss-Up started,
        False if all three are done (triple_done is then
        True and the toss-up is no longer active).
        """
        if self.triple_index >= 2:
            self.triple_done = True
            self.tossup_active = False
            return False
        self.triple_index += 1
        self.start_tossup(number=self.triple_index + 1,
                          kind="triple")
        return True

    def finish_triple_tossup(self):
        """Mark the Triple Toss-Up finished, after the
        third one ends. Round 4 can then start."""
        self.triple_done = True
        self.tossup_active = False

    def current_puzzle_category(self):
        """Category of the puzzle now in play, for Pat
        and for NVDA: the toss-up category while a
        toss-up is running, else the round category."""
        if self.tossup_active:
            return self.tossup_category
        return self.category

    def tossup_board(self):
        """Toss-up phrase with hidden letters as underscores."""
        words = []
        current = []
        for ch, rev in zip(self.tossup_phrase,
                           self.tossup_revealed):
            if ch == " ":
                if current:
                    words.append(" ".join(current))
                    current = []
            else:
                current.append(ch if rev else "_")
        if current:
            words.append(" ".join(current))
        return "   ".join(words)

    def tossup_hidden_count(self):
        return sum(1 for ch, rev in zip(self.tossup_phrase,
                                        self.tossup_revealed)
                   if ch != " " and not rev)

    def reveal_next_tossup_letter(self):
        """Reveal the next hidden toss-up letter, left to right.

        Returns the letter, or None if every letter is shown.
        """
        if not self.tossup_active:
            return None
        for i, ch in enumerate(self.tossup_phrase):
            if ch != " " and not self.tossup_revealed[i]:
                self.tossup_revealed[i] = True
                return ch
        return None

    def solve_tossup(self, text, player_index):
        """Try a toss-up solve. Returns True on a win.

        A correct solve wins the toss-up prize for that
        player ($1,000 for Toss-Up 1 and Toss-Up 2,
        $2,000 for each Triple Toss-Up) and ends that
        toss-up. The winner is remembered: Toss-Up 1 /
        Toss-Up 2 winners for starting Round 1, Triple
        Toss-Up winners in order for starting Round 4.
        A wrong solve locks that player out of this
        toss-up only; if every player is locked out,
        the toss-up ends with no winner.
        """
        self.solves_attempted += 1
        if answer_matches(text, self.tossup_phrase):
            self.tossup_winner = player_index
            self.players[player_index]["bank"] += self.tossup_prize
            if self.tossup_kind == "triple":
                self.triple_winners.append(player_index)
            elif self.tossup_number == 1:
                self.tossup1_winner = player_index
            else:
                self.tossup2_winner = player_index
            self.tossup_active = False
            return True
        self.tossup_out.add(player_index)
        if len(self.tossup_out) >= len(self.players):
            self.tossup_active = False
            self.tossup_winner = None
        return False

    def start_round_1(self):
        """Start Round 1, after Toss-Up 2 ends.

        Round 1 is a proper separate round: round_number = 1,
        round_over = False. It starts with the Toss-Up 2
        winner; if nobody solved Toss-Up 2, the Toss-Up 1
        winner starts it, or player 0 if nobody solved
        either toss-up. Picks a fresh category and phrase
        for Round 1 only.
        """
        category, phrase = self._pick_puzzle(self._level_for(1))
        if self.tossup2_winner is not None:
            starter = self.tossup2_winner
        elif self.tossup1_winner is not None:
            starter = self.tossup1_winner
        elif self.tossup_winner is not None:
            starter = self.tossup_winner
        else:
            starter = 0
        self.current = starter
        self.spelling_segment = False
        self.spelling_active = False
        self.spun = False
        self.must_pass = False
        self.game_over = False
        self.winner = None
        self.round_number = 1
        self.round_over = False
        self.round_winner = None
        self.round_start_banks = [p["bank"] for p in self.players]
        self.mystery_pending = None
        self.mystery_letter = None
        self.mystery_letter_count = 0
        self.category = category
        self._new_phrase()
        self.phrase = phrase
        self.positions_revealed = [ch == " " for ch in phrase]
        self.letters_on_board = set()
        self.spins = 0
        self.letters_bought = 0

    def start_main_phrase(self):
        """Pick the main phrase, after the toss-up ends.

        Kept as the Round 1 entry point: it starts Round 1.
        """
        self.start_round_1()

    def start_round_2(self):
        """Start Round 2, after Round 1 is solved.

        Round 2 is a proper separate round: round_number = 2,
        round_over = False. It starts with the Round 1 winner
        (the solver starts the next round, as on the show).
        No Toss-Up 2 is needed to start Round 2. Picks a
        fresh category and phrase for Round 2 only, keeps
        the banks as they stand, and clears any Mystery
        wedge left over from Round 1 (there cannot be one,
        but it is cleared so Round 2 starts clean).
        """
        category, phrase = self._pick_puzzle(self._level_for(2))
        self.current = (self.round_winner
                        if self.round_winner is not None else 0)
        self.spun = False
        self.must_pass = False
        self.game_over = False
        self.winner = None
        self.round_number = 2
        self.round_over = False
        self.round_winner = None
        self.round_start_banks = [p["bank"] for p in self.players]
        self.mystery_pending = None
        self.mystery_letter = None
        self.mystery_letter_count = 0
        self.category = category
        self._new_phrase()
        self.phrase = phrase
        self.positions_revealed = [ch == " " for ch in phrase]
        self.letters_on_board = set()
        self.spins = 0
        self.letters_bought = 0

    def start_round_3(self):
        """Start Round 3, after Round 2 is solved.

        Round 3 is a proper separate round: round_number = 3,
        round_over = False. It starts with the Round 2 winner
        (the solver starts the next round, as on the show).
        Round 3 is the Prize Puzzle round: the winner wins a
        prize as well as keeping the bank (see prize_won,
        set when the Round 3 phrase is solved). Its wheel
        is mostly $500 to $900 with a top wedge of $3,500,
        and it adds the Express wedge. Picks a fresh category
        and phrase for Round 3 only, keeps the banks as they
        stand, and clears any Mystery / Express wedge left
        over from Round 2.
        """
        category, phrase = self._pick_puzzle(self._level_for(3))
        self.current = (self.round_winner
                        if self.round_winner is not None else 0)
        self.spun = False
        self.must_pass = False
        self.game_over = False
        self.winner = None
        self.round_number = 3
        self.round_over = False
        self.round_winner = None
        self.round_start_banks = [p["bank"] for p in self.players]
        self.mystery_pending = None
        self.mystery_letter = None
        self.mystery_letter_count = 0
        self.express_pending = False
        self.express_letter = None
        self.express_letter_count = 0
        self.express_active = False
        self.prize_won = False
        self.speedup_active = False
        self.speedup_value = 0
        self.bonus_active = False
        self.bonus_player = None
        self.bonus_won = False
        self.category = category
        self._new_phrase()
        self.phrase = phrase
        self.positions_revealed = [ch == " " for ch in phrase]
        self.letters_on_board = set()
        self.spins = 0
        self.letters_bought = 0

    def start_round_4(self):
        """Start Round 4, after the Triple Toss-Up ends.

        Round 4 is a proper separate round: round_number = 4,
        round_over = False. It starts with the winner of
        the third Triple Toss-Up; if nobody solved the
        third one, it starts with the Round 3 winner.
        Round 4 is the speed-up round: the host spins
        (see host_spin), then players take turns guessing
        letters for free, each correct letter worth the
        host's spin value. Its wheel is mostly $500 to
        $900 with a top wedge of $5,000. Picks a fresh
        category and phrase for Round 4 only, keeps the
        banks as they stand.
        """
        category, phrase = self._pick_puzzle(self._level_for(4))
        if self.triple_done and self.triple_winners:
            starter = self.triple_winners[-1]
        elif self.round_winner is not None:
            starter = self.round_winner
        else:
            starter = 0
        self.current = starter
        self.spun = False
        self.must_pass = False
        self.game_over = False
        self.winner = None
        self.round_number = 4
        self.round_over = False
        self.round_winner = None
        self.round_start_banks = [p["bank"] for p in self.players]
        self.mystery_pending = None
        self.mystery_letter = None
        self.mystery_letter_count = 0
        self.express_pending = False
        self.express_letter = None
        self.express_letter_count = 0
        self.express_active = False
        self.prize_won = False
        self.speedup_active = True
        self.speedup_value = 0
        self.bonus_active = False
        self.bonus_player = None
        self.bonus_won = False
        self.category = category
        self._new_phrase()
        self.phrase = phrase
        self.positions_revealed = [ch == " " for ch in phrase]
        self.letters_on_board = set()
        self.spins = 0
        self.letters_bought = 0

    def start_bonus_round(self):
        """Start the Bonus Round, after Round 4 is solved.

        The Bonus Round is played alone by the player with
        the most total money after Round 4 (first player
        wins a tie). It picks a fresh category and phrase,
        and R, S, T, L, N, E are already filled in on the
        board. The player then picks 3 more consonants and
        1 vowel (see bonus_pick_consonant / bonus_pick_vowel),
        and then has 10 seconds to solve (see bonus_solve).
        Solving wins the $25,000 bonus prize. Sets
        round_number = 5 so the wheel, spin and buy rules
        for the main rounds do not apply here.
        """
        if not self.players:
            return None
        bonus_player = max(
            range(len(self.players)),
            key=lambda i: self.players[i]["bank"])
        category, phrase = self._pick_puzzle(self._level_for("bonus"))
        self.current = bonus_player
        self.spun = False
        self.must_pass = False
        self.game_over = False
        self.winner = None
        self.round_number = 5
        self.round_over = False
        self.round_winner = None
        self.round_start_banks = [p["bank"] for p in self.players]
        self.mystery_pending = None
        self.mystery_letter = None
        self.mystery_letter_count = 0
        self.express_pending = False
        self.express_letter = None
        self.express_letter_count = 0
        self.express_active = False
        self.prize_won = False
        self.speedup_active = False
        self.speedup_value = 0
        self.bonus_active = True
        self.bonus_player = bonus_player
        self.bonus_won = False
        self.bonus_consonants = []
        self.bonus_vowel = None
        self.bonus_seconds_left = 10
        self.category = category
        self._new_phrase()
        self.phrase = phrase
        self.positions_revealed = [
            ch == " " or ch in "RSTLNE" for ch in phrase]
        self.letters_on_board = set(
            ch for ch in phrase if ch in "RSTLNE")
        self.spins = 0
        self.letters_bought = 0
        return bonus_player

    def hidden_counts(self):
        """Count hidden consonants and vowels in the phrase."""
        consonants = vowels = 0
        for ch, rev in zip(self.phrase, self.positions_revealed):
            if ch == " " or rev:
                continue
            if ch in VOWELS:
                vowels += 1
            else:
                consonants += 1
        return consonants, vowels

    def state(self):
        """One of: none, over, round_over, must_pass, revealed,
        not_spun, spun, bonus."""
        if not self.in_game():
            return "none"
        if self.game_over:
            return "over"
        if self.bonus_active:
            return "bonus"
        if self.round_over:
            return "round_over"
        if self.must_pass:
            return "must_pass"
        c, v = self.hidden_counts()
        if c == 0 and v == 0:
            return "revealed"
        if not self.spun:
            return "not_spun"
        # A money spin that has been answered with its consonant
        # call is finished: the player may spin again, buy a
        # vowel, or solve, exactly as before spinning. A spin is
        # still "spun" while its consonant call is waiting, or
        # while a Mystery / Express wedge or the Round 4 speed-up
        # is in play.
        if self.spin_value <= 0 and not self.mystery_pending \
                and not self.express_pending and not self.express_active \
                and not (self.round_number == 4 and self.speedup_active
                         and self.speedup_value > 0):
            return "not_spun"
        return "spun"

    def host_spin(self):
        """The host spins in Round 4 (speed-up).

        Returns (kind, value) as spin() does, but adds no
        money yet: the value is kept in speedup_value, and
        each correct letter guessed after it adds that value
        for each time the letter appears (see buy_consonant
        / buy_vowel). A Bankrupt / Bankruptcy wedge wipes
        the bank and passes the turn. Refused, returning
        ("none", 0), when a round is over, the game is over,
        the turn must pass, the toss-up is running, a
        Mystery / Express wedge is waiting, or the host
        has already spun for this turn (spun is True).
        """
        if self.round_number != 4 or self.round_over \
                or self.game_over or self.must_pass \
                or self.tossup_active or self.mystery_pending \
                or self.express_pending or self.express_active \
                or self.spun:
            return ("none", 0)
        self.spins += 1
        space = random.choice(wheel_spaces_for_round(4))
        if isinstance(space, str):
            self.players[self.current]["bank"] = 0
            self.spun = True
            self.speedup_value = 0
            self.must_pass = True
            return ("special", space)
        self.speedup_value = space
        self.spun = True
        return ("dollars", space)

    def spin(self):
        """Spin the wheel. Returns (kind, value) where kind is
        'dollars', 'special', 'mystery' or 'express'. Returns
        ("none", 0) and changes nothing when a round is over,
        the game is over, the turn must pass, the toss-up is
        still running, a Mystery wedge is still waiting for
        its letter, or Express mode is on. In Round 4 this
        is the host's spin (see host_spin): no money is added
        yet, the value is kept for the speed-up guesses.
        The wheel used is the current round's wheel: Round 4
        uses WHEEL_SPACES_ROUND4 (top $5,000), Round 3 uses
        WHEEL_SPACES_ROUND3 (top $3,500, Express wedge),
        Round 2 uses WHEEL_SPACES_ROUND2 (top $3,500,
        Mystery wedges), Round 1 uses WHEEL_SPACES
        (top $2,500). A Mystery wedge sets mystery_pending
        and changes no money yet: the next letter guess
        decides it (see resolve_mystery). An Express wedge
        sets express_pending the same way (see
        resolve_express)."""
        if self.bonus_active:
            return ("none", 0)
        if self.round_number == 4:
            return self.host_spin()
        if self.round_over or self.game_over or self.must_pass \
                or self.tossup_active or self.mystery_pending \
                or self.express_pending or self.express_active:
            return ("none", 0)
        # Real show: a money spin must be answered with a
        # consonant call before the wheel can be spun again,
        # and the wheel cannot be spun once every consonant
        # is showing.
        if self.spin_value > 0:
            return ("none", 0)
        if self.hidden_counts()[0] == 0:
            return ("none", 0)
        self.spins += 1
        space = random.choice(wheel_spaces_for_round(self.round_number))
        if isinstance(space, str) and space.startswith("MYSTERY"):
            # Mystery wedge (Round 2 only): no money yet,
            # no bank wipe, no pass. The next letter guess
            # decides it.
            self.mystery_pending = space
            self.mystery_letter = None
            self.mystery_letter_count = 0
            self.spun = True
            return ("mystery", space)
        if isinstance(space, str) and space == "EXPRESS":
            # Express wedge (Round 3 only): no money yet,
            # no bank wipe, no pass. The next letter guess
            # decides it.
            self.express_pending = True
            self.express_letter = None
            self.express_letter_count = 0
            self.spun = True
            return ("express", space)
        if isinstance(space, str):
            # Bankrupt or Bankruptcy: wipe the bank, turn must pass.
            self.players[self.current]["bank"] = 0
            self.spun = True
            self.must_pass = True
            return ("special", space)
        # Real show: the spin itself pays nothing. The amount
        # waits for the consonant call (see buy_consonant),
        # which pays it once for each time the letter appears.
        self.spin_value = space
        self.spun = True
        return ("dollars", space)

    def resolve_express(self, choice):
        """Settle an Express wedge after a correct letter guess.

        choice is "express" or "normal". "express" turns
        Express mode on and adds $1,000 for each time the
        guessed letter appeared. "normal" keeps the revealed
        letters, adds no money for that letter, and plays
        on normally. Returns ("express", amount) or
        ("normal", 0), or None if no Express wedge is
        waiting, or no correct letter has been guessed for
        it yet. The wedge is cleared either way, except
        that "express" leaves express_active on."""
        if not self.express_pending or self.express_letter_count <= 0:
            return None
        count = self.express_letter_count
        self.express_pending = False
        self.express_letter = None
        self.express_letter_count = 0
        if choice == "express":
            amount = 1000 * count
            self.players[self.current]["bank"] += amount
            self.express_active = True
            return ("express", amount)
        if choice == "normal":
            return ("normal", 0)
        return None

    def resolve_mystery(self, choice):
        """Settle a Mystery wedge after a correct letter guess.

        choice is "take" or "turn". "take" adds $1,000 for
        each time the guessed letter appeared. "turn" reveals
        what is underneath: $10,000 for MYSTERY_10000, or
        Bankrupt (bank wiped, turn must pass) for
        MYSTERY_BANKRUPT. Returns (kind, value) -- ("take",
        amount), ("turn", 10000) or ("turn", "BANKRUPT") --
        or None if no Mystery wedge is waiting, or no
        correct letter has been guessed for it yet. The
        wedge is cleared either way it is settled."""
        if not self.mystery_pending or self.mystery_letter_count <= 0:
            return None
        wedge = self.mystery_pending
        count = self.mystery_letter_count
        self.mystery_pending = None
        self.mystery_letter = None
        self.mystery_letter_count = 0
        if choice == "take":
            amount = 1000 * count
            self.players[self.current]["bank"] += amount
            return ("take", amount)
        if choice == "turn":
            if wedge == "MYSTERY_10000":
                self.players[self.current]["bank"] += 10000
                return ("turn", 10000)
            # MYSTERY_BANKRUPT underneath: bank wiped, pass.
            self.players[self.current]["bank"] = 0
            self.must_pass = True
            return ("turn", "BANKRUPT")
        return None

    def _reveal(self, letter):
        count = 0
        for i, ch in enumerate(self.phrase):
            if ch == letter and not self.positions_revealed[i]:
                self.positions_revealed[i] = True
                count += 1
        self.letters_on_board.add(letter)
        return count

    def buy_consonant(self, letter):
        """Buy a consonant for $250. Returns number of letters
        revealed, or None when the buy is not allowed (a round
        is over, toss-up running, or not enough money) -- the bank
        is never taken below $0. EXCEPTIONS: when a Mystery
        wedge is waiting (Round 2), this guess is FREE -- it
        is the Mystery letter guess, not a purchase -- and it
        sets mystery_letter_count for resolve_mystery(). A
        wrong Mystery guess (0 letters) clears the wedge.
        When an Express wedge is waiting (Round 3), this
        guess is also FREE, and it sets express_letter_count
        for resolve_express(). A wrong Express guess clears
        the wedge. When Express mode is ON, a correct letter
        adds $1,000 for each time it appears, and a wrong
        letter is Bankrupt (bank wiped, turn must pass).
        In Round 4 (speed-up), a guess after the host's spin
        is FREE: a correct letter adds the host's spin value
        for each time it appears, a wrong letter passes the
        turn. A guess before the host spins is refused."""
        if self.round_over or self.game_over or self.tossup_active \
                or self.bonus_active:
            return None
        if isinstance(letter, str) and len(letter) == 1:
            self.guessed_letters.add(letter.upper())
        if self.mystery_pending:
            count = self._reveal(letter)
            self.mystery_letter = letter
            self.mystery_letter_count = count
            if count == 0:
                self.mystery_pending = None
                self.mystery_letter = None
                self.mystery_letter_count = 0
            return count
        if self.express_pending:
            count = self._reveal(letter)
            self.express_letter = letter
            self.express_letter_count = count
            if count == 0:
                self.express_pending = False
                self.express_letter = None
                self.express_letter_count = 0
            return count
        if self.express_active:
            count = self._reveal(letter)
            if count == 0:
                self.players[self.current]["bank"] = 0
                self.express_active = False
                self.must_pass = True
            else:
                self.players[self.current]["bank"] += 1000 * count
            return count
        if self.round_number == 4 and self.speedup_active:
            if self.speedup_value <= 0:
                return None
            count = self._reveal(letter)
            if count == 0:
                self.speedup_value = 0
                self.must_pass = True
            else:
                self.players[self.current]["bank"] += \
                    self.speedup_value * count
            return count
        # Normal play, real-show rules: the consonant call
        # answers a money spin. It is free, and pays the spin
        # amount once for each time the letter appears. A
        # letter that is not in the puzzle, or one that has
        # already been called, loses the turn. Refused (None)
        # when no money spin is waiting for its call.
        if self.spin_value <= 0:
            return None
        letter = (letter or "").strip().upper()
        if len(letter) != 1 or not letter.isalpha() or letter in VOWELS:
            return None
        value = self.spin_value
        self.spin_value = 0
        self.spun = False
        self.letters_bought += 1
        if letter in self.letters_on_board:
            self.last_call_repeated = True
            self.must_pass = True
            return 0
        self.last_call_repeated = False
        count = self._reveal(letter)
        if count == 0:
            self.must_pass = True
        else:
            self.players[self.current]["bank"] += value * count
        return count

    def buy_vowel(self, letter):
        """Buy a vowel for $100. Returns number of letters
        revealed, or None when the buy is not allowed (a round
        is over, toss-up running, or not enough money) -- the bank
        is never taken below $0. EXCEPTIONS: when a Mystery
        wedge is waiting (Round 2), this guess is FREE, as
        for a consonant above. The same free-guess rule
        applies for an Express wedge waiting (Round 3),
        for Express mode (Round 3, $1,000 per letter, wrong
        letter is Bankrupt), and for the Round 4 speed-up
        (free guess after the host spins, worth the host's
        spin value per letter)."""
        if self.round_over or self.game_over or self.tossup_active \
                or self.bonus_active:
            return None
        if isinstance(letter, str) and len(letter) == 1:
            self.guessed_letters.add(letter.upper())
        if self.mystery_pending:
            count = self._reveal(letter)
            self.mystery_letter = letter
            self.mystery_letter_count = count
            if count == 0:
                self.mystery_pending = None
                self.mystery_letter = None
                self.mystery_letter_count = 0
            return count
        if self.express_pending:
            count = self._reveal(letter)
            self.express_letter = letter
            self.express_letter_count = count
            if count == 0:
                self.express_pending = False
                self.express_letter = None
                self.express_letter_count = 0
            return count
        if self.express_active:
            count = self._reveal(letter)
            if count == 0:
                self.players[self.current]["bank"] = 0
                self.express_active = False
                self.must_pass = True
            else:
                self.players[self.current]["bank"] += 1000 * count
            return count
        if self.round_number == 4 and self.speedup_active:
            if self.speedup_value <= 0:
                return None
            count = self._reveal(letter)
            if count == 0:
                self.speedup_value = 0
                self.must_pass = True
            else:
                self.players[self.current]["bank"] += \
                    self.speedup_value * count
            return count
        # Normal play, real-show rules: a vowel costs
        # VOWEL_COST ($250) from the bank and needs no spin,
        # but not while a money spin is still waiting for its
        # consonant call. A vowel that is not in the puzzle,
        # or one already called, loses the turn (the $250 is
        # still spent).
        if self.spin_value > 0:
            return None
        letter = (letter or "").strip().upper()
        if len(letter) != 1 or letter not in VOWELS:
            return None
        if self.players[self.current]["bank"] < VOWEL_COST:
            return None
        self.players[self.current]["bank"] -= VOWEL_COST
        self.letters_bought += 1
        if letter in self.letters_on_board:
            self.last_call_repeated = True
            self.must_pass = True
            return 0
        self.last_call_repeated = False
        count = self._reveal(letter)
        if count == 0:
            self.must_pass = True
        return count

    def bonus_pick_consonant(self, letter):
        """Pick one Bonus Round consonant. Returns the number
        of times it appears in the bonus phrase, or None when
        the pick is not allowed: no Bonus Round running, 3
        consonants already picked, the letter is a vowel, or
        it is already on the board. A pick is free and does
        not need a spin. R, S, T, L, N, E are already on the
        board, so picking one of them is refused."""
        if not self.bonus_active:
            return None
        letter = (letter or "").strip().upper()
        if len(letter) != 1 or not letter.isalpha() \
                or letter in VOWELS or letter in self.bonus_consonants \
                or letter in self.letters_on_board \
                or len(self.bonus_consonants) >= 3:
            return None
        self.bonus_consonants.append(letter)
        return self._reveal(letter)

    def bonus_pick_vowel(self, letter):
        """Pick the Bonus Round vowel. Returns the number of
        times it appears, or None when the pick is not
        allowed: no Bonus Round running, a vowel already
        picked, or the letter is not a vowel / is already
        on the board. A pick is free."""
        if not self.bonus_active:
            return None
        letter = (letter or "").strip().upper()
        if len(letter) != 1 or not letter.isalpha() \
                or letter not in VOWELS or self.bonus_vowel is not None \
                or letter in self.letters_on_board:
            return None
        self.bonus_vowel = letter
        return self._reveal(letter)

    def bonus_ready_to_solve(self):
        """True when the 3 consonants and 1 vowel are picked."""
        return self.bonus_active \
            and len(self.bonus_consonants) == 3 \
            and self.bonus_vowel is not None

    def bonus_tick(self):
        """One second of the Bonus Round's 10-second solve.

        Returns the seconds left. At 0 the Bonus Round ends:
        bonus_active is False, game_over is True, and
        bonus_won stays False. Returns None when no Bonus
        Round is running."""
        if not self.bonus_active:
            return None
        self.bonus_seconds_left -= 1
        if self.bonus_seconds_left <= 0:
            self.bonus_seconds_left = 0
            self.bonus_active = False
            self.game_over = True
            return 0
        return self.bonus_seconds_left

    def bonus_solve(self, text, elapsed_seconds=None):
        """Try to solve the Bonus Round phrase.

        Returns True on a win: the bonus prize ($25,000) is
        added to the bonus player's bank, bonus_won is True,
        and the game ends cleanly (game_over True).
        Returns False when the picks are not finished, when
        the time is up (elapsed_seconds over 10, or the
        timer already ran out), or when the guess is wrong --
        a wrong guess ends the Bonus Round and the game.
        elapsed_seconds is the time the player took to type
        the solve; when it is not given, the timer count
        (bonus_seconds_left) decides instead."""
        if not self.bonus_active:
            return False
        if not self.bonus_ready_to_solve():
            return False
        if elapsed_seconds is not None and elapsed_seconds > 10:
            self.bonus_active = False
            self.game_over = True
            return False
        if elapsed_seconds is None and self.bonus_seconds_left <= 0:
            self.bonus_active = False
            self.game_over = True
            return False
        self.solves_attempted += 1
        if answer_matches(text, self.phrase):
            self.players[self.bonus_player]["bank"] += BONUS_PRIZE
            self.bonus_won = True
            self.bonus_active = False
            self.round_over = True
            self.round_winner = self.bonus_player
            self.winner = self.bonus_player
            self.game_over = True
            return True
        self.bonus_active = False
        self.game_over = True
        return False

    def attempt_solve(self, text):
        """Try to solve the phrase. Returns True on a win.

        A correct solve ends the current round cleanly:
        round_over is True, round_winner is the solver, and
        the bank is kept. It does NOT set game_over and does
        NOT start the next round (the next round is started
        by hand, with its Start Round button). Solving a
        Round 3 phrase also wins the Prize Puzzle prize
        (prize_won True). Solving forfeits any waiting
        Mystery or Express wedge, and ends Express mode and
        the speed-up value, so they are cleared first.
        The Bonus Round has its own solve (bonus_solve);
        this one refuses while the Bonus Round is running."""
        self.solves_attempted += 1
        if self.round_over or self.game_over or self.bonus_active:
            return False
        self.mystery_pending = None
        self.mystery_letter = None
        self.mystery_letter_count = 0
        self.express_pending = False
        self.express_letter = None
        self.express_letter_count = 0
        self.express_active = False
        self.speedup_value = 0
        self.spin_value = 0
        if answer_matches(text, self.phrase):
            self.round_over = True
            self.round_winner = self.current
            self.winner = self.current
            if self.round_number == 3:
                self.prize_won = True
            return True
        # Wrong solve: the turn passes, but the money is kept.
        self.must_pass = True
        return False

    # --- Spelling rounds (easy words on, Rounds 1 to 4) -------------

    def spell_round_active(self):
        """True in Rounds 1-4 with easy words on. Each turn is one
        spin, then the next letter of the word."""
        return bool(self.easy_words and 1 <= self.round_number <= 4
                    and self.players and not self.round_over
                    and not self.game_over and not self.bonus_active
                    and not self.tossup_active
                    and not self.spelling_segment)

    def spell_next_letter(self):
        """The next letter of the word still to spell, or ""."""
        for ch, rev in zip(self.phrase, self.positions_revealed):
            if ch != " " and not rev:
                return ch
        return ""

    def spell_pass_turn(self):
        """The turn goes to the next player."""
        self.spell_waiting = False
        self.spell_value = 0
        self.current = (self.current + 1) % len(self.players)
        self.spun = False
        self.must_pass = False

    def spell_spin(self):
        """One spin in a spelling round. Returns (kind, value):
          ("dollars", amount) - call the next letter for amount
          ("bankrupt", 0)     - this round's money is lost, the
                                turn passes
          ("lose_turn", 0)    - the turn passes
          ("none", 0)         - no spin now
        Mystery and Express wedges count as $1,000."""
        if not self.spell_round_active() or self.spell_waiting:
            return ("none", 0)
        self.spins += 1
        space = random.choice(wheel_spaces_for_round(self.round_number))
        if space == "BANKRUPT":
            i = self.current
            start = (self.round_start_banks[i]
                     if i < len(self.round_start_banks) else 0)
            self.players[i]["bank"] = min(self.players[i]["bank"], start)
            self.spell_pass_turn()
            return ("bankrupt", 0)
        if space == "BANKRUPTCY":
            self.spell_pass_turn()
            return ("lose_turn", 0)
        self.spell_value = space if isinstance(space, int) else 1000
        self.spell_waiting = True
        self.spun = True
        return ("dollars", self.spell_value)

    def spell_type_letter(self, letter):
        """The player who spun calls the next letter. Returns
        (result, right_letter):
          ("correct", L) - right: L goes up, the money is won,
                           the turn passes
          ("done", L)    - right, and it was the last letter:
                           this player wins the round
          ("wrong", L)   - wrong: no money, the turn passes and
                           the next player gets the same letter
          ("none", "")   - nobody is waiting to call a letter"""
        if not self.spell_waiting:
            return ("none", "")
        expected = self.spell_next_letter()
        value = self.spell_value
        self.spell_waiting = False
        letter = (letter or "").strip().upper()[:1]
        if letter != expected:
            self.spell_pass_turn()
            return ("wrong", expected)
        for i, (ch, rev) in enumerate(zip(self.phrase,
                                          self.positions_revealed)):
            if ch != " " and not rev:
                self.positions_revealed[i] = True
                break
        self.letters_on_board.add(expected)
        self.players[self.current]["bank"] += value
        if not self.spell_next_letter():
            self.attempt_solve(self.phrase)
            return ("done", expected)
        self.spell_pass_turn()
        return ("correct", expected)

    def npc_spell_letter(self):
        """The letter a computer player calls: usually right."""
        expected = self.spell_next_letter()
        if not expected or random.random() < NPC_SPELL_RIGHT:
            return expected
        return random.choice([c for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
                              if c != expected])

    def pass_turn(self):
        if self.game_over or self.round_over:
            return
        # Passing forfeits any waiting Mystery or Express
        # wedge, and ends Express mode and the speed-up value.
        self.mystery_pending = None
        self.mystery_letter = None
        self.mystery_letter_count = 0
        self.express_pending = False
        self.express_letter = None
        self.express_letter_count = 0
        self.express_active = False
        self.speedup_value = 0
        self.spin_value = 0
        self.last_call_repeated = False
        self.current = (self.current + 1) % len(self.players)
        self.spun = False
        self.must_pass = False


# ---------------------------------------------------------------------------
# Small modal dialogs (native controls, Enter to confirm).
# ---------------------------------------------------------------------------

class LetterDialog(wx.Dialog):
    """Ask for one letter: a consonant or a vowel."""

    def __init__(self, parent, kind):
        self.kind = kind
        title = ("Call a consonant" if kind == "consonant"
                 else "Buy a " + kind)
        super().__init__(parent, title=title,
                         style=wx.DEFAULT_DIALOG_STYLE)
        self.SetName(title + " dialog")
        sizer = wx.BoxSizer(wx.VERTICAL)
        if kind == "consonant":
            prompt = ("Type one consonant (any letter except A, E, I, O, U). "
                      "It is free: you win the spin amount for each time "
                      "it appears. A letter that is not there, or already "
                      "called, loses your turn.")
        else:
            prompt = ("Type one vowel: A, E, I, O, or U. Cost: $250. "
                      "A vowel that is not there, or already called, "
                      "loses your turn.")
        label = wx.StaticText(self, label=prompt)
        label.SetName("Letter instructions")
        sizer.Add(label, 0, wx.ALL, 10)
        self.field = wx.TextCtrl(self, size=(140, -1), style=wx.TE_PROCESS_ENTER)
        self.field.SetMaxLength(1)
        self.field.SetName("Letter to buy")
        sizer.Add(self.field, 0, wx.ALL, 10)
        buttons = self.CreateButtonSizer(wx.OK | wx.CANCEL)
        sizer.Add(buttons, 0, wx.ALL, 10)
        self.SetSizer(sizer)
        self.Fit()
        self.field.Bind(wx.EVT_TEXT_ENTER, self.on_enter)
        self.Bind(wx.EVT_BUTTON, self.on_ok, id=wx.ID_OK)

    def _valid(self):
        val = self.field.GetValue().strip().upper()
        ok = len(val) == 1 and val.isalpha()
        if self.kind == "consonant":
            ok = ok and val not in VOWELS
        else:
            ok = ok and val in VOWELS
        return ok, val

    def on_enter(self, event):
        ok, val = self._valid()
        if ok:
            self.field.SetValue(val)
            self.EndModal(wx.ID_OK)
        else:
            self.field.SelectAll()
            self.field.SetFocus()

    def on_ok(self, event):
        ok, val = self._valid()
        if ok:
            self.field.SetValue(val)
            self.EndModal(wx.ID_OK)
        else:
            self.field.SelectAll()
            self.field.SetFocus()

    def open(self):
        """Show the dialog modally. Returns the letter, or None if cancelled."""
        self.field.SetValue("")
        self.field.SetFocus()
        if self.ShowModal() == wx.ID_OK:
            return self.field.GetValue().strip().upper()
        return None


class AddPuzzleDialog(wx.Dialog):
    """Add a puzzle: choose or type a category, type a phrase.

    Only native controls with labels and accessible names.
    If the puzzle is not valid, the reason is shown as text in
    the dialog and focus goes back to the box to fix."""

    def __init__(self, parent):
        super().__init__(parent, title="Add a Puzzle",
                         style=wx.DEFAULT_DIALOG_STYLE)
        self.SetName("Add a Puzzle dialog")
        self.result_message = ""
        sizer = wx.BoxSizer(wx.VERTICAL)

        intro = wx.StaticText(
            self,
            label="Choose a category from the list or type a new one. "
                  "Then type the phrase and press Save Puzzle.")
        intro.SetName("Add puzzle instructions")
        sizer.Add(intro, 0, wx.ALL, 10)

        cat_label = wx.StaticText(self, label="&Category:")
        sizer.Add(cat_label, 0, wx.LEFT | wx.RIGHT | wx.TOP, 10)
        self.category_ctrl = wx.ComboBox(
            self, choices=sorted(CATEGORY_PHRASES), style=wx.CB_DROPDOWN,
            size=(320, -1))
        self.category_ctrl.SetName("Category")
        sizer.Add(self.category_ctrl, 0, wx.ALL, 10)

        phrase_label = wx.StaticText(
            self, label=f"&Phrase (letters and spaces, up to "
                        f"{MAX_PUZZLE_PHRASE} characters):")
        sizer.Add(phrase_label, 0, wx.LEFT | wx.RIGHT | wx.TOP, 10)
        self.phrase_ctrl = wx.TextCtrl(
            self, size=(320, -1), style=wx.TE_PROCESS_ENTER)
        self.phrase_ctrl.SetMaxLength(MAX_PUZZLE_PHRASE + 10)
        self.phrase_ctrl.SetName("Phrase")
        sizer.Add(self.phrase_ctrl, 0, wx.ALL, 10)

        self.error_label = wx.StaticText(self, label="")
        self.error_label.SetName("Problem with the puzzle")
        sizer.Add(self.error_label, 0, wx.ALL, 10)

        row = wx.BoxSizer(wx.HORIZONTAL)
        save = wx.Button(self, wx.ID_OK, label="&Save Puzzle")
        save.SetName("Save Puzzle")
        save.SetDefault()
        cancel = wx.Button(self, wx.ID_CANCEL, label="Cancel")
        cancel.SetName("Cancel")
        row.Add(save, 0, wx.RIGHT, 10)
        row.Add(cancel, 0)
        sizer.Add(row, 0, wx.ALL, 10)

        self.SetSizer(sizer)
        self.Fit()
        self.phrase_ctrl.Bind(wx.EVT_TEXT_ENTER, self.on_save)
        save.Bind(wx.EVT_BUTTON, self.on_save)
        self.category_ctrl.SetFocus()

    def on_save(self, event):
        ok, message = add_custom_puzzle(
            self.category_ctrl.GetValue(), self.phrase_ctrl.GetValue())
        if ok:
            self.result_message = message
            self.EndModal(wx.ID_OK)
            return
        # Show the reason as text and ring the bell, then put
        # focus back on the box that needs fixing.
        self.error_label.SetLabel(message)
        self.Layout()
        self.Fit()
        wx.Bell()
        if "category" in message.lower():
            self.category_ctrl.SetFocus()
        else:
            self.phrase_ctrl.SetFocus()
            self.phrase_ctrl.SelectAll()


class SolveDialog(wx.Dialog):
    """Ask for the full phrase, showing the board Pat is presenting.

    The dialog shows the category and the board exactly as it
    stands: revealed letters, underscores for hidden letters.
    It never shows the hidden answer. The "Hear the board"
    button speaks that board (category, each word as revealed
    letters and "blank", how many letters are still hidden).
    It tries Pat Sajak's Fish Audio voice first
    (speak_text_pat, key from fish_audio_key.txt), and falls
    back to the built-in Windows voice, or NVDA reading the
    board text if Windows speech is unavailable too. If Pat
    is not available, the reason is written in the feedback
    area in plain words.
    """

    def __init__(self, parent, category="", board_display="",
                 board_speech=""):
        super().__init__(parent, title="Solve the Phrase",
                         style=wx.DEFAULT_DIALOG_STYLE)
        self.SetName("Solve the phrase dialog")
        self.board_speech = board_speech
        sizer = wx.BoxSizer(wx.VERTICAL)
        label = wx.StaticText(self, label="Type the whole phrase. "
                                          "Use spaces between words.")
        label.SetName("Solve instructions")
        sizer.Add(label, 0, wx.ALL, 10)
        # Pat presents the board: category + board, as text NVDA
        # can read. The board is a read-only text box (focusable,
        # so NVDA reads it when you Tab to it), not a static
        # label that Tab skips over.
        category_label = wx.StaticText(
            self, label="Category: " + (category or "(no game)"))
        category_label.SetName("Category")
        sizer.Add(category_label, 0, wx.ALL, 10)
        board_label = wx.StaticText(self, label="Phrase board:")
        board_label.SetName("Phrase board label")
        sizer.Add(board_label, 0, wx.LEFT | wx.RIGHT | wx.TOP, 10)
        self.board_ctrl = wx.TextCtrl(
            self, value=board_display, size=(380, 60),
            style=wx.TE_MULTILINE | wx.TE_READONLY)
        self.board_ctrl.SetName("Phrase board")
        sizer.Add(self.board_ctrl, 0, wx.ALL | wx.EXPAND, 10)
        self.hear_button = wx.Button(self, label="&Hear the board")
        self.hear_button.SetName("Hear the board")
        self.hear_button.SetToolTip(
            "Hear the category and the phrase board: revealed "
            "letters and blanks for hidden letters.")
        self.hear_button.Bind(wx.EVT_BUTTON, self.on_hear_board)
        sizer.Add(self.hear_button, 0, wx.ALL, 10)
        self.field = wx.TextCtrl(self, size=(380, -1), style=wx.TE_PROCESS_ENTER)
        self.field.SetName("Your solution")
        sizer.Add(self.field, 0, wx.ALL, 10)
        buttons = self.CreateButtonSizer(wx.OK | wx.CANCEL)
        sizer.Add(buttons, 0, wx.ALL, 10)
        self.SetSizer(sizer)
        self.Fit()
        self.field.Bind(wx.EVT_TEXT_ENTER, self.on_enter)
        self.Bind(wx.EVT_BUTTON, self.on_ok, id=wx.ID_OK)

    def on_hear_board(self, event):
        """Speak the board in Pat's voice, or fall back.

        Tries Pat Sajak's Fish Audio voice first. If Pat is
        not available right now, or the Pat attempt fails,
        falls back to the Windows voice, and if that fails
        too, puts focus on the board text so NVDA reads it.
        The fallback runs on the main thread (wx.CallAfter)
        because the Pat failure is reported from a background
        thread. The reason Pat was not used is written in
        the feedback area, in plain words, never with the key.
        """
        if not self.board_speech:
            self.board_ctrl.SetFocus()
            return
        started, reason = speak_text_pat(
            self.board_speech,
            on_failed=lambda r: wx.CallAfter(
                self._hear_board_fallback, r))
        if started:
            return
        self._hear_board_fallback(reason)

    def _hear_board_fallback(self, reason):
        """Windows voice (then NVDA) after Pat was not used."""
        if reason:
            parent = None
            get_parent = getattr(self, "GetParent", None)
            if callable(get_parent):
                try:
                    parent = get_parent()
                except Exception:
                    parent = None
            if parent is not None and hasattr(parent,
                                             "append_feedback"):
                try:
                    parent.append_feedback(
                        "Hear the board: " + reason + ".")
                except Exception:
                    pass
        if self.board_speech and speak_text_windows(self.board_speech):
            return
        # No Windows speech: put focus on the board text so
        # NVDA reads it out loud instead.
        self.board_ctrl.SetFocus()

    def _valid(self):
        return bool(self.field.GetValue().strip())

    def on_enter(self, event):
        if self._valid():
            self.EndModal(wx.ID_OK)
        else:
            self.field.SetFocus()

    def on_ok(self, event):
        if self._valid():
            self.EndModal(wx.ID_OK)
        else:
            self.field.SetFocus()

    def open(self):
        """Show the dialog modally. Returns the phrase, or None if cancelled."""
        self.field.SetValue("")
        self.field.SetFocus()
        if self.ShowModal() == wx.ID_OK:
            return self.field.GetValue().strip()
        return None


# ---------------------------------------------------------------------------
# Main window.
# ---------------------------------------------------------------------------

HELP_TEXT = """AUDIO WHEEL OF FORTUNE - HELP

Setup:
- Choose how many players (1 to 3) and press Start Game.
- The program picks a category and a phrase. Hidden letters are
  shown as underscores.

On your turn:
- Spin the Wheel: 24 spaces with dollar amounts, plus Bankrupt and
  Bankruptcy. A dollar amount is added to your bank. In Round 2
  there are also two Mystery wedges: land on one, guess a correct
  letter (that guess is free), and you can take $1,000 for each
  time the letter appears, or turn the wedge over -- $10,000 is
  underneath one of them, Bankrupt is underneath the other.
- Bankrupt or Bankruptcy: you lose your whole bank and must pass
  the turn.
- After a money spin you may:
  - Buy a Consonant for $250
  - Buy a Vowel for $100
  - Spin the Wheel again
  - Solve the Phrase
  - Give Up (pass the turn)
- A letter you buy appears in the phrase if it is in it. If it is
  not in the phrase, you lose the money. You cannot buy a letter
  that is already on the board.
- You may also Solve the Phrase or Give Up at any time.
- A wrong guess at the phrase passes your turn. You keep your money.
- Solving the phrase correctly wins the round you are in. You keep
  your bank. After Round 1, press Start Round 2 to play Round 2.
  After Round 2, press Start Round 3 to play Round 3. After
  Round 3, press Start Triple Toss-Up for three $2,000
  toss-ups, then press Start Round 4 to play Round 4. After
  Round 4, press Start Bonus Round to play the Bonus Round.
- The game opens with Toss-Up 1 and Toss-Up 2, each $1,000.
  The winner of Toss-Up 2 starts Round 1. Every puzzle has
  a category: Pat says the category out loud before the
  puzzle starts, and the category is shown in the game
  text, so NVDA can read it too.
- Round 3 is the Prize Puzzle round: the winner wins a prize
  as well as keeping the bank. Round 3 adds the Express wedge:
  land on it, guess a correct letter (that guess is free), and
  you can play Express -- $1,000 for each time a letter
  appears, without spinning -- or continue normally. A wrong
  letter in Express mode is Bankrupt.
- Round 4 is the speed-up round: the host spins, then players
  take turns guessing letters for free. Each correct letter is
  worth the host's spin value for each time it appears. A wrong
  letter passes the turn. The top wedge in Round 4 is $5,000.
- Bonus Round: the player with the most money plays alone.
  R, S, T, L, N and E are already on the board. Pick 3 more
  consonants and 1 vowel, then you have 10 seconds to solve.
  Solving wins the $25,000 bonus prize. The clock sound
  plays while you solve.
- When every letter is revealed, you can only Solve or Give Up.

Add a Puzzle (Alt+A):
- Press Add a Puzzle to add your own puzzle. You can do this
  at any time, before or during a game.
- Category: choose one from the list with the arrow keys, or
  type a new one, for example Before & After.
- Phrase: type the answer. Use letters and spaces only, at
  least 3 letters and up to 30 characters. Spell out numbers
  and leave out punctuation. Upper or lower case is fine.
- Press Save Puzzle or Enter to save it, or Cancel to close
  without saving. If something needs fixing, the reason is
  written in the dialog and you go back to the box to fix it.
- The result is written in the feedback area.
- Your puzzles are saved in custom_puzzles.json in the game
  folder. They can come up in any round, in this game and in
  later games. The built-in puzzles are never changed.

Sounds:
- When the window opens, exactly like the real show: the
  audience chant first, then the theme song, then the
  announcer's opening line while the theme song is playing,
  then the audience clapping, then host Pat Sajak says
  welcome. The game waits
  for you to press Start Game.
- The puzzle sound plays when the main game starts, as the
  cue that the puzzle board is up for play.
- Solving plays Solve Music when the Solve the Phrase dialog
  opens. The dialog shows the category and the board, and
  the "Hear the board" button speaks the board (revealed
  letters and blanks) in Pat Sajak's Fish Audio voice when
  his key file is there, or with the Windows system voice
  if Pat is not available, or NVDA reads the board if
  Windows speech is not available. It never says the hidden
  letters.
- Buying a vowel ($100) plays a soft bell, then a cash-register
  cha-ching.
- If a sound file is missing or fails to play, the reason is
  written in the feedback area instead of failing silently.
- Tick-tick-tick while the wheel spins and slows down.
- A cash jingle for a money amount, and Pat Sajak says the
  result out loud in his Fish Audio voice, then reads the
  board (the Windows voice says the same lines, in the
  same order, when Fish Audio is not available).
- A sad slide for Bankrupt or Bankruptcy, and Pat Sajak
  says it out loud the same way.
- A ding for a letter found, a low boop for a letter not found.
- A two-note blip when the turn passes.
- A fanfare when the game is won.
- Sound is only extra feedback; everything is written as text too.
- If pygame is not installed, the program uses the system beep and
  the spin ticks stay silent.

Keyboard:
- Tab and Shift+Tab move between controls in order.
- Enter in the letter box or the phrase box confirms it.
- No mouse is needed.
"""


SETTINGS_FILE = "game_settings.json"


def _load_settings():
    """Saved choices (like the difficulty), or {} if none yet."""
    try:
        with open(os.path.join(_game_folder(), SETTINGS_FILE),
                  encoding="utf-8") as fh:
            data = json.load(fh)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _save_settings(data):
    """Save choices for next time. Never raises."""
    try:
        with open(os.path.join(_game_folder(), SETTINGS_FILE), "w",
                  encoding="utf-8") as fh:
            json.dump(data, fh, indent=2)
    except Exception:
        pass


def _turn_taking_sounds():
    """Short sounds that wait their turn on the speech line, so a
    sound never plays on top of a voice or another sound. Long
    background music (theme, Solve Music, the clock, the spin
    sound, the intro) still plays the old way."""
    return {BELL_FILE, WRONG_FILE, PUZZLE_FILE, NEXT_SCENE_FILE,
            END_CREDITS_FILE, BANKRUPT_FILE, BUY_VOWEL_BELL_FILE,
            BUY_VOWEL_CHA_CHING_FILE}


class WheelFrame(wx.Frame):
    """One window: setup area, game area, action buttons, feedback."""

    def __init__(self):
        super().__init__(
            parent=None,
            title="Spelling Wheel of Fortune - NVDA Friendly",
            size=(720, 820),
        )
        self.SetName("Spelling Wheel of Fortune window")

        self.game = WheelGame()
        self.game.easy_words = EASY_WORDS_MODE
        self._npc_scheduled = False  # an NPC step is already queued
        # Plain letter keys never press a button (see _on_char_hook).
        self.Bind(wx.EVT_CHAR_HOOK, self._on_char_hook)
        self.sound = SoundBank()
        self.feedback_history = []
        self.spinning = False
        # True while the wheel.mp3 spin sound is playing; the
        # generated ticks are then skipped (see on_spin).
        self._spin_file_playing = False
        self.spin_result = None       # (kind, value) from the last spin
        self.spin_bank_before = 0
        self.spin_tick = 0
        self.spin_total_ticks = 22
        self.spin_base_interval = 90
        self.spin_accel = 18
        self.spin_timer = wx.Timer(self)
        # A wx.Timer owned by the frame sends its ticks to the
        # frame, so the handler is bound on the frame, for this
        # timer. Binding it on the timer itself never fires,
        # which left the wheel "spinning" forever.
        self.Bind(wx.EVT_TIMER, self.on_spin_tick, self.spin_timer)

        # Intro sequencer (chant + theme + clapping + announcer + host).
        # File sounds are kept in _file_sounds so pygame does not
        # drop them while they play; delayed calls are kept in
        # _delayed_calls for the same reason.
        self._file_sounds = {}
        self._file_channels = {}
        self._delayed_calls = []
        # Sound problems are recorded here and written to the
        # feedback area, so a missing/failed sound is never
        # swallowed silently (see _play_file_sound).
        self._sound_errors = []
        self.last_sound_error = ""
        self.intro_timer = wx.Timer(self)
        # Bound on the frame, for this timer (see spin_timer).
        self.Bind(wx.EVT_TIMER, self.on_intro_tick, self.intro_timer)
        self.intro_step = 0
        self.intro_started = False

        panel = wx.Panel(self)
        panel.SetName("Wheel of Fortune main panel")
        sizer = wx.BoxSizer(wx.VERTICAL)

        # --- Welcome (plain text, read by NVDA) ---
        intro = wx.StaticText(
            panel,
            label="Welcome to Spelling Wheel of Fortune. Choose the number "
                  "of players and press Start Game. First come two "
                  "toss-ups for $1,000 each: letters appear one at a "
                  "time, buzz in when you know it. The winner of "
                  "Toss-Up 2 starts Round 1. Then the main game: a "
                  "category and a phrase are picked, and players take "
                  "turns spinning, buying letters, and solving. Pat "
                  "reads the board out loud automatically whenever "
                  "it changes, so you do not have to ask him. "
                  "With the NPC box ticked, you play as Ashley "
                  "with three NPCs: Christina, Clyde McBride and "
                  "Arnold, each in their own voice.",
        )
        intro.Wrap(680)
        intro.SetName("Welcome message")
        sizer.Add(intro, 0, wx.ALL | wx.EXPAND, 8)

        # --- Setup: player count + names ---
        setup_label = wx.StaticText(panel, label="Setup:")
        setup_label.SetName("Setup section label")
        sizer.Add(setup_label, 0, wx.LEFT | wx.RIGHT | wx.TOP, 8)

        self.players_box = wx.RadioBox(
            panel,
            label="Number of players",
            choices=["1 player", "2 players", "3 players"],
            majorDimension=1,
            style=wx.RA_SPECIFY_ROWS,
        )
        self.players_box.SetName("Number of players")
        self.players_box.SetSelection(2)  # 3 players by default
        self.players_box.Bind(wx.EVT_RADIOBOX, self.on_player_count_changed)
        sizer.Add(self.players_box, 0, wx.ALL | wx.EXPAND, 8)

        self.name_ctrls = []
        for i in range(3):
            row = wx.BoxSizer(wx.HORIZONTAL)
            name_label = wx.StaticText(panel, label=f"Player {i + 1} name:")
            name_label.SetName(f"Player {i + 1} name label")
            row.Add(name_label, 0, wx.ALIGN_CENTER_VERTICAL)
            name_ctrl = wx.TextCtrl(
                panel,
                value=("Ashley" if i == 0 else f"Player {i + 1}"),
                size=(200, -1))
            name_ctrl.SetName(f"Player {i + 1} name")
            row.Add(name_ctrl, 1, wx.EXPAND | wx.LEFT, 8)
            self.name_ctrls.append(name_ctrl)
            sizer.Add(row, 0, wx.LEFT | wx.RIGHT | wx.TOP, 8)

        # --- Easy spelling words on/off (Ashley, 2026-12-08) ---
        # Ticked: two spelling words start the game, and every
        # puzzle is one 2-letter word. Unticked: the toss-ups and
        # the long puzzles, as before.
        self.easy_box = wx.CheckBox(
            panel, label="&Easy spelling words (grade levels)")
        self.easy_box.SetName("Easy spelling words, grade levels")
        self.easy_box.SetToolTip(
            "Ticked: the game starts with two spelling words for "
            "$1,000 each, and every puzzle is one 2-letter word. "
            "Untick it for the toss-ups and the longer puzzles.")
        self.easy_box.SetValue(EASY_WORDS_MODE)
        sizer.Add(self.easy_box, 0, wx.LEFT | wx.RIGHT | wx.TOP, 8)

        # --- Difficulty: Easy, Medium or Hard spelling words ---
        self.difficulty_box = wx.RadioBox(
            panel, label="&Difficulty", choices=DIFFICULTY_NAMES,
            majorDimension=1, style=wx.RA_SPECIFY_ROWS)
        self.difficulty_box.SetName("Difficulty")
        self.difficulty_box.SetToolTip(
            "Easy: the easiest words. Medium: Grade 1 to Grade 6. "
            "Hard: harder words, up to Grade 7. Use the arrow keys "
            "to choose. The game remembers your choice.")
        saved = _load_settings().get("difficulty", DEFAULT_DIFFICULTY)
        if saved not in DIFFICULTY_NAMES:
            saved = DEFAULT_DIFFICULTY
        self.difficulty_box.SetSelection(DIFFICULTY_NAMES.index(saved))
        self.difficulty_box.Bind(wx.EVT_RADIOBOX, self._on_difficulty_changed)
        sizer.Add(self.difficulty_box, 0, wx.LEFT | wx.RIGHT | wx.TOP, 8)

        # --- NPC competitors: Ashley plus Christina, Clyde, Arnold ---
        self.npc_box = wx.CheckBox(
            panel,
            label="Play with three NPCs: Christina, Clyde "
                  "McBride and Arnold")
        self.npc_box.SetName(
            "Play with three NPCs Christina Clyde McBride and Arnold")
        self.npc_box.SetToolTip(
            "Ticked: you play as Ashley with three computer "
            "players, each in their own voice. Untick it to "
            "play with human players only, using the number "
            "of players and names above.")
        self.npc_box.SetValue(True)
        self.npc_box.Bind(wx.EVT_CHECKBOX, self.on_npc_changed)
        sizer.Add(self.npc_box, 0, wx.ALL, 8)

        self.start_button = wx.Button(panel, label="&Start Game")
        self.start_button.SetName("Start Game")
        self.start_button.SetToolTip(
            "Start a new game with the chosen players."
        )
        self.start_button.Bind(wx.EVT_BUTTON, self.on_start_game)
        sizer.Add(self.start_button, 0, wx.ALL, 8)
        self._apply_name_enabling()

        # --- Game area: category, phrase, turn, letters, banks ---
        game_label = wx.StaticText(panel, label="Game:")
        game_label.SetName("Game section label")
        sizer.Add(game_label, 0, wx.LEFT | wx.RIGHT | wx.TOP, 8)

        self.category_label = wx.StaticText(
            panel, label="Category: (game not started)")
        self.category_label.SetName("Category")
        sizer.Add(self.category_label, 0, wx.LEFT | wx.RIGHT | wx.TOP, 8)

        self.phrase_label = wx.StaticText(panel, label="", size=(680, 34))
        self.phrase_label.SetName("Phrase")
        self.phrase_font = wx.Font(16, wx.FONTFAMILY_TELETYPE,
                                   wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD)
        self.phrase_label.SetFont(self.phrase_font)
        sizer.Add(self.phrase_label, 0, wx.LEFT | wx.RIGHT | wx.TOP, 8)

        self.turn_label = wx.StaticText(panel, label="Turn: (no game)")
        self.turn_label.SetName("Current turn and bank")
        sizer.Add(self.turn_label, 0, wx.LEFT | wx.RIGHT, 8)

        self.letters_label = wx.StaticText(panel, label="Letters still hidden: -")
        self.letters_label.SetName("Letters still hidden")
        sizer.Add(self.letters_label, 0, wx.LEFT | wx.RIGHT, 8)

        self.banks_label = wx.StaticText(panel, label="Banks: -")
        self.banks_label.SetName("All player banks")
        sizer.Add(self.banks_label, 0, wx.LEFT | wx.RIGHT | wx.BOTTOM, 8)

        # --- Spelling word text box (in place of the opening
        # toss-ups). Type one letter at a time, as Vanna says it.
        self.spell_label = wx.StaticText(
            panel, label="Type the letters here, one at a time:")
        sizer.Add(self.spell_label, 0, wx.LEFT | wx.RIGHT | wx.TOP, 8)
        self.spell_ctrl = wx.TextCtrl(panel)
        self.spell_ctrl.SetName("Type the letters here, one at a time")
        self.spell_ctrl.SetToolTip(
            "Spelling word: type each letter Vanna says. Spell the "
            "word right to win $1,000.")
        self.spell_ctrl.Bind(wx.EVT_TEXT, self.on_spell_text)
        sizer.Add(self.spell_ctrl, 0, wx.ALL | wx.EXPAND, 8)
        self.spell_ctrl.Disable()

        # --- Toss-up buttons (used first, before the main game) ---
        self.tossup_reveal_button = wx.Button(
            panel, label="&Reveal Next Toss-Up Letter")
        self.tossup_reveal_button.SetName("Reveal Next Toss-Up Letter")
        self.tossup_reveal_button.SetToolTip(
            "Reveal the next letter of the toss-up puzzle.")
        self.tossup_reveal_button.Bind(
            wx.EVT_BUTTON, self.on_reveal_tossup)
        sizer.Add(self.tossup_reveal_button, 0, wx.ALL, 8)

        self.tossup_buzz_button = wx.Button(
            panel, label="Toss-Up &Buzz In to Solve ($1,000)")
        self.tossup_buzz_button.SetName("Toss-Up Buzz In to Solve")
        self.tossup_buzz_button.SetToolTip(
            "Buzz in when you know the toss-up phrase, then "
            "type the whole phrase. A correct toss-up wins "
            "$1,000.")
        self.tossup_buzz_button.Bind(wx.EVT_BUTTON, self.on_buzz_tossup)
        sizer.Add(self.tossup_buzz_button, 0, wx.ALL, 8)

        # --- Hear the board, in Pat's voice ---
        self.hear_board_button = wx.Button(
            panel, label="&Hear the Board (Pat)")
        self.hear_board_button.SetName("Hear the Board")
        self.hear_board_button.SetToolTip(
            "Pat reads the board out loud: the category, the "
            "revealed letters, and blanks for hidden letters.")
        self.hear_board_button.Bind(wx.EVT_BUTTON, self.on_hear_board)
        sizer.Add(self.hear_board_button, 0, wx.ALL, 8)

        # --- Ask Pat for a hint (clues first, then the phrase) ---
        self.clue_button = wx.Button(panel, label="Get a Cl&ue (Pat)")
        self.clue_button.SetName("Get a Clue")
        self.clue_button.SetToolTip(
            "Pat gives a hint about the phrase. Each press gives a "
            "stronger hint. The fourth press tells you the phrase. "
            "The puzzle keeps going, so you can still solve it.")
        self.clue_button.Bind(wx.EVT_BUTTON, self.on_clue)
        sizer.Add(self.clue_button, 0, wx.ALL, 8)
        self._clue_key = None
        self._clue_level = 0

        # --- Hear the wedges on the wheel, in Pat's voice ---
        self.wheel_button = wx.Button(
            panel, label="&Wheel Wedges (Pat)")
        self.wheel_button.SetName("Wheel Wedges")
        self.wheel_button.SetToolTip(
            "Pat reads the wedges on this round's wheel: the dollar "
            "amounts, the top wedge, and the special wedges.")
        self.wheel_button.Bind(wx.EVT_BUTTON, self.on_hear_wheel)
        sizer.Add(self.wheel_button, 0, wx.ALL, 8)

        # --- Action buttons (logical tab order) ---
        self.spin_button = wx.Button(panel, label="&Spin the Wheel")
        self.spin_button.SetName("Spin the Wheel")
        self.spin_button.SetToolTip("Spin the wheel.")
        self.spin_button.Bind(wx.EVT_BUTTON, self.on_spin)
        sizer.Add(self.spin_button, 0, wx.ALL, 8)

        # --- Type a letter, or the whole answer, then Enter ---
        # One letter calls that consonant (after a spin) or buys
        # that vowel. More than one letter is a solve: the
        # toss-up, the round, or the Bonus Round. No dialog has
        # to open, and NVDA says what happened.
        answer_label = wx.StaticText(
            panel, label="T&ype a letter, or the whole answer to "
                         "solve, then press Enter:")
        sizer.Add(answer_label, 0, wx.LEFT | wx.RIGHT, 8)
        self.answer_box = wx.TextCtrl(
            panel, size=(320, -1), style=wx.TE_PROCESS_ENTER)
        self.answer_box.SetName(
            "Type a letter, or the whole answer to solve")
        self.answer_box.SetToolTip(
            "Type one letter and press Enter to call it, or type "
            "the whole answer and press Enter to solve.")
        self.answer_box.Bind(wx.EVT_TEXT_ENTER, self.on_answer_enter)
        # Say each letter as it is typed, so Ashley hears what
        # she is writing ("B", "E", "space", ...).
        self._answer_last_value = ""
        self.answer_box.Bind(wx.EVT_TEXT, self.on_answer_text)
        # The answer Ashley chose to spell, waiting for her to
        # type it (spelling practice), or None.
        self._practice_answer = None
        sizer.Add(self.answer_box, 0, wx.ALL, 8)

        # --- Answer choice buttons (Alt+1 to Alt+4) ---
        # Four possible answers for the puzzle on the board: the
        # right one and three from the same category, in a
        # random order. Live only when Ashley may solve (her
        # turn, a toss-up, or the Bonus Round solve).
        self._choices_for = None
        self._choices = []
        self.choice_buttons = []
        for i in range(4):
            btn = wx.Button(panel, label=f"&{i + 1}. (answer choice)")
            btn.SetName(f"Answer choice {i + 1}")
            btn.Bind(wx.EVT_BUTTON,
                     lambda event, index=i: self.on_answer_choice(index))
            sizer.Add(btn, 0, wx.LEFT | wx.RIGHT | wx.BOTTOM, 8)
            btn.Disable()
            self.choice_buttons.append(btn)

        # --- Spell it back for me (Alt+K) ---
        self.spell_button = wx.Button(panel, label="Spell it bac&k for me")
        self.spell_button.SetName("Spell it back for me")
        self.spell_button.SetToolTip(
            "Hear the answer you chose and how to spell it, letter "
            "by letter, as many times as you like.")
        self.spell_button.Bind(wx.EVT_BUTTON, self.on_spell_it)
        sizer.Add(self.spell_button, 0, wx.ALL, 8)
        # F5 spins the wheel from anywhere in the window, but only
        # when the Spin button itself could be pressed. On a
        # Surface Laptop, F5 sends Play/Pause unless Fn is held
        # (or Fn lock is on), so Control+Space spins too: it is
        # not on the media-key row.
        self._spin_hotkey_id = wx.NewIdRef()
        self.Bind(wx.EVT_MENU, self.on_spin_hotkey,
                  id=self._spin_hotkey_id)
        self.SetAcceleratorTable(wx.AcceleratorTable([
            wx.AcceleratorEntry(
                wx.ACCEL_NORMAL, wx.WXK_F5, self._spin_hotkey_id),
            wx.AcceleratorEntry(
                wx.ACCEL_CTRL, wx.WXK_SPACE, self._spin_hotkey_id)]))

        self.buy_c_button = wx.Button(panel, label="Call a &Consonant")
        self.buy_c_button.SetName("Call a Consonant")
        self.buy_c_button.SetToolTip(
            "After a money spin, call a consonant. It is free, and "
            "you win the spin amount for each time it appears. A "
            "letter that is not there, or already called, loses "
            "your turn."
        )
        self.buy_c_button.Bind(wx.EVT_BUTTON, self.on_buy_consonant)
        sizer.Add(self.buy_c_button, 0, wx.ALL, 8)

        self.buy_v_button = wx.Button(panel, label="Buy a &Vowel ($250)")
        self.buy_v_button.SetName("Buy a Vowel")
        self.buy_v_button.SetToolTip(
            "Buy a vowel for $250. You do not spin for a vowel. "
            "A vowel that is not there, or already called, loses "
            "your turn."
        )
        self.buy_v_button.Bind(wx.EVT_BUTTON, self.on_buy_vowel)
        sizer.Add(self.buy_v_button, 0, wx.ALL, 8)

        # Alt+O, not Alt+S: Alt+S is Spin the Wheel.
        self.solve_button = wx.Button(panel, label="S&olve the Phrase")
        self.solve_button.SetName("Solve the Phrase")
        self.solve_button.SetToolTip(
            "Type the whole phrase to win the game."
        )
        self.solve_button.Bind(wx.EVT_BUTTON, self.on_solve)
        sizer.Add(self.solve_button, 0, wx.ALL, 8)

        # Alt+P, not Alt+U: Alt+U is Get a Clue.
        self.pass_button = wx.Button(panel, label="Give U&p (Pass Turn)")
        self.pass_button.SetName("Give Up")
        self.pass_button.SetToolTip(
            "Pass the turn to the next player."
        )
        self.pass_button.Bind(wx.EVT_BUTTON, self.on_pass)
        sizer.Add(self.pass_button, 0, wx.ALL, 8)

        # --- New Game / Help / Save / Quit ---
        self.new_game_button = wx.Button(panel, label="&New Game")
        self.new_game_button.SetName("New Game")
        self.new_game_button.SetToolTip(
            "After the game ends, set up and start a new game."
        )
        self.new_game_button.Bind(wx.EVT_BUTTON, self.on_new_game)
        sizer.Add(self.new_game_button, 0, wx.ALL, 8)
        self.new_game_button.Disable()

        # --- Start Round 2, after Round 1 is solved ---
        self.start_round2_button = wx.Button(
            panel, label="Start &Round 2")
        self.start_round2_button.SetName("Start Round 2")
        self.start_round2_button.SetToolTip(
            "After Round 1 is solved, start Round 2 with the "
            "Round 1 winner. Round 2 uses Wheel2 for its spins "
            "and adds the Mystery wedges."
        )
        self.start_round2_button.Bind(
            wx.EVT_BUTTON, self.on_start_round2)
        sizer.Add(self.start_round2_button, 0, wx.ALL, 8)
        self.start_round2_button.Disable()

        # --- Start Round 3, after Round 2 is solved ---
        self.start_round3_button = wx.Button(
            panel, label="Start &Round 3")
        self.start_round3_button.SetName("Start Round 3")
        self.start_round3_button.SetToolTip(
            "After Round 2 is solved, start Round 3 with the "
            "Round 2 winner. Round 3 is the Prize Puzzle round "
            "and adds the Express wedge."
        )
        self.start_round3_button.Bind(
            wx.EVT_BUTTON, self.on_start_round3)
        sizer.Add(self.start_round3_button, 0, wx.ALL, 8)
        self.start_round3_button.Disable()

        # --- Start Triple Toss-Up, after Round 3 is solved ---
        self.start_triple_button = wx.Button(
            panel, label="Start &Triple Toss-Up")
        self.start_triple_button.SetName("Start Triple Toss-Up")
        self.start_triple_button.SetToolTip(
            "After Round 3 is solved, play the Triple Toss-Up: "
            "three quick toss-ups in a row, each $2,000. The "
            "winner of the third one starts Round 4."
        )
        self.start_triple_button.Bind(
            wx.EVT_BUTTON, self.on_start_triple)
        sizer.Add(self.start_triple_button, 0, wx.ALL, 8)
        self.start_triple_button.Disable()

        # --- Start Round 4, after the Triple Toss-Up ends ---
        self.start_round4_button = wx.Button(
            panel, label="Start &Round 4")
        self.start_round4_button.SetName("Start Round 4")
        self.start_round4_button.SetToolTip(
            "After the Triple Toss-Up ends, start Round 4 with "
            "the winner of the third Triple Toss-Up. Round 4 "
            "is the speed-up round: the host spins, then "
            "players guess letters."
        )
        self.start_round4_button.Bind(
            wx.EVT_BUTTON, self.on_start_round4)
        sizer.Add(self.start_round4_button, 0, wx.ALL, 8)
        self.start_round4_button.Disable()

        # --- Start Bonus Round, after Round 4 is solved ---
        self.start_bonus_button = wx.Button(
            panel, label="Start &Bonus Round")
        self.start_bonus_button.SetName("Start Bonus Round")
        self.start_bonus_button.SetToolTip(
            "After Round 4 is solved, start the Bonus Round "
            "with the player who has the most money. R, S, T, "
            "L, N and E are already on the board."
        )
        self.start_bonus_button.Bind(
            wx.EVT_BUTTON, self.on_start_bonus)
        sizer.Add(self.start_bonus_button, 0, wx.ALL, 8)
        self.start_bonus_button.Disable()

        # --- Bonus Round: pick letters, then solve in 10 seconds ---
        self.bonus_picks_button = wx.Button(
            panel, label="Bonus: &Pick 3 Consonants and 1 Vowel")
        self.bonus_picks_button.SetName("Bonus Pick Letters")
        self.bonus_picks_button.SetToolTip(
            "In the Bonus Round, pick 3 consonants and 1 vowel. "
            "R, S, T, L, N and E are already on the board."
        )
        self.bonus_picks_button.Bind(
            wx.EVT_BUTTON, self.on_bonus_picks)
        sizer.Add(self.bonus_picks_button, 0, wx.ALL, 8)
        self.bonus_picks_button.Disable()

        self.bonus_solve_button = wx.Button(
            panel, label="Bonus: &Solve in 10 Seconds")
        self.bonus_solve_button.SetName("Bonus Solve")
        self.bonus_solve_button.SetToolTip(
            "After picking your letters, solve the bonus phrase. "
            "You have 10 seconds. Solving wins $25,000."
        )
        self.bonus_solve_button.Bind(
            wx.EVT_BUTTON, self.on_bonus_solve)
        sizer.Add(self.bonus_solve_button, 0, wx.ALL, 8)
        self.bonus_solve_button.Disable()

        # Alt+L, not Alt+H: Alt+H is Hear the Board.
        self.help_button = wx.Button(panel, label="He&lp")
        self.help_button.SetName("Help")
        self.help_button.Bind(wx.EVT_BUTTON, self.on_help)
        sizer.Add(self.help_button, 0, wx.ALL, 8)

        self.add_puzzle_button = wx.Button(panel, label="&Add a Puzzle")
        self.add_puzzle_button.SetName("Add a Puzzle")
        self.add_puzzle_button.SetToolTip(
            "Add your own puzzle: a category and a phrase. It is "
            "saved and can come up in any round, now and in later games."
        )
        self.add_puzzle_button.Bind(wx.EVT_BUTTON, self.on_add_puzzle)
        sizer.Add(self.add_puzzle_button, 0, wx.ALL, 8)

        # Alt+E, not Alt+S: Alt+S is Spin the Wheel.
        self.save_button = wx.Button(panel, label="Save R&esults")
        self.save_button.SetName("Save Results")
        self.save_button.SetToolTip(
            "Save the game summary to a timestamped text file."
        )
        self.save_button.Bind(wx.EVT_BUTTON, self.on_save_results)
        sizer.Add(self.save_button, 0, wx.ALL, 8)
        self.save_button.Disable()

        self.quit_button = wx.Button(panel, label="&Quit")
        self.quit_button.SetName("Quit")
        self.quit_button.SetToolTip(
            "Save the game summary if there is a game, then close."
        )
        self.quit_button.Bind(wx.EVT_BUTTON, self.on_quit)
        sizer.Add(self.quit_button, 0, wx.ALL, 8)

        # --- Feedback: focusable, read-only, plain text ---
        feedback_label = wx.StaticText(
            panel, label="Feedback and results:")
        feedback_label.SetName("Feedback and results label")
        sizer.Add(feedback_label, 0, wx.LEFT | wx.RIGHT | wx.TOP, 8)
        self.feedback_ctrl = wx.TextCtrl(
            panel,
            style=wx.TE_MULTILINE | wx.TE_READONLY | wx.TE_WORDWRAP,
        )
        self.feedback_ctrl.SetName("Feedback and results")
        sizer.Add(self.feedback_ctrl, 1, wx.ALL | wx.EXPAND, 8)

        panel.SetSizer(sizer)
        self.Centre()

        self.set_feedback(
            "Welcome to Spelling Wheel of Fortune.\n"
            "Choose the number of players and press Start Game."
        )
        self.update_all()

    # ---------- helpers ----------

    def set_feedback(self, message):
        self.feedback_history = [message]
        self.feedback_ctrl.SetValue(message)

    def append_feedback(self, message):
        """Add a message, keeping only the last 8 in the box."""
        self.feedback_history.append(message)
        if len(self.feedback_history) > 8:
            self.feedback_history = self.feedback_history[-8:]
        self.feedback_ctrl.SetValue("\n\n".join(self.feedback_history))

    # ---------- file sounds (chant, announcer, host, next scene,
    # clapping, solve music, puzzle, wheel, buy-a-vowel) ----------

    def _report_sound_error(self, message):
        """Record a sound failure and make it visible, not silent.

        The reason goes to stderr, to self._sound_errors /
        self.last_sound_error, and to the feedback area, so a
        blind player can find it in the feedback text instead
        of just hearing nothing. The game keeps working.
        """
        self.last_sound_error = message
        self._sound_errors.append(message)
        print("Sound problem: " + message, file=sys.stderr)
        try:
            self.append_feedback("Sound problem: " + message)
        except Exception:
            pass

    def _play_file_sound(self, filename, volume=None):
        """Play one file from Sounds/ on a mixer.Sound channel.

        Voice/music files play on Sound channels, so they can
        overlap the theme, which is on pygame.mixer.music.
        volume, when given, is set on the Sound before it
        plays (1.0 is full volume). The chant passes 1.0;
        other sounds leave it unset and play at pygame's
        default full volume.
        Tries, in order:
          1. the WAV copy next to the MP3 (for example
             Clapping.wav), because mixer.Sound supports WAV
             reliably on Windows while MP3 through mixer.Sound
             is only supported on some pygame builds;
          2. the MP3 itself through mixer.Sound;
          3. the MP3 through mixer.music, but ONLY if the
             music stream is not busy -- using music while the
             theme is playing would cut the theme off, so an
             intro step that fails while the theme plays is
             reported instead of cutting the theme.
        Returns True if it started, False otherwise. A failure
        is reported in the feedback area (see
        _report_sound_error), never swallowed silently.
        """
        if not SOUND_AVAILABLE:
            self._report_sound_error(
                f"{filename} did not play: pygame is not available.")
            return False
        if filename in _turn_taking_sounds():
            return self._queue_file_sound(filename)
        base = os.path.dirname(os.path.abspath(__file__))
        wav_path = _wav_sibling(filename)
        tried = []
        last_error = None
        for path in [p for p in (wav_path,
                                 os.path.join(base, "Sounds", filename))
                     if p]:
            tried.append(os.path.basename(path))
            try:
                if not os.path.isfile(path):
                    continue
                sound = pygame.mixer.Sound(path)
                if volume is not None:
                    sound.set_volume(volume)
                self._file_sounds[filename] = sound
                channel = sound.play()
                if channel is None:
                    raise RuntimeError("no free mixer channel")
                self._file_channels[filename] = channel
                return True
            except Exception as exc:
                # Keep the real reason: do not overwrite it
                # after the loop (a for...else here would do
                # exactly that, and report "file missing" for
                # a channel/format failure instead).
                last_error = exc
        # Last resort, standalone sounds only: the music stream.
        # Never while the theme (or another music sound) is busy.
        try:
            if not pygame.mixer.music.get_busy():
                path = os.path.join(base, "Sounds", filename)
                if os.path.isfile(path):
                    pygame.mixer.music.load(path)
                    pygame.mixer.music.play(loops=0)
                    return True
        except Exception as exc:
            last_error = exc
        reason = f"{last_error}" if last_error else "file missing"
        self._report_sound_error(
            f"{filename} did not play ({', '.join(tried)} tried): "
            f"{reason}. The game still works, but that sound "
            "did not play.")
        return False

    def _play_wrong_answer(self):
        """A wrong answer: the wrong-answer sound, then the audience
        "aww", one after the other on the speech line."""
        if not self._play_file_sound(WRONG_FILE):
            self.sound.play("boop")
        if SOUND_AVAILABLE:
            self._queue_file_sound(AWW_FILE)

    def _ring_right_bell(self):
        """A right word: the Wheel of Fortune bell, then clapping,
        one after the other on the speech line."""
        if not self._play_file_sound(BELL_FILE):
            self.sound.play("win")
        if SOUND_AVAILABLE:
            self._queue_file_sound(CLAPPING_FILE, max_ms=CLAP_AFTER_BELL_MS)

    def _queue_file_sound(self, filename, max_ms=None):
        """Play a short sound on the speech line, after any voice
        or sound already waiting, so two never play at once.
        Returns True when it is queued."""
        base = os.path.dirname(os.path.abspath(__file__))
        paths = [p for p in (_wav_sibling(filename),
                             os.path.join(base, "Sounds", filename))
                 if p and os.path.isfile(p)]
        if not paths:
            self._report_sound_error(
                f"{filename} did not play: file missing. The game "
                "still works, but that sound did not play.")
            return False

        def _job():
            error = None
            for path in paths:
                try:
                    sound = pygame.mixer.Sound(path)
                    channel = sound.play()
                    if channel is None:
                        raise RuntimeError("no free mixer channel")
                    started = time.time()
                    while channel.get_busy():
                        if max_ms and (time.time() - started) * 1000 >= max_ms:
                            channel.fadeout(500)
                            time.sleep(0.55)
                            break
                        time.sleep(0.05)
                    return
                except Exception as exc:
                    error = exc
            try:
                wx.CallAfter(
                    self._report_sound_error,
                    f"{filename} did not play: {error}. The game "
                    "still works, but that sound did not play.")
            except Exception:
                pass

        self._sound_turns = getattr(self, "_sound_turns", 0) + 1
        return _enqueue_speech(_job, ("sound", filename, self._sound_turns))

    def _play_round_end_sounds(self):
        """Sounds for the end of Rounds 1 to 4, after a solve.

        End Credits plays first, then the real show's
        next-scene sound (Next scene.mp3) once End Credits is
        done. If End Credits cannot play, the next-scene sound
        plays right away. The next-scene sound is skipped if
        the next round has already been started by then.
        """
        if not 1 <= self.game.round_number <= 4:
            self._play_file_sound(END_CREDITS_FILE)
            return

        def _next_scene():
            if self.game.round_over and not self.game.tossup_active:
                self._play_file_sound(NEXT_SCENE_FILE)

        # Both wait their turn on the speech line, so End
        # Credits plays first and the next-scene sound after it.
        self._play_file_sound(END_CREDITS_FILE)
        _next_scene()

    def _stop_file_sound(self, filename):
        """Stop one file sound if it is still playing."""

        try:
            channel = self._file_channels.get(filename)
            if channel is not None and channel.get_busy():
                channel.stop()
        except Exception:
            pass

    def start_intro_sequence(self):
        """Start the intro: chant, theme, announcer, clapping, Pat.

        In the exact order the real Wheel of Fortune show
        opens: chant first, alone, then theme, then the
        announcer while the theme plays, then clapping,
        then Pat Sajak last. Non-blocking: a one-shot
        wx.Timer steps through
        INTRO_STEPS. Call once, from main(). Does nothing
        if pygame is missing or if it has already started.
        Never auto-starts the game. The theme is played
        by the intro itself, as step 2, so main() must
        NOT play it separately.
        """
        if self.intro_started or not SOUND_AVAILABLE:
            return
        self.intro_started = True
        self.intro_step = 0
        delay, _filename = INTRO_STEPS[0]
        self.intro_timer.Start(delay if delay > 0 else 1, oneShot=True)

    def on_intro_tick(self, event):
        """Play the current intro step, then schedule the next."""
        if self.intro_step >= len(INTRO_STEPS):
            self.intro_timer.Stop()
            return
        _delay, filename = INTRO_STEPS[self.intro_step]
        if filename == ANNOUNCER_FILE:
            # Announcer must speak over the music well: duck
            # the theme down to a quarter volume while he
            # talks, so his voice is on top, not buried.
            try:
                pygame.mixer.music.set_volume(0.25)
            except Exception:
                pass
        if filename == HOST_FILE:
            # Pat comes after the announcer: bring the music
            # back up a little (the theme is nearly done
            # by now, so this is harmless if it already ended).
            try:
                pygame.mixer.music.set_volume(0.5)
            except Exception:
                pass
        if filename == THEME_SONG_FILE:
            # Theme plays on the music stream, not a Sound
            # channel, so it is played here, not by
            # _play_file_sound. If it fails, the reason is
            # in the feedback area, and the intro moves on.
            if not play_startup_theme():
                self.append_feedback("Theme song: " + _THEME_ERROR)
        else:
            if filename == CHANT_FILE:
                # Chant up loud, at full volume, so Ashley
                # can hear it before she plays.
                self._play_file_sound(filename, volume=CHANT_VOLUME)
            else:
                self._play_file_sound(filename)
        self.intro_step += 1
        if self.intro_step < len(INTRO_STEPS):
            next_delay = INTRO_STEPS[self.intro_step][0]
            self.intro_timer.Start(
                next_delay if next_delay > 0 else 1, oneShot=True)
        else:
            self.intro_timer.Stop()

    def _play_buy_vowel_sounds(self):
        """Buy-a-vowel sounds: soft bell now, cha-ching after it.

        The bell is 1.6 seconds, so the cha-ching is scheduled
        1600 ms later with wx.CallLater (non-blocking).
        """
        self._play_file_sound(BUY_VOWEL_BELL_FILE)
        call = wx.CallLater(
            1600, self._play_file_sound, BUY_VOWEL_CHA_CHING_FILE)
        self._delayed_calls.append(call)

    def _speak_sequence(self, lines):
        """Speak lines in order, in the Fish Audio voices, like the show.

        lines is a list of (voice, text) pairs, where voice
        is "pat" or "announcer". The lines are spoken one
        after the other, in order, in the Fish Audio
        voices, in a background thread, so the window never
        blocks. A line Fish Audio cannot speak (no key
        file, no sound, no internet, or the audio will not
        play) is spoken with the Windows voice instead, in
        place, so the order of the lines is kept. When
        Fish Audio is not available at all, one note is
        written in the feedback area (through wx.CallAfter,
        so it runs on the main thread), and every line uses
        the Windows voice. This never steals focus, and the
        game keeps working either way.
        """
        lines = [(voice, text) for voice, text in lines if text]
        if not lines:
            return

        def _speak_all():
            api_key = _load_fish_audio_key()
            if not api_key or not SOUND_AVAILABLE:
                try:
                    wx.CallAfter(self.append_feedback,
                                 "Fish Audio is not available right "
                                 "now, so the game is using the "
                                 "Windows voice.")
                except Exception:
                    pass
                for _voice, text in lines:
                    _speak_windows_blocking(text)
                return
            for voice, text in lines:
                if voice == "pat":
                    reference_id = _load_pat_reference_id()
                else:
                    reference_id = _load_announcer_reference_id()
                try:
                    audio = _fish_audio_tts_bytes(text, api_key,
                                                  reference_id)
                    played = _play_pat_mp3_bytes(audio)
                except Exception:
                    played = False
                if not played:
                    _speak_windows_blocking(text)

        # The whole sequence is one turn on the speech line, so
        # its lines stay together and in order, and no other
        # voice talks over them.
        _enqueue_speech(_speak_all, ("sequence", tuple(lines)))

    def phrase_display(self):
        """The phrase with hidden letters as underscores."""
        g = self.game
        words = []
        current = []
        for ch, rev in zip(g.phrase, g.positions_revealed):
            if ch == " ":
                if current:
                    words.append(" ".join(current))
                    current = []
            else:
                current.append(ch if rev else "_")
        if current:
            words.append(" ".join(current))
        return "   ".join(words)

    def _apply_name_enabling(self):
        if getattr(self, "npc_box", None) is not None \
                and self.npc_box.GetValue():
            # NPC game: only Ashley's name is used; the
            # other three players are Christina, Clyde
            # McBride and Arnold, with their own voices.
            self.players_box.Disable()
            for i, ctrl in enumerate(self.name_ctrls):
                if i == 0:
                    ctrl.Enable()
                else:
                    ctrl.Disable()
            return
        self.players_box.Enable()
        count = self.players_box.GetSelection()
        for i, ctrl in enumerate(self.name_ctrls):
            if count is None or i <= count:
                ctrl.Enable()
            else:
                ctrl.Disable()

    def on_npc_changed(self, event):
        self._apply_name_enabling()
        event.Skip()

    def _set_setup_enabled(self, enabled):
        self.players_box.Enable(enabled)
        if getattr(self, "easy_box", None) is not None:
            self.easy_box.Enable(enabled)
        if getattr(self, "difficulty_box", None) is not None:
            self.difficulty_box.Enable(enabled)
        if getattr(self, "npc_box", None) is not None:
            self.npc_box.Enable(enabled)
        self.start_button.Enable(enabled)
        if enabled:
            self._apply_name_enabling()
        else:
            for ctrl in self.name_ctrls:
                ctrl.Disable()

    def _set_start_buttons_enabled(self, enabled):
        for b in (self.start_round2_button, self.start_round3_button,
                  self.start_triple_button, self.start_round4_button,
                  self.start_bonus_button):
            if enabled:
                b.Enable()
            else:
                b.Disable()

    def _set_actions_enabled(self, enabled):
        for b in (self.spin_button, self.buy_c_button, self.buy_v_button,
                  self.solve_button, self.pass_button):
            if enabled:
                b.Enable()
            else:
                b.Disable()

    def _set_tossup_enabled(self, enabled):
        for b in (self.tossup_reveal_button, self.tossup_buzz_button):
            if enabled:
                b.Enable()
            else:
                b.Disable()

    def update_all(self):
        """Refresh every label and button state, then the answer
        choice buttons, from the game state."""
        self._update_all_inner()
        self._apply_spell_round_buttons()
        try:
            self._refresh_choice_buttons()
        except Exception:
            pass

    def _update_all_inner(self):
        """Refresh every label and button state from the game state."""
        g = self.game
        self.spell_ctrl.Enable(bool(g.in_game() and (
            g.spelling_active
            or (g.spell_round_active() and g.spell_waiting
                and not g.is_npc(g.current)))))
        if g.in_game() and g.spelling_segment:
            # Spelling words: only the text box is live.
            name = g.players[g.spelling_player]["name"]
            left = len(g.spelling_word) - len(g.spelling_typed)
            if g.spelling_kind == "triple":
                title = (f"Triple Toss-Up {g.spelling_number} of "
                         f"{TRIPLE_SPELLING_WORDS}! Spelling word, "
                         f"${g.spelling_prize:,}")
            else:
                title = (f"Spelling Word {g.spelling_number} of "
                         f"{SPELLING_WORDS}! ${g.spelling_prize:,}")
            self.category_label.SetLabel(title)
            self.phrase_label.SetLabel(
                " ".join(list(g.spelling_typed) + ["_"] * left))
            self.turn_label.SetLabel(
                f"{name}, type the letters Vanna says, one at a time.")
            self.letters_label.SetLabel(f"Letters still to type: {left}")
            self.banks_label.SetLabel(
                "Banks: " + "   ".join(
                    f"{p['name']}: ${p['bank']}" for p in g.players))
            self._set_actions_enabled(False)
            self._set_tossup_enabled(False)
            for b in (self.hear_board_button, self.clue_button,
                      self.wheel_button, self.new_game_button,
                      self.start_round2_button, self.start_round3_button,
                      self.start_triple_button, self.start_round4_button,
                      self.start_bonus_button, self.bonus_picks_button,
                      self.bonus_solve_button):
                b.Disable()
            self.save_button.Enable()
            return
        if not g.in_game():
            self.category_label.SetLabel("Category: (game not started)")
            self.phrase_label.SetLabel("")
            self.turn_label.SetLabel("Turn: (no game)")
            self.letters_label.SetLabel("Letters still hidden: -")
            self.banks_label.SetLabel("Banks: -")
            self._set_actions_enabled(False)
            self._set_tossup_enabled(False)
            self.hear_board_button.Disable()
            self.clue_button.Disable()
            self.wheel_button.Disable()
            self.new_game_button.Disable()
            self.start_round2_button.Disable()
            self.start_round3_button.Disable()
            self.start_triple_button.Disable()
            self.start_round4_button.Disable()
            self.start_bonus_button.Disable()
            self.bonus_picks_button.Disable()
            self.bonus_solve_button.Disable()
            self.save_button.Disable()
            return

        # Toss-up first: show the toss-up board, not the main
        # board, and only the toss-up buttons (plus Hear the
        # Board, in Pat's voice) are live. The label names
        # the toss-up and its prize, and shows its category,
        # so NVDA reads the category for every toss-up.
        if g.tossup_active:
            self.category_label.SetLabel(
                f"{g.tossup_label()}! Category: "
                + g.tossup_category)
            self.phrase_label.SetLabel(g.tossup_board())
            self.turn_label.SetLabel(
                f"{g.tossup_label()}! ${g.tossup_prize:,}. "
                "Reveal a letter, then buzz in when you know it.")
            hidden = g.tossup_hidden_count()
            self.letters_label.SetLabel(
                f"Toss-up letters still hidden: {hidden}")
            self.banks_label.SetLabel(
                "Banks: " + "   ".join(
                    f"{p['name']}: ${p['bank']}" for p in g.players))
            self._set_actions_enabled(False)
            self._set_tossup_enabled(True)
            self.hear_board_button.Enable()
            self.clue_button.Enable()
            self.wheel_button.Enable()
            self.new_game_button.Disable()
            self.start_round2_button.Disable()
            self.start_round3_button.Disable()
            self.start_triple_button.Disable()
            self.start_round4_button.Disable()
            self.start_bonus_button.Disable()
            self.bonus_picks_button.Disable()
            self.bonus_solve_button.Disable()
            self.save_button.Enable()
            # An NPC may buzz in on this toss-up once
            # enough letters are showing (see _run_npc_step).
            self._schedule_npc_turn()
            return

        self.hear_board_button.Enable()
        self.clue_button.Enable()
        self.wheel_button.Enable()
        cur = g.players[g.current]
        c, v = g.hidden_counts()
        if g.bonus_active:
            self.category_label.SetLabel(
                "Bonus Round - Category: " + g.category)
        else:
            self.category_label.SetLabel(
                f"Round {g.round_number} - Category: " + g.category
                if g.round_number >= 1 else "Category: " + g.category)
        self.phrase_label.SetLabel(self.phrase_display())
        if g.bonus_active:
            self.turn_label.SetLabel(
                f"Bonus Round - Turn: {cur['name']}.  "
                f"Bank: ${cur['bank']}")
        else:
            self.turn_label.SetLabel(
                f"Round {g.round_number} - Turn: {cur['name']}.  "
                f"Bank: ${cur['bank']}"
                if g.round_number >= 1
                else f"Turn: {cur['name']}.  Bank: ${cur['bank']}")
        self.letters_label.SetLabel(
            f"Letters still hidden: {c + v} ({c} consonant, {v} vowel)")
        self.banks_label.SetLabel(
            "Banks: " + "   ".join(
                f"{p['name']}: ${p['bank']}" for p in g.players))

        self.new_game_button.Disable()
        self.start_round2_button.Disable()
        self.start_round3_button.Disable()
        self.start_triple_button.Disable()
        self.start_round4_button.Disable()
        self.start_bonus_button.Disable()
        self.bonus_picks_button.Disable()
        self.bonus_solve_button.Disable()
        self.save_button.Enable()
        self._set_tossup_enabled(False)
        if self.spinning:
            # While the wheel is spinning nothing may be pressed.
            self._set_actions_enabled(False)
            return

        st = g.state()
        self._set_actions_enabled(False)
        if st == "over":
            self.new_game_button.Enable()
        elif st == "bonus":
            # Bonus Round: no spinning or buying. Pick the
            # letters first, then solve in 10 seconds.
            if g.bonus_ready_to_solve():
                self.bonus_solve_button.Enable()
            else:
                self.bonus_picks_button.Enable()
        elif st == "round_over":
            # A round is solved: no more spins or buys in
            # this round. The next step's Start button is
            # the way to play on: Round 1 -> Round 2,
            # Round 2 -> Round 3, Round 3 -> Triple
            # Toss-Up -> Round 4, Round 4 -> Bonus Round.
            if g.round_number == 1:
                self.start_round2_button.Enable()
            elif g.round_number == 2:
                self.start_round3_button.Enable()
            elif g.round_number == 3:
                if g.triple_done:
                    self.start_round4_button.Enable()
                else:
                    self.start_triple_button.Enable()
            elif g.round_number == 4:
                self.start_bonus_button.Enable()
            else:
                self.new_game_button.Enable()
        elif st == "must_pass":
            self.pass_button.Enable()
            # Real show: a lost turn passes by itself. Ashley's
            # lost turn passes after a short pause, so she hears
            # why first; an NPC passes its own turn.
            if not g.is_npc(g.current):
                self._schedule_auto_pass()
        elif st == "revealed":
            self.solve_button.Enable()
            self.pass_button.Enable()
        elif st == "not_spun":
            # Start of a turn, or after a correct consonant:
            # spin (while consonants are left), buy a vowel
            # ($250, no spin), or solve.
            speedup = g.round_number == 4 and g.speedup_active
            if c > 0 or (speedup and v > 0):
                self.spin_button.Enable()
            if not speedup and cur["bank"] >= VOWEL_COST and v > 0:
                self.buy_v_button.Enable()
            self.solve_button.Enable()
            self.pass_button.Enable()
        else:  # st == "spun"
            self.pass_button.Enable()
            # A Mystery wedge guess is free, so the buy
            # buttons stay live even with a $0 bank while
            # a Mystery wedge is waiting. The same free-guess
            # rule applies for an Express wedge waiting, for
            # Express mode, and for the Round 4 speed-up
            # after the host spins.
            if g.mystery_pending or g.express_pending \
                    or g.express_active \
                    or (g.round_number == 4 and g.speedup_value > 0):
                self.spin_button.Enable()
                self.solve_button.Enable()
                if c > 0:
                    self.buy_c_button.Enable()
                if v > 0:
                    self.buy_v_button.Enable()
            elif c > 0:
                # Real show: a money spin waits for its
                # consonant call, and nothing else.
                self.buy_c_button.Enable()
        # If the turn now belongs to an NPC, queue its turn.
        # _schedule_npc_turn does nothing for Ashley's turn.
        self._schedule_npc_turn()

    # ---------- dialogs ----------

    def _ashley_out_of_tossup(self):
        """True when every real player has tried this toss-up."""
        g = self.game
        humans = [i for i in range(len(g.players)) if not g.is_npc(i)]
        return bool(humans) and all(h in g.tossup_out for h in humans)

    def _schedule_tossup_autoreveal(self):
        """Once Ashley is out of a toss-up, turn the next letter by
        itself every few seconds (like the show), so an NPC can
        buzz in and the game moves on without her pressing Reveal."""
        if getattr(self, "_autoreveal_scheduled", False):
            return
        g = self.game
        key = (g.tossup_kind, g.tossup_number,
               getattr(g, "triple_index", 0), g.tossup_phrase)
        if getattr(self, "_out_announced_for", None) != key:
            self._out_announced_for = key
            nvda_say("You're out of this toss-up. The letters will keep "
                     "turning until someone solves it.")
        self._autoreveal_scheduled = True
        try:
            wx.CallLater(TOSSUP_AUTOREVEAL_MS, self._tossup_autoreveal)
        except Exception:
            self._autoreveal_scheduled = False

    def _tossup_autoreveal(self):
        self._autoreveal_scheduled = False
        g = self.game
        if not g.in_game() or not g.tossup_active \
                or not self._ashley_out_of_tossup():
            return
        if g.tossup_hidden_count() > 0:
            self.on_reveal_tossup(None)  # also re-schedules via update_all
        else:
            # Every letter is showing: let an NPC buzz in now.
            self._schedule_npc_turn()

    # ---------- answer choice buttons ----------

    def _answer_choices(self, answer, category):
        """Four choices for this answer: it, plus three from the
        same category (other categories if that one is short),
        shuffled. The same four stay for the whole puzzle."""
        if self._choices_for == answer:
            return self._choices
        rng = random.Random()
        same = [p for p in CATEGORY_PHRASES.get(category, []) if p != answer]
        decoys = rng.sample(same, min(3, len(same)))
        if len(decoys) < 3:
            others = [p for c, ps in CATEGORY_PHRASES.items()
                      if c != category for p in ps
                      if p != answer and p not in decoys]
            decoys += rng.sample(others, min(3 - len(decoys), len(others)))
        choices = decoys + [answer]
        rng.shuffle(choices)
        self._choices_for = answer
        self._choices = choices
        # A new puzzle: forget the answer being practised.
        self._practice_answer = None
        return choices

    def _refresh_choice_buttons(self):
        """Show this puzzle's four choices, live only when Ashley
        may solve now."""
        g = self.game
        answer = category = None
        if g.in_game() and not g.game_over:
            if g.tossup_active:
                answer, category = g.tossup_phrase, g.tossup_category
            else:
                answer, category = g.phrase, g.category
        allowed = bool(answer) and not self.spinning and (
            self.solve_button.IsEnabled()
            or self.tossup_buzz_button.IsEnabled()
            or self.bonus_solve_button.IsEnabled())
        if allowed and not g.tossup_active and g.is_npc(g.current):
            allowed = False
        if g.in_game() and g.tossup_active and self._ashley_out_of_tossup():
            # Ashley already tried this toss-up: she is out, so
            # her choices are off, and the letters keep turning
            # by themselves until an NPC solves it.
            allowed = False
            self._schedule_tossup_autoreveal()
        choices = self._answer_choices(answer, category) if answer else []
        for i, btn in enumerate(self.choice_buttons):
            if allowed and i < len(choices):
                btn.SetLabel(f"&{i + 1}. {choices[i]}")
                btn.SetName(f"Answer choice {i + 1}: {choices[i]}")
                btn.Enable()
            else:
                btn.SetLabel(f"&{i + 1}. (not your turn to solve)")
                btn.SetName(f"Answer choice {i + 1}, not your turn to solve")
                btn.Disable()

    def on_answer_choice(self, index):
        """An answer choice button starts spelling practice: Pat's
        line says the answer and spells it, letter by letter, and
        Ashley types it into the box. Typing it right solves."""
        if index >= len(self._choices) \
                or not self.choice_buttons[index].IsEnabled():
            return
        self._practice_answer = self._choices[index]
        self._say(f"{self._spoken_word(self._practice_answer)}. "
                  f"{spell_out(self._practice_answer)}. "
                  "Now type it and press Enter.")
        self.answer_box.ChangeValue("")
        self._answer_last_value = ""
        self.answer_box.SetFocus()

    @staticmethod
    def _spoken_word(answer):
        """BEDROOM -> Bedroom, HOT DOG -> Hot dog (reads naturally)."""
        return answer.capitalize()

    def on_spell_it(self, event):
        """Alt+K: say the chosen answer and its spelling again."""
        if self._practice_answer:
            self._say(f"{self._spoken_word(self._practice_answer)}. "
                      f"{spell_out(self._practice_answer)}.")
        else:
            self._say("Choose an answer first, with Alt plus 1 to Alt "
                      "plus 4, and I'll spell it for you.")
        self.answer_box.SetFocus()

    def on_answer_text(self, event):
        """Say each new letter as it is typed in the answer box."""
        value = self.answer_box.GetValue()
        last = self._answer_last_value
        self._answer_last_value = value
        if len(value) == len(last) + 1 and value.startswith(last):
            ch = value[-1]
            if ch == " ":
                nvda_say("space")
            elif ch.isalpha():
                nvda_say(ch.upper())
        if event is not None:
            event.Skip()

    # ---------- the type-a-letter box ----------

    def _say(self, message):
        """Write a message in the feedback and have NVDA say it."""
        self.append_feedback(message)
        nvda_say(message)

    def on_answer_enter(self, event):
        """Enter in the type-a-letter box: call / buy one letter,
        or solve with the whole answer. NVDA says the result."""
        text = self.answer_box.GetValue().strip().upper()
        self.answer_box.ChangeValue("")
        self._answer_last_value = ""
        if not text:
            self._say("Type a letter, or your answer, then press Enter.")
            return
        practice = self._practice_answer
        if practice and len(text.replace(" ", "")) > 1 \
                and not any(answer_matches(text, c) for c in self._choices):
            # Spelling practice: not spelled right yet. No penalty,
            # just help, and try again.
            self._say(f"Almost! You typed {spell_out(text)}. "
                      f"{self._spoken_word(practice)} is spelled "
                      f"{spell_out(practice)}. Try again.")
            wx.CallAfter(self.answer_box.SetFocus)
            return
        if practice and answer_matches(text, practice):
            nvda_say(f"Well spelled! {self._spoken_word(practice)}.")
            self._practice_answer = None
        else:
            # Read back what was typed first, so Ashley hears
            # exactly what the game got before the result.
            nvda_say(f"You typed {spell_out(text) if len(text) <= 2 else text}.")
        said = []
        original = self.append_feedback

        def capture(message):
            said.append(message)
            original(message)

        self.append_feedback = capture
        try:
            self._handle_typed(text)
        finally:
            del self.append_feedback  # back to the normal method
        # _say already spoke its own message; anything else the
        # game wrote (a letter result, a solve) is spoken here.
        if said and not getattr(self, "_typed_said", False):
            nvda_say(said[-1])
        self._typed_said = False
        wx.CallAfter(self.answer_box.SetFocus)

    def _handle_typed(self, text):
        g = self.game
        self._typed_said = False

        def say(message):
            self._typed_said = True
            self._say(message)

        if not g.in_game():
            say("Press Start Game first.")
            return
        if self.spinning:
            say("The wheel is still spinning.")
            return
        if len(text.replace(" ", "")) > 1:
            # A whole answer: solve.
            self._typed_answer = text
            try:
                if g.tossup_active:
                    self.on_buzz_tossup(None)
                elif g.bonus_active:
                    self.on_bonus_solve(None)
                else:
                    self.on_solve(None)
            finally:
                self._typed_answer = None
            return
        letter = text
        if not letter.isalpha():
            say("Type a letter from A to Z.")
            return
        if g.tossup_active:
            say("This is a toss-up, so you can't call letters. Press "
                "Alt plus R to show a letter, or type the whole answer "
                "and press Enter.")
            return
        if g.bonus_active:
            say("In the Bonus Round, press Alt plus P to pick your letters.")
            return
        if g.is_npc(g.current):
            say(f"It is {g.players[g.current]['name']}'s turn. "
                "Please wait for your turn.")
            return
        st = g.state()
        if st in ("over", "round_over"):
            say("This round is over. Press the Start button for the "
                "next round.")
            return
        if st == "must_pass":
            say("You lost your turn. It passes to the next player.")
            return
        kind = "vowel" if letter in VOWELS else "consonant"
        special = (g.mystery_pending is not None or g.express_pending
                   or g.express_active
                   or (g.round_number == 4 and g.speedup_active
                       and g.speedup_value > 0))
        if kind == "consonant" and st != "spun":
            say("Spin the wheel first: press Control plus Space. "
                "Then type your consonant here.")
            return
        if kind == "vowel" and not special:
            if g.spin_value > 0:
                say("You spun, so type a consonant first.")
                return
            if g.round_number == 4 and g.speedup_active:
                say("In Round 4 the host spins first: press "
                    "Control plus Space.")
                return
            bank = g.players[g.current]["bank"]
            if bank < VOWEL_COST:
                say(f"A vowel costs {VOWEL_COST} dollars, and you have "
                    f"{bank} dollars. Spin instead: press Control "
                    "plus Space.")
                return
        self._typed_letter = letter
        try:
            self._on_buy_letter(kind)
        finally:
            self._typed_letter = None

    def _ask_letter(self, kind):
        typed = getattr(self, "_typed_letter", None)
        if typed:
            return typed
        dlg = LetterDialog(self, kind)
        letter = dlg.open()
        dlg.Destroy()
        return letter

    def _ask_phrase(self, tossup=False):
        typed = getattr(self, "_typed_answer", None)
        if typed:
            return typed
        # Pat presents the board in the dialog: category and the
        # board as it stands (revealed letters, underscores for
        # hidden letters). The hidden answer is never passed in.
        # For a toss-up, Pat presents the toss-up board instead.
        if tossup:
            category = self.game.tossup_category
            board_display = self.game.tossup_board()
            board_speech = describe_board(
                category, self.game.tossup_phrase,
                self.game.tossup_revealed)
        else:
            category = self.game.category
            board_display = self.phrase_display()
            board_speech = describe_board(
                category, self.game.phrase,
                self.game.positions_revealed)
        dlg = SolveDialog(
            self,
            category=category,
            board_display=board_display,
            board_speech=board_speech)
        text = dlg.open()
        dlg.Destroy()
        return text

    def _current_board_speech(self):
        """Speech text for the board Pat reads out loud."""
        if self.game.tossup_active:
            return describe_board(
                self.game.tossup_category, self.game.tossup_phrase,
                self.game.tossup_revealed)
        if not self.game.in_game() or not self.game.phrase:
            return ""
        return describe_board(
            self.game.category, self.game.phrase,
            self.game.positions_revealed)

    def on_hear_board(self, event):
        """Pat reads the board out loud, on the main window.

        Tries Pat Sajak's Fish Audio voice first, then the
        Windows voice, then NVDA reading the board text.
        Works for the toss-up board and for the main board.
        """
        speech = self._current_board_speech()
        if not speech:
            self.append_feedback(
                "There is no board to read yet. "
                "Press Start Game first.")
            return
        started, reason = speak_text_pat(
            speech,
            on_failed=lambda r: wx.CallAfter(
                self._hear_board_fallback_main, r))
        if started:
            self.append_feedback("Pat is reading the board.")
            return
        self._hear_board_fallback_main(reason)

    def on_spin_hotkey(self, event):
        """F5: spin, exactly as if the Spin button was pressed."""
        if self.spin_button.IsEnabled():
            self.on_spin(None)
        else:
            self.append_feedback("You can't spin right now.")

    def _say_lines(self, lines):
        """Speak (voice, text) lines in order on the speech line.

        voice is "vanna", "pat" or "announcer". With Fish Audio,
        each line is queued in order on the shared speech line,
        so nobody talks over anybody. Without it, the Windows
        voice says them all, in order, in one background thread.
        """
        lines = [(v, t) for v, t in lines if t]
        if not lines:
            return
        if not _load_fish_audio_key() or not SOUND_AVAILABLE:
            # Windows voice, still one line at a time on the
            # shared speech line.
            for _v, text in lines:
                speak_text_windows(text)
            return
        speakers = {"vanna": speak_text_vanna, "pat": speak_text_pat,
                    "announcer": speak_text_announcer}
        for voice, text in lines:
            started, _reason = speakers[voice](
                text, on_failed=lambda r, t=text: wx.CallAfter(
                    speak_text_windows, t))
            if not started:
                speak_text_windows(text)

    def _start_spelling_word(self, number, first=False, kind="opening"):
        """Start a spelling word: one of the two at the start of the
        game (kind "opening", $1,000) or a Triple Toss-Up word
        (kind "triple", $2,000).

        Vanna says the word clearly, with a short sentence. Pat
        says the player's name, then "spell the word." Vanna
        says the word again, Pat spells it slowly, then Vanna
        says the first letter to type.
        """
        g = self.game
        word = g.start_spelling_word(number, kind)
        name = g.players[g.spelling_player]["name"]
        spoken = word.lower()
        example = SPELLING_EXAMPLES.get(word, "")
        prize = g.spelling_prize
        if kind == "triple":
            title = f"Triple Toss-Up {number} of {TRIPLE_SPELLING_WORDS}"
        else:
            title = f"Spelling Word {number} of {SPELLING_WORDS}"
        self.spell_ctrl.ChangeValue("")
        self.set_feedback(
            f"{title}, for ${prize:,}!\n"
            f"The word is: {spoken}."
            + (f" As in: {example}" if example else "") + "\n"
            f"{name}, listen to Vanna and Pat, then type each "
            "letter Vanna says in the box, one at a time. Spell "
            f"the word right to win ${prize:,}.")
        self.update_all()
        lines = []
        if first and kind == "triple":
            lines.append(("announcer",
                          "It's the Triple Toss-Up! Three spelling "
                          "words, for two thousand dollars each!"))
        elif first:
            lines.append(("announcer",
                          "Let's start with a spelling word, for one "
                          "thousand dollars!"))
        lines.append(("vanna", f"Your word is: {spoken}."
                      + (f" {spoken.capitalize()}, as in: {example}"
                         if example else "")))
        lines += [("pat", f"{name}, spell the word."),
                  ("vanna", f"The word is: {spoken}.")]
        lines.append(("pat", "... ".join(word) + "."))
        lines.append(("vanna", f"Type {word[0]}."))
        self._say_lines(lines)
        self.spell_ctrl.SetFocus()

    def on_spell_text(self, event):
        """A letter was typed in the spelling box."""
        g = self.game
        if g.spell_round_active() and g.spell_waiting \
                and not g.is_npc(g.current):
            letters = [ch for ch in self.spell_ctrl.GetValue().upper()
                       if ch.isalpha()]
            self.spell_ctrl.ChangeValue("")
            if letters:
                ch = letters[0]
                self.append_feedback(f"{ch}.")
                self._say_lines([("pat", f"{ch}.")])
                self._spell_letter_result(ch)
            return
        if not g.spelling_active:
            return
        letters = "".join(ch for ch in self.spell_ctrl.GetValue().upper()
                          if ch.isalpha())
        typed = g.spelling_typed
        if len(letters) <= len(typed) or not letters.startswith(typed):
            # Backspace or a non-letter: put back what is right.
            self.spell_ctrl.ChangeValue(typed.lower())
            self.spell_ctrl.SetInsertionPointEnd()
            return
        for ch in letters[len(typed):]:
            result, letter = g.spell_letter(ch)
            if result == "correct":
                # Pat says each letter as it is typed, then Vanna
                # says the next one to type.
                self.append_feedback(f"{ch}. Right! Now type {letter}.")
                self._say_lines([("pat", f"{ch}."),
                                 ("vanna", f"Type {letter}.")])
            elif result == "done":
                self._finish_spelling_word(True, ch)
                return
            elif result == "wrong":
                self._finish_spelling_word(False, ch, letter)
                return
        self.spell_ctrl.ChangeValue(g.spelling_typed.lower())
        self.spell_ctrl.SetInsertionPointEnd()
        self.update_all()

    def _finish_spelling_word(self, won, typed=None, right=None):
        """Spelling word over: win $1,000, or the wrong answer."""
        g = self.game
        player = g.players[g.spelling_player]
        word = g.spelling_word
        spelled = ", ".join(word)
        if won:
            self.append_feedback(
                f"That's right! {word.lower()} is spelled {spelled}. "
                f"{player['name']} wins ${g.spelling_prize:,} and now has "
                f"${player['bank']:,}.")
            # Pat says the last letter typed, then spells the
            # whole word back before the win line.
            # One at a time: Pat says the last letter, then the
            # bell, then Pat spells the word back.
            self._say_lines([("pat", f"{typed}.")])
            self._ring_right_bell()
            self._say_lines([
                ("pat", f"That's right! {spelled}. {word.lower()}. "
                        "You win "
                        f"{_PRIZE_WORDS.get(g.spelling_prize, 'the money')}!")])
        else:
            self.append_feedback(
                f"Sorry, {typed} is not right. The right letter is "
                f"{right}. {word.lower()} is spelled {spelled}. No "
                "money this time.")
            # Pat says the letter that was typed, then Vanna says
            # the right one.
            self._say_lines([("pat", f"{typed}.")])
            self._play_wrong_answer()
            self._say_lines([("vanna", f"The right letter is {right}.")])
        self.spell_ctrl.ChangeValue("")
        self.update_all()
        # Wait for the bell or the wrong-answer sound (2.4 s).
        wx.CallLater(2600, self._after_spelling_word)

    def _after_spelling_word(self):
        """Next spelling word, or move on after the last one:
        Round 1 after the opening words, or the Start Round 4
        button after the Triple Toss-Up words."""
        g = self.game
        if not g.in_game() or not g.spelling_segment:
            return
        if g.spelling_kind == "triple":
            if g.spelling_number < TRIPLE_SPELLING_WORDS:
                self._start_spelling_word(g.spelling_number + 1,
                                          kind="triple")
                return
            g.spelling_segment = False
            self._finish_triple_tossup()
            self._say_lines([("pat", "That's the end of the Triple "
                                     "Toss-Up. Press Start Round 4 when "
                                     "you're ready.")])
            return
        if g.spelling_number < SPELLING_WORDS:
            self._start_spelling_word(g.spelling_number + 1)
            return
        self._say_lines([("pat", "Now let's play Round 1.")])
        self._start_main_after_tossup()

    def on_hear_wheel(self, event):
        """Pat reads the wedges on this round's wheel."""
        if not self.game.in_game():
            self.append_feedback(
                "There is no wheel yet. Press Start Game first.")
            return
        if self.game.bonus_active:
            text = "There is no wheel in the Bonus Round."
        else:
            text = describe_wheel(self.game.round_number)
        self.append_feedback(text)
        started, reason = speak_text_pat(
            text,
            on_failed=lambda r: wx.CallAfter(
                self._clue_fallback, text, r))
        if not started:
            self._clue_fallback(text, reason)

    def on_clue(self, event):
        """Pat gives the next hint for the current puzzle.

        Each press gives a stronger hint (see phrase_clue). The
        counter starts over for every new puzzle. The puzzle
        stays playable after the phrase is told.
        """
        g = self.game
        if g.tossup_active:
            category, phrase = g.tossup_category, g.tossup_phrase
        elif g.in_game() and g.phrase:
            category, phrase = g.category, g.phrase
        else:
            self.append_feedback(
                "There is no puzzle yet. Press Start Game first.")
            return
        key = (category, phrase)
        if key != self._clue_key:
            self._clue_key = key
            self._clue_level = 0
        self._clue_level = min(self._clue_level + 1, CLUE_LAST_LEVEL)
        text = phrase_clue(category, phrase, self._clue_level)
        self.append_feedback(text)
        started, reason = speak_text_pat(
            text,
            on_failed=lambda r: wx.CallAfter(
                self._clue_fallback, text, r))
        if not started:
            self._clue_fallback(text, reason)

    def _clue_fallback(self, text, reason):
        if reason:
            self.append_feedback(
                "Pat could not speak the hint: " + reason +
                " Using the Windows voice instead.")
        if not speak_text_windows(text):
            self.phrase_label.SetFocus()

    def _hear_board_fallback_main(self, reason):
        if reason:
            self.append_feedback(
                "Pat could not read the board: " + reason +
                " Using the Windows voice instead.")
        if not speak_text_windows(self._current_board_speech()):
            self.phrase_label.SetFocus()

    def _auto_read_board(self):
        """Pat automatically reads the board, no button needed.

        Called whenever the board changes: when the toss-up
        starts, when a toss-up letter is revealed, when the
        main game starts, after a spin, after buying a
        letter, and after passing the turn. Tries Pat's
        Fish Audio voice first, then the Windows voice.
        The Hear the Board button is still there if she
        wants Pat to read it again.
        """
        speech = self._current_board_speech()
        if not speech:
            return
        started, reason = speak_text_pat(
            speech,
            on_failed=lambda r: wx.CallAfter(
                self._hear_board_fallback_main, r))
        if not started:
            self._hear_board_fallback_main(reason)

    # ---------- NPC turns ----------
    # An NPC turn is driven one step at a time, about 1.5
    # seconds apart, so Ashley can hear each NPC in its
    # own voice and hear Pat read the board between steps.
    # npc_take_turn() does the logic; these methods say it
    # out loud, play the right sound, and queue the next
    # step until the turn passes back to Ashley.

    def _speak_npc(self, name, text):
        """Say a short NPC line in that NPC's Fish Audio voice.

        Falls back to the Windows voice when Fish Audio is
        not available (no key file, no internet, no sound),
        so the NPC is still heard, just not in its own
        voice. The feedback text always says the same thing
        for NVDA, so nothing is voice-only.
        """
        if not text:
            return
        started, _reason = speak_text_npc(
            text, name,
            on_failed=lambda r: wx.CallAfter(
                speak_text_windows, text))
        if not started:
            speak_text_windows(text)

    def _speak_vanna(self, text):
        """Say a short Vanna line in her Fish Audio voice.

        Vanna shows the letters on the board; she is not a
        contestant, so she never speaks as a player. Same
        fallback as _speak_npc: the Windows voice when Fish
        Audio is not available (no key file, no internet,
        no sound). The feedback text already says the same
        thing for NVDA, so nothing is voice-only.
        """
        if not text:
            return
        # NVDA says the letter at once, so Ashley always knows
        # it straight away; Vanna then says it in her own voice
        # when her turn on the speech line comes.
        nvda_say(text)
        started, _reason = speak_text_vanna(
            text,
            on_failed=lambda r: wx.CallAfter(
                speak_text_windows, text))
        if not started:
            speak_text_windows(text)

    def _schedule_auto_pass(self):
        """Pass Ashley's lost turn by itself, after a short pause.

        Real show: Bankrupt, Lose a Turn, a letter that is not
        there or already called, and a wrong solve all pass the
        turn without anyone pressing anything. The pause lets
        her hear why the turn was lost first.
        """
        if getattr(self, "_auto_pass_scheduled", False):
            return
        self._auto_pass_scheduled = True
        try:
            wx.CallLater(AUTO_PASS_DELAY_MS, self._auto_pass)
        except Exception:
            self._auto_pass_scheduled = False

    def _auto_pass(self):
        self._auto_pass_scheduled = False
        g = self.game
        if self.spinning or not g.in_game() or g.state() != "must_pass" \
                or g.is_npc(g.current):
            return
        self.on_pass(None)

    def _schedule_npc_turn(self):
        """Queue one NPC step, if it is an NPC's turn now."""
        if self._npc_scheduled or self.spinning:
            return
        g = self.game
        if not g.in_game() or g.game_over or g.round_over:
            return
        if g.spelling_segment or g.spell_round_active():
            return
        if not g.tossup_active and not g.is_npc(g.current):
            return
        self._npc_scheduled = True
        try:
            wx.CallLater(1500, self._run_npc_step)
        except Exception:
            self._npc_scheduled = False
            self._run_npc_step()

    def _run_npc_step(self):
        """Run one NPC step, narrate it, queue the next."""
        self._npc_scheduled = False
        g = self.game
        if not g.in_game() or g.game_over or self.spinning:
            return
        if g.spelling_segment or g.spell_round_active():
            return
        if g.tossup_active:
            # A toss-up has no current turn: any NPC can
            # buzz. Only run when an NPC should buzz; until
            # enough letters are revealed, wait for Ashley
            # to press Reveal Next Toss-Up Letter again.
            if not g.npc_tossup_should_buzz():
                return
            buzzer = None
            for i in range(len(g.players)):
                if g.is_npc(i) and i not in g.tossup_out:
                    buzzer = i
                    break
            if buzzer is None:
                return
            g.current = buzzer
        elif not g.is_npc(g.current):
            return
        result = g.npc_take_turn()
        self._narrate_npc_step(result)
        self.update_all()
        action = result.get("action")
        if action in ("spin", "buy", "mystery", "express"):
            # The NPC's turn is not over yet: another step.
            self._schedule_npc_turn()
        elif action == "bonus_picks":
            self._schedule_npc_turn()
        elif action == "buzz":
            if result.get("solved"):
                # _after_tossup starts the next toss-up or
                # round, and schedules an NPC there if needed.
                self._after_tossup()
            elif g.tossup_active:
                self._schedule_npc_turn()
        elif action == "solve" and result.get("solved"):
            # Round solved: the next round's Start button
            # is the way on, pressed by Ashley by hand.
            self._focus_next_start_button()
        elif action == "pass":
            # Turn is back with Ashley (or the next player).
            if g.in_game() and not g.is_npc(g.current) \
                    and not g.tossup_active and not g.round_over:
                self.spin_button.SetFocus()

    def _focus_next_start_button(self):
        """Focus the next round's Start button after a solve."""
        g = self.game
        button = {
            1: self.start_round2_button,
            2: self.start_round3_button,
            3: self.start_triple_button,
            4: self.start_bonus_button,
        }.get(g.round_number, self.new_game_button)
        try:
            button.SetFocus()
        except Exception:
            pass

    def _narrate_npc_step(self, result):
        """Say what one NPC step did, in that NPC's voice."""
        g = self.game
        name = result.get("name", "")
        action = result.get("action")
        if action == "spin":
            kind, value = result.get("kind"), result.get("value")
            spin_file = (SPIN_WHEEL_FILE2
                         if g.round_number == 2
                         else SPIN_WHEEL_FILE)
            if kind == "dollars":
                self._play_file_sound(spin_file)
                self.sound.play("cash")
                line = f"{name} spun ${value}!"
                if g.round_number == 4:
                    self.append_feedback(
                        f"{line} {name} now has "
                        f"${g.players[result['player']]['bank']}.")
                else:
                    self.append_feedback(
                        f"{line} {name} calls a consonant next.")
            elif kind in ("mystery", "express"):
                self.append_feedback(
                    f"{name} landed on a {kind} wedge! "
                    "Guessing a free letter next.")
                line = f"{name} landed on a {kind} wedge!"
            elif kind == "special":
                if not self._play_file_sound(BANKRUPT_FILE):
                    self.sound.play("bankrupt")
                self.append_feedback(
                    f"{value}! {name}'s bank is now $0. "
                    "The turn must pass.")
                line = f"Oh no, {name} got {value}!"
            else:
                return
            self._speak_npc(name, line)
        elif action == "buy":
            letter = result.get("letter", "")
            count = result.get("count", 0)
            bank = result.get("bank", 0)
            if count > 0:
                if not self._play_file_sound(BELL_FILE):
                    self.sound.play("ding")
                plural = "s" if count != 1 else ""
                line = f"{name} found {count} {letter}{plural}!"
                self.append_feedback(
                    f"{letter}: {count} {letter}{plural} revealed. "
                    f"{name} now has ${bank}.")
            else:
                self._play_wrong_answer()
                if g.last_call_repeated:
                    line = (f"{name} called {letter}, but it was "
                            "already called.")
                else:
                    line = f"{name} tried {letter}, and it is not there."
                self.append_feedback(
                    f"{line} {name} has ${bank} and loses the turn.")
            self._speak_npc(name, line)
            if count > 0:
                # Vanna shows the letter on the board.
                self._speak_vanna(g.vanna_reveal_text(letter, count))
        elif action == "mystery":
            letter = result.get("letter", "")
            count = result.get("count", 0)
            res = result.get("result")
            if count > 0 and res:
                self.sound.play("cash")
                line = (f"{name} took ${res[1]} from the "
                        "Mystery wedge!")
                self.append_feedback(
                    f"Mystery wedge: {name} found {count} "
                    f"{letter} and took ${res[1]}! "
                    f"{name} now has "
                    f"${g.players[result['player']]['bank']}.")
            else:
                line = f"{name} tried {letter}, and it is not there."
                self.append_feedback(
                    f"{letter}: sorry, there is no {letter} in "
                    "the phrase. The Mystery wedge is lost.")
            self._speak_npc(name, line)
            if count > 0:
                # Vanna shows the letter on the board.
                self._speak_vanna(g.vanna_reveal_text(letter, count))
        elif action == "express":
            letter = result.get("letter", "")
            count = result.get("count", 0)
            line = (f"{name} found {count} {letter} on the "
                    "Express wedge and is continuing normally."
                    if count > 0 else
                    f"{name} tried {letter}, and it is not there.")
            self.append_feedback(
                f"Express wedge: {name} guessed {letter}, "
                f"{count} revealed, continuing normally.")
            self._speak_npc(name, line)
            if count > 0:
                # Vanna shows the letter on the board.
                self._speak_vanna(g.vanna_reveal_text(letter, count))
        elif action == "solve":
            if result.get("solved"):
                self._ring_right_bell()
                self._play_round_end_sounds()
                winner = g.players[g.round_winner]
                line = f"{name} solved Round {g.round_number}!"
                self.append_feedback(
                    f"Round {g.round_number} SOLVED! "
                    f"{winner['name']} wins Round "
                    f"{g.round_number} with "
                    f"${winner['bank']}! "
                    f"The phrase was: {g.phrase}")
                self._speak_npc(name, line)
        elif action == "buzz":
            if result.get("solved"):
                self._ring_right_bell()
                winner = g.players[result["player"]]
                line = (f"{name} solved the toss-up and wins "
                        f"${result.get('prize', 0):,}!")
                self.append_feedback(
                    f"{g.tossup_label()} solved! "
                    f"{winner['name']} wins "
                    f"${result.get('prize', 0):,} and now has "
                    f"${winner['bank']}. "
                    f"The toss-up was: {g.tossup_phrase}")
                self._speak_npc(name, line)
            else:
                line = f"{name} tried, and that is not it."
                self.append_feedback(
                    f"Sorry, that is not the toss-up. "
                    f"{name} is out of this toss-up.")
                self._speak_npc(name, line)
        elif action == "pass":
            self.sound.play("turn")
            nxt = g.players[g.current]["name"] \
                if g.in_game() else ""
            line = f"{name} passes the turn."
            self.append_feedback(
                f"{line} Now it is {nxt}'s turn.")
            self._speak_npc(name, line)
        elif action == "bonus_picks":
            cons = result.get("consonants") or []
            vowel = result.get("vowel")
            line = (f"{name} picked {', '.join(cons)} "
                    f"and {vowel} for the Bonus Round.")
            self.append_feedback(line)
            self._speak_npc(name, line)
        elif action == "bonus_solve":
            if result.get("solved"):
                self._ring_right_bell()
                self._play_file_sound(END_CREDITS_FILE)
                winner = g.players[g.winner]
                line = f"{name} solved the Bonus Round!"
                self.append_feedback(
                    f"Bonus Round SOLVED! {winner['name']} wins "
                    f"the $25,000 bonus prize and now has "
                    f"${winner['bank']}! "
                    f"The phrase was: {g.phrase}")
                self._speak_npc(name, line)
                self.new_game_button.SetFocus()
            else:
                line = f"{name} did not solve the Bonus Round."
                # End of the show: the outro plays, won or lost.
                self._play_file_sound(END_CREDITS_FILE)
                self.append_feedback(
                    f"{line} The phrase was: {g.phrase}. "
                    "That is the end of the game. Press New Game "
                    "to play again, or Save Results.")
                self._speak_npc(name, line)
                self.new_game_button.SetFocus()

    # ---------- setup / game flow ----------

    def on_player_count_changed(self, event):
        self._apply_name_enabling()
        event.Skip()

    def _intro_busy(self):
        """True while the intro still has a step to play, or one
        of its recorded voices (chant, announcer, clapping, Pat)
        is still playing. Safe to call from the speech thread."""
        try:
            if self.intro_started and self.intro_step < len(INTRO_STEPS):
                return True
            for filename in (CHANT_FILE, ANNOUNCER_FILE,
                             CLAPPING_FILE, HOST_FILE):
                channel = self._file_channels.get(filename)
                if channel is not None and channel.get_busy():
                    return True
        except Exception:
            return False
        return False

    def _end_intro(self):
        """Let the intro finish before the game's voices start.

        The intro (chant, theme, announcer, clapping, and the
        66-second recorded Pat welcome) plays all the way
        through, even if Start Game is pressed early. Pat's
        Fish Audio voice, Vanna and the NPCs wait on the
        speech line until the intro is done, so the recorded
        Pat and the Fish Audio Pat never talk at once.
        """
        if not self._intro_busy():
            return

        def _wait_for_intro():
            waited = 0.0
            # Never wait more than 3 minutes, even if a sound
            # channel misbehaves.
            while self._intro_busy() and waited < 180:
                time.sleep(0.25)
                waited += 0.25

        _enqueue_speech(_wait_for_intro, ("wait for intro",))

    def on_start_game(self, event):
        self._end_intro()
        self.spin_timer.Stop()
        self.spinning = False
        # Easy spelling words: read the toggle before the game
        # starts, so every puzzle this game follows it.
        self.game.easy_words = bool(self.easy_box.GetValue())
        self.game.difficulty = self._chosen_difficulty()
        # NPC game (the default, box ticked): Ashley plus
        # Christina, Clyde McBride and Arnold, each in
        # their own voice. Unticked: human players only,
        # using the number of players and names above.
        if getattr(self, "npc_box", None) is not None \
                and self.npc_box.GetValue():
            human = self.name_ctrls[0].GetValue().strip() or "Ashley"
            self.game.start_game_with_npcs(human)
            self._set_setup_enabled(False)
            if self.game.easy_words:
                self._start_spelling_word(1, first=True)
                return
            self.set_feedback(
                f"Toss-Up 1! {human} plays with three NPCs: "
                "Christina, Clyde McBride and Arnold, "
                "$1,000.\n"
                f"Category: {self.game.tossup_category}.\n"
                f"Board: {self.game.tossup_board()}\n"
                "Press Reveal Next Toss-Up Letter to show a "
                "letter, then Buzz In to Solve when you know "
                "it. The NPCs can buzz in too. Pat reads the "
                "board out loud automatically."
            )
            self.update_all()
            self._auto_read_board()
            self.tossup_reveal_button.SetFocus()
            self._schedule_npc_turn()
            return
        count = self.players_box.GetSelection()
        if count < 0:
            count = 2
        count += 1
        names = []
        for i, ctrl in enumerate(self.name_ctrls):
            value = ctrl.GetValue().strip()
            names.append(value if value else f"Player {i + 1}")
        names = names[:count]

        # Start Game starts Toss-Up 1 ($1,000), then Toss-Up 2
        # ($1,000). The Round 1 phrase is picked only after
        # Toss-Up 2 ends. Pat announces the category out
        # loud (see _auto_read_board) and it is shown here
        # for NVDA.
        self.game.start_game(names)
        self._set_setup_enabled(False)
        if self.game.easy_words:
            self._start_spelling_word(1, first=True)
            return
        plural = "s" if count > 1 else ""
        self.set_feedback(
            f"Toss-Up 1! {count} player{plural}, $1,000.\n"
            f"Category: {self.game.tossup_category}.\n"
            f"Board: {self.game.tossup_board()}\n"
            "Press Reveal Next Toss-Up Letter to show a letter, "
            "then Buzz In to Solve when you know it. "
            "Pat reads the board out loud automatically."
        )
        self.update_all()
        # Just like the real show: the announcer opens the
        # game, then Pat Sajak reads the board. When Fish
        # Audio is not available, the Windows voice says the
        # same lines, in the same order.
        self._speak_sequence([
            ("announcer",
             f"A toss-up, for one thousand dollars! Here is "
             f"your first puzzle, {self.game.tossup_category}."),
            ("pat", self._current_board_speech()),
        ])
        self.tossup_reveal_button.SetFocus()

    def _start_tossup_2(self):
        """Start Toss-Up 2, after Toss-Up 1 ends."""
        self.game.start_tossup_2()
        self.set_feedback(
            f"Toss-Up 2! $1,000.\n"
            f"Category: {self.game.tossup_category}.\n"
            f"Board: {self.game.tossup_board()}\n"
            "Press Reveal Next Toss-Up Letter to show a letter, "
            "then Buzz In to Solve when you know it. The "
            "winner of Toss-Up 2 starts Round 1. "
            "Pat reads the board out loud automatically."
        )
        self.update_all()
        self._auto_read_board()
        self.tossup_reveal_button.SetFocus()

    def _start_next_triple_tossup(self):
        """Start the next Triple Toss-Up, after one ends."""
        self.game.start_next_triple_tossup()
        label = self.game.tossup_label()
        self.set_feedback(
            f"{label}! $2,000.\n"
            f"Category: {self.game.tossup_category}.\n"
            f"Board: {self.game.tossup_board()}\n"
            "Press Reveal Next Toss-Up Letter to show a letter, "
            "then Buzz In to Solve when you know it. "
            "Pat reads the board out loud automatically."
        )
        self.update_all()
        self._auto_read_board()
        self.tossup_reveal_button.SetFocus()

    def _finish_triple_tossup(self):
        """Finish the Triple Toss-Up, after the third one ends."""
        self.game.finish_triple_tossup()
        winners = [self.game.players[i]["name"]
                   for i in self.game.triple_winners]
        if winners:
            starter = winners[-1]
            who = (f"The winner of the third Triple Toss-Up, "
                   f"{starter}, starts Round 4.")
        else:
            who = ("Nobody solved a Triple Toss-Up, so the "
                   "Round 3 winner starts Round 4.")
        self.set_feedback(
            "Triple Toss-Up finished! "
            + (f"Winners: {', '.join(dict.fromkeys(winners))}. "
               if winners else "")
            + who + " Press Start Round 4."
        )
        self.update_all()
        self.start_round4_button.SetFocus()

    def _after_tossup(self, intro_line=None):
        """Move on after a toss-up ends, in show order.

        Toss-Up 1 -> Toss-Up 2 -> Round 1.
        Triple Toss-Up 1 -> 2 -> 3 -> Round 4.
        intro_line is what Pat says about the toss-up result;
        it is spoken only when Round 1 starts next, so it never
        talks over Pat reading the next toss-up board.
        """
        g = self.game
        if g.tossup_kind == "opening" and g.tossup_number == 1:
            self._start_tossup_2()
        elif g.tossup_kind == "opening":
            self._start_main_after_tossup(intro_line=intro_line)
        elif g.tossup_kind == "triple" and g.triple_index < 2:
            self._start_next_triple_tossup()
        else:
            self._finish_triple_tossup()

    def _chosen_difficulty(self):
        """Easy, Medium or Hard, from the Difficulty buttons."""
        i = self.difficulty_box.GetSelection()
        if 0 <= i < len(DIFFICULTY_NAMES):
            return DIFFICULTY_NAMES[i]
        return DEFAULT_DIFFICULTY

    def _on_difficulty_changed(self, event):
        """Remember the difficulty for next time."""
        data = _load_settings()
        data["difficulty"] = self._chosen_difficulty()
        _save_settings(data)

    def _on_char_hook(self, event):
        """Plain letter keys never press a button.

        On Windows a button's underlined letter works even without
        Alt while a button has focus, so typing a word on the main
        window could open Solve the Phrase by accident. Plain letters
        are ignored unless a text box or list has focus. Alt+letter
        shortcuts, Enter, Space and the spin keys still work.
        """
        key = event.GetKeyCode()
        plain = not (event.AltDown() or event.ControlDown()
                     or event.CmdDown())
        if plain and ord("A") <= key <= ord("Z"):
            focus = wx.Window.FindFocus()
            if not isinstance(focus, (wx.TextCtrl, wx.ComboBox, wx.Choice,
                                      wx.ListBox, wx.SpinCtrl)):
                if not getattr(self, "_letter_hint_given", False):
                    self._letter_hint_given = True
                    self.append_feedback(
                        "Spin the wheel first, then type the letter "
                        "Vanna calls in the box."
                        if self.game.spell_round_active() else
                        "To type the word, press Solve the Phrase first.")
                return
        event.Skip()

    def _tell_round_word(self):
        """Easy spelling rounds (Rounds 1 to 4): Pat tells the word,
        then the first player spins."""
        g = self.game
        if not g.easy_words or not g.phrase:
            return
        self._letter_hint_given = False
        word = g.phrase.lower()
        self.append_feedback(
            f"Your word is: {word}. Spin the wheel, then type the "
            "letter Vanna calls.")
        self._say_lines([("pat", f"Your word is: {word}. Spin the "
                                 "wheel, and Vanna will call each "
                                 "letter.")])
        self._spell_next_turn()

    def _apply_spell_round_buttons(self):
        """Spelling rounds: only Spin (on your turn) and the
        spelling box (after your spin) are live."""
        g = self.game
        if not g.in_game() or not g.spell_round_active():
            return
        my_turn = not g.is_npc(g.current)
        for b in (self.buy_c_button, self.buy_v_button,
                  self.solve_button, self.pass_button):
            b.Disable()
        self.spin_button.Enable(
            my_turn and not g.spell_waiting and not self.spinning)
        name = g.players[g.current]["name"]
        if g.spell_waiting:
            letter = g.spell_next_letter()
            self.turn_label.SetLabel(
                f"Round {g.round_number} - {name}, type {letter} for "
                f"${g.spell_value:,}.")
        else:
            self.turn_label.SetLabel(
                f"Round {g.round_number} - {name}'s turn to spin.")

    def _spell_next_turn(self):
        """Hand the spelling round to whoever's turn it is now."""
        g = self.game
        self.update_all()
        if not g.spell_round_active():
            return
        name = g.players[g.current]["name"]
        if g.is_npc(g.current):
            self.append_feedback(f"{name}'s turn to spin.")
            wx.CallLater(2500, self._npc_spell_spin)
        else:
            self.append_feedback(f"{name}, spin the wheel.")
            self._say_lines([("pat", f"{name}, spin the wheel.")])
            self.spin_button.SetFocus()

    def _npc_spell_spin(self):
        """A computer player spins, once the voices are quiet."""
        g = self.game
        if not g.spell_round_active() or not g.is_npc(g.current) \
                or g.spell_waiting or self.spinning:
            return
        if not _speech_line_idle():
            wx.CallLater(500, self._npc_spell_spin)
            return
        self.on_spin(None)

    def _announce_spell_spin(self, kind, value):
        """Where the wheel stopped, in a spelling round."""
        g = self.game
        name = g.players[self._spin_player]["name"]
        if kind == "dollars":
            letter = g.spell_next_letter()
            self.append_feedback(
                f"Spin: ${value:,}! {name}, type the next letter: "
                f"{letter}.")
            self._say_lines([("pat", f"{value} dollars!"),
                             ("vanna", f"Type {letter}.")])
            self.update_all()
            if g.is_npc(g.current):
                wx.CallLater(1500, self._npc_spell_answer)
            else:
                self.spell_ctrl.ChangeValue("")
                self.spell_ctrl.SetFocus()
            return
        if kind == "bankrupt":
            if not self._play_file_sound(BANKRUPT_FILE):
                self.sound.play("bankrupt")
            self.append_feedback(
                f"Bankrupt! {name} loses this round's money.")
            self._say_lines([("pat", f"Oh no, Bankrupt! {name} loses "
                                     "this round's money.")])
        elif kind == "lose_turn":
            self.append_feedback(f"Lose a Turn! {name}'s turn passes.")
            self._say_lines([("pat", f"Lose a Turn. Sorry, {name}.")])
        else:
            self.append_feedback("That spin did not count.")
        self._spell_next_turn()

    def _npc_spell_answer(self):
        """A computer player calls the letter Vanna said."""
        g = self.game
        if not g.spell_round_active() or not g.spell_waiting \
                or not g.is_npc(g.current):
            return
        name = g.players[g.current]["name"]
        ch = g.npc_spell_letter()
        self.append_feedback(f"{name}: {ch}.")
        self._speak_npc(name, f"{ch}.")
        self._spell_letter_result(ch)

    def _spell_letter_result(self, ch):
        """Check the letter just called, for any player."""
        g = self.game
        player_i = g.current
        name = g.players[player_i]["name"]
        value = g.spell_value
        result, right = g.spell_type_letter(ch)
        if result == "none":
            return
        if result == "wrong":
            self._play_wrong_answer()
            self.append_feedback(
                f"Sorry, {ch} is not right. The right letter is "
                f"{right}. No money this time.")
            self._say_lines([("vanna", f"The right letter is {right}.")])
            self._spell_next_turn()
            return
        if result == "done":
            self._spell_round_won(player_i)
            return
        self._play_file_sound(BUY_VOWEL_BELL_FILE)
        bank = g.players[player_i]["bank"]
        self.append_feedback(
            f"{right} is right! {name} wins ${value:,} and now has "
            f"${bank:,}. Board: {self.phrase_display()}")
        self._say_lines([("pat", f"That's right! {value} dollars.")])
        self._spell_next_turn()

    def _spell_round_won(self, player_i):
        """The last letter was called: that player wins the round."""
        g = self.game
        winner = g.players[player_i]
        word = g.phrase
        self._ring_right_bell()
        self._say_lines([("pat", f"That's right, {winner['name']}! "
                                 f"The word is {word.lower()}: "
                                 f"{', '.join(word)}.")])
        self._play_round_end_sounds()
        next_button = {1: "Start Round 2", 2: "Start Round 3",
                       3: "Start Triple Toss-Up",
                       4: "Start Bonus Round"}.get(g.round_number,
                                                   "New Game")
        self.append_feedback(
            f"Round {g.round_number} SOLVED! {winner['name']} called "
            f"the last letter and wins Round {g.round_number} with "
            f"${winner['bank']:,}!\nThe word was: {word}\n"
            f"Press {next_button}.")
        self.update_all()
        self._focus_next_start_button()

    def _start_main_after_tossup(self, intro_line=None):
        """Pick the Round 1 phrase and start Round 1.

        intro_line is an optional line Pat Sajak says first,
        in his Fish Audio voice (for example the toss-up
        result), before he reads the new board.
        """
        self.game.start_main_phrase()
        self._play_file_sound(PUZZLE_FILE)
        first = self.game.players[self.game.current]
        self.set_feedback(
            f"Round 1! Category: {self.game.category}.\n"
            f"Board: {self.phrase_display()}\n"
            f"It is {first['name']}'s turn. "
            "You can: Spin the Wheel, Solve the Phrase, or Give Up."
        )
        self.update_all()
        if intro_line:
            self._speak_sequence([("pat", intro_line),
                                   ("pat", self._current_board_speech())])
        else:
            self._auto_read_board()
        self.spin_button.SetFocus()
        self._tell_round_word()

    def _start_round2_after_round1(self):
        """Pick the Round 2 phrase and start Round 2."""
        self.game.start_round_2()
        self._play_file_sound(PUZZLE_FILE)
        first = self.game.players[self.game.current]
        self.set_feedback(
            f"Round 2! Category: {self.game.category}.\n"
            f"Board: {self.phrase_display()}\n"
            f"It is {first['name']}'s turn. Round 2 spins "
            "play Wheel2, and there are two Mystery wedges "
            "on the wheel. "
            "You can: Spin the Wheel, Solve the Phrase, or Give Up."
        )
        self.update_all()
        self._auto_read_board()
        self.spin_button.SetFocus()
        self._tell_round_word()

    def on_start_round2(self, event):
        """Start Round 2, only after Round 1 is solved."""
        g = self.game
        if not g.in_game() or g.round_number != 1 or not g.round_over:
            return
        self.spin_timer.Stop()
        self.spinning = False
        self._start_round2_after_round1()

    def _start_round3_after_round2(self):
        """Pick the Round 3 phrase and start Round 3."""
        self.game.start_round_3()
        self._play_file_sound(PUZZLE_FILE)
        first = self.game.players[self.game.current]
        self.set_feedback(
            f"Round 3! Prize Puzzle round. Category: "
            f"{self.game.category}.\n"
            f"Board: {self.phrase_display()}\n"
            f"It is {first['name']}'s turn. Round 3 spins "
            "play the wheel, and there is an Express wedge "
            "on the wheel. The winner of this round also "
            "wins a prize. "
            "You can: Spin the Wheel, Solve the Phrase, or Give Up."
        )
        self.update_all()
        self._auto_read_board()
        self.spin_button.SetFocus()
        self._tell_round_word()

    def on_start_round3(self, event):
        """Start Round 3, only after Round 2 is solved."""
        g = self.game
        if not g.in_game() or g.round_number != 2 or not g.round_over:
            return
        self.spin_timer.Stop()
        self.spinning = False
        self._start_round3_after_round2()

    def _start_triple_after_round3(self):
        """Start the Triple Toss-Up, after Round 3 is solved.

        With easy words on, it is three spelling words instead,
        $2,000 each (see _start_spelling_word)."""
        if self.game.easy_words:
            self._start_spelling_word(1, first=True, kind="triple")
            return
        self.game.start_triple_tossup()
        self.set_feedback(
            "Triple Toss-Up 1 of 3! $2,000.\n"
            f"Category: {self.game.tossup_category}.\n"
            f"Board: {self.game.tossup_board()}\n"
            "Press Reveal Next Toss-Up Letter to show a letter, "
            "then Buzz In to Solve when you know it. The "
            "winner of the third Triple Toss-Up starts Round 4. "
            "Pat reads the board out loud automatically."
        )
        self.update_all()
        self._auto_read_board()
        self.tossup_reveal_button.SetFocus()

    def on_start_triple(self, event):
        """Start the Triple Toss-Up, only after Round 3 is solved."""
        g = self.game
        if not g.in_game() or g.round_number != 3 or not g.round_over \
                or g.triple_done or g.tossup_active or g.spelling_segment:
            return
        self.spin_timer.Stop()
        self.spinning = False
        self._start_triple_after_round3()

    def _start_round4_after_round3(self):
        """Pick the Round 4 phrase and start Round 4."""
        self.game.start_round_4()
        self._play_file_sound(PUZZLE_FILE)
        first = self.game.players[self.game.current]
        self.set_feedback(
            f"Round 4! Speed-up round. Category: "
            f"{self.game.category}.\n"
            f"Board: {self.phrase_display()}\n"
            f"It is {first['name']}'s turn. The host spins, "
            "then players take turns guessing letters for "
            "free. Each correct letter is worth the host's "
            "spin value. "
            "You can: Spin the Wheel (the host spins), Solve "
            "the Phrase, or Give Up."
        )
        self.update_all()
        self._auto_read_board()
        self.spin_button.SetFocus()
        self._tell_round_word()

    def on_start_round4(self, event):
        """Start Round 4, only after the Triple Toss-Up ends."""
        g = self.game
        if not g.in_game() or g.round_number != 3 or not g.round_over \
                or not g.triple_done:
            return
        self.spin_timer.Stop()
        self.spinning = False
        self._start_round4_after_round3()

    def _start_bonus_after_round4(self):
        """Pick the Bonus Round phrase and start it."""
        bonus_player = self.game.start_bonus_round()
        self._play_file_sound(PUZZLE_FILE)
        player = self.game.players[bonus_player]
        self.set_feedback(
            f"Bonus Round! {player['name']} has the most money, "
            f"${player['bank']}, and plays alone.\n"
            f"Category: {self.game.category}.\n"
            f"Board: {self.phrase_display()}\n"
            "R, S, T, L, N and E are already on the board. "
            "Press Bonus: Pick 3 Consonants and 1 Vowel, then "
            "Bonus: Solve in 10 Seconds. Solving wins $25,000."
        )
        self.update_all()
        self._auto_read_board()
        self.bonus_picks_button.SetFocus()

    def on_start_bonus(self, event):
        """Start the Bonus Round, only after Round 4 is solved."""
        g = self.game
        if not g.in_game() or g.round_number != 4 or not g.round_over:
            return
        self.spin_timer.Stop()
        self.spinning = False
        self._start_bonus_after_round4()

    def on_bonus_picks(self, event):
        """Pick the Bonus Round letters: 3 consonants, 1 vowel."""
        g = self.game
        if not g.bonus_active or g.bonus_ready_to_solve():
            return
        player = g.players[g.current]
        # 3 consonants first, then 1 vowel, each with the
        # plain letter dialog. These picks are free, not
        # purchases, and the feedback says so.
        while len(g.bonus_consonants) < 3:
            letter = self._ask_letter("consonant")
            if letter is None:
                self.update_all()
                self.bonus_picks_button.SetFocus()
                return  # cancelled: picks so far are kept
            if letter in VOWELS:
                self.append_feedback(
                    f"{letter} is a vowel. Pick a consonant.")
                continue
            if letter in g.letters_on_board:
                self.append_feedback(
                    f"{letter} is already on the board. "
                    "Pick another consonant.")
                continue
            count = g.bonus_pick_consonant(letter)
            if count is None:
                self.append_feedback(
                    f"Sorry, {letter} cannot be picked. "
                    "Pick another consonant.")
                continue
            plural = "s" if count != 1 else ""
            self.append_feedback(
                f"Bonus consonant {letter}: {count} {letter}{plural} "
                "revealed. That pick was free.")
        while g.bonus_vowel is None:
            letter = self._ask_letter("vowel")
            if letter is None:
                self.update_all()
                self.bonus_picks_button.SetFocus()
                return  # cancelled: picks so far are kept
            if letter not in VOWELS:
                self.append_feedback(
                    f"{letter} is not a vowel. Pick a vowel.")
                continue
            if letter in g.letters_on_board:
                self.append_feedback(
                    f"{letter} is already on the board. "
                    "Pick another vowel.")
                continue
            count = g.bonus_pick_vowel(letter)
            if count is None:
                self.append_feedback(
                    f"Sorry, {letter} cannot be picked. "
                    "Pick another vowel.")
                continue
            plural = "s" if count != 1 else ""
            self.append_feedback(
                f"Bonus vowel {letter}: {count} {letter}{plural} "
                "revealed. That pick was free.")
        self.append_feedback(
            f"Bonus letters picked: "
            f"{', '.join(g.bonus_consonants)} and "
            f"{g.bonus_vowel}. Board: {self.phrase_display()} "
            "Press Bonus: Solve in 10 Seconds when you are ready."
        )
        self.update_all()
        self._auto_read_board()
        self.bonus_solve_button.SetFocus()

    def on_bonus_solve(self, event):
        """Solve the Bonus Round phrase in 10 seconds.

        The clock sound plays, then the Solve dialog opens.
        The time taken to type the solve is measured; over
        10 seconds, the Bonus Round is lost. A correct solve
        in time wins $25,000 and ends the game.
        """
        g = self.game
        if not g.bonus_active or not g.bonus_ready_to_solve():
            return
        self._play_file_sound(CLOCK1_FILE)
        self._play_file_sound(SOLVE_MUSIC_FILE)
        started = time.time()
        text = self._ask_phrase()
        elapsed = time.time() - started
        if text is None:
            return  # cancelled: the Bonus Round is still open
        if g.bonus_solve(text, elapsed_seconds=elapsed):
            self._ring_right_bell()
            self._play_file_sound(END_CREDITS_FILE)
            winner = g.players[g.winner]
            self.append_feedback(
                f"Bonus Round SOLVED! {winner['name']} wins "
                f"the $25,000 bonus prize and now has "
                f"${winner['bank']}!\n"
                f"The phrase was: {g.phrase}\n"
                f"Category: {g.category}\n"
                "That is the end of the game. Press New Game "
                "to play again, or Save Results."
            )
        else:
            self._play_wrong_answer()
            # End of the show: the outro (End Credits) plays,
            # won or lost, once the wrong-answer sound (2.4 s)
            # is done.
            wx.CallLater(2500, self._play_file_sound, END_CREDITS_FILE)
            if elapsed > 10:
                reason = ("The 10 seconds ran out.")
            else:
                reason = ("Sorry, that is not the phrase.")
            self.append_feedback(
                f"{reason} The Bonus Round is over.\n"
                f"The phrase was: {g.phrase}\n"
                f"Category: {g.category}\n"
                "That is the end of the game. Press New Game "
                "to play again, or Save Results."
            )
        self.update_all()
        self.new_game_button.SetFocus()

    def on_reveal_tossup(self, event):
        if not self.game.tossup_active:
            return
        letter = self.game.reveal_next_tossup_letter()
        if letter is None:
            self.append_feedback(
                "Every toss-up letter is shown now. "
                "Buzz in when you know it.")
            self.tossup_buzz_button.SetFocus()
        else:
            self.sound.play("ding")
            # Vanna shows the toss-up letter on the board.
            self._speak_vanna(self.game.vanna_tossup_text(letter))
            self.append_feedback(
                f"Toss-up letter revealed: {letter}. "
                f"Board: {self.game.tossup_board()}")
        self.update_all()
        self._auto_read_board()
        self.tossup_reveal_button.SetFocus()

    def on_buzz_tossup(self, event):
        g = self.game
        if not g.tossup_active:
            return
        # Who buzzed? With only one real player (for example
        # Ashley against the NPCs, who buzz on their own), it is
        # always that player, so no list is shown. With more
        # than one real player, pick the player from a native
        # list, so NVDA can read it.
        humans = [i for i in range(len(g.players)) if not g.is_npc(i)]
        if len(humans) == 1:
            buzzer = humans[0]
        elif len(g.players) == 1:
            buzzer = 0
        else:
            names = [p["name"] for p in g.players]
            dlg = wx.SingleChoiceDialog(
                self, "Who buzzed in?", "Toss-Up Buzz In",
                names)
            dlg.SetName("Who buzzed in")
            if dlg.ShowModal() != wx.ID_OK:
                dlg.Destroy()
                return
            buzzer = dlg.GetSelection()
            dlg.Destroy()
        if buzzer in g.tossup_out:
            self.append_feedback(
                f"{g.players[buzzer]['name']} already tried this "
                "toss-up and is out. Another player can buzz in.")
            return
        self._play_file_sound(SOLVE_MUSIC_FILE)
        text = self._ask_phrase(tossup=True)
        if text is None:
            return  # cancelled
        label = g.tossup_label()
        prize = g.tossup_prize
        if g.solve_tossup(text, buzzer):
            winner = g.players[buzzer]
            self._ring_right_bell()
            self.append_feedback(
                f"{label} solved! {winner['name']} wins "
                f"${prize:,} and now has ${winner['bank']}. "
                f"The toss-up was: {g.tossup_phrase}")
            self._after_tossup(
                intro_line=f"You got it! {winner['name']} wins "
                           f"{prize:,} dollars, and now has "
                           f"{winner['bank']} dollars.")
        else:
            if g.tossup_active:
                self.append_feedback(
                    f"Sorry, that is not the {label.lower()}. "
                    f"{g.players[buzzer]['name']} is out of this "
                    "toss-up. Reveal another letter or buzz in.")
                self.update_all()
                self.tossup_reveal_button.SetFocus()
            else:
                self.append_feedback(
                    f"No one solved the {label.lower()}. "
                    f"It was: {g.tossup_phrase}.")
                self._after_tossup(
                    intro_line=f"No one solved the {label.lower()}.")

    def on_spin(self, event, _waited=0):
        if self.spinning:
            return
        # Sounds take turns: the spin (and its wheel sound) waits
        # until Pat and Vanna have finished talking, for up to
        # about 8 seconds. Pressing Spin again while it waits
        # does nothing extra.
        if not _speech_line_idle() and _waited < 20:
            if _waited == 0:
                if getattr(self, "_spin_queued", False):
                    return
                self._spin_queued = True
            wx.CallLater(400, self.on_spin, None, _waited + 1)
            return
        self._spin_queued = False
        spell = self.game.spell_round_active()
        if spell:
            if self.game.spell_waiting:
                return
        elif self.game.state() not in ("not_spun", "spun"):
            return
        player = self.game.players[self.game.current]
        self.spin_bank_before = player["bank"]
        self._spin_player = self.game.current
        self._spin_was_spell = spell
        self.spin_result = (self.game.spell_spin() if spell
                            else self.game.spin())
        self.spin_tick = 0
        if SOUND_AVAILABLE:
            # ~6.5 seconds: ticks slow down as the wheel stops.
            self.spin_total_ticks = 22
        else:
            # No sound: a short, quiet spin instead.
            self.spin_total_ticks = 12
        # The Next Scene Groove was removed, so there is
        # nothing to stop here. A spin plays only the
        # round's wheel sound: Wheel2.mp3 in Round 2,
        # wheel.mp3 in Round 1. If it starts, the generated
        # ticks are not needed on top of it; if it fails to
        # play, the ticks are the fallback so the spin is
        # still audible. Wheel2 has no WAV copy in Sounds/,
        # so it plays as an MP3 through mixer.Sound.
        spin_file = (SPIN_WHEEL_FILE2
                     if self.game.round_number == 2
                     else SPIN_WHEEL_FILE)
        self._spin_file_playing = self._play_file_sound(spin_file)
        self.spinning = True
        self.append_feedback("Spinning the wheel...")
        self.update_all()
        self.spin_timer.Start(self.spin_base_interval)

    def on_spin_tick(self, event):
        self.spin_tick += 1
        if SOUND_AVAILABLE and not self._spin_file_playing:
            self.sound.play("tick", bell=False)
        if self.spin_tick >= self.spin_total_ticks:
            self.spin_timer.Stop()
            self.spinning = False
            self._announce_spin_result()
        else:
            if SOUND_AVAILABLE:
                interval = (self.spin_base_interval
                            + self.spin_accel * self.spin_tick)
            else:
                interval = 180
            self.spin_timer.Start(interval)

    def _announce_spin_result(self):
        self._spin_file_playing = False
        kind, value = self.spin_result
        if getattr(self, "_spin_was_spell", False):
            self._spin_was_spell = False
            self._announce_spell_spin(kind, value)
            return
        if kind == "none":
            # Spin was refused (Round 1 over, turn must pass,
            # or toss-up running): nothing happened, no bank
            # change, no Bankrupt sound.
            self.spinning = False
            self.append_feedback("That spin did not count.")
            self.update_all()
            return
        player = self.game.players[self.game.current]
        if kind == "express":
            # Express wedge (Round 3): no money yet. The
            # next letter guess is free, and if it is in
            # the phrase the player chooses Express mode
            # ($1,000 per letter, no spinning) or normal play.
            self.append_feedback(
                "Express wedge! Call a consonant or a vowel "
                "to guess a letter -- that guess is free. "
                "If the letter is in the phrase, you can "
                "play Express for $1,000 for each time it "
                "appears, without spinning, or continue "
                "normally. A wrong letter in Express mode "
                "is Bankrupt."
            )
            self.update_all()
            self._speak_sequence([
                ("pat", "You landed on the Express wedge! Call a "
                        "letter. That guess is free."),
                ("pat", self._current_board_speech())])
            self.buy_c_button.SetFocus()
            return
        if kind == "dollars" and self.game.round_number == 4:
            # Speed-up round: the host spun, no money yet.
            # The next letter guesses are free, each correct
            # letter worth this spin value.
            self.sound.play("cash")
            self.append_feedback(
                f"Host spun: ${value}! {player['name']}, guess "
                f"a letter -- that guess is free. Each correct "
                f"letter is worth ${value} for each time it "
                "appears. A wrong letter passes the turn."
            )
            self.update_all()
            self._speak_sequence([
                ("pat", f"The wheel stopped on {value} dollars. "
                        f"{player['name']}, call a letter."),
                ("pat", self._current_board_speech())])
            self.buy_c_button.SetFocus()
            return
        if kind == "mystery":
            # Mystery wedge (Round 2): no money yet. The
            # next letter guess is free, and if it is in
            # the phrase the player chooses Take or Turn.
            self.append_feedback(
                "Mystery wedge! Call a consonant or a vowel "
                "to guess a letter -- that guess is free. "
                "If the letter is in the phrase, you can "
                "take $1,000 for each time it appears, or "
                "turn the wedge over to see what is "
                "underneath: $10,000, or Bankrupt."
            )
            self.update_all()
            self._speak_sequence([
                ("pat", "You landed on a Mystery wedge! Call a "
                        "letter. That guess is free."),
                ("pat", self._current_board_speech())])
            self.buy_c_button.SetFocus()
            return
        if kind == "dollars":
            # Real show: the spin pays nothing yet. The
            # consonant call that follows pays the amount
            # once for each time the letter appears.
            self.sound.play("cash")
            self.append_feedback(
                f"Spin: ${value}! {player['name']}, call a "
                f"consonant. It is free, and each time it "
                f"appears is worth ${value}."
            )
            focus_target = self.answer_box
            nvda_say(f"{value} dollars. Type a consonant and press Enter.")
        else:
            if not self._play_file_sound(BANKRUPT_FILE):
                self.sound.play("bankrupt")
            self.append_feedback(
                f"{value}! {player['name']}'s bank is now $0. "
                "The turn must pass.\n"
                "The turn passes to the next player."
            )
            focus_target = self.pass_button
        # Turn the buttons back on FIRST, then move focus: while
        # the wheel was spinning every button was off, and focus
        # cannot land on a button that is off (it would be lost,
        # and NVDA would go quiet).
        self.update_all()
        focus_target.SetFocus()
        # The wheel spin is announced the way it is on the
        # real show: Pat Sajak says the result out loud in
        # his Fish Audio voice, then reads the board. When
        # Fish Audio is not available, the Windows voice
        # says the same two lines, in the same order
        # (see _speak_sequence).
        if kind == "dollars":
            spin_line = (f"{value} dollars. {player['name']}, "
                         "call a consonant.")
        else:
            spin_line = (f"{value}! {player['name']}'s bank is now "
                         "zero dollars. The turn must pass.")
        self._speak_sequence([("pat", spin_line),
                              ("pat", self._current_board_speech())])

    def on_buy_consonant(self, event):
        self._on_buy_letter("consonant")

    def on_buy_vowel(self, event):
        self._on_buy_letter("vowel")

    def _on_buy_letter(self, kind):
        g = self.game
        st = g.state()
        # Real show: a consonant is called only to answer a
        # money spin (state "spun"). A vowel is bought with no
        # spin (state "not_spun"), or as a free guess on a
        # Mystery / Express wedge or the Round 4 speed-up.
        if kind == "consonant" and st != "spun":
            if st == "not_spun":
                self.append_feedback(
                    "Spin the wheel first, then call a consonant.")
                self.spin_button.SetFocus()
            return
        if kind == "vowel" and st not in ("spun", "not_spun"):
            return
        player = g.players[g.current]
        # A letter already called loses the turn in normal play
        # (real show). On a Mystery / Express wedge or in the
        # speed-up it is refused instead, as before.
        special = (g.mystery_pending is not None or g.express_pending
                   or g.express_active
                   or (g.round_number == 4 and g.speedup_active
                       and g.speedup_value > 0))
        spin_value = g.spin_value
        letter = self._ask_letter(kind)
        if letter is None:
            return  # cancelled
        if kind == "consonant":
            if letter in VOWELS:
                self.append_feedback(
                    f"{letter} is a vowel. Use Buy a Vowel instead.")
                self.buy_c_button.SetFocus()
                return
            if letter in g.letters_on_board and special:
                self.append_feedback(
                    f"The letter {letter} is already on the board. "
                    "Choose another consonant.")
                self.buy_c_button.SetFocus()
                return
            # Was a Mystery wedge waiting? The guess is
            # free then, and a correct letter opens the
            # Take / Turn choice (handled below). The same
            # free-guess rule applies for an Express wedge
            # waiting, for Express mode, and for the Round 4
            # speed-up after the host spins.
            was_mystery = g.mystery_pending is not None
            was_express = g.express_pending
            was_express_active = g.express_active
            was_speedup = (g.round_number == 4 and g.speedup_active
                           and g.speedup_value > 0)
            speedup_value = g.speedup_value
            count = g.buy_consonant(letter)
            if count is not None:
                # Vanna shows the letter on the board.
                self._speak_vanna(
                    g.vanna_reveal_text(letter, count))
            cost = 250
            focus_button = self.buy_c_button
        else:
            if letter not in VOWELS:
                self.append_feedback(
                    f"{letter} is not a vowel (A, E, I, O, U). "
                    "Use Call a Consonant instead.")
                self.buy_v_button.SetFocus()
                return
            if letter in g.letters_on_board and special:
                self.append_feedback(
                    f"The letter {letter} is already on the board. "
                    "Choose another vowel.")
                self.buy_v_button.SetFocus()
                return
            was_mystery = g.mystery_pending is not None
            was_express = g.express_pending
            was_express_active = g.express_active
            was_speedup = (g.round_number == 4 and g.speedup_active
                           and g.speedup_value > 0)
            speedup_value = g.speedup_value
            count = g.buy_vowel(letter)
            if count is not None:
                # Vanna shows the letter on the board.
                self._speak_vanna(
                    g.vanna_reveal_text(letter, count))
            cost = VOWEL_COST
            # Buy a vowel: soft bell, then the
            # cash-register cha-ching 1.6 seconds later.
            self._play_buy_vowel_sounds()
            focus_button = self.buy_v_button

        if count is None:
            # Refused in the game logic, bank unchanged: the
            # round is over, a consonant was called with no
            # spin waiting, or a vowel was bought without
            # $250 or while a spin waits for its consonant.
            if kind == "consonant":
                why = "Spin the wheel first, then call a consonant."
            elif g.spin_value > 0:
                why = "Call a consonant for your spin first."
            else:
                why = f"A vowel costs ${VOWEL_COST}."
            self.append_feedback(
                f"Sorry, you cannot take {letter} right now. {why} "
                f"{player['name']} has ${player['bank']}."
            )
            self.update_all()
            focus_button.SetFocus()
            return

        if was_mystery:
            # Mystery wedge guess: free, so no cost is
            # charged and no "you spent" message applies.
            if count == 0:
                self.append_feedback(
                    f"{letter}: sorry, there is no {letter} in "
                    "the phrase. The Mystery wedge is lost, "
                    "and no money was spent. "
                    f"{player['name']} has ${player['bank']}."
                )
                self.update_all()
                self._auto_read_board()
                focus_button.SetFocus()
                return
            # Correct Mystery letter: ask Take or Turn.
            plural = "s" if count > 1 else ""
            self.append_feedback(
                f"{letter}: {count} {letter}{plural} revealed. "
                "Mystery wedge! Take $1,000 for each one, "
                "or turn the wedge over?"
            )
            dlg = wx.SingleChoiceDialog(
                self, "Mystery wedge! Take $1,000 for each "
                f"{letter}, or turn the wedge over?",
                "Mystery wedge",
                [f"Take ${1000 * count}",
                 "Turn the wedge over"])
            dlg.SetName("Mystery wedge choice")
            if dlg.ShowModal() != wx.ID_OK:
                dlg.Destroy()
                # No choice made: keep the wedge waiting.
                self.update_all()
                focus_button.SetFocus()
                return
            choice = dlg.GetSelection()
            dlg.Destroy()
            result = g.resolve_mystery(
                "take" if choice == 0 else "turn")
            if result is None:
                self.append_feedback(
                    "The Mystery wedge is gone now.")
            elif result[0] == "take":
                self.sound.play("cash")
                self.append_feedback(
                    f"Mystery wedge: you took ${result[1]}! "
                    f"{player['name']} now has "
                    f"${player['bank']}."
                )
            elif result[1] == 10000:
                self.sound.play("cash")
                self.append_feedback(
                    "Mystery wedge: $10,000 underneath! "
                    f"{player['name']} now has "
                    f"${player['bank']}."
                )
            else:
                if not self._play_file_sound(BANKRUPT_FILE):
                    self.sound.play("bankrupt")
                self.append_feedback(
                    "Mystery wedge: Bankrupt underneath! "
                    f"{player['name']}'s bank is now $0. "
                    "The turn must pass.\n"
                    "The turn passes to the next player."
                )
                self.pass_button.SetFocus()
                self.update_all()
                self._auto_read_board()
                return
            self.update_all()
            self._auto_read_board()
            focus_button.SetFocus()
            return

        if was_express:
            # Express wedge guess: free, so no cost is
            # charged and no "you spent" message applies.
            if count == 0:
                self.append_feedback(
                    f"{letter}: sorry, there is no {letter} in "
                    "the phrase. The Express wedge is lost, "
                    "and no money was spent. "
                    f"{player['name']} has ${player['bank']}."
                )
                self.update_all()
                self._auto_read_board()
                focus_button.SetFocus()
                return
            # Correct Express letter: ask Express or normal.
            plural = "s" if count > 1 else ""
            self.append_feedback(
                f"{letter}: {count} {letter}{plural} revealed. "
                "Express wedge! Play Express for $1,000 for "
                "each one, without spinning, or continue "
                "normally?"
            )
            dlg = wx.SingleChoiceDialog(
                self, "Express wedge! Play Express for $1,000 "
                f"for each {letter}, or continue normally?",
                "Express wedge",
                [f"Play Express: ${1000 * count}",
                 "Continue normally"])
            dlg.SetName("Express wedge choice")
            if dlg.ShowModal() != wx.ID_OK:
                dlg.Destroy()
                # No choice made: keep the wedge waiting.
                self.update_all()
                focus_button.SetFocus()
                return
            choice = dlg.GetSelection()
            dlg.Destroy()
            result = g.resolve_express(
                "express" if choice == 0 else "normal")
            if result is None:
                self.append_feedback(
                    "The Express wedge is gone now.")
            elif result[0] == "express":
                self.sound.play("cash")
                self.append_feedback(
                    f"Express: you won ${result[1]}! "
                    f"{player['name']} now has "
                    f"${player['bank']}. Express mode is on: "
                    "guess letters for $1,000 each, no spinning. "
                    "A wrong letter in Express mode is Bankrupt."
                )
            else:
                self.append_feedback(
                    "Continuing normally. "
                    f"{player['name']} has ${player['bank']}."
                )
            self.update_all()
            self._auto_read_board()
            focus_button.SetFocus()
            return

        if was_speedup:
            # Speed-up guess: free. A correct letter already
            # added the host's spin value per letter in the
            # game logic; a wrong letter passes the turn.
            if count == 0:
                self._play_wrong_answer()
                self.append_feedback(
                    f"{letter}: sorry, there is no {letter} in "
                    "the phrase. No money was spent. "
                    f"{player['name']} has ${player['bank']}. "
                    "The turn must pass.\n"
                    "The turn passes to the next player."
                )
                self.pass_button.SetFocus()
                self.update_all()
                self._auto_read_board()
                return
            plural = "s" if count > 1 else ""
            self.sound.play("cash")
            self.append_feedback(
                f"{letter}: {count} {letter}{plural} revealed. "
                f"Speed-up: ${speedup_value} for each one, "
                f"so {player['name']} now has "
                f"${player['bank']}."
            )
            self.update_all()
            self._auto_read_board()
            focus_button.SetFocus()
            return

        if was_express_active:
            # A letter guessed while Express mode was already
            # on: the game logic already added $1,000 per
            # letter, or wiped the bank on a wrong letter.
            if count == 0:
                if not self._play_file_sound(BANKRUPT_FILE):
                    self.sound.play("bankrupt")
                self.append_feedback(
                    f"{letter}: sorry, there is no {letter} in "
                    "the phrase. Express mode: that is Bankrupt! "
                    f"{player['name']}'s bank is now $0. "
                    "The turn must pass.\n"
                    "The turn passes to the next player."
                )
                self.pass_button.SetFocus()
                self.update_all()
                self._auto_read_board()
                return
            plural = "s" if count > 1 else ""
            self.sound.play("cash")
            self.append_feedback(
                f"{letter}: {count} {letter}{plural} revealed. "
                f"Express mode: $1,000 for each one, so "
                f"{player['name']} now has ${player['bank']}."
            )
            self.update_all()
            self._auto_read_board()
            focus_button.SetFocus()
            return

        if count > 0:
            if not self._play_file_sound(BELL_FILE):
                self.sound.play("ding")
            plural = "s" if count > 1 else ""
            if kind == "consonant":
                won = spin_value * count
                self.append_feedback(
                    f"{letter}: {count} {letter}{plural}! "
                    f"${spin_value} each, so {player['name']} wins "
                    f"${won} and now has ${player['bank']}. "
                    "You can: Spin the Wheel, Buy a Vowel, or "
                    "Solve the Phrase."
                )
            else:
                self.append_feedback(
                    f"{letter}: {count} {letter}{plural} revealed. "
                    f"You spent ${cost}. {player['name']} now has "
                    f"${player['bank']}. You can: Spin the Wheel, "
                    "Buy a Vowel, or Solve the Phrase."
                )
            focus_button = self.spin_button
        else:
            self._play_wrong_answer()
            if g.last_call_repeated:
                why = f"{letter} has already been called"
            else:
                why = f"there is no {letter} in the phrase"
            spent = f" You spent ${cost}." if kind == "vowel" else ""
            self.append_feedback(
                f"{letter}: sorry, {why}.{spent} {player['name']} "
                f"has ${player['bank']} and loses the turn. "
                "The turn passes to the next player."
            )
            focus_button = self.pass_button
        self.update_all()
        self._auto_read_board()
        focus_button.SetFocus()

    def on_solve(self, event):
        g = self.game
        if g.state() in ("over", "round_over", "bonus"):
            return
        # Solving music: Solve Music plays when the Solve the
        # Phrase dialog opens. The Next Scene Groove was
        # removed and is never played for solving.
        self._play_file_sound(SOLVE_MUSIC_FILE)
        text = self._ask_phrase()
        if text is None:
            return  # cancelled
        if g.attempt_solve(text):
            self._ring_right_bell()
            # End of the round: the phrase is solved. The
            # round ends cleanly here; the next round's Start
            # button is the way on.
            # The Next Scene Groove was removed at Ashley's
            # request. End Credits plays now, then the real
            # show's next-scene sound (see
            # _play_round_end_sounds).
            # Pat says it was right just after the bell, before
            # End Credits.
            winner = g.players[g.round_winner]
            answer = g.phrase.lower()
            if g.easy_words and " " not in g.phrase:
                right_line = (f"That's right, {winner['name']}! The word "
                              f"is {answer}: {', '.join(g.phrase)}.")
            else:
                right_line = (f"That's right, {winner['name']}! The "
                              f"answer is {answer}.")
            self._say_lines([("pat", right_line)])
            self._play_round_end_sounds()
            winner = g.players[g.round_winner]
            round_no = g.round_number
            if round_no == 1:
                next_text = ("Round 1 is complete. Press Start "
                             "Round 2 to play Round 2, or New Game "
                             "to play again, or Save Results.")
                focus_button = self.start_round2_button
            elif round_no == 2:
                next_text = ("Round 2 is complete. Press Start "
                             "Round 3 to play Round 3, or New Game "
                             "to play again, or Save Results.")
                focus_button = self.start_round3_button
            elif round_no == 3:
                next_text = ("Round 3 is complete. "
                             f"{winner['name']} also wins the "
                             "Prize Puzzle prize! Press Start "
                             "Round 4 to play Round 4, or New Game "
                             "to play again, or Save Results.")
                focus_button = self.start_round4_button
            elif round_no == 4:
                next_text = ("Round 4 is complete. Press Start "
                             "Bonus Round to play the Bonus Round, "
                             "or New Game to play again, or Save "
                             "Results.")
                focus_button = self.start_bonus_button
            else:
                next_text = (f"Round {round_no} is complete. "
                             "Press New Game to play again, or "
                             "Save Results.")
                focus_button = self.new_game_button
            self.append_feedback(
                f"Round {round_no} SOLVED! {winner['name']} wins "
                f"Round {round_no} with ${winner['bank']}!\n"
                f"The phrase was: {g.phrase}\n"
                f"Category: {g.category}\n"
                + next_text
            )
            self.update_all()
            focus_button.SetFocus()
        else:
            self._play_wrong_answer()
            player = g.players[g.current]
            self.append_feedback(
                "Sorry, that is not the phrase. The turn passes. "
                f"{player['name']} keeps ${player['bank']}.\n"
                "The turn passes to the next player."
            )
            self.update_all()
            self.pass_button.SetFocus()

    def on_pass(self, event):
        g = self.game
        if g.state() in ("over", "round_over", "bonus") or self.spinning:
            return
        g.pass_turn()
        self.sound.play("turn")
        player = g.players[g.current]
        c, v = g.hidden_counts()
        if c == 0 and v == 0:
            options = ("Every letter is revealed. You can Solve the "
                       "Phrase or Give Up.")
            focus_button = self.solve_button
        else:
            if g.round_number == 4 and g.speedup_active:
                options = ("The host spins, then you can guess a "
                           "letter, Solve the Phrase, or Give Up.")
            else:
                options = ("You can: Spin the Wheel, Buy a Vowel "
                           f"(${VOWEL_COST}), or Solve the Phrase.")
            focus_button = self.spin_button
        self.append_feedback(
            f"Now it is {player['name']}'s turn. {player['name']} has "
            f"${player['bank']}. {options}"
        )
        self.update_all()
        self._auto_read_board()
        focus_button.SetFocus()

    def on_new_game(self, event):
        self.spin_timer.Stop()
        self.spinning = False
        self.game = WheelGame()
        self.game.easy_words = EASY_WORDS_MODE
        self._set_setup_enabled(True)
        self.set_feedback(
            "New game ready. Choose the number of players and press "
            "Start Game."
        )
        self.update_all()
        self.start_button.SetFocus()

    # ---------- help / save / quit ----------

    def on_help(self, event):
        self.set_feedback(HELP_TEXT)

    def on_add_puzzle(self, event):
        dialog = AddPuzzleDialog(self)
        try:
            if dialog.ShowModal() == wx.ID_OK:
                self.append_feedback(dialog.result_message)
            else:
                self.append_feedback("Add a Puzzle cancelled. "
                                     "No puzzle was added.")
        finally:
            dialog.Destroy()
        self.add_puzzle_button.SetFocus()

    def _save_game(self):
        g = self.game
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"wheel_of_fortune_results_{timestamp}.txt"
        filepath = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                filename)
        try:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write("AUDIO WHEEL OF FORTUNE RESULTS\n")
                f.write("=" * 50 + "\n")
                f.write(f"Date: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Players: {len(g.players)}\n")
                for p in g.players:
                    f.write(f"  {p['name']}: ${p['bank']}\n")
                f.write(f"\nCategory: {g.category}\n")
                f.write(f"Phrase: {g.phrase}\n")
                if g.game_over:
                    winner = g.players[g.winner]
                    f.write(f"Result: {winner['name']} solved the phrase "
                            f"and won the game with ${winner['bank']}.\n")
                    if g.bonus_won:
                        f.write("Bonus Round: won the $25,000 "
                                "bonus prize.\n")
                    if g.prize_won:
                        f.write("Round 3: won the Prize Puzzle "
                                "prize.\n")
                elif g.round_over:
                    winner = g.players[g.round_winner]
                    f.write(f"Result: {winner['name']} solved "
                            f"Round {g.round_number} "
                            f"and won Round {g.round_number} "
                            f"with ${winner['bank']}.\n")
                else:
                    f.write("Result: Game not finished.\n")
                f.write(f"Spins: {g.spins}\n")
                f.write(f"Letters bought: {g.letters_bought}\n")
                f.write(f"Solves attempted: {g.solves_attempted}\n")
            return filepath
        except Exception:
            return None

    def on_save_results(self, event):
        g = self.game
        if not g.in_game():
            self.set_feedback("There is no game to save yet.")
            return
        filepath = self._save_game()
        if filepath:
            self.set_feedback(
                f"Game summary saved to: {os.path.basename(filepath)}")
        else:
            self.set_feedback(
                "Error saving. Check that you can write to the program "
                "folder, then try Save Results again."
            )

    def on_quit(self, event):
        if self.game.in_game():
            filepath = self._save_game()
            if filepath:
                wx.MessageBox(
                    f"Game summary saved to:\n{os.path.basename(filepath)}\n\n"
                    "Thank you for playing Spelling Wheel of Fortune!",
                    "Game summary saved",
                    wx.OK | wx.ICON_INFORMATION,
                )
            else:
                wx.MessageBox(
                    "The game summary could not be saved. Check that you "
                    "can write to the program folder.\n\n"
                    "Thank you for playing Spelling Wheel of Fortune!",
                    "Summary not saved",
                    wx.OK | wx.ICON_INFORMATION,
                )
        self.Close(True)


def main():
    app = wx.App(False)
    frame = WheelFrame()
    frame.Show(True)
    # Do NOT play the theme here. The intro plays it as
    # step 2, after the chant, so the chant is heard
    # first and the theme does not drown the announcer.
    frame.start_intro_sequence()
    app.MainLoop()


if __name__ == "__main__":
    main()
