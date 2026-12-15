"""Photo-supported details in the existing serving-window local coordinates, in metres."""

from math import cos, radians, sin

from pipe_source import F, al, pts, vec


# Masks sampled from the rectified Rednet original. Each hex value is one row.
# Menu digits and window numbers are legible. The smaller print uses image marks.
_CARD_ROWS = {
    9: '200000 78f77772 f8377717 80307370 80783bb5 c0783bb1 ff3ff3b7 c0bc16b0',
    10: '1 7f3fbb70 e61bff7e 60183920 e01c3320 60181120 7f9ff36e 601c3b30',
    11: '0 309ffbfe fbff69fe 30c73800 70e001c0 60073980 508e00de 50cc7dc0',
}
_MENU_ROWS = {
    7: 'ffc000 fff8c0 fff9e0 ffffe0 1c9e0 0 3fff400 35ffff8 3dffffc 3dffffc f17ec 0 '
       '3ee6000 3cefffc 1cefff8 3eefffc 87fdf8 0 85000 1eff80 1af780 1ef700 7000',
    8: '0 fffffc 3fffffe 3fffffe 7ffff8 0 1fffff8 3fffffc 3fffffc 1fffffe 1fff7f8 0 '
       '7aef38 1fffff8 1fffffc 1fffff8 1fffff8 0 10820 1f7ff0 3ffff0 3ffff0 1fffe0',
}
PHOTO_WINDOWS = tuple(_CARD_ROWS)


def _photo_ink(m, rows, columns, x, y, z, w, h, color):
    masks = rows.split()
    step_x, step_y = w/columns, h/len(masks)
    for j, mask in enumerate(masks):
        bits = f'{int(mask, 16):0{columns}b}'
        cursor = 0
        for run in bits.split('0'):
            if run:
                m.box(x-w/2+(cursor+len(run)/2)*step_x,
                      y+h/2-(j+.5)*step_y, z, (len(run)-.08)*step_x,
                      .9*step_y, .0015, color)
            cursor += len(run)+1


def photo_window_sign(m, u, number):
    """Replace only the text card and medallion at a photographed window."""
    parent = m.name
    m.name = parent+'/照片标牌'
    # The original steel mullion ends at local depth .249 m.
    m.tube((u,2.707,.251),(u,2.707,.262),.186,'e8aa5b',24)
    m.tube((u,2.707,.263),(u,2.707,.269),.167,'da8e57',24)
    m.label(u,2.71,.270,.249,.223,str(number),'b0492e',False,'latin')
    m.box(u,2.32,.258,.732,.164,.014,'ce8654')
    w,h,rim=.732,.164,.008
    outer=pts([(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)])
    inner=pts([(-w/2+rim,-h/2+rim),(-w/2+rim,h/2-rim),
               (w/2-rim,h/2-rim),(w/2-rim,-h/2+rim)])
    m.add(f'extrude2d({outer},0,.002,holes=[{inner}]) | rot(90,0,0)',
          u,2.32,.266,'eac77a')
    _photo_ink(m,_CARD_ROWS[number],32,u,2.32,.2675,.651,.109,'eee1c9')
    m.name = parent


def photo_window_displays(m, anchors):
    """Add the two visible menu displays and the adjacent angled monitor."""
    parent = m.name
    m.name = parent+'/照片显示设备'
    left,right=anchors[9],anchors[11]
    # White wall strip in this run, facing the existing header at depth .110 m.
    m.box((left+right)/2,3.543,.115,right-left+1.04,.736,.008,'d9d8d0')
    for number,u in ((7,left),(8,right)):
        x=u+.035
        m.box(x,3.55,.151,.975,.586,.061,'292c30')
        m.box(x,3.55,.1837,.929,.541,.0024,'303336')
        m.label(x-.296,3.565,.186,.174,.193,str(number),'ff785b',False,'latin')
        _photo_ink(m,_MENU_ROWS[number],28,x+.164,3.554,.1865,.487,.409,'ff785b')

    # The left monitor in the photograph is angled down toward the service aisle.
    x,y,z=left-.69,2.91,.448
    tilt=15
    pose=' | rot'+vec((tilt,0,0))
    m.box(x,2.905,.328,.16,.074,.153,al)
    m.add('box(.79,.057,.5) | bevel(vertical,.009)'+pose,x,y,z,F)
    offset=.0313
    m.add('box(.733,.003,.444)'+pose,x,y-offset*sin(radians(tilt)),
          z+offset*cos(radians(tilt)),'465359')
    m.name = parent
