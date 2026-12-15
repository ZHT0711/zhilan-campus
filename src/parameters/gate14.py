"""South gate v14: folded roof skin follows the existing photo-fit outline.

Only Sculta generates geometry. Existing lettering/badge code stays unchanged.
The candidate roof is clipped to the actual fascia, including the curved fold.
"""
from gate_profile import *

ROOF_THICKNESS = .031
ROOF_HALF_DEPTH = 5.88

def roof_expression(thickness=ROOF_THICKNESS, half_depth=ROOF_HALF_DEPTH):
    # Miter the outward normal of the existing upper contour. Vertical-copy CSG
    # leaves three shells at a reversing fold; this ribbon remains one shell.
    p = outline()
    top = p[:next(i for i,q in enumerate(p) if q[0]==RIGHT)+1]
    normals=[]
    for a,b in zip(top,top[1:]):
        dx,dy=b[0]-a[0],b[1]-a[1]
        length=hypot(dx,dy)
        normals.append((-dy/length,dx/length))
    outer=[]
    for i,(x,y) in enumerate(top):
        a=normals[max(0,i-1)]; b=normals[min(i,len(normals)-1)]
        divisor=1+a[0]*b[0]+a[1]*b[1]
        assert divisor>.1, 'Roof contour has an unsupported sharp reversal'
        outer.append((x+thickness*(a[0]+b[0])/divisor,
                      y+thickness*(a[1]+b[1])/divisor))
    ribbon=top+list(reversed(outer))
    return 'extrude2d('+pts(ribbon)+','+num(-half_depth)+','+num(half_depth)+') | rot(90,0,0)'

def roof(m):
    m.name = '23 南门/屋面压边'
    m.add(roof_expression(), 0, 0, 0, '918b83')
    # Keep the two photo-supported edge flashings. Remove the rectangular plates
    # and vertical end caps, whose boundaries cut across the curved fold.
    for a,b,h,r in [(LEFT+.13,-8.18,HIGH,0),(-8.53,RIGHT-.14,LOW+east(-8.53),RAMP)]:
        for z in (-5.96,5.96):
            m.beam((a,h+.056,z),(b,h+.056+r*(b-a),z),.16,'ebe8df',.112)

def build():
    import entry_source as es
    import pipe_source as ps
    ps.parts.clear()
    es.entry()
    write('Gate14', ps.parts)
    write('Roof14', [p for p in ps.parts if p[0]=='23 南门/屋面压边'])
    write('Emblem14', [p for p in ps.parts if '/芷兰校徽/' in p[0]])
    write('Fold14', [p for p in ps.parts if p[0]=='23 南门/Z形通长门楣' or p[0]=='23 南门/屋面压边'])
    (Path('parts14.json')).write_text(json.dumps({'parts':len(ps.parts),
        'roof_parts':sum(p[0]=='23 南门/屋面压边' for p in ps.parts),
        'emblem_parts':sum('/芷兰校徽/' in p[0] for p in ps.parts),
        'groups':dict((name,sum(p[0]==name for p in ps.parts)) for name in sorted(set(p[0] for p in ps.parts)))},ensure_ascii=False,indent=2),encoding='utf8')

if __name__ == '__main__':
    build()
