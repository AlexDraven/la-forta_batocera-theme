"""Genera la imagen y el video de arranque en splash/. Requiere Pillow y ffmpeg."""
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FUENTES, OUT = ROOT / "tools/fuentes", ROOT / "splash"
W, H, FPS, DUR = 1920, 1080, 24, 5.0  # a 30 fps la Pi 3 no llega a decodificar 1080p a tiempo
FONDO, ROJO, AZUL, DORADO, SUAVE = (10, 10, 15), (220, 38, 38), (37, 99, 235), (212, 168, 65), (180, 180, 196)


def e(v):
    """Las medidas están pensadas sobre 1280x720 y se escalan al tamaño real."""
    return round(v * W / 1280)


LADO, LX, LY = e(400), e(440), e(70)  # tamaño y posición del logo

src = Image.open(FUENTES / "logo_fortaleza.png").convert("RGBA")
caja = (528, 14, 776, 244)  # el dado, separado del resto
dado_src = Image.new("RGBA", src.size, (0, 0, 0, 0))
dado_src.paste(src.crop(caja), caja[:2])
borde = (528, 14, 600, 40)  # resto del círculo que entra en la caja del dado
dado_src.paste((0, 0, 0, 0), borde)
cuerpo_src = src.copy()
cuerpo_src.paste((0, 0, 0, 0), caja)
cuerpo_src.paste(src.crop(borde), borde[:2])
corte = 671
izq_src, der_src = cuerpo_src.copy(), cuerpo_src.copy()
izq_src.paste((0, 0, 0, 0), (corte, 0, src.width, src.height))
der_src.paste((0, 0, 0, 0), (0, 0, corte, src.height))
izq, der, dado = (i.resize((LADO, LADO), Image.LANCZOS) for i in (izq_src, der_src, dado_src))


def fuente(nombre, t):
    return ImageFont.truetype(str(ROOT / "fonts" / nombre), e(t))


def resplandor():
    im = Image.new("RGB", (W, H), FONDO)
    for color, x in ((ROJO, 490), (AZUL, 790)):
        m = Image.new("L", (W, H), 0)
        ImageDraw.Draw(m).ellipse((e(x - 230), e(40), e(x + 230), e(500)), fill=80)
        im.paste(Image.new("RGB", (W, H), color), mask=m.filter(ImageFilter.GaussianBlur(e(110))))
    return im


def capa_texto(linea, f, y, color):
    c = Image.new("RGBA", (W, H), color + (0,))
    ImageDraw.Draw(c).text((W // 2, e(y)), linea, font=f, fill=color + (255,), anchor="mm")
    return c


def pegar(im, capa, xy=(0, 0), a=1.0):
    m = capa.getchannel("A")
    im.paste(capa, xy, m if a >= 1 else m.point(lambda v: int(v * a)))


def tramo(t, ini, fin):
    return max(0.0, min(1.0, (t - ini) / (fin - ini)))


def rebote(x):
    for lim, c, b in ((1 / 2.75, 0, 0), (2 / 2.75, 1.5 / 2.75, .75), (2.5 / 2.75, 2.25 / 2.75, .9375), (9, 2.625 / 2.75, .984375)):
        if x < lim:
            return 7.5625 * (x - c) ** 2 + b


negro, brillo = Image.new("RGB", (W, H), FONDO), resplandor()
nombre = capa_texto("La Fortaleza", fuente("Cinzel-Bold.ttf", 84), 560, DORADO)
credito = capa_texto("Tema creado por Arcade Fighters", fuente("NunitoSans-SemiBold.ttf", 22), 640, SUAVE)
carga = capa_texto("Preparando la partida", fuente("NunitoSans-SemiBold.ttf", 28), 640, SUAVE)


def cuadro(t):
    im = Image.blend(negro, brillo, tramo(t, 0.7, 1.5))
    d = round(e(760) * (1 - tramo(t, 0.1, 0.9)) ** 3)  # las mitades frenan al encontrarse
    pegar(im, izq, (LX - d, LY))
    pegar(im, der, (LX + d, LY))
    if t > 1.0:
        pegar(im, dado, (LX, LY - round(e(300) * (1 - rebote(tramo(t, 1.0, 1.9))))))
    pegar(im, nombre, a=tramo(t, 1.9, 2.5))
    pegar(im, credito, a=tramo(t, 2.6, 3.1))
    return im


OUT.mkdir(exist_ok=True)
ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                       "-i", "-", "-c:v", "libx264", "-profile:v", "main", "-pix_fmt", "yuv420p", "-crf", "18", "-tune", "fastdecode",
                       "-movflags", "+faststart", str(OUT / "la-fortaleza.mp4")], stdin=subprocess.PIPE)
for i in range(int(FPS * DUR)):
    ff.stdin.write(cuadro(i / FPS).tobytes())
ff.stdin.close()
assert ff.wait() == 0

fija = resplandor()
for c in (izq, der, dado):
    pegar(fija, c, (LX, LY))
pegar(fija, nombre)
fija.save(ROOT / "art/cargando.png", optimize=True)  # fondo de splash.xml
pegar(fija, carga)
fija.save(OUT / "boot-logo.png", optimize=True)
