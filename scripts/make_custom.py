import sys
sys.path.insert(0, sys.argv[1])
from PIL import ImageDraw
from make_brand import NAVY, SOFT, WHITE, YEL, card, footer, page, para, pill, title
from make_poster import W, font
c = page(1, 1, "CUSTOM MOULDING")
d = ImageDraw.Draw(c)
y = title(d, (60, 190), [("Aapka Idea,", WHITE), ("Hamari Moulding", YEL)], 960, size=100)
pill(c, (60, y + 10), "Custom plastic product development  •  Surat", font("SemiBold", 28),
     (255, 255, 255, 34), WHITE, h=58, outline=(140, 207, 238))
rows = [("DESIGN", "Aapke product ka design."), ("PROTOTYPE", "Pehle sample banta hai."),
        ("MOULD", "Product ke liye mould development."), ("PRODUCTION", "Mass production."),
        ("PACKAGING", "Packaging ke saath taiyar.")]
for i, (t, tx) in enumerate(rows):
    y0 = 500 + i * 126
    card(c, (60, y0, 1020, y0 + 114))
    d = ImageDraw.Draw(c)
    d.ellipse([98, y0 + 21, 170, y0 + 93], fill=YEL)
    d.text((134, y0 + 59), str(i + 1), font=font("ExtraBold", 42), fill=NAVY, anchor="mm")
    d.text((200, y0 + 17), t, font=font("ExtraBold", 34), fill=YEL)
    para(d, (200, y0 + 64), tx, font("SemiBold", 27), WHITE, 790, 34)
d = ImageDraw.Draw(c)
d.text((W // 2, 1148), "Apna idea bataiye, call karein.", font=font("ExtraBold", 40), fill=WHITE, anchor="ma")
footer(c)
c.convert("RGB").save("poster.jpg", "JPEG", quality=93)
