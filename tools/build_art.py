"""Genera los fondos de art/ a partir de tools/fuentes/. Uso: python3 tools/build_art.py (requiere Pillow)."""
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
W, H = 1920, 1080  # resolución de la tele: a 720p los logos y el título se ven borrosos
FONDO, SUPERFICIE = (10, 10, 15), (20, 20, 32)
ROJO, AZUL = (220, 38, 38), (37, 99, 235)
FUENTES = ROOT / "tools/fuentes"
logo = Image.open(FUENTES / "logo_fortaleza.png").convert("RGBA")


def e(v):
    """Las medidas están pensadas sobre 1280x720 y se escalan al tamaño real."""
    return round(v * W / 1280)


def base(cx, cy, r, alpha):
    """Fondo oscuro con un resplandor rojo a la izquierda de cx y azul a la derecha."""
    cx, cy, r = e(cx), e(cy), e(r)
    im = Image.new("RGB", (W, H), FONDO)
    for color, x in ((ROJO, cx - r // 2), (AZUL, cx + r // 2)):
        m = Image.new("L", (W, H), 0)
        ImageDraw.Draw(m).ellipse((x - r, cy - r, x + r, cy + r), fill=alpha)
        im.paste(Image.new("RGB", (W, H), color), mask=m.filter(ImageFilter.GaussianBlur(r // 2)))
    return im


def put_logo(im, size, cx, cy):
    size, cx, cy = e(size), e(cx), e(cy)
    l = logo.resize((size, size), Image.LANCZOS)
    im.paste(l, (cx - size // 2, cy - size // 2), l)


def seam(im, y, h=3):
    """Franja roja y azul, partida al medio como el castillo."""
    y, h = e(y), e(h)
    d = ImageDraw.Draw(im)
    d.rectangle((0, y, W // 2 - 4, y + h - 1), fill=ROJO)
    d.rectangle((W // 2 + 4, y, W, y + h - 1), fill=AZUL)


def contorno(im, px):
    """Borde claro tipo sticker, para que lo negro se distinga del fondo oscuro."""
    lienzo = Image.new("RGBA", (im.width + 4 * px, im.height + 4 * px), (0, 0, 0, 0))
    lienzo.paste(im, (2 * px, 2 * px))
    borde = lienzo.getchannel("A").filter(ImageFilter.GaussianBlur(px))
    borde = borde.point(lambda v: max(0, min(255, (v - 20) * 8)))  # borde redondeado y suave
    out = Image.new("RGBA", lienzo.size, (232, 232, 240, 0))
    out.putalpha(borde)
    return Image.alpha_composite(out, lienzo)


def mascota(nombre, alto, px=3):
    alto, px = e(alto), e(px)
    im = Image.open(FUENTES / f"mascota_fortalium-{nombre}.png").convert("RGBA")
    im = im.crop(im.getchannel("A").getbbox())
    return contorno(im.resize((round(im.width * alto / im.height), alto), Image.LANCZOS), px)


# Consolas: castillo tenue de fondo, Fortalium señalando la lista, nombre del bar y crédito
s = base(300, 350, 230, 80)
l = logo.resize((e(560), e(560)), Image.LANCZOS)
l.putalpha(l.getchannel("A").point(lambda a: a * 30 // 100))
s.paste(l, (e(20), e(70)), l)
m = mascota("senialando", 1040)
fade = Image.new("L", m.size, 255)
d = ImageDraw.Draw(fade)
for y in range(m.height):  # la cola se desvanece antes de la ayuda de botones
    d.line((0, y, m.width, y), fill=max(0, min(255, (e(640) - y) * 4 * 1280 // W)))
m.putalpha(ImageChops.multiply(m.getchannel("A"), fade))
s.paste(m, (e(110), e(30)), m)
af = Image.open(FUENTES / "logo_arcade-fighters.png").convert("RGB")
af = af.resize((e(92), round(e(92) * af.height / af.width)), Image.LANCZOS)
r, g_, b_ = af.split()  # el original tiene fondo negro opaco: se quita por brillo
brillo = ImageChops.lighter(ImageChops.lighter(r, g_), b_).point(lambda v: max(0, min(255, (v - 24) * 2)))
s.paste(af, (W - e(30) - af.width, H - e(16) - af.height), brillo)
d = ImageDraw.Draw(s)
chica = ImageFont.truetype(str(ROOT / "fonts/NunitoSans-SemiBold.ttf"), e(17))
for i, linea in enumerate(("Tema creado por Arcade Fighters", "para La Fortaleza")):
    d.text((W - e(42) - af.width, H - e(53) + i * e(22)), linea, font=chica, fill=(180, 180, 196), anchor="rm")

# Encabezado: castillo y nombre del bar, centrados sobre la lista
titulo = ImageFont.truetype(str(ROOT / "fonts/Cinzel-Bold.ttf"), e(44))
ancho = 90 + round(titulo.getlength("La Fortaleza") * 1280 / W)
x = 922 - ancho // 2
put_logo(s, 72, x + 36, 66)
d.text((e(x + 90), e(66)), "La Fortaleza", font=titulo, fill=(212, 168, 65), anchor="lm")
s.save(ROOT / "art/fondo-sistemas.png", optimize=True)

# Listas de juegos
g = base(970, 300, 220, 45)
ImageDraw.Draw(g).rectangle((0, 0, W, e(86)), fill=SUPERFICIE)
seam(g, 86)
put_logo(g, 62, 1090, 43)  # deja libre la esquina del reloj y el WiFi
g.save(ROOT / "art/fondo-juegos.png", optimize=True)

mascota("sorprendido", 330).save(ROOT / "art/sin-imagen.png", optimize=True)
mascota("tomando", 460).save(ROOT / "art/fortalium-tomando.png", optimize=True)
