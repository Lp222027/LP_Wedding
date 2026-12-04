"""QR แบบจุดสี่เหลี่ยมเล็ก + โลโก้ LP (เวกเตอร์) ตรงกลาง  ->  python make_qr_svg.py [URL]
ต้องติดตั้ง: pip install segno pillow numpy scipy potracer
ได้ไฟล์ LP_Wedding_QR_logo.svg (เวกเตอร์ทั้งไฟล์ พิมพ์คมทุกขนาด)
"""
import sys
import numpy as np, segno, potrace
from PIL import Image
from scipy import ndimage

URL = sys.argv[1] if len(sys.argv) > 1 else "https://lp222027.github.io/LP_Wedding/"
LOGO = "../assets/logo.png"          # โลโก้เต็ม (กรอบ + LP + EST. 2027) พื้นโปร่ง
FG, BG = "#2b2a1c", "#ffffff"        # สีจุด / สีพื้น (ต้องเข้มบนอ่อน สแกนได้ทุกเครื่อง)
U, BORDER = 10, 4                    # หน่วยต่อโมดูล / ขอบว่างรอบ QR (มาตรฐานขั้นต่ำ 4)
DOT = 0.78                           # ขนาดจุดสี่เหลี่ยมเทียบกับช่อง (เว้นช่องไฟ 22%)
LOGO_H = 0.29                        # ความสูงโลโก้เทียบกับความกว้าง QR
MARGIN = 0.75                        # ระยะว่างรอบโลโก้ (หน่วย = โมดูล)

# ---- 1) ตัดเฉพาะกรอบ + LP (ไม่เอาตัวหนังสือ EST. / 2027 ที่ด้านข้าง) แล้วลากเส้นเป็นเวกเตอร์
a = np.array(Image.open(LOGO).convert("RGBA"))[:, :, 3] > 110
lab, k = ndimage.label(a)
sizes = ndimage.sum(a, lab, range(1, k + 1))
objs = ndimage.find_objects(lab)
fy, fx = objs[int(np.argmax([(o[0].stop - o[0].start) * (o[1].stop - o[1].start) for o in objs]))]
ink = a[fy, fx]
inside = ndimage.binary_fill_holes(ink)                 # เงาทึบของกรอบ (ใช้กำหนดพื้นที่ว่าง)
lh, lw = ink.shape
paths = []
# potracer กลับสีเอง (ถือว่า True = พื้นขาว) จึงส่ง ~ink
for c in potrace.Bitmap(~ink).trace(turdsize=6, alphamax=1.0, opticurve=True, opttolerance=0.2):
    p = c.start_point; d = [f"M{p.x:.1f} {p.y:.1f}"]
    for s in c.segments:
        if s.is_corner: d.append(f"L{s.c.x:.1f} {s.c.y:.1f}L{s.end_point.x:.1f} {s.end_point.y:.1f}")
        else: d.append(f"C{s.c1.x:.1f} {s.c1.y:.1f} {s.c2.x:.1f} {s.c2.y:.1f} {s.end_point.x:.1f} {s.end_point.y:.1f}")
    paths.append("".join(d) + "Z")

# ---- 2) QR ระดับแก้ผิด H (ซ่อมได้ ~30%) เพื่อให้มีที่วางโลโก้
qr = segno.make(URL, error="h", boost_error=False)
m = np.array([list(r) for r in qr.matrix], dtype=bool)
n = m.shape[0]
func = np.zeros_like(m)                                 # ช่องที่ห้ามแตะ: finder / timing / alignment / format
for ox, oy in [(0, 0), (n - 7, 0), (0, n - 7)]:
    func[max(0, oy - 1):oy + 8, max(0, ox - 1):ox + 8] = True
func[6, :] = func[:, 6] = True
func[8, :9] = func[:9, 8] = func[8, n - 8:] = func[n - 8:, 8] = True

# ---- 3) วางโลโก้กลาง QR แล้วเคลียร์เฉพาะจุดที่ทับรูปทรงกรอบ (+ ระยะว่าง)
sc = (n * LOGO_H) / lh                                  # โมดูลต่อพิกเซลโลโก้
Lw, Lh = lw * sc, lh * sc
lx0, ly0 = (n - Lw) / 2, (n - Lh) / 2
R = 24                                                  # ความละเอียดตรวจทับ (px ต่อโมดูล)
sil = np.array(Image.fromarray(inside).resize((max(1, round(Lw * R)), max(1, round(Lh * R))), Image.NEAREST))
grid = np.zeros((n * R, n * R), bool)
gx, gy = round(lx0 * R), round(ly0 * R)
grid[gy:gy + sil.shape[0], gx:gx + sil.shape[1]] = sil
grid = ndimage.binary_dilation(grid, structure=np.ones((3, 3)), iterations=round(MARGIN * R))
cleared = 0
for y in range(n):
    for x in range(n):
        if grid[y * R:(y + 1) * R, x * R:(x + 1) * R].any() and not func[y, x]:
            cleared += m[y, x]; m[y, x] = False
print(f"version {qr.version}-{qr.error} | {n}x{n} modules | cleared {cleared} dark modules ({cleared / m.size:.1%} of grid)")

# ---- 4) เขียน SVG
S = (n + BORDER * 2) * U
off, ds = (1 - DOT) / 2 * U, DOT * U
eyes = [(0, 0), (n - 7, 0), (0, n - 7)]
def in_eye(x, y): return any(ox <= x < ox + 7 and oy <= y < oy + 7 for ox, oy in eyes)
dots = []
for y in range(n):
    for x in range(n):
        if m[y, x] and not in_eye(x, y):
            px, py = (x + BORDER) * U + off, (y + BORDER) * U + off
            dots.append(f"M{px:g} {py:g}h{ds:g}v{ds:g}h-{ds:g}z")
eye = []
for ox, oy in eyes:                                     # ตาทั้ง 3 มุม: สี่เหลี่ยมทึบ (สแกนเร็ว)
    X, Y = (ox + BORDER) * U, (oy + BORDER) * U
    eye.append(f"M{X} {Y}h{7*U}v{7*U}h-{7*U}zM{X+U} {Y+U}v{5*U}h{5*U}v-{5*U}z")
    eye.append(f"M{X+2*U} {Y+2*U}h{3*U}v{3*U}h-{3*U}z")
lsc = sc * U
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {S} {S}" width="{S*2}" height="{S*2}">
<title>QR Lee &amp; Praew → {URL}</title>
<rect width="{S}" height="{S}" fill="{BG}"/>
<g fill="{FG}">
<path fill-rule="evenodd" d="{''.join(eye)}"/>
<path d="{''.join(dots)}"/>
<g transform="translate({(lx0 + BORDER) * U:.2f} {(ly0 + BORDER) * U:.2f}) scale({lsc:.5f})"><path fill-rule="evenodd" d="{''.join(paths)}"/></g>
</g>
</svg>
'''
open("LP_Wedding_QR_logo.svg", "w", encoding="utf-8").write(svg)
print("OK ->", URL, "| svg", len(svg) // 1024, "KB")
