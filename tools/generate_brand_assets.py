from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
ASSETS.mkdir(exist_ok=True)


def font(size: int, bold: bool = False):
    candidates = [
        Path("C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf"),
        Path("C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf"),
    ]
    for candidate in candidates:
        if candidate.exists():
            return ImageFont.truetype(str(candidate), size)
    return ImageFont.load_default()


def shield(draw, box, scale=1):
    x1, y1, x2, y2 = box
    pts = [(x1+(x2-x1)*.5,y1),(x2,y1+(y2-y1)*.18),(x2-(x2-x1)*.05,y1+(y2-y1)*.62),
           (x1+(x2-x1)*.5,y2),(x1+(x2-x1)*.05,y1+(y2-y1)*.62),(x1,y1+(y2-y1)*.18)]
    draw.polygon(pts, fill=(24, 18, 23), outline=(239, 47, 59), width=max(2,int(3*scale)))
    inset = [(x1+(x2-x1)*.5,y1+(y2-y1)*.12),(x1+(x2-x1)*.84,y1+(y2-y1)*.25),
             (x1+(x2-x1)*.78,y1+(y2-y1)*.60),(x1+(x2-x1)*.5,y1+(y2-y1)*.84),
             (x1+(x2-x1)*.22,y1+(y2-y1)*.60),(x1+(x2-x1)*.16,y1+(y2-y1)*.25)]
    draw.line(inset+[inset[0]], fill=(110, 32, 40), width=max(1,int(2*scale)), joint="curve")
    # Angular DG-like mark
    mark = [(x1+.36*(x2-x1),y1+.30*(y2-y1)),(x1+.68*(x2-x1),y1+.30*(y2-y1)),
            (x1+.60*(x2-x1),y1+.43*(y2-y1)),(x1+.72*(x2-x1),y1+.43*(y2-y1)),
            (x1+.40*(x2-x1),y1+.74*(y2-y1)),(x1+.49*(x2-x1),y1+.53*(y2-y1)),
            (x1+.34*(x2-x1),y1+.53*(y2-y1))]
    draw.polygon(mark, fill=(245, 48, 61))


# Standalone logo, high-resolution transparent PNG and Windows multi-size ICO.
logo = Image.new("RGBA", (512, 512), (13, 14, 18, 0))
ld = ImageDraw.Draw(logo)
shield(ld, (54, 28, 458, 482), 4)
logo.save(ASSETS / "darkguard-logo.png")
logo.save(ASSETS / "darkguard.ico", format="ICO", sizes=[(16,16),(24,24),(32,32),(48,48),(64,64),(128,128),(256,256)])

# Inno Setup's classic left-side wizard artwork (164 x 314 px).
w, h = 164, 314
panel = Image.new("RGB", (w, h))
px = panel.load()
for y in range(h):
    for x in range(w):
        glow = max(0, 1 - (((x-38)/145)**2 + ((y-145)/190)**2)**.5)
        px[x,y] = (int(9+glow*28), int(10+glow*4), int(15+glow*7))
pd = ImageDraw.Draw(panel)
for y in range(0,h,22):
    pd.line((0,y,w,y-35), fill=(28,20,25), width=1)
shield(pd, (27, 34, 137, 160), 1)
pd.text((13, 183), "DARK", font=font(22, True), fill=(242,242,245))
pd.text((65, 183), "GUARD", font=font(22, True), fill=(239,47,59))
pd.line((16, 218, 148, 218), fill=(190,38,49), width=2)
pd.text((17, 230), "ADVANCED PC", font=font(10, True), fill=(205,207,214))
pd.text((17, 245), "SECURITY", font=font(10, True), fill=(205,207,214))
pd.text((17, 284), "YOUR PC. OUR PRIORITY.", font=font(7, True), fill=(137,140,150))
panel.save(ASSETS / "installer-sidebar.bmp")

small = Image.new("RGBA", (55,55), (15,16,21,255))
sd = ImageDraw.Draw(small)
shield(sd, (7,4,48,51), .5)
small.save(ASSETS / "installer-small.bmp")
print("Generated DARKGUARD branding assets.")
