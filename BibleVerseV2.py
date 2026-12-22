"""
Verse of the Day - a desktop take on the Bible app's daily verse screen.

Run:      python verse_of_the_day.py
Needs:    Python 3.8+ (Tkinter ships with the standard Windows/macOS installer)

Verses are from the King James Version (public domain), so it works offline.

The Background button cycles through scenes drawn in code (no image files):
mountain lake, pine forest with a stag, ocean sunset with gulls, desert canyon
with a hawk, moonlit meadow with geese, then five plain color gradients.

Keys:   Left / Right  previous / next day      Home  back to today
        B  change background                   F     change verse font
        C  copy verse                          S     save / unsave verse
        F11  full screen                       Esc   leave full screen
"""

import datetime
import json
import math
import random
import tkinter as tk
from pathlib import Path

# ---------------------------------------------------------------------------
# Verses (King James Version, public domain)
# ---------------------------------------------------------------------------
VERSES = [
    ("Genesis 1:1", "In the beginning God created the heaven and the earth."),
    ("Proverbs 12:1", "Whoso loveth instruction loveth knowledge: but he that hateth reproof is brutish."),
    ("Luke 9:25", "For what is a man advantaged, if he gain the whole world, and lose himself, or be cast away?"),
    ("Luke 9:24", "For whosoever will save his life shall lose it: but whosoever will lose his life for my sake, the same shall save it."),
    ("Romans 10:9-10", "That if thou shalt confess with thy mouth the Lord Jesus, and shalt believe in thine heart that God hath raised him from the dead, thou shalt be saved. For with the heart man believeth unto righteousness; and with the mouth confession is made unto salvation."),
    ("Luke 9:23", "And he said to them all, If any man will come after me, let him deny himself, and take up his cross daily, and follow me."),
    ("Proverbs 1:7", "The fear of the LORD is the beginning of knowledge: but fools despise wisdom and instruction."),
    ("Proverbs 27:17", "Iron sharpeneth iron; so a man sharpeneth the countenance of his friend."),
    ("Proverbs 18:21", "Death and life are in the power of the tongue: and they that love it shall eat the fruit thereof."),
    ("John 14:6", "Jesus saith unto him, I am the way, the truth, and the life: no man cometh unto the Father, but by me."),
    ("Proverbs 18:1", "Through desire a man, having separated himself, seeketh and intermeddleth with all wisdom."),
    ("Proverbs 18:2", "A fool hath no delight in understanding, but that his heart may discover itself."),
    ("Proverbs 18:24", "A man that hath friends must shew himself friendly: and there is a friend that sticketh closer than a brother."),
    ("Romans 3:23", "For all have sinned, and come short of the glory of God;"),
    ("Proverbs 13:20", "He that walketh with wise men shall be wise: but a companion of fools shall be destroyed."),
    ("Matthew 6:27", "Which of you by taking thought can add one cubit unto his stature?"),
    ("Matthew 11:28-29", "Come unto me, all ye that labour and are heavy laden, and I will give you rest. Take my yoke upon you, and learn of me; for I am meek and lowly in heart: and ye shall find rest unto your souls."),
    ("Matthew 12:33", "Either make the tree good, and his fruit good; or else make the tree corrupt, and his fruit corrupt: for the tree is known by his fruit."),
    ("Matthew 6:21", "For where your treasure is, there will your heart be also."),
    ("Matthew 9:20-21", "And, behold, a woman, which was diseased with an issue of blood twelve years, came behind him, and touched the hem of his garment: For she said within herself, If I may but touch his garment, I shall be whole."),
    ("1 Thessalonians 5:17", "Pray without ceasing."),
    ("Matthew 5:44", "But I say unto you, Love your enemies, bless them that curse you, do good to them that hate you, and pray for them which despitefully use you, and persecute you;"),
    ("John 19:30", "When Jesus therefore had received the vinegar, he said, It is finished: and he bowed his head, and gave up the ghost."),
    ("Matthew 28:5-6", "And the angel answered and said unto the women, Fear not ye: for I know that ye seek Jesus, which was crucified. He is not here: for he is risen, as he said. Come, see the place where the Lord lay."),
    ("Matthew 28:19", "Go ye therefore, and teach all nations, baptizing them in the name of the Father, and of the Son, and of the Holy Ghost:"),
    ("Mark 9:3", "And his raiment became shining, exceeding white as snow; so as no fuller on earth can white them."),
    ("Luke 1:37", "For with God nothing shall be impossible."),
    ("Luke 1:41", "And it came to pass, that, when Elisabeth heard the salutation of Mary, the babe leaped in her womb; and Elisabeth was filled with the Holy Ghost:"),
    ("Matthew 7:25-26", "And the rain descended, and the floods came, and the winds blew, and beat upon that house; and it fell not: for it was founded upon a rock. And every one that heareth these sayings of mine, and doeth them not, shall be likened unto a foolish man, which built his house upon the sand:"),
    ("Luke 6:27-28", "But I say unto you which hear, Love your enemies, do good to them which hate you, Bless them that curse you, and pray for them which despitefully use you."),
    ("Luke 6:43", "For a good tree bringeth not forth corrupt fruit; neither doth a corrupt tree bring forth good fruit."),
    ("Luke 6:49", "But he that heareth, and doeth not, is like a man that without a foundation built an house upon the earth; against which the stream did beat vehemently, and immediately it fell; and the ruin of that house was great."),
    ("Luke 9:26", "For whosoever shall be ashamed of me and of my words, of him shall the Son of man be ashamed, when he shall come in his own glory, and in his Father’s, and of the holy angels."),
    ("Luke 8:48", "And he said unto her, Daughter, be of good comfort: thy faith hath made thee whole; go in peace."),
    ("Luke 10:3-4", "Go your ways: behold, I send you forth as lambs among wolves. Carry neither purse, nor scrip, nor shoes: and salute no man by the way."),
    ("Luke 10:27", "And he answering said, Thou shalt love the Lord thy God with all thy heart, and with all thy soul, and with all thy strength, and with all thy mind; and thy neighbour as thyself."),
    ("Luke 11:9-10", "And I say unto you, Ask, and it shall be given you; seek, and ye shall find; knock, and it shall be opened unto you. For every one that asketh receiveth; and he that seeketh findeth; and to him that knocketh it shall be opened."),
    ("Luke 11:28", "But he said, Yea rather, blessed are they that hear the word of God, and keep it."),
    ("Luke 11:34", "The light of the body is the eye: therefore when thine eye is single, thy whole body also is full of light; but when thine eye is evil, thy body also is full of darkness."),
    ("Luke 12:25", "And which of you with taking thought can add to his stature one cubit?"),
    ("Luke 13:3", "I tell you, Nay: but, except ye repent, ye shall all likewise perish."),
    ("Luke 15:7", "I say unto you, that likewise joy shall be in heaven over one sinner that repenteth, more than over ninety and nine just persons, which need no repentance."),
    ("John 1:1-3", "In the beginning was the Word, and the Word was with God, and the Word was God. The same was in the beginning with God. All things were made by him; and without him was not any thing made that was made."),
    ("John 3:3", "Jesus answered and said unto him, Verily, verily, I say unto thee, Except a man be born again, he cannot see the kingdom of God."),
    ("John 4:14", "But whosoever drinketh of the water that I shall give him shall never thirst; but the water that I shall give him shall be in him a well of water springing up into everlasting life."),
    ("John 6:35", "And Jesus said unto them, I am the bread of life: he that cometh to me shall never hunger; and he that believeth on me shall never thirst."),
    ("John 7:38", "He that believeth on me, as the scripture hath said, out of his belly shall flow rivers of living water."),
    ("John 8:12", "Then spake Jesus again unto them, saying, I am the light of the world: he that followeth me shall not walk in darkness, but shall have the light of life."),
    ("John 10:11", "I am the good shepherd: the good shepherd giveth his life for the sheep."),
    ("John 15:1-2", "I am the true vine, and my Father is the husbandman. Every branch in me that beareth not fruit he taketh away: and every branch that beareth fruit, he purgeth it, that it may bring forth more fruit."),
    ("Romans 5:2", "By whom also we have access by faith into this grace wherein we stand, and rejoice in hope of the glory of God."),
    ("Romans 6:6", "Knowing this, that our old man is crucified with him, that the body of sin might be destroyed, that henceforth we should not serve sin."),
    ("Romans 14:8", "For whether we live, we live unto the Lord; and whether we die, we die unto the Lord: whether we live therefore, or die, we are the Lord’s."),
    ("Romans 14:11", "For it is written, As I live, saith the Lord, every knee shall bow to me, and every tongue shall confess to God."),
    ("1 Corinthians 1:4", "I thank my God always on your behalf, for the grace of God which is given you by Jesus Christ;"),
    ("1 Corinthians 6:18", "Flee fornication. Every sin that a man doeth is without the body; but he that committeth fornication sinneth against his own body."),
    ("1 Corinthians 13:4-6", "Charity suffereth long, and is kind; charity envieth not; charity vaunteth not itself, is not puffed up, Doth not behave itself unseemly, seeketh not her own, is not easily provoked, thinketh no evil; Rejoiceth not in iniquity, but rejoiceth in the truth;"),
    ("2 Corinthians 8:2", "How that in a great trial of affliction the abundance of their joy and their deep poverty abounded unto the riches of their liberality."),
    ("Galatians 1:8", "But though we, or an angel from heaven, preach any other gospel unto you than that which we have preached unto you, let him be accursed."),
    ("Galatians 3:11", "But that no man is justified by the law in the sight of God, it is evident: for, The just shall live by faith."),
    ("Galatians 5:22-23", "But the fruit of the Spirit is love, joy, peace, longsuffering, gentleness, goodness, faith, Meekness, temperance: against such there is no law."),
    ("Galatians 6:7", "Be not deceived; God is not mocked: for whatsoever a man soweth, that shall he also reap."),
    ("Ephesians 2:8-9", "For by grace are ye saved through faith; and that not of yourselves: it is the gift of God: Not of works, lest any man should boast."),
    ("Ephesians 5:20-21", "Giving thanks always for all things unto God and the Father in the name of our Lord Jesus Christ; Submitting yourselves one to another in the fear of God."),
    ("Ephesians 6:12", "For we wrestle not against flesh and blood, but against principalities, against powers, against the rulers of the darkness of this world, against spiritual wickedness in high places."),
    ("Colossians 3:2-3", "Set your affection on things above, not on things on the earth. For ye are dead, and your life is hid with Christ in God."),
    ("2 Thessalonians 2:16-17", "Now our Lord Jesus Christ himself, and God, even our Father, which hath loved us, and hath given us everlasting consolation and good hope through grace, Comfort your hearts, and stablish you in every good word and work."),
    ("Hebrews 12:2", "Looking unto Jesus the author and finisher of our faith; who for the joy that was set before him endured the cross, despising the shame, and is set down at the right hand of the throne of God."),
    ("Hebrews 12:6", "For whom the Lord loveth he chasteneth, and scourgeth every son whom he receiveth."),
    ("Hebrews 13:1-2", "Let brotherly love continue. Be not forgetful to entertain strangers: for thereby some have entertained angels unawares."),
    ("Hebrews 13:7", "Remember them which have the rule over you, who have spoken unto you the word of God: whose faith follow, considering the end of their conversation."),
    ("James 1:3", "Knowing this, that the trying of your faith worketh patience."),
    ("James 1:17", "Every good gift and every perfect gift is from above, and cometh down from the Father of lights, with whom is no variableness, neither shadow of turning."),
    ("James 2:1", "My brethren, have not the faith of our Lord Jesus Christ, the Lord of glory, with respect of persons."),
    ("James 2:8", "If ye fulfil the royal law according to the scripture, Thou shalt love thy neighbour as thyself, ye do well:"),
    ("James 5:7", "Be patient therefore, brethren, unto the coming of the Lord. Behold, the husbandman waiteth for the precious fruit of the earth, and hath long patience for it, until he receive the early and latter rain."),
    ("Revelation 22:20-21", "He which testifieth these things saith, Surely I come quickly. Amen. Even so, come, Lord Jesus. The grace of our Lord Jesus Christ be with you all. Amen."),
    ("John 3:16", "For God so loved the world, that he gave his only begotten Son, that whosoever believeth in him should not perish, but have everlasting life."),
    ("Philippians 4:13", "I can do all things through Christ which strengtheneth me."),
    ("Psalm 23:1", "The LORD is my shepherd; I shall not want."),
    ("Proverbs 3:5-6", "Trust in the LORD with all thine heart; and lean not unto thine own understanding. In all thy ways acknowledge him, and he shall direct thy paths."),
    ("Jeremiah 29:11", "For I know the thoughts that I think toward you, saith the LORD, thoughts of peace, and not of evil, to give you an expected end."),
    ("Isaiah 41:10", "Fear thou not; for I am with thee: be not dismayed; for I am thy God: I will strengthen thee; yea, I will help thee; yea, I will uphold thee with the right hand of my righteousness."),
    ("Romans 8:28", "And we know that all things work together for good to them that love God, to them who are the called according to his purpose."),
    ("Joshua 1:9", "Have not I commanded thee? Be strong and of a good courage; be not afraid, neither be thou dismayed: for the LORD thy God is with thee whithersoever thou goest."),
    ("Psalm 46:1", "God is our refuge and strength, a very present help in trouble."),
    ("Romans 12:2", "And be not conformed to this world: but be ye transformed by the renewing of your mind, that ye may prove what is that good, and acceptable, and perfect, will of God."),
    ("Psalm 119:105", "Thy word is a lamp unto my feet, and a light unto my path."),
    ("Philippians 4:6-7", "Be careful for nothing; but in every thing by prayer and supplication with thanksgiving let your requests be made known unto God. And the peace of God, which passeth all understanding, shall keep your hearts and minds through Christ Jesus."),
    ("Isaiah 40:31", "But they that wait upon the LORD shall renew their strength; they shall mount up with wings as eagles; they shall run, and not be weary; and they shall walk, and not faint."),
    ("Matthew 6:33", "But seek ye first the kingdom of God, and his righteousness; and all these things shall be added unto you."),
    ("2 Timothy 1:7", "For God hath not given us the spirit of fear; but of power, and of love, and of a sound mind."),
    ("Psalm 27:1", "The LORD is my light and my salvation; whom shall I fear? the LORD is the strength of my life; of whom shall I be afraid?"),
    ("John 14:27", "Peace I leave with you, my peace I give unto you: not as the world giveth, give I unto you. Let not your heart be troubled, neither let it be afraid."),
    ("Deuteronomy 31:6", "Be strong and of a good courage, fear not, nor be afraid of them: for the LORD thy God, he it is that doth go with thee; he will not fail thee, nor forsake thee."),
    ("Lamentations 3:22-23", "It is of the LORD's mercies that we are not consumed, because his compassions fail not. They are new every morning: great is thy faithfulness."),
    ("Micah 6:8", "He hath shewed thee, O man, what is good; and what doth the LORD require of thee, but to do justly, and to love mercy, and to walk humbly with thy God?"),
    ("Psalm 118:24", "This is the day which the LORD hath made; we will rejoice and be glad in it."),
    ("Romans 15:13", "Now the God of hope fill you with all joy and peace in believing, that ye may abound in hope, through the power of the Holy Ghost."),
    ("1 John 4:19", "We love him, because he first loved us."),
    ("Hebrews 11:1", "Now faith is the substance of things hoped for, the evidence of things not seen."),
    ("Colossians 3:23", "And whatsoever ye do, do it heartily, as to the Lord, and not unto men;"),
]

SANS = "Segoe UI"

# (family, style, size factor). Fonts that aren't installed are skipped.
FONT_CHOICES = [
    ("Georgia", "italic", 1.0),
    ("Palatino Linotype", "italic", 1.0),
    ("Constantia", "italic", 1.0),
    ("Cambria", "normal", 1.0),
    ("Times New Roman", "italic", 1.05),
    ("Segoe UI Light", "normal", 1.0),
    ("Segoe Script", "normal", 0.8),
    ("Ink Free", "normal", 1.05),
    ("Lucida Handwriting", "normal", 0.8),
]


def installed_fonts(root):
    """Keep only the fonts this computer has (falls back to Georgia/Times)."""
    try:
        from tkinter import font as tkfont
        have = {f.lower() for f in tkfont.families(root)}
    except Exception:
        return FONT_CHOICES
    found = [f for f in FONT_CHOICES if f[0].lower() in have]
    return found or [("Times", "italic", 1.0)]

PREFS_FILE = Path.home() / ".verse_of_the_day.json"


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------
def blend(c1, c2, t):
    """Mix two #rrggbb colors; t=0 gives c1, t=1 gives c2."""
    t = max(0.0, min(1.0, t))
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def verse_for(day):
    return VERSES[day.toordinal() % len(VERSES)]


# ---------------------------------------------------------------------------
# Scene building blocks (only use create_polygon/rectangle/oval/line)
# ---------------------------------------------------------------------------
def ridge(c, w, h, base, amp, seed, color, sharp=0.6):
    """A mountain/hill silhouette filling everything below its ridge line."""
    r = random.Random(seed)
    ph = [r.uniform(0, 6.28) for _ in range(3)]
    fr = [r.uniform(1.6, 2.6), r.uniform(4, 6.5), r.uniform(10, 15)]
    pts, n = [], 90
    for i in range(n + 1):
        u = i / n
        peak = 1 - abs(math.sin(u * fr[0] * math.pi + ph[0]))
        roll = math.sin(u * fr[1] * math.pi + ph[1]) * 0.5 + 0.5
        grit = math.sin(u * fr[2] * math.pi + ph[2]) * 0.5 + 0.5
        v = sharp * peak * 0.65 + (1 - sharp) * roll * 0.65 + 0.12 * grit
        pts += [u * w, h * (base - amp * v)]
    pts += [w, h, 0, h]
    c.create_polygon(pts, fill=color, outline="")


def glow(c, cx, cy, r, color, bg, rings=7):
    for i in range(rings, 0, -1):
        rr = r * (1 + i * 0.16)
        c.create_oval(cx - rr, cy - rr, cx + rr, cy + rr,
                      fill=blend(bg, color, (1 - i / (rings + 1)) * 0.35), outline="")
    c.create_oval(cx - r, cy - r, cx + r, cy + r, fill=color, outline="")


def bird(c, x, y, s, color, width=2):
    pts = [x - s, y + s * 0.05, x - s * 0.5, y - s * 0.45, x, y,
           x + s * 0.5, y - s * 0.45, x + s, y + s * 0.05]
    c.create_line(pts, smooth=True, fill=color, width=width, capstyle="round")


def flock(c, cx, cy, s, n, color, width=2):
    """Birds flying in a V."""
    for i in range(n):
        k, side = (i + 1) // 2, (1 if i % 2 else -1)
        bird(c, cx + side * k * s * 1.9, cy + k * s * 1.0, s, color, width)


def hawk(c, x, y, s, color):
    pts = [x - s, y + s * 0.18, x - s * 0.55, y - s * 0.3, x - s * 0.1, y - s * 0.08,
           x + s * 0.1, y - s * 0.08, x + s * 0.55, y - s * 0.3, x + s, y + s * 0.18]
    c.create_line(pts, smooth=True, fill=color, width=max(3, s * 0.12), capstyle="round")
    c.create_oval(x - s * 0.12, y - s * 0.12, x + s * 0.12, y + s * 0.16, fill=color, outline="")
    c.create_polygon(x - s * 0.07, y + s * 0.1, x + s * 0.07, y + s * 0.1,
                     x + s * 0.12, y + s * 0.38, x - s * 0.12, y + s * 0.38,
                     fill=color, outline="")


def pine(c, x, base, s, color):
    c.create_rectangle(x - s * 0.03, base - s * 0.12, x + s * 0.03, base, fill=color, outline="")
    for apex, bottom, hw in ((1.0, 0.62, 0.16), (0.8, 0.38, 0.22), (0.58, 0.1, 0.29)):
        c.create_polygon(x, base - s * apex, x - s * hw, base - s * bottom,
                         x + s * hw, base - s * bottom, fill=color, outline="")


def pine_row(c, w, base, size, count, color, seed, x0=0.0, x1=1.0):
    r = random.Random(seed)
    for _ in range(count):
        pine(c, w * r.uniform(x0, x1), base + r.uniform(-0.01, 0.015) * size * 6,
             size * r.uniform(0.7, 1.25), color)


def stag(c, cx, ground, s, color):
    """A stag silhouette facing right. s is its approximate body height."""
    def P(x, y):
        return cx + x * s, ground + y * s

    c.create_oval(*P(-0.36, -0.64), *P(0.26, -0.32), fill=color, outline="")
    for lx in (-0.30, -0.22, 0.12, 0.21):                       # legs
        c.create_line(*P(lx, -0.42), *P(lx + 0.01, 0), fill=color, width=max(2, s * 0.05),
                      capstyle="round")
    c.create_polygon(*P(0.14, -0.56), *P(0.28, -0.56), *P(0.40, -0.90), *P(0.31, -0.93),
                     fill=color, outline="")                      # neck
    c.create_polygon(*P(0.30, -0.97), *P(0.52, -0.89), *P(0.53, -0.84), *P(0.38, -0.82),
                     fill=color, outline="")                      # head
    c.create_polygon(*P(-0.34, -0.58), *P(-0.42, -0.62), *P(-0.36, -0.50),
                     fill=color, outline="")                      # tail
    w = max(1, s * 0.022)
    for beam in ((0.34, -0.96, 0.27, -1.28), (0.40, -0.96, 0.46, -1.26)):   # antlers
        c.create_line(*P(beam[0], beam[1]), *P(beam[2], beam[3]), fill=color, width=w)
    for tine in ((0.30, -1.10, 0.20, -1.16), (0.29, -1.20, 0.37, -1.28),
                 (0.43, -1.12, 0.53, -1.18), (0.45, -1.22, 0.38, -1.30)):
        c.create_line(*P(tine[0], tine[1]), *P(tine[2], tine[3]), fill=color, width=w)


def cactus(c, x, ground, s, color):
    t = max(4, s * 0.12)
    c.create_line(x, ground, x, ground - s, fill=color, width=t, capstyle="round")
    c.create_line(x - s * 0.28, ground - s * 0.62, x - s * 0.28, ground - s * 0.38,
                  x, ground - s * 0.38, fill=color, width=t * 0.8, capstyle="round", joinstyle="round")
    c.create_line(x + s * 0.28, ground - s * 0.78, x + s * 0.28, ground - s * 0.52,
                  x, ground - s * 0.52, fill=color, width=t * 0.8, capstyle="round", joinstyle="round")


def glints(c, cx, y0, y1, spread, color, seed, count=45, length=0.03, w=1000):
    r = random.Random(seed)
    for _ in range(count):
        t = r.random()
        y = y0 + (y1 - y0) * t
        x = cx + r.uniform(-1, 1) * spread * (0.3 + t)
        ln = w * length * (0.4 + t)
        c.create_line(x - ln, y, x + ln, y, fill=color, width=1 + (t > 0.5))


# ---------------------------------------------------------------------------
# Scenes: each draws on top of the sky gradient
# ---------------------------------------------------------------------------
def scene_lake(c, w, h):
    glow(c, w * 0.68, h * 0.55, h * 0.06, "#ffe3b0", "#e9a47f")
    ridge(c, w, h, 0.76, 0.34, 11, "#b07f88", sharp=0.85)
    ridge(c, w, h, 0.76, 0.26, 23, "#76607f", sharp=0.8)
    ridge(c, w, h, 0.77, 0.17, 5, "#403b66", sharp=0.6)
    horizon = h * 0.75
    steps = 24
    for i in range(steps):
        c.create_rectangle(0, horizon + (h - horizon) * i / steps, w,
                           horizon + (h - horizon) * (i + 1) / steps + 1,
                           fill=blend("#d49a84", "#2a2f5c", i / (steps - 1)), outline="")
    glints(c, w * 0.68, h * 0.77, h * 0.97, w * 0.08, "#ffd9a8", 3, w=w)
    glints(c, w * 0.4, h * 0.78, h * 0.97, w * 0.4, "#8c76a0", 4, count=25, w=w)
    flock(c, w * 0.80, h * 0.50, h * 0.016, 7, "#2d2a4d")


def scene_forest(c, w, h):
    ridge(c, w, h, 0.78, 0.30, 8, "#8aa19c", sharp=0.8)
    ridge(c, w, h, 0.80, 0.22, 15, "#5b7b76", sharp=0.7)
    c.create_rectangle(0, h * 0.70, w, h, fill="#a9b8aa", outline="")       # mist band
    pine_row(c, w, h * 0.80, h * 0.20, 26, "#335a50", 2)
    c.create_rectangle(0, h * 0.78, w, h, fill="#b5c3b4", outline="")       # more mist
    pine_row(c, w, h * 0.86, h * 0.28, 16, "#244b41", 4)
    c.create_oval(w * 0.35, h * 0.80, w * 1.15, h * 1.5, fill="#16352d", outline="")
    c.create_rectangle(0, h * 0.90, w, h, fill="#16352d", outline="")
    stag(c, w * 0.75, h * 0.805, h * 0.23, "#0c1d19")
    pine_row(c, w, h * 1.0, h * 0.50, 4, "#0f2a24", 6, 0.0, 0.14)
    pine_row(c, w, h * 1.0, h * 0.46, 3, "#0f2a24", 9, 0.90, 1.0)


def scene_ocean(c, w, h):
    glow(c, w * 0.5, h * 0.64, h * 0.10, "#ffd08a", "#f08a5c")
    r = random.Random(3)
    for _ in range(7):                                                     # thin clouds
        x, y = w * r.uniform(0, 1), h * r.uniform(0.53, 0.62)
        c.create_oval(x - w * 0.10, y - h * 0.010, x + w * 0.10, y + h * 0.010,
                      fill="#d9708a", outline="")
    horizon = h * 0.64
    steps = 26
    for i in range(steps):
        c.create_rectangle(0, horizon + (h - horizon) * i / steps, w,
                           horizon + (h - horizon) * (i + 1) / steps + 1,
                           fill=blend("#e8805a", "#1a1d48", (i / (steps - 1)) ** 0.7), outline="")
    glints(c, w * 0.5, h * 0.65, h * 0.98, w * 0.07, "#ffe0a8", 7, count=70, w=w)
    glints(c, w * 0.5, h * 0.70, h * 0.98, w * 0.45, "#8a5c88", 8, count=30, w=w)
    flock(c, w * 0.18, h * 0.45, h * 0.015, 5, "#2b1f45")
    bird(c, w * 0.30, h * 0.36, h * 0.012, "#2b1f45")


def scene_canyon(c, w, h):
    glow(c, w * 0.82, h * 0.30, h * 0.035, "#fff0c8", "#e8b890")

    def mesa(x0, x1, top, base, color, shade):
        a, b = w * x0, w * x1
        t, bs, inset = h * top, h * base, w * 0.025
        c.create_polygon(a, bs, a + inset, t, b - inset, t, b, bs, fill=color, outline="")
        k = 0.5                                   # shaded lower half of the mesa
        y = t + (bs - t) * k
        c.create_polygon(a, bs, a + inset * (1 - k), y, b - inset * (1 - k), y, b, bs,
                         fill=shade, outline="")

    mesa(0.02, 0.30, 0.50, 0.82, "#d98c6a", "#c27458")
    mesa(0.55, 0.88, 0.45, 0.82, "#d38566", "#bb6e52")
    mesa(0.82, 1.08, 0.58, 0.82, "#c27458", "#a85f47")
    mesa(-0.08, 0.16, 0.62, 0.84, "#a85f47", "#8f4c39")
    ridge(c, w, h, 0.88, 0.07, 6, "#8a4636", sharp=0.1)
    c.create_rectangle(0, h * 0.90, w, h, fill="#6b3328", outline="")
    cactus(c, w * 0.20, h * 0.90, h * 0.30, "#243b2e")
    cactus(c, w * 0.84, h * 0.93, h * 0.20, "#243b2e")
    hawk(c, w * 0.42, h * 0.58, w * 0.04, "#2a1e24")


def scene_night(c, w, h):
    r = random.Random(12)
    for _ in range(110):
        x, y, s = w * r.random(), h * r.uniform(0, 0.62), r.choice((1, 1, 1, 2))
        c.create_oval(x, y, x + s, y + s, fill=blend("#ffffff", "#34406e", r.uniform(0, 0.5)), outline="")
    glow(c, w * 0.80, h * 0.24, h * 0.055, "#f4efd8", "#1a2147")
    flock(c, w * 0.76, h * 0.22, h * 0.014, 7, "#10162f")
    ridge(c, w, h, 0.78, 0.26, 17, "#2d3866", sharp=0.8)
    ridge(c, w, h, 0.82, 0.18, 29, "#1c2549", sharp=0.65)
    ridge(c, w, h, 0.90, 0.08, 31, "#10162f", sharp=0.2)
    pine_row(c, w, h * 0.97, h * 0.42, 4, "#0a0f22", 5, 0.0, 0.16)
    pine_row(c, w, h * 0.95, h * 0.30, 3, "#0a0f22", 7, 0.88, 1.0)
    for _ in range(30):                                                    # fireflies
        x, y = w * r.uniform(0.1, 0.95), h * r.uniform(0.74, 0.96)
        c.create_oval(x - 5, y - 5, x + 5, y + 5, fill="#3b4a4a", outline="")
        c.create_oval(x - 2, y - 2, x + 2, y + 2, fill="#f2e68a", outline="")


def scene_none(c, w, h):
    """Plain gradient: nothing is drawn on top of the sky."""


# name, sky gradient (top, bottom), accent for buttons, draw function
SCENES = [
    ("Mountain lake", ("#3d4682", "#f4b27f"), "#3a2f5b", scene_lake),
    ("Pine forest", ("#27403f", "#d9ccaa"), "#1f4037", scene_forest),
    ("Ocean sunset", ("#26244f", "#ff9a5a"), "#3b2552", scene_ocean),
    ("Desert canyon", ("#2f4f86", "#f3c58c"), "#6b3b2a", scene_canyon),
    ("Moonlit meadow", ("#080c24", "#34406e"), "#1a2147", scene_night),
    ("Sunrise gradient", ("#f6b26b", "#b4476b"), "#b4476b", scene_none),
    ("Ocean gradient", ("#4a90a4", "#1b2f4b"), "#1b2f4b", scene_none),
    ("Forest gradient", ("#8fb996", "#25473a"), "#25473a", scene_none),
    ("Night gradient", ("#3b2f63", "#12111f"), "#12111f", scene_none),
    ("Dusk gradient", ("#e8a7a0", "#5b3a6e"), "#5b3a6e", scene_none),
]
NUM_SCENES = sum(1 for sc in SCENES if sc[3] is not scene_none)


# ---------------------------------------------------------------------------
# The app
# ---------------------------------------------------------------------------
class VerseApp:
    def __init__(self, root):
        self.root = root
        root.title("Verse of the Day")
        root.geometry("1000x660")
        root.minsize(560, 440)

        self.today = datetime.date.today()
        self.day = self.today
        prefs = self._read_json(PREFS_FILE, {})
        if isinstance(prefs, list):                      # older save format
            prefs = {"saved": prefs}
        self.saved = set(prefs.get("saved", []))
        self.fonts = installed_fonts(root)
        fi = prefs.get("font")
        self.font_i = fi if isinstance(fi, int) and 0 <= fi < len(self.fonts) else 0
        scene = prefs.get("scene")
        self.scene = scene if isinstance(scene, int) and 0 <= scene < len(SCENES) \
            else self.today.toordinal() % NUM_SCENES

        self.toast_text, self.toast_job = "", None
        self.fullscreen = False

        self.canvas = tk.Canvas(root, highlightthickness=0, bd=0)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", lambda e: self.draw())

        for key, fn in (("<Left>", lambda e: self.shift(-1)), ("<Right>", lambda e: self.shift(1)),
                        ("<Home>", lambda e: self.go_today()), ("<c>", lambda e: self.copy()),
                        ("<s>", lambda e: self.toggle_save()), ("<b>", lambda e: self.next_scene()), ("<f>", lambda e: self.next_font()),
                        ("<F11>", lambda e: self.toggle_fullscreen()),
                        ("<Escape>", lambda e: self.toggle_fullscreen(False))):
            root.bind(key, fn)

    # ---------- storage ----------
    @staticmethod
    def _read_json(path, default):
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return default

    def _write_prefs(self):
        data = {"saved": sorted(self.saved), "scene": self.scene, "font": self.font_i}
        try:
            PREFS_FILE.write_text(json.dumps(data), encoding="utf-8")
        except OSError:
            pass

    # ---------- actions ----------
    def shift(self, delta):
        self.day += datetime.timedelta(days=delta)
        self.draw()

    def go_today(self):
        self.day = datetime.date.today()
        self.draw()

    def next_font(self):
        self.font_i = (self.font_i + 1) % len(self.fonts)
        self._write_prefs()
        self.show_toast(self.fonts[self.font_i][0])

    def next_scene(self):
        self.scene = (self.scene + 1) % len(SCENES)
        self._write_prefs()
        self.draw()

    def copy(self):
        ref, text = verse_for(self.day)
        self.root.clipboard_clear()
        self.root.clipboard_append(f"\u201c{text}\u201d \u2014 {ref} (KJV)")
        self.show_toast("Verse copied")

    def toggle_save(self):
        ref = verse_for(self.day)[0]
        if ref in self.saved:
            self.saved.remove(ref)
            self.show_toast("Removed from saved verses")
        else:
            self.saved.add(ref)
            self.show_toast("Verse saved")
        self._write_prefs()

    def toggle_fullscreen(self, state=None):
        self.fullscreen = (not self.fullscreen) if state is None else state
        self.root.attributes("-fullscreen", self.fullscreen)

    def show_toast(self, text, ms=1800):
        self.toast_text = text
        if self.toast_job:
            self.root.after_cancel(self.toast_job)
        self.toast_job = self.root.after(ms, self._clear_toast)
        self.draw()

    def _clear_toast(self):
        self.toast_text, self.toast_job = "", None
        self.draw()

    # ---------- drawing ----------
    def _text(self, x, y, shadow, **kw):
        """Text with a soft drop shadow so it stays readable on any background."""
        sk = {k: v for k, v in kw.items() if k != "fill"}
        self.canvas.create_text(x + 2, y + 2, fill=shadow, **sk)
        return self.canvas.create_text(x, y, **kw)

    def draw(self):
        c = self.canvas
        w, h = c.winfo_width(), c.winfo_height()
        if w < 10 or h < 10:
            return
        c.delete("all")

        scene_name, (top, bottom), accent, scene_fn = SCENES[self.scene]
        shadow = blend(accent, "#000000", 0.55)
        scale = max(0.6, min(w / 1000, h / 660))
        ref, text = verse_for(self.day)

        # sky gradient (stays dark longer so the verse is easy to read)
        bands = 90
        for i in range(bands):
            t = (i / (bands - 1)) ** 1.5
            c.create_rectangle(0, h * i / bands, w, h * (i + 1) / bands + 1,
                               fill=blend(top, bottom, t), outline="")
        scene_fn(c, w, h)

        d = self.day
        date_str = f"{d:%A, %B} {d.day}, {d.year}"
        if d == datetime.date.today():
            date_str = "Today, " + date_str
        self._text(w / 2, 50 * scale, shadow, text=date_str, fill="#f4f1ec",
                   font=(SANS, max(10, int(13 * scale))))
        self._text(w / 2, 88 * scale, shadow, text="Verse of the Day", fill="white",
                   font=(SANS, max(14, int(22 * scale)), "bold"))

        n = len(text)
        size = 34 if n < 90 else 29 if n < 170 else 25 if n < 230 else 22
        family, style, factor = self.fonts[self.font_i]
        size = max(14, int(size * scale * factor))
        verse_id = self._text(w / 2, h * 0.38, shadow, text=f"\u201c{text}\u201d", fill="white",
                              width=w * 0.72, justify="center", font=(family, size, style))
        x0, y0, x1, y1 = c.bbox(verse_id)
        self._text(w / 2, y1 + 34 * scale, shadow, text=f"{ref}   KJV", fill="#f4f1ec",
                   font=(SANS, max(12, int(17 * scale)), "bold"))

        # buttons
        saved = ref in self.saved
        buttons = [
            ("\u2039  Previous", lambda: self.shift(-1)),
            ("Today", self.go_today),
            ("Next  \u203a", lambda: self.shift(1)),
            ("\u2665  Saved" if saved else "\u2661  Save", self.toggle_save),
            ("Copy", self.copy),
            ("Background", self.next_scene),
            ("Font", self.next_font),
        ]
        bw, bh, gap = 112 * scale, 38 * scale, 10 * scale
        total = len(buttons) * bw + (len(buttons) - 1) * gap
        if total > w - 30:
            bw = (w - 30 - (len(buttons) - 1) * gap) / len(buttons)
            total = w - 30
        x, y = (w - total) / 2, h - 44 * scale
        for i, (label, cmd) in enumerate(buttons):
            self._pill(x + bw / 2, y, bw, bh, label, cmd, f"btn{i}", accent,
                       active=(saved and i == 3), fsize=max(9, int(11 * scale)))
            x += bw + gap

        # scene name, bottom corner
        c.create_text(w - 16, h - 12 * scale - 66 * scale, text=scene_name, anchor="e",
                      fill=blend(bottom, "#ffffff", 0.6), font=(SANS, max(8, int(10 * scale))))

        if self.toast_text:
            tw = (36 + 8.5 * len(self.toast_text)) * scale
            tw = min(tw, w - 24)
            ty = h - 100 * scale
            self._round_rect(w / 2 - tw / 2, ty - 19 * scale, w / 2 + tw / 2, ty + 19 * scale,
                             19 * scale, fill="#ffffff", outline="")
            c.create_text(w / 2, ty, text=self.toast_text, fill=accent, width=tw - 20,
                          font=(SANS, max(10, int(12 * scale)), "bold"))

    def _round_rect(self, x0, y0, x1, y1, r, **kw):
        pts = [x0 + r, y0, x1 - r, y0, x1, y0, x1, y0 + r, x1, y1 - r, x1, y1,
               x1 - r, y1, x0 + r, y1, x0, y1, x0, y1 - r, x0, y0 + r, x0, y0]
        return self.canvas.create_polygon(pts, smooth=True, **kw)

    def _pill(self, cx, cy, w, h, label, cmd, tag, accent, active=False, fsize=11):
        c = self.canvas
        fill = "#ffffff" if active else blend(accent, "#ffffff", 0.08)
        hover = "#ffffff" if active else blend(accent, "#ffffff", 0.28)
        txt = accent if active else "white"
        shape = self._round_rect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, h / 2,
                                 fill=fill, outline=blend(accent, "#ffffff", 0.35), tags=(tag,))
        c.create_text(cx, cy, text=label, fill=txt, font=(SANS, fsize), tags=(tag,))
        c.tag_bind(tag, "<Button-1>", lambda e: cmd())
        c.tag_bind(tag, "<Enter>", lambda e: (c.itemconfig(shape, fill=hover), c.config(cursor="hand2")))
        c.tag_bind(tag, "<Leave>", lambda e: (c.itemconfig(shape, fill=fill), c.config(cursor="")))


def main():
    root = tk.Tk()
    VerseApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()