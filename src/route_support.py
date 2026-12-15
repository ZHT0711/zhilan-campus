from pathlib import Path
from math import *
import json, os, shutil, subprocess
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
node=Path(os.environ.get('SCULTA_NODE') or shutil.which('node') or 'node')
cli=Path(os.environ.get('SCULTA_CLI') or ROOT.parent/'node_modules/sculta-3d/bin/sculta.mjs')
LEVELS=[0.132, 3.37, 6.92, 10.47, 14.02, 17.57, 21.12, 24.67]
FRONT_TURN=27.35
FRONT_ENTRY=27.35
BACK=38.25
SOUTH=44.39
NORTH_BAYS=(-22.44, 20.88)
AXES=(-24.45, 22.05)
def num(x):return f'{x:.7f}'.rstrip('0').rstrip('.') if abs(x)>.00000005 else '0'
def vec(a):return '('+','.join(map(num,a))+')'
