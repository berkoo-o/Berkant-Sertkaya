# Endfassung: Reichstagskuppel mit roter Rampe, etwas kleiner, damit der Sockel Luft zum Kreisrand hat
from sym import *
f=.925; z=lambda y:238+(y-256+4)*f
s('E',d='s3',cx=256,a=196*f,h=252*f,c=70*f,base=z(362),fr=28*f,rw=26*f,rk=(-.36,.36),w=46*f,ys=(z(272),z(186)),dr=(64*f,44*f),platte=(208*f,34*f),fuss=22*f,rnd=6)
