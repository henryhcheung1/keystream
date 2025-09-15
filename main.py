import time
import random
import usb_hid
from adafruit_hid.keyboard import Keyboard
from adafruit_hid.keycode import Keycode

kbd = Keyboard(usb_hid.devices)

CHAR_HOLD_MIN = 0.08
CHAR_HOLD_MAX = 0.28

INTER_CHAR_MIN = 0.60
INTER_CHAR_MAX = 1.80

WORD_PAUSE_MIN = 1.80
WORD_PAUSE_MAX = 4.00

SENTENCE_PAUSE_MIN = 5.00
SENTENCE_PAUSE_MAX = 12.00

THINK_PAUSE_PROB = 0.25
THINK_PAUSE_MIN  = 4.0
THINK_PAUSE_MAX  = 12.0

TYPO_PROB = 0.06
DIGIT_IN_WORD_PROB = 0.10
END_PUNCT_PROB = 0.22

WORD_LEN_MIN, WORD_LEN_MAX = 2, 9

LETTER_KEYS = [getattr(Keycode, c) for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"]
NUM_KEYS_NAMES = ["ZERO","ONE","TWO","THREE","FOUR","FIVE","SIX","SEVEN","EIGHT","NINE"]
NUM_KEYS = [getattr(Keycode, n) for n in NUM_KEYS_NAMES]

PUNCT_KEYS = {
    ".": Keycode.PERIOD,
    ",": Keycode.COMMA,
    "-": Keycode.MINUS,
}

def tap(keycode, use_shift=False, hold=None):
    if hold is None:
        hold = random.uniform(CHAR_HOLD_MIN, CHAR_HOLD_MAX)
    if use_shift:
        kbd.press(Keycode.SHIFT, keycode)
    else:
        kbd.press(keycode)
    time.sleep(hold)
    kbd.release_all()

def delay_between_chars():
    time.sleep(random.uniform(INTER_CHAR_MIN, INTER_CHAR_MAX))

def delay_between_words(sentence_end=False):
    if sentence_end:
        time.sleep(random.uniform(SENTENCE_PAUSE_MIN, SENTENCE_PAUSE_MAX))
        if random.random() < THINK_PAUSE_PROB:
            time.sleep(random.uniform(THINK_PAUSE_MIN, THINK_PAUSE_MAX))
    else:
        time.sleep(random.uniform(WORD_PAUSE_MIN, WORD_PAUSE_MAX))

def random_letter_key(uppercase=False):
    key = random.choice(LETTER_KEYS)
    return key, uppercase

def random_digit_key():
    return random.choice(NUM_KEYS)

def type_letter(uppercase=False):
    key, up = random_letter_key(uppercase)
    tap(key, use_shift=up)

def type_digit():
    tap(random_digit_key())

def maybe_typo(correct_fn):
    if random.random() < TYPO_PROB:
        if random.random() < 0.75:
            wrong_key, _ = random_letter_key(uppercase=False)
            tap(wrong_key, use_shift=False)
        else:
            tap(random_digit_key())
        delay_between_chars()
        tap(Keycode.BACKSPACE)
        delay_between_chars()
    correct_fn()

def type_word(sentence_start=False):
    n = random.randint(WORD_LEN_MIN, WORD_LEN_MAX)
    for i in range(n):
        is_first_char = (i == 0)
        if not is_first_char and random.random() < DIGIT_IN_WORD_PROB:
            maybe_typo(type_digit)
        else:
            uppercase = sentence_start and is_first_char and (random.random() < 0.85)
            maybe_typo(lambda: type_letter(uppercase))
        delay_between_chars()

def type_punct_and_spacing():
    r = random.random()
    if r < 0.65:
        tap(PUNCT_KEYS["."])
        delay_between_chars()
        sentence_end = True
    elif r < 0.85:
        tap(PUNCT_KEYS[","])
        delay_between_chars()
        sentence_end = False
    else:
        tap(PUNCT_KEYS["-"])
        delay_between_chars()
        sentence_end = False

    tap(Keycode.SPACE)

    delay_between_words(sentence_end=sentence_end)
    return sentence_end

def type_space_then_pause():
    tap(Keycode.SPACE)
    delay_between_words(sentence_end=False)

sentence_start = True
while True:
    type_word(sentence_start=sentence_start)

    if random.random() < END_PUNCT_PROB:
        sentence_end = type_punct_and_spacing()
        sentence_start = sentence_end
    else:
        type_space_then_pause()
        sentence_start = False
