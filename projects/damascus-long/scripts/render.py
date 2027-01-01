#!/usr/bin/env python3
"""Damascus — 3D-timelapse film (1920x1080, 30fps). Continuous globe->city flight (intro/outro),
satellite timelapse of the growing city: expanding built-up footprint, year + population HUD,
compass, event cards with leader lines, word-synced captions. Better-version-of-reference design:
same HUD/card grammar as Latos Charts' 'TEHRAN - 3D Timelapse', plus full narration, a real
space-to-street continuous camera, and a labelled 2027 projection ending."""
from __future__ import annotations
import argparse, json, math, os, random, subprocess, sys, time
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
W, H, FPS = 1920, 1080, 30
CITY = (36.312, 33.511)          # old Damascus (lon, lat)
GOLD = (255, 196, 86); WHITE = (245, 242, 235); CREAM = (236, 226, 204)

# ---------------- fonts ----------------
def find_font(*cands):
    for c in cands:
        p = Path(c)
        if p.exists(): return str(p)
    return None
FONT_DIRS = [ROOT/"assets"/"fonts", Path("/usr/share/fonts/truetype/dejavu"),
             Path("/System/Library/Fonts/Supplemental"), Path("/System/Library/Fonts")]
def font(name, size):
    p = find_font(*[d/name for d in FONT_DIRS])
    if p is None:
        p = find_font("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                      "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
                      "/System/Library/Fonts/Supplemental/Arial.ttf")
    return ImageFont.truetype(p, size)
F = {}
def fonts():
    if F: return F
    F.update(
        hud=font("ArchivoBlack-Regular.ttf", 27), hud2=font("Inter[opsz,wght].ttf", 21),
        year=font("IBMPlexMono-Medium.ttf", 42), pop=font("IBMPlexMono-Medium.ttf", 21),
        cardt=font("ArchivoBlack-Regular.ttf", 29), cardb=font("Inter[opsz,wght].ttf", 26),
        cap=font("Inter[opsz,wght].ttf", 34), label=font("Inter[opsz,wght].ttf", 24),
        big=font("ArchivoBlack-Regular.ttf", 92), sub=font("Inter[opsz,wght].ttf", 34))
    return F

# ---------------- narration timing ----------------
def vo_duration():
    env = os.environ.get("VO_DURATION")
    if env: return float(env)
    cands = [os.environ["VO_FILE"]] if os.environ.get("VO_FILE") else \
            ["audio/vo.wav", "audio/vo.mp3", "audio/vo_raw.wav"]
    for cand in cands:
        p = ROOT/cand
        if p.exists():
            out = subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(p)],
                                 capture_output=True, text=True).stdout.strip()
            if out: return float(out)
    return 474.26
def script_paragraphs():
    txt = (ROOT/os.environ.get("SCRIPT_FILE", "script.txt")).read_text(encoding="utf-8")
    return [p.strip() for p in txt.split("\n\n") if p.strip()]

# ---------------- beats (one per narration paragraph, in order) ----------------
# year: display year at beat END (negative = BC). pop: at beat end. span: visible width km at end.
# ctr: centre lon/lat at end. card: (title, text, lon, lat, t_in, t_out)
B = [
 dict(era="THE OASIS",            year=-9000, pop=2500,    span=26, ctr=CITY, card=None),
 dict(era="NEOLITHIC OASIS",      year=-8000, pop=4000,    span=17, ctr=(36.44,33.50), card=("TELL RAMAD · ~9000 BC","Neolithic farmers settle by the Barada springs — among the first farming villages on Earth.",36.44,33.50,0.15,0.85)),
 dict(era="ARAMAEAN KINGDOM",     year=-1000, pop=20000,   span=13, ctr=CITY, card=("ARAMAEAN DAMASCUS","A kingdom of caravans grows around the temple of Hadad-Ramman, on the ground of today's Great Mosque.",36.315,33.511,0.1,0.8)),
 dict(era="ASSYRIA TO PERSIA",    year=-333,  pop=25000,   span=64, ctr=(36.35,33.52), card=("THE CROSSROADS","Assyria annexes Damascus in 732 BC. Babylon, then Persia. The caravans never stop — geography cannot be moved.",36.31,33.51,0.15,0.85)),
 dict(era="HELLENISTIC AGE",      year=-333,  pop=30000,   span=9,  ctr=CITY, card=("ALEXANDER · 333 BC","Alexander the Great rides in. Damascus surrenders — and keeps its markets, its temple, its people.",36.315,33.511,0.1,0.85)),
 dict(era="ROMAN DAMASCUS",       year=100,   pop=120000,  span=7.5,ctr=CITY, card=("TEMPLE OF JUPITER","Rome raises one of the largest temple platforms in the empire. Its podium still stands under the Great Mosque.",36.313,33.511,0.15,0.9)),
 dict(era="BYZANTINE DAMASCUS",   year=600,   pop=150000,  span=8,  ctr=CITY, card=("A CHRISTIAN CITY","Churches replace temples. Earthquakes shake the walls; the city rises again on the same ground, over the same spring.",36.315,33.511,0.15,0.85)),
 dict(era="THE YEAR 636",         year=636,   pop=140000,  span=10, ctr=CITY, card=("THE TREATY OF 636","After a siege, Damascus treats with the Arab armies — and keeps its churches, its markets and its people.",36.315,33.511,0.15,0.9)),
 dict(era="UMAYYAD CAPITAL",      year=715,   pop=200000,  span=6.5,ctr=CITY, card=("THE GREAT MOSQUE · 706–715","Caliph al-Walid raises the Umayyad Mosque in gold mosaic on the old temple podium. For 90 years this rules an empire.",36.312,33.511,0.15,0.92)),
 dict(era="PROVINCIAL CAPITAL",   year=1000,  pop=180000,  span=11, ctr=CITY, card=("AFTER BAGHDAD","The capital moves east in 750. Dynasties change; the souks stay open and the Ghouta waterwheels keep turning.",36.315,33.511,0.15,0.85)),
 dict(era="CRUSADES FRONTIER",    year=1174,  pop=160000,  span=10, ctr=CITY, card=("SALADIN'S DAMASCUS","Nur al-Din, then Saladin, rebuild the walls and found hospitals — the counterweight to the Crusader coast.",36.315,33.511,0.15,0.88)),
 dict(era="MAMLUK DAMASCUS",      year=1399,  pop=200000,  span=9,  ctr=CITY, card=("THE MAMLUK CENTURIES","Saved at Ain Jalut in 1260, Damascus is endowed with hospitals, schools and covered markets still in use today.",36.315,33.511,0.15,0.88)),
 dict(era="CATASTROPHE",          year=1401,  pop=90000,   span=7,  ctr=CITY, card=("TIMUR'S SACK · 1401","Tamerlane empties the treasuries and deports the craftsmen to Samarkand. The city must survive being emptied.",36.315,33.511,0.15,0.9)),
 dict(era="OTTOMAN DAMASCUS",     year=1759,  pop=120000,  span=10, ctr=CITY, card=("OTTOMAN DAMASCUS","Four Ottoman centuries: the Süleymaniye, the Azm Palace of 1749 — then the great earthquake of 1759.",36.315,33.511,0.15,0.9)),
 dict(era="THE LONG 19TH CENTURY",year=1908,  pop=180000,  span=13, ctr=CITY, card=("THE HIJAZ RAILWAY · 1908","Telegraphs, presses, a modern grid. In 1860 sectarian violence scars the quarters; in 1908 the railway to Medina arrives.",36.31,33.50,0.15,0.9)),
 dict(era="KINGDOM & MANDATE",    year=1946,  pop=300000,  span=16, ctr=CITY, card=("INDEPENDENCE · 1946","Faisal's Arab kingdom ends at Maysalun in 1920. The Great Revolt of 1925 burns whole quarters. In 1946, independence at last.",36.315,33.511,0.15,0.9)),
 dict(era="THE MODERN REPUBLIC",  year=2010,  pop=1700000, span=34, ctr=(36.33,33.51), card=("THE CITY SPRAWS","United with Egypt, then the Ba'ath decades. The Ghouta orchards become suburbs; the Barada shrinks to a thread.",36.38,33.50,0.15,0.88)),
 dict(era="CIVIL WAR",            year=2023,  pop=2600000, span=24, ctr=(36.40,33.51), card=("GHOUTA · 2013","Siege and chemical attack on the suburbs. Millions flee; the old souks mostly survive — their people are scattered.",36.42,33.51,0.15,0.9)),
 dict(era="A NEW TRANSITION",     year=2024,  pop=2700000, span=19, ctr=CITY, card=("DECEMBER 2024","After a lightning offensive the government falls. Exiles come home to houses unseen for a decade.",36.315,33.511,0.15,0.9)),
 dict(era="DAMASCUS 2027",        year=2027,  pop=2750000, span=28, ctr=(36.33,33.51), card=("DAMASCUS 2027 — PROJECTED","The footprint keeps growing over the orchards. What is rebuilt first: the stones, or the trust?",36.34,33.51,0.15,0.92)),
 dict(era="TODAY",                year=2027,  pop=2750000, span=28, ctr=(36.33,33.51), card=None),
]
# built-up radius (km) by year — growth-curve stops
GROWTH = [(-9000,0.25),(-1000,0.9),(-333,1.1),(100,1.7),(715,2.6),(1174,2.9),(1401,2.8),
          (1759,3.2),(1908,4.2),(1946,6.5),(1970,9),(2000,12.5),(2010,13.5),(2023,15),(2027,16)]
def growth_r(year):
    if year <= GROWTH[0][0]: return GROWTH[0][1]
    for (y0,r0),(y1,r1) in zip(GROWTH, GROWTH[1:]):
        if year <= y1:
            return r0 + (r1-r0) * (year-y0)/max(1,(y1-y0))
    return GROWTH[-1][1] * (1 + 0.02*max(0,year-2027))

def build_beats():
    paras = script_paragraphs()
    dur = vo_duration()
    total_words = sum(len(p.split()) for p in paras) or 1
    beats, t = [], 0.0
    short_idx = [0, 2, 5, 8, 12, 16, 18, 20] if os.environ.get("DAMASCUS_SHORT") else None
    for i, p in enumerate(paras):
        d = dur * len(p.split())/total_words
        b = dict(B[short_idx[i]] if short_idx and i < len(short_idx) else B[min(i, len(B)-1)])
        b = dict(b); b.update(t0=t, t1=t+d, idx=i, nwords=len(p.split()))
        beats.append(b); t += d
    return beats, dur

# ---------------- assets ----------------
class Mosaic:
    def __init__(self, name):
        p = ROOT/"assets"/"geo"/f"esri_{name}.jpg"; m = ROOT/"assets"/"geo"/f"esri_{name}.json"
        self.img = cv2.imread(str(p)); self.meta = json.loads(m.read_text()); self.z = self.meta["z"]
        self.x0, self.y0 = self.meta["x0"], self.meta["y0"]
    def px(self, lon, lat):
        n = 1 << self.z
        wx = (lon+180)/360*n*256 - self.x0*256
        wy = (1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n*256 - self.y0*256
        return wx, wy
    def lonlat(self, x, y):
        n = 1 << self.z
        lon = (x+self.x0*256)/(256*n)*360-180
        lat = math.degrees(math.atan(math.sinh(math.pi*(1-2*(y+self.y0*256)/(256*n)))))
        return lon, lat
MOS = {}
def mosaic_for(span):
    name = "damascus14" if span < 16 else ("damascus12" if span < 36 else "damascus10")
    if name not in MOS:
        for cand in (name, "damascus12", "damascus10"):
            try: MOS[name] = Mosaic(cand); break
            except Exception: continue
    return MOS[name]

def load_texture():
    for rel in ("assets/space/world_blue_marble_hi.png", "assets/space/world_blue_marble_4k.jpg"):
        p = ROOT/rel
        if p.exists():
            im = cv2.imread(str(p)); return cv2.cvtColor(im, cv2.COLOR_BGR2RGB)
    z = np.zeros((1024,2048,3), np.uint8); z[:] = (30,70,110); return z
TEX = None; CLOUDS = None
def textures():
    global TEX, CLOUDS
    if TEX is None:
        TEX = load_texture()
        cp = ROOT/"assets"/"space"/"fair_clouds_4k.png"
        CLOUDS = cv2.cvtColor(cv2.imread(str(cp)), cv2.COLOR_BGR2RGB) if cp.exists() else None
    return TEX, CLOUDS

STARS = None
def stars():
    global STARS
    if STARS is None:
        STARS = Image.new("RGB", (W,H), (3,5,12))
        d = ImageDraw.Draw(STARS); rng = random.Random(42)
        for _ in range(1600):
            x,y = rng.uniform(0,W), rng.uniform(0,H); r = rng.uniform(0.4,1.8)
            b = rng.randint(90,255); d.ellipse([x-r,y-r,x+r,y+r], fill=(b,b,min(255,b+30)))
    return STARS

def render_globe(radius, clon, clat, clouds_off=0.0):
    if radius > 1000:  # render small, upscale (disc fills frame near end of zoom anyway)
        small = render_globe(950, clon, clat, clouds_off)
        return small.resize((int(radius*2+8), int(radius*2+8)), Image.LANCZOS)
    tex, clouds = textures()
    th, tw = tex.shape[:2]
    S = int(radius*2+8)
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    cx = cy = S/2
    x = (xx-cx)/radius; y = (yy-cy)/radius
    r2 = x*x+y*y; mask = r2 < 1.0
    z = np.sqrt(np.maximum(0, 1-r2))
    # orthographic: image y grows downward, so north = -y
    latr = math.radians(clat)
    lat = np.degrees(np.arcsin(np.clip((-y)*math.cos(latr) + z*math.sin(latr), -1, 1)))
    lon = clon + np.degrees(np.arctan2(x, z - 1e-9))
    u = ((lon+180)/360*tw).astype(np.int32) % tw
    v = ((90-lat)/180*th).astype(np.int32); v = np.clip(v, 0, th-1)
    img = tex[v, u].astype(np.float32)
    if clouds is not None:
        ch, cw = clouds.shape[:2]
        uc = (((lon+180)/360 + clouds_off)*cw).astype(np.int32) % cw
        vc = np.clip(((90-lat)/180*ch).astype(np.int32), 0, ch-1)
        ca = clouds[vc, uc].astype(np.float32)
        if ca.ndim == 3: ca = ca.max(axis=2)
        ca = ca/255.0
        img = img*(1-ca[...,None]*0.28) + 255*(ca[...,None]*0.28)
    sun = np.clip((x*-0.55 + z*0.75 + 0.45), 0.25, 1.15)[...,None]
    limb = np.clip(1-r2*0.55, 0.45, 1)[...,None]
    img = img*sun*limb
    out = np.full((S,S,3), 0, np.float32); out[mask] = img[mask]
    glow = np.clip(1-np.sqrt(r2),0,1)**3 * 160
    out += np.dstack([glow*0.35, glow*0.55, glow]) * (r2<1.44)[...,None]
    alpha = np.where(r2 < 1.02, 255, np.clip((1.18-np.sqrt(r2))*900, 0, 255)).astype(np.uint8)
    im = Image.fromarray(np.clip(out,0,255).astype(np.uint8)).convert("RGBA")
    im.putalpha(Image.fromarray(alpha))
    return im

# ---------------- helpers ----------------
def lerp(a,b,f): return a+(b-a)*f
def smooth(f): f = max(0,min(1,f)); return f*f*(3-2*f)
def mix_state(a, b, f):
    return dict(
        year=lerp(a["year"], b["year"], f),
        pop=math.exp(lerp(math.log(max(a["pop"],1)), math.log(max(b["pop"],1)), f)),
        span=math.exp(lerp(math.log(a["span"]), math.log(b["span"]), f)),
        lon=lerp(a["ctr"][0], b["ctr"][0], f), lat=lerp(a["ctr"][1], b["ctr"][1], f))
def fmt_year(y):
    y = int(round(y))
    return f"year {abs(y):,} BC" if y < 0 else f"year {y:,}"
BLOTCH = [(1.0,0.0),(0.72,0.62),(0.15,0.92),(-0.55,0.78),(-0.95,0.25),(-0.7,-0.55),(-0.1,-0.95),(0.5,-0.8),(0.92,-0.3)]
DOTS = None
def footprint(frame_im, mos, lon, lat, span_km, year, projected=False):
    global DOTS
    if DOTS is None:
        rng = random.Random(7); DOTS = [(rng.uniform(-1,1), rng.uniform(-1,1)) for _ in range(900)]
    r_km = growth_r(year)
    excl = span_km/W  # km per pixel horizontally
    excl_y = excl  # square pixels in source crop before resize: crop is W x H px at span_km wide -> same scale
    cx, cy = lonlat_to_px(mos, lon, lat, CITY[0], CITY[1], span_km)
    rx, ry = r_km/excl, r_km/excl
    ov = Image.new("RGBA", (W,H), (0,0,0,0)); d = ImageDraw.Draw(ov)
    pts = []
    for i in range(48):
        a = 2*math.pi*i/48
        rr = 1 + 0.07*math.sin(3*a+1.3) + 0.045*math.sin(7*a+0.5) + 0.03*math.sin(11*a)
        pts.append((cx+rx*rr*math.cos(a), cy+ry*rr*math.sin(a)))
    d.polygon(pts, fill=(255,176,74,30))
    if projected:
        for i in range(len(pts)):
            x0,y0 = pts[i]; x1,y1 = pts[(i+1)%len(pts)]
            for s in range(0, 10, 2):
                d.line([x0+(x1-x0)*s/10, y0+(y1-y0)*s/10, x0+(x1-x0)*(s+1)/10, y0+(y1-y0)*(s+1)/10], fill=(255,196,86,235), width=4)
    else:
        d.line(pts+[pts[0]], fill=(255,196,86,220), width=3)
    for dx,dy in DOTS:
        if dx*dx+dy*dy < 0.85:
            x,y = cx+dx*rx*0.92, cy+dy*ry*0.92
            if 0 <= x < W and 0 <= y < H: d.ellipse([x-3,y-3,x+3,y+3], fill=(255,200,110,130))
    frame_im.alpha_composite(ov)
def lonlat_to_px(mos, lon0, lat0, lon, lat, span_km):
    # frame pixel for (lon,lat) when centre is (lon0,lat0) with width span_km, square km/px
    k = span_km/W
    x0,y0 = mos.px(lon0,lat0); x1,y1 = mos.px(lon,lat)
    mpp = 156543.03392*math.cos(math.radians(lat0))/(1<<mos.z)
    return W/2 + (x1-x0)*mpp/1000.0/k, H/2 + (y1-y0)*mpp/1000.0/k
def polyline(im, mos, lon0, lat0, span_km, pts_ll, fill, width=4):
    pts = [lonlat_to_px(mos, lon0, lat0, lo, la, span_km) for lo,la in pts_ll]
    d = ImageDraw.Draw(im); d.line(pts, fill=fill, width=width, joint="curve")
    return pts
BARADA = [(35.98,33.66),(36.06,33.625),(36.14,33.585),(36.20,33.555),(36.26,33.532),(36.30,33.518),(36.36,33.510),(36.44,33.503),(36.54,33.495),(36.66,33.482),(36.80,33.468)]
HIJAZ = [(36.31,33.50),(36.35,33.42),(36.38,33.30),(36.42,33.10)]
def text_wrapped(d, txt, x, y, fnt, fill, maxw, lh=None):
    words = txt.split(); line = ""; yy = y
    lh = lh or int(fnt.size*1.32)
    for w in words:
        t = (line+" "+w).strip()
        if d.textlength(t, font=fnt) > maxw and line:
            d.text((x,yy), line, font=fnt, fill=fill); yy += lh; line = w
        else: line = t
    if line: d.text((x,yy), line, font=fnt, fill=fill); yy += lh
    return yy
def draw_card(base, mos, st, span, card, lon0, lat0, alpha):
    if alpha <= 0.01: return
    title, body, lo, la, tin, tout = card
    px, py = lonlat_to_px(mos, lon0, lat0, lo, la, span)
    F_ = fonts()
    tw = 520; pad = 26
    ov = Image.new("RGBA", (W,H), (0,0,0,0)); d = ImageDraw.Draw(ov)
    # measure body height
    tmp = ImageDraw.Draw(Image.new("RGBA",(10,10)))
    lines = 1; cur = ""
    for w in body.split():
        t = (cur+" "+w).strip()
        if tmp.textlength(t, font=F_["cardb"]) > tw-2*pad and cur: lines += 1; cur = w
        else: cur = t
    bh = pad + 44 + lines*36 + pad
    bx = min(max(px-tw//2, 40), W-tw-40); by = max(py-bh-90, 120)
    al = int(235*alpha)
    d.rounded_rectangle([bx,by,bx+tw,by+bh], 14, fill=(18,14,10,al), outline=(245,242,235,int(200*alpha)), width=2)
    d.text((bx+pad, by+pad-4), title, font=F_["cardt"], fill=(255,255,255,al))
    d.text((bx+pad, by+pad+48), "", font=F_["cardb"], fill=(255,255,255,al))
    yy = by+pad+52; line=""
    for w in body.split():
        t=(line+" "+w).strip()
        if d.textlength(t, font=F_["cardb"]) > tw-2*pad and line:
            d.text((bx+pad,yy), line, font=F_["cardb"], fill=(WHITE+(al,))); yy += 36; line = w
        else: line = t
    if line: d.text((bx+pad,yy), line, font=F_["cardb"], fill=(WHITE+(al,)))
    cxp, cyp = bx+tw//2, by+bh
    d.line([(cxp,cyp),(px,py)], fill=(255,255,255,int(190*alpha)), width=2)
    d.ellipse([px-6,py-6,px+6,py+6], fill=(255,196,86,int(255*alpha)), outline=(255,255,255,int(255*alpha)), width=2)
    base.alpha_composite(ov)
def draw_hud(base, era, year, pop, alpha=1.0):
    F_ = fonts(); ov = Image.new("RGBA",(W,H),(0,0,0,0)); d = ImageDraw.Draw(ov)
    a = int(255*alpha)
    d.ellipse([58,44,74,60], fill=GOLD+(a,))
    d.text((88,38), era, font=F_["hud"], fill=WHITE+(a,), stroke_width=2, stroke_fill=(0,0,0,int(120*alpha)))
    yr = fmt_year(year)
    d.text((W-64,34), yr, font=F_["year"], fill=WHITE+(a,), anchor="ra", stroke_width=2, stroke_fill=(0,0,0,int(120*alpha)))
    d.text((W-64,88), f"POP {pop:,.0f}", font=F_["pop"], fill=CREAM+(int(215*alpha),), anchor="ra",
           stroke_width=2, stroke_fill=(0,0,0,int(120*alpha)))
    # compass
    cx, cy, r = W-100, 168, 30
    d.ellipse([cx-r,cy-r,cx+r,cy+r], outline=(255,255,255,int(170*alpha)), width=2)
    d.polygon([(cx,cy-r+6),(cx-7,cy),(cx+7,cy)], fill=(220,60,50,int(230*alpha)))
    d.polygon([(cx,cy+r-6),(cx-7,cy),(cx+7,cy)], fill=(255,255,255,int(200*alpha)))
    d.text((cx,cy+2), "N", font=F_["pop"], fill=WHITE+(a,), anchor="mm")
    base.alpha_composite(ov)
def draw_caption(base, words_timed, t):
    if not words_timed: return
    # find active chunk (7 words)
    idx = None
    for i,(ws,we,_) in enumerate(words_timed):
        if ws <= t < we: idx = i; break
    if idx is None: return
    chunk = words_timed[max(0,idx-3):idx+4]
    # build display segments: before / active / after within chunk
    F_ = fonts(); d0 = ImageDraw.Draw(base)
    segs = []
    for (ws,we,w) in chunk:
        active = (ws <= t < we)
        segs.append((w, active))
    # wrap to max width 1500
    lines = [[]]; curw = 0
    sp = d0.textlength(" ", font=F_["cap"])
    for w,act in segs:
        ww = d0.textlength(w, font=F_["cap"])
        if curw + ww > 1480 and lines[-1]:
            lines.append([]); curw = 0
        lines[-1].append((w,act,ww)); curw += ww + sp
    lh = 46; total_h = lh*len(lines)+26
    y0 = H-total_h-36
    ov = Image.new("RGBA",(W,H),(0,0,0,0)); d = ImageDraw.Draw(ov)
    d.rounded_rectangle([180,y0-14,W-180,y0+total_h+6], 16, fill=(8,8,10,150))
    base.alpha_composite(ov)
    d = ImageDraw.Draw(base)
    for li, line in enumerate(lines):
        tw = sum(x[2] for x in line) + sp*(len(line)-1)
        x = (W-tw)/2; y = y0 + li*lh
        for w,act,ww in line:
            col = GOLD if act else WHITE
            d.text((x,y), w, font=F_["cap"], fill=col, stroke_width=3, stroke_fill=(0,0,0,190))
            x += ww + sp

# ---------------- camera ----------------
def base_frame(st, span):
    mos = mosaic_for(span)
    k = span/W
    # crop rect in mosaic px (square pixels: height covers H* k km)
    cx, cy = mos.px(st["lon"], st["lat"])
    mpp = 156543.03392*math.cos(math.radians(st["lat"]))/(1<<mos.z)
    cw = span*1000/mpp; ch = cw*H/W
    x0 = int(cx-cw/2); y0 = int(cy-ch/2)
    pad_l = max(0,-x0); pad_t = max(0,-y0)
    x0c, y0c = max(0,x0), max(0,y0)
    x1c = int(min(mos.img.shape[1], x0+cw)); y1c = int(min(mos.img.shape[0], y0+ch))
    crop = mos.img[y0c:y1c, x0c:x1c]
    if crop.size == 0: crop = np.zeros((8,8,3), np.uint8)
    interp = cv2.INTER_AREA if crop.shape[1] > W else cv2.INTER_LINEAR
    resized = cv2.resize(crop, (W,H), interpolation=interp)
    if pad_l or pad_t or x0+cw > mos.img.shape[1] or y0+ch > mos.img.shape[0]:
        canvas = np.zeros((H,W,3), np.uint8); canvas[:] = (38,44,36)
        # place roughly (edges only at extreme spans)
        tmp = cv2.resize(crop, (max(2,int(crop.shape[1]*W/cw)), max(2,int(crop.shape[0]*H/ch))), interpolation=interp)
        th, tw = tmp.shape[:2]
        oy = int(pad_t*H/ch); ox = int(pad_l*W/cw)
        canvas[oy:min(H,oy+th), ox:min(W,ox+tw)] = tmp[:min(th,H-oy), :min(tw,W-ox)]
        resized = canvas
    rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
    im = Image.fromarray(rgb).convert("RGBA")
    im = ImageEnhance.Color(im.convert("RGB")).enhance(1.08)
    im = ImageEnhance.Contrast(im).enhance(1.04).convert("RGBA")
    return im, mos

def oblique(im):
    arr = np.array(im.convert("RGB"))
    src = np.float32([[0,0],[W,0],[W,H],[0,H]])
    dst = np.float32([[150,26],[W-150,26],[W,H],[0,H]])
    M = cv2.getPerspectiveTransform(src, dst)
    out = cv2.warpPerspective(arr, M, (W,H), borderMode=cv2.BORDER_REPLICATE)
    return Image.fromarray(out).convert("RGBA")

# ---------------- main frame ----------------
BEATS = None; DUR = 0.0; WORDS = None; INTRO = 16.0; OUTRO = 15.0
def init():
    global BEATS, DUR, WORDS
    if BEATS is not None: return
    paras = script_paragraphs(); DUR = vo_duration()
    BEATS, _ = build_beats()
    # word timings: constant rate within whole narration
    allw = " ".join(paras).split()
    wps = len(allw)/DUR
    WORDS = []
    t = 0.0
    for i,w in enumerate(allw):
        WORDS.append((i/wps, (i+1)/wps, w))
def state_at(t):
    init()
    cur = BEATS[0]
    for b in BEATS:
        if b["t0"] <= t < b["t1"]: cur = b; break
        cur = b
    i = BEATS.index(cur)
    prev = BEATS[i-1] if i > 0 else cur
    f = smooth((t-cur["t0"])/max(0.1,(cur["t1"]-cur["t0"])))
    st = mix_state(prev, cur, f)
    # wide establishing tweaks for the empires beat (span already in data for i>=3)
    return st, cur, f
def render_frame(t):
    init(); F_ = fonts()
    st, cur, f = state_at(t)
    span = st["span"]
    # intro/outro overrides
    intro_f = smooth(t/INTRO) if t < INTRO else 1.0
    outro_f = smooth((t-(DUR-OUTRO))/OUTRO) if t > DUR-OUTRO else 0.0
    span_eff = span
    if t < INTRO: span_eff = lerp(150, span, intro_f)
    if outro_f > 0: span_eff = lerp(span, 190, outro_f)
    im, mos = base_frame(st, span_eff)
    base = im
    lon0, lat0 = st["lon"], st["lat"]
    # Barada river
    polyline(base, mos, lon0, lat0, span_eff, BARADA, (90,170,235,105), width=3)
    # footprint growth
    footprint(base, mos, lon0, lat0, span_eff, st["year"], projected=(st["year"] >= 2026.5 and cur["idx"] >= 19))
    # Roman walls + Via Recta (Roman/Byzantine/Umayyad eras)
    if -100 <= st["year"] <= 750:
        ov_pts = []
        for a in range(0,360,12):
            lo = CITY[0] + 1.55*math.cos(math.radians(a))/92.7  # ~1.55km in lon deg at lat33.5 (111*cos)
            la = CITY[1] + 1.55*math.sin(math.radians(a))/111.0
            ov_pts.append(lonlat_to_px(mos, lon0, lat0, lo, la, span_eff))
        d = ImageDraw.Draw(base); d.line(ov_pts+[ov_pts[0]], fill=(255,220,150,150), width=3)
        if span_eff < 11:
            polyline(base, mos, lon0, lat0, span_eff, [(36.295,33.510),(36.312,33.511),(36.333,33.513)], (255,196,86,210), width=5)
    # Hijaz railway from 1908
    if st["year"] >= 1908:
        pts = polyline(base, mos, lon0, lat0, span_eff, HIJAZ, (240,240,240,190), width=4)
    # place labels (fade by span)
    d = ImageDraw.Draw(base)
    def label(lo, la, txt, col=WHITE+(235,), size=None, dy=-14):
        x,y = lonlat_to_px(mos, lon0, lat0, lo, la, span_eff)
        if 30 < x < W-30 and 30 < y < H-10:
            fn = F_["label"]
            d.text((x,y+dy), txt, font=fn, fill=col, anchor="mm", stroke_width=3, stroke_fill=(0,0,0,160))
    if span_eff < 60:
        label(36.315,33.558,"Mt Qasioun")
        label(36.52,33.47,"Ghouta orchards")
        if span_eff < 14: label(CITY[0],CITY[1],"OLD DAMASCUS", col=GOLD+(240,), dy=26)
    if span_eff >= 40:
        label(35.85,33.52,"← to the Mediterranean", dy=0)
        label(36.85,33.60,"to Aleppo ↑", dy=0)
        label(36.85,33.42,"to Baghdad →", dy=0)
    # event card
    if cur.get("card"):
        _,_,_,_,tin,tout = cur["card"]
        bf = (t-cur["t0"])/max(0.1,(cur["t1"]-cur["t0"]))
        a_in = smooth((bf-tin)/0.08); a_out = 1-smooth((bf-tout)/0.08)
        draw_card(base, mos, st, span_eff, cur["card"], lon0, lat0, max(0,min(a_in,a_out)))
    # intro globe blend
    if t < INTRO:
        gf = smooth(t/10.0)  # globe visible first ~10s, zooming in
        if gf < 1.0:
            clon = lerp(8, CITY[0], gf)
            rad = lerp(470, 2600, gf**1.6)
            g = render_globe(rad, clon, lerp(24, CITY[1], gf), clouds_off=t*0.0015)
            fade = 1-smooth((t-8.5)/5.0)
            if fade > 0:
                ga = g.split()[3] if g.mode=="RGBA" else None
                base_rgba = base
                g_pos = ((W-g.width)//2, (H-g.height)//2)
                holder = Image.new("RGBA",(W,H),(0,0,0,0)); holder.alpha_composite(g, dest=g_pos)
                if fade < 1.0:
                    alpha = holder.split()[3].point(lambda a: int(a*fade))
                    holder.putalpha(alpha)
                base_rgba.alpha_composite(holder)
    # outro globe pull-back
    if outro_f > 0:
        gf = outro_f
        clon = lerp(CITY[0], 28, gf)
        rad = lerp(2400, 520, gf)
        g = render_globe(rad, clon, lerp(CITY[1], 26, gf), clouds_off=t*0.0015)
        fade = smooth((t-(DUR-OUTRO))/4.0)
        holder = Image.new("RGBA",(W,H),(3,5,12,255))
        holder.alpha_composite(g, dest=((W-g.width)//2,(H-g.height)//2))
        gd = ImageDraw.Draw(holder)
        gd.rounded_rectangle([W/2-560, H*0.72-78, W/2+560, H*0.72+128], 18, fill=(0,0,0,135))
        gd.text((W/2, H*0.72), "DAMASCUS", font=F_["big"], fill=WHITE+(255,), anchor="mm",
                stroke_width=3, stroke_fill=(0,0,0,160))
        gd.text((W/2, H*0.72+86), "9000 BC → 2027 · ONE SPRING, ONE CITY", font=F_["sub"],
                fill=GOLD+(255,), anchor="mm", stroke_width=2, stroke_fill=(0,0,0,140))
        base = Image.blend(base.convert("RGB"), holder.convert("RGB"), fade).convert("RGBA")
    # HUD + captions (not over outro globe title)
    if outro_f < 0.55:
        draw_hud(base, cur["era"], st["year"], st["pop"], alpha=1-outro_f)
        if t >= 2.5:
            draw_caption(base, WORDS, t)
    # intro title
    if 3.5 < t < 13:
        tf = smooth((t-3.5)/1.5) * (1-smooth((t-11)/2.0))
        if tf > 0.01:
            d = ImageDraw.Draw(base)
            d.rounded_rectangle([W/2-560, H*0.72-78, W/2+560, H*0.72+128], 18, fill=(0,0,0,int(135*tf)))
            d.text((W/2, H*0.72), "DAMASCUS", font=F_["big"], fill=WHITE+(int(255*tf),), anchor="mm",
                   stroke_width=4, stroke_fill=(0,0,0,int(190*tf)))
            d.text((W/2, H*0.72+88), "eleven thousand years in one city", font=F_["sub"],
                   fill=CREAM+(int(240*tf),), anchor="mm", stroke_width=3, stroke_fill=(0,0,0,int(170*tf)))
    return base.convert("RGB")

FRAMES_DIR_G = ROOT/"frames"/"video"
def _job(i):
    fr = render_frame(i/FPS)
    fr.save(FRAMES_DIR_G/f"f_{i:05d}.jpg", quality=92)
    return i
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--range", default="")
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--stills", action="store_true")
    ap.add_argument("--sheet", action="store_true")
    args = ap.parse_args()
    init()
    frames_dir = ROOT/"frames"/"video"; frames_dir.mkdir(parents=True, exist_ok=True)
    if args.stills or args.sheet:
        times = [b["t0"]+(b["t1"]-b["t0"])*0.55 for b in BEATS]
        times += [6, DUR-8]
        outd = ROOT/"frames"; outd.mkdir(exist_ok=True)
        thumbs = []
        for i,t in enumerate(times):
            fr = render_frame(t); p = outd/f"still_{i:02d}.jpg"
            fr.save(p, quality=90); print("still", p, round(t,1))
            thumbs.append(fr.resize((480,270)))
        if args.sheet:
            cols = 4; rows = math.ceil(len(thumbs)/cols)
            sheet = Image.new("RGB",(cols*480, rows*270),(10,10,10))
            for i,th in enumerate(thumbs): sheet.paste(th, ((i%cols)*480,(i//cols)*270))
            sheet.save(ROOT/"time"/"qa_final.jpg", quality=88); print("sheet saved")
        return 0
    t0, t1 = 0.0, DUR
    if args.range:
        a,b = args.range.split(":"); t0, t1 = float(a), float(b)
    f0, f1 = int(round(t0*FPS)), int(round(t1*FPS))
    global FRAMES_DIR_G; FRAMES_DIR_G = frames_dir
    t_ = time.time()
    if args.workers > 1:
        import multiprocessing as mp
        with mp.Pool(args.workers) as pool:
            for n,i in enumerate(pool.imap_unordered(_job, range(f0,f1), chunksize=8)):
                if n % 200 == 0: print(f"{i} elapsed {time.time()-t_:.0f}s", flush=True)
    else:
        for i in range(f0,f1):
            _job(i)
            if i % 150 == 0: print(f"{i} elapsed {time.time()-t_:.0f}s", flush=True)
    return 0
if __name__ == "__main__":
    sys.exit(main())
