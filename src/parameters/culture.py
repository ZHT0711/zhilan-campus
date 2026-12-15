"""柳叶大道本部文化長廊。局部米制坐标沿用 teaching_source 和 campus_source。

Only Sculta constructs solids. OpenCV samples the original 1280 x 1707 photo.
Rectangles/quad coordinates below use that photo, with the top left as origin.
"""
import cv2
import numpy as np
from pathlib import Path
from pipe_source import Mesh, clear, gold, num, pts, series

wood, dark, base = '74402b', '3c251f', '384449'
FLOOR, SOFFIT, DECK = .144, 2.720, 3.010
LEFT, RIGHT, WALL = -3.825, 1.566, -1.266


def _rectify(photo, quad, w, h):
    dest = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
    transform = cv2.getPerspectiveTransform(np.float32(quad), dest)
    return cv2.warpPerspective(photo, transform, (w, h), flags=cv2.INTER_CUBIC).astype(np.float32)


def _ink(m, mask, x, y, z, w, h, color, depth, blur=.56, area=1.7):
    # Smooth pixel corners before extrusion, retaining counters as real holes.
    s = 4
    a = np.pad(mask.astype('uint8') * 255, 4)
    a = cv2.resize(a, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC)
    a = (cv2.GaussianBlur(a, (0, 0), blur*s) > 119).astype('uint8')
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    for op in (cv2.MORPH_OPEN, cv2.MORPH_CLOSE):
        a = cv2.morphologyEx(a, op, kernel)
    paths, info = cv2.findContours(a, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    if info is None:
        return

    def line(i):
        p = cv2.approxPolyDP(paths[i], .9, True).reshape(-1, 2)
        return pts([((u+.5-a.shape[1]/2)*w/(s*mask.shape[1]),
                     (a.shape[0]/2-v-.5)*h/(s*mask.shape[0])) for u, v in p])

    for i, (_, _, child, parent) in enumerate(info[0]):
        if parent >= 0 or cv2.contourArea(paths[i]) < area*s*s:
            continue
        holes = []
        while child != -1:
            if cv2.contourArea(paths[child]) >= 20:
                holes.append(line(child))
            child = info[0, child, 0]
        inner = ',holes=['+','.join(holes)+']' if holes else ''
        m.add('extrude2d('+line(i)+',0,'+num(depth)+inner+') | rot(90,0,0)', x, y, z, color)


def _panel(m, mask, x, y, z, w, h, k, depth):
    # Distant, very fine ink. Join identical runs across successive rows without
    # filling in missing strokes, specular highlights or inventing characters.
    ny, nx = mask.shape
    dx, dy = w / nx, h / ny
    active = {}
    for j, row in enumerate(np.pad(mask.astype('uint8'), ((0, 1), (1, 1)))):
        runs = [tuple(q) for q in np.flatnonzero(np.diff(row)).reshape(-1, 2)]
        pending = {r: active.pop(r, j) for r in runs}
        for (a, b), i in active.items():
            m.box(x+(a+b-nx)*dx/2, y+(ny-i-j)*dy/2, z+depth/2,
                  (b-a)*dx, (j-i)*dy, depth, k)
        active = pending


def _tile(m):
    # The section walls begin at -2.39. Stop the wide tiles before the returns.
    for x in series(13, .72):
        for z in series(8, .625, .11):
            m.box(x, .138, z, .713, .012, .618, '45494b')
    for z in series(11, .73, -6.405):
        for x in (2.4, 3.1):
            m.box(x, .138, z, .693, .012, .723, '4a5051')


def _post(m, x, z, w, d, photo, plaque=None):
    # Thin recessed mortar courses, independent from the uninterrupted boards.
    step = (SOFFIT-FLOOR)/8
    for j in range(8):
        y = FLOOR+j*step
        h = step - (.007 if j < 7 else 0)
        m.box(x, y+h/2, z, w, h, d, base)
        if j < 7:
            m.box(x, y+h+.0035, z, w-.004, .007, d-.004, '827f75')
    if not plaque:
        return
    quad, bw, lower, upper, crop, threshold = plaque
    bh, cy, face = upper-lower, (upper+lower)/2, z+d/2
    m.box(x, cy, face+.029, bw, bh, .058, '391d1b', bevel=.009)
    m.box(x, cy, face+.063, bw-.014, bh-.018, .010, '5b2620')
    m.box(x, cy, face+.073, bw-.027, bh-.034, .010, '471b1c')
    # Correct individual boards. The dark left board has a different exposure.
    width, height = crop
    b, g, r = cv2.split(_rectify(photo, quad, width, height))
    mask = (g > threshold) & (r > threshold+3) & (r-b > 2) & (g-b > 0)
    mask[:7, :] = mask[-7:, :] = mask[:, :4] = mask[:, -4:] = False
    if x < 0:
        # The bright line below the inscription belongs to an adjacent return.
        mask[228:, :10] = False
    _ink(m, mask, x, cy, face+.078, bw, bh, 'ebc371', .009, .47, 1.35)


def _posts(m, photo):
    m.name = '文化长廊/柱联'
    _post(m, -4.11, -1.175, .57, .50, photo,
          ([(60,638),(119,639),(111,1010),(53,1010)], .374, .274, 2.657, (59,372), 29))
    _post(m, 1.85, -1.175, .568, .50, photo,
          ([(655,668),(710,668),(705,1003),(650,1003)], .354, .316, 2.549, (55,335), 39))
    _post(m, 3.64, 1.04, .56, .532, photo,
          ([(996,630),(1064,631),(1058,1038),(990,1037)], .369, .317, 2.508, (68,408), 49))
    _post(m, -4.486, 2.284, .388, .65, photo)
    _post(m, 4.29, 2.284, .53, .65, photo)


def _wall(m, photo):
    m.name = '文化长廊/展墙'
    x0, span = (LEFT+RIGHT)/2, RIGHT-LEFT
    m.box(x0, (FLOOR+SOFFIT)/2, WALL-.124, span, SOFFIT-FLOOR, .248, 'dfd5ad')
    m.box(x0, .265, WALL+.025, span, .242, .050, '293a3e')
    m.box(x0, .398, WALL+.029, span, .024, .058, dark)
    m.box(x0, 2.701, WALL+.029, span, .038, .058, dark)

    def frame(x, y, w, h, roi, paper, ink, limit, style='fine'):
        # Back, raised ebony rails, linen mount, rule, paper, ink and glazing
        # have disjoint depths. Different mounts retain visible sheet margins.
        z = WALL
        m.box(x, y, z+.015, w, h, .030, '221e1c')
        rail = .030
        for s in (-1, 1):
            m.box(x+s*(w-rail)/2, y, z+.053, rail, h, .046, '211d1b')
            m.box(x, y+s*(h-rail)/2, z+.053, w-2*rail, rail, .046, '211d1b')
        m.box(x, y, z+.035, w-2*rail, h-2*rail, .010, 'ded6c4')
        iw, ih = w-(.46 if w>2 else .175 if w>.4 else .09), h-(.185 if w>2 else .245)
        m.box(x, y, z+.044, iw+.022, ih+.022, .008, 'aa9c7b')
        m.box(x, y, z+.052, iw, ih, .008, paper)
        l, t, r, b = roi
        gray = cv2.cvtColor(photo[t:b, l:r], cv2.COLOR_BGR2GRAY).astype('float32')
        delta = cv2.GaussianBlur(gray, (0, 0), 2.75)-gray
        mask = delta > limit
        if style == 'bold':
            _ink(m, mask, x, y, z+.056, iw-.018, ih-.018, ink, .006, .47, 1.2)
        else:
            _panel(m, mask, x, y, z+.056, iw-.018, ih-.018, ink, .006)
        m.box(x, y, z+.065, w-2*rail, h-2*rail, .006, clear)

    frame(-1.084, 2.010, 3.710, .702, (255,713,547,777), 'ebe0bf', '42352c', 8)
    frame(-2.546, 1.018, .782, .955, (244,838,296,924), 'ebe8d8', '231d1b', 15, 'bold')
    frame(-1.140, 1.041, .841, 1.055, (362,826,422,928), 'dac9a2', '877153', 5)
    frame(.285, 1.017, .832, .955, (492,836,554,925), 'f0e7ce', '3c3329', 13)
    # Only the rightmost sliver of this tall yellow insert is visible.
    frame(-3.676, 1.540, .290, 1.561, (156,731,171,908), 'dec36b', '775334', 7)

    # Upper right only. Trace the stepped key forms and pierced botanical centre.
    bracket = cv2.cvtColor(photo[643:687,522:635], cv2.COLOR_BGR2GRAY) < 38
    _ink(m, bracket, RIGHT-.627, 2.514, WALL, 1.249, .331, '291c18', .058, .52, 2.5)


def _lamp(m, x, z):
    # Suspended rectangular light with inset ivory diffuser and central muntin.
    m.box(x, 2.997, z, .402, .026, .270, '382b26')
    for s in (-1, 1):
        m.box(x+s*.192, 2.955, z, .018, .058, .270, dark)
        m.box(x, 2.955, z+s*.125, .366, .058, .020, dark)
    m.box(x, 2.967, z, .366, .034, .230, 'fff9e9')
    m.box(x-.033, 2.938, z, .011, .024, .230, dark)


def _pendant(m, x, z, hand):
    # A thin shouldered crosspiece, a short and a long drop, turned tips.
    # Only the photographed right-hand ornament is reconstructed. Do not infer
    # an unseen mirrored ornament from symmetry.
    m.box(x, 2.697, z, 1.028, .046, .087, '825337')
    shape = [(-.523, .029),(.523, .029),(.523, -.003),(.435, -.029),
             (-.435, -.029),(-.523, -.003)]
    m.add('extrude2d('+pts(shape)+',0,.090) | rot(90,0,0)', x, 2.579, z-.045, 'a27047')
    for s in (-1, 1):
        a = x+s*.218*hand
        m.box(a, 2.641, z, .093, .066, .080, '8c5c3e')
        y = 2.499 if s<0 else 2.408
        m.box(a, (2.550+y)/2, z, .093, 2.550-y, .080, '9b6a42')
        m.cyl(a, y-.017, z, .047, .017, dark, 16)
        profile = [(.017, 0),(.024,.010),(.024,.024),(.012,.037),(.013,.046),
                   (.035,.054),(.047,.069),(.049,.090),(.041,.105),(.028,.113)]
        m.add('revolve('+pts(profile)+',segs=16)', a, y-.130, z, 'bd935e')


def _ceiling(m):
    m.name = '文化长廊/檐下'
    # Longitudinal members bear on the tiled posts. Cross members are above,
    # and the lighting is centred in the clear bays between them.
    for x in (-4.11, -2.12, -.13, 1.85, 3.64):
        m.box(x, 2.780, .115, .202, .120, 5.010, '75412a')
    for x in (-4.465, 4.26):
        m.box(x, 2.780, 2.272, .430, .120, .696, wood)
    for z in series(8, .620, .110):
        m.box(0, 2.925, z, 9.36, .170, .130, wood)
    for x in (-3.115, -1.125, .860, 2.745):
        for z in (-1.750, -.510, .730, 1.970):
            _lamp(m, x, z)
    for x in (2.121, 3.379):
        m.box(x, 2.780, -6.420, .142, .120, 8.060, wood)
        for z in series(4, 2.510, -6.380):
            m.box(x, (FLOOR+SOFFIT)/2, z, .142, SOFFIT-FLOOR, .211, base)
    for j in range(13):
        z = -2.60-j*.63
        m.box(2.75, 2.925, z, 1.4, .170, .114, wood)
        if j<12 and j%2==0:
            _lamp(m, 2.75, z-.315)
    _pendant(m, 3.590, 1.610, 1)
    m.box(0, 2.888, 2.735, 9.36, .244, .230, '875132')
    m.box(0, 2.790, 2.862, 9.36, .034, .024, 'a56d42')


def _tablet(m, photo):
    m.name = '文化长廊/白砖'
    # The photograph shows about 22 small square tiles across the 2.22 m board
    # and 14 rows between the cap and fascia. Carry the grid down over the slab.
    m.box(0, (DECK+4.466)/2, 2.768, 9.35, 4.466-DECK, .056, '888a83')
    for j, y in enumerate(series(14, .104, 3.738)):
        for i, x in enumerate(series(93, .1005)):
            tile = ('e4e3dd','e9e8e2','e0e1dc','ecebe6')[(11*i+7*j+i*j)%4]
            m.box(x, y, 2.803, .094, .097, .014, tile)
    m.box(0, 4.479, 2.789, 9.35, .026, .074, 'cacbc4')
    m.name = '文化长廊/匾额'
    x, y, w, h = -.740, 3.754, 2.22, .860
    m.box(x, y, 2.832, w-.045, h-.040, .044, '805321', bevel=.014)
    m.box(x, y, 2.877, w, h, .046, 'cd9e43', bevel=.010)
    m.box(x, y, 2.909, w-.018, h-.018, .018, 'f4d16c', bevel=.009)
    # Rectified photographic calligraphy, preserving the traditional 長.
    quad = [(206,134),(765,141),(762,355),(205,349)]
    b, g, r = cv2.split(_rectify(photo, quad, 560, 216))
    vermilion = ((r-g>46) & (g<152)) | ((g<126) & (r<177))
    dark_ink = (g<143) & (r<180)

    def detail(box, mask, k, blur, size):
        l, t, right, bottom = box
        cx = x+((l+right)/2-280)*w/560
        cy = y+(108-(t+bottom)/2)*h/216
        _ink(m, mask[t:bottom, l:right], cx, cy, 2.918,
             (right-l)*w/560, (bottom-t)*h/216, k, .010, blur, size)

    detail((60,34,470,193), vermilion, 'a82218', .55, 2.5)
    detail((484,39,519,103), dark_ink, '533013', .47, 1.4)
    detail((486,104,518,133), (g<159)&(r<206), '9b4b22', .45, 1.1)
    corners = dark_ink.copy()
    corners[39:104, 484:519] = False
    for box in [(9,9,58,56),(500,9,551,56),(9,154,60,205),(501,155,551,206)]:
        detail(box, corners, '523213', .46, 1.6)


def gallery():
    m = Mesh(True, '文化长廊/地面')
    # Resolve next to this module so the public gallery() interface also works
    # when the parent build is launched from a different working directory.
    photo_path = Path(__file__).resolve().parent / 'traces' / 'column.jpg'
    photo = cv2.imread(str(photo_path))
    if photo is None or photo.shape[:2] != (1707, 1280):
        raise ValueError('Expected the original 1280 by 1707 traces/column.jpg')
    _tile(m)
    _wall(m, photo)
    _posts(m, photo)
    _ceiling(m)
    _tablet(m, photo)
