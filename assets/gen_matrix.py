import random
from PIL import Image, ImageDraw, ImageFont

SRC = "avatar_src.png"
FONT_PATH = "/System/Library/Fonts/SFNSMono.ttf"
COLS, ROWS = 64, 64
CELL = 9
FRAMES = 24
DURATION_MS = 110

CHARS = "01ﾊﾐﾋｰｳｼﾅﾓﾆｻﾜﾂｵﾘｱﾎﾃﾏｹﾒｴｶｷﾑﾕﾗｾﾈｽﾀﾇﾍ"

random.seed(7)

def load_luma(path):
    img = Image.open(path).convert("L").resize((COLS, ROWS), Image.LANCZOS)
    mask = Image.open(path).convert("L").resize((COLS, ROWS), Image.LANCZOS)
    return list(img.getdata()), list(mask.getdata())

def render(theme):
    luma, _ = load_luma(SRC)
    W, H = COLS * CELL, ROWS * CELL
    bg = (13, 17, 23) if theme == "dark" else (255, 255, 255)
    font = ImageFont.truetype(FONT_PATH, CELL)

    if theme == "dark":
        def color(v, bright):
            g = int(60 + (v / 255) * 140)
            if bright:
                return (170, 255, 170)
            return (0, max(g, 40), 60)
    else:
        def color(v, bright):
            g = int(140 - (v / 255) * 90)
            if bright:
                return (0, 90, 30)
            return (0, max(g, 30), 20)

    grid_chars = [[random.choice(CHARS) for _ in range(COLS)] for _ in range(ROWS)]
    flicker_phase = [[random.random() for _ in range(COLS)] for _ in range(ROWS)]

    frames = []
    for f in range(FRAMES):
        img = Image.new("RGB", (W, H), bg)
        draw = ImageDraw.Draw(img)
        t = f / FRAMES
        for row in range(ROWS):
            for col in range(COLS):
                v = 255 - luma[row * COLS + col]
                if v < 40:
                    continue
                if random.random() < 0.12:
                    grid_chars[row][col] = random.choice(CHARS)
                bright = ((flicker_phase[row][col] + t) % 1.0) < 0.06
                ch = grid_chars[row][col]
                x, y = col * CELL, row * CELL
                draw.text((x, y), ch, font=font, fill=color(v, bright))
        frames.append(img)

    out = f"avatar_matrix_{theme}.gif"
    frames[0].save(
        out, save_all=True, append_images=frames[1:],
        duration=DURATION_MS, loop=0, optimize=True,
    )
    print(out)

render("dark")
render("light")
