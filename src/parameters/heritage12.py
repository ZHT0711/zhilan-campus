"""Local details for the existing 兰亭 and 躬行桥 Mesh origins, in metres."""

from base64 import b64decode
from math import cos, floor, pi, sin
from zlib import decompress

import numpy as np

from lettering import trace
from pipe_source import gold, num, pts, series


def _plaque_letters(m, mask_data, size, y, z, width, height):
    w, h = size
    bits = np.frombuffer(decompress(b64decode(mask_data)), dtype=np.uint8)
    mask = np.unpackbits(bits, count=w*h).reshape(h,w)
    trace(m,mask,0,y,z,width,height,gold,.014,.72,.27,2.4)


def pavilion(m):
    """Replace the sign and couplet boards, and detail the existing eaves."""
    black, fret, tile = '242221', '3d3430', '7b8388'
    m.box(0,4.16,2.156,1.99,.61,.095,black)
    _plaque_letters(m,_PAVILION_INK,(120,38),4.16,2.2035,1.99,.61)
    # The couplet boards retain their positions and the dark lacquer finish.
    for a in (-1.88,1.88):
        m.box(a,2.44,2.119,.297,2.81,.064,'241f20')

    key=[(0,0),(0,4),(5,4),(5,0),(2,0),(2,2),(3,2),(3,1),
         (4,1),(4,3),(1,3),(1,0)]
    meander='extrude2d('+pts([((u-2.5)*.043,(v-2)*.043) for u,v in key])+',-.018,.018) | rot(90,0,0)'
    origin=m.o
    x,y,z,angle=origin
    try:
        for side in range(4):
            m.origin(x,z,angle+side*90,y)
            positions=series(14,.246) if side else series(4,.246,-1.51)+series(4,.246,1.51)
            band_y=3.915 if side else 4.16
            for u in positions:
                m.add(meander,u,band_y,2.119,fret)
            for u in series(23,.291):
                end_y=4.818+.64*(abs(u)/3.376)**3
                m.tube((u,end_y+.026,3.407),(u,end_y+.026,3.449),.077,tile,12)
    finally:
        m.origin(x,z,angle,y)


def water(m):
    """Build the bridge span and its stone balustrades; basin stays with the caller."""
    stone, coping, inset = '555b5e', '757c7d', '656b6d'

    def arch(x):
        return .163+1.12*(1-(x/4.7)**2)

    step=9.4/32
    arc=[(x,arch(x)) for x in series(33,step)]

    def deck_height(x):
        i=min(31,floor((x+4.7)/step))
        a,b=arc[i:i+2]
        return a[1]+(b[1]-a[1])*(x-a[0])/step

    for top,bottom,half_width,material in ((-.043,-.257,1.41,stone),(0,-.043,1.44,coping)):
        section=[(x,y+top) for x,y in arc]+[(x,y+bottom) for x,y in reversed(arc)]
        m.add('extrude2d('+pts(section)+','+num(-half_width)+','+num(half_width)+') | rot(90,0,0)',0,0,0,material)

    posts=(-4.62,-3.10,-1.12,1.12,3.10,4.62)
    lobes=[]
    for j in range(40):
        angle=j*pi/20
        radius=.82+.18*cos(5*angle)
        lobes.append((.182*radius*cos(angle),.148*radius*sin(angle)))
    relief='extrude2d('+pts(lobes)+',-.005,.005) | rot(90,0,0)'
    for side in (-1,1):
        for x in posts:
            y=deck_height(x)
            m.box(x,y+.612,side*1.32,.245,1.224,.258,stone,bevel=.019)
            m.box(x,y+1.248,side*1.32,.279,.048,.286,coping)
            m.box(x,y+1.301,side*1.32,.268,.058,.278,inset)
            m.box(x,y+1.4515,side*1.32,.302,.243,.31,stone,bevel=.022)

        for a,b in zip(posts,posts[1:]):
            left,right=a+.123,b-.123
            span=right-left
            # Interpolate the panel top between posts and keep the bottom on the curved coping.
            def face(u,v):
                x=left+u*span
                return x,arch(left)+(arch(right)-arch(left))*u+v

            panel=[(left,deck_height(left))]+[(x,y) for x,y in arc if left<x<right]
            panel.append((right,deck_height(right)))
            panel.extend([face(1,1.218),face(0,1.218)])
            holes=[]
            for u in (.11,.56):
                holes.append(pts([face(u+p,v) for p,v in ((0,.94),(0,1.065),(.045,1.105),
                                  (.285,1.105),(.33,1.065),(.33,.94),(.285,.895),(.045,.895))]))
            shape='extrude2d('+pts(panel)+',-.094,.094,holes=['+','.join(holes)+']) | rot(90,0,0)'
            m.add(shape,0,0,side*1.32,stone)
            cap=[face(0,1.218),face(1,1.218),face(1,1.268),face(0,1.268)]
            m.add('extrude2d('+pts(cap)+',-.109,.109) | rot(90,0,0)',0,0,side*1.32,coping)

            if a!=-1.12:
                # Low-contrast floral relief, with no transcription of blurred inscriptions.
                u=(a+b)/2
                for q in (-1,1):
                    cx=u+q*.265
                    m.add(relief,cx,arch(cx)+.45,side*1.419,inset)

    m.box(0,1.817,1.433,1.64,.482,.037,'44494b')
    for sign in (-1,1):
        m.box(sign*.773,1.817,1.456,.014,.448,.009,gold)
        m.box(0,1.817+sign*.217,1.456,1.532,.014,.009,gold)
    _plaque_letters(m,_BRIDGE_INK,(136,52),1.817,1.4515,1.59,.493)


# Gold masks rectified from the original zhilan_gallery/05.jpg and /06.jpg.
# Source quads in 810x550 pixels (top-left, top-right, bottom-right, bottom-left):
# 05: (500,241) (618,223) (621,260) (501,275)
# 06: (291,324) (426,316) (427,368) (291,374)
# Packed binary masks keep image files out of the geometry build dependencies.
_PAVILION_INK = (
    'eJxjYBg4wA4mBeDcGUCCUQ7GZf4B4k6Ayz4AcY1hXLkEEJneAOW+h5BQLuNxMHkXJst+AGTeeTj3'
    'GUgWwf0PJFj/wrhsIC7LHzi3DsT9D+O6VaBwEz6AuLUwbiLIItYaGDcdxOX9cwDmaBCDZx+cC/IR'
    'zyZULiOqYlQujAS6ngGFOxAAAIBbKJc='
)
_BRIDGE_INK = (
    'eJzl0TEOgjAUBuCfNKEb7wb2JnIVj+FgBMPAyAmMR8HEwdEjyOaKmwNS36OvxHADY5f38uWnLX3A'
    'L6/NErol9LEx51DHJFBitXoFU2sVSKqSmwAkYK8vbhQehw50GZDPCQZ3HlD4l0LNUI3I7xGohzt5'
    'UKPQMFDrYeuYMAxuBClY2TQHH3v15ZRoJ9jC3RSIofiC6ROB3Acwvuyxxw5ueJbhbxnWDMYHgMBK'
    'oH1r4sA3FTjFTasemcBRj73ZDilfzCCAa0gedyvhCTJHcTo2vHo2DyRdTuj/1gd8728j'
)
