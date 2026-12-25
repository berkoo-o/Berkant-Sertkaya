from bau import *
import os;os.makedirs('fb',exist_ok=True)
def prof(k,i,fn,bg,c1,c2=None,r=836,sk=None,cy=520):
    k,i=lage(k,i,r,(540,cy)); s=f'<path fill="{c1}" fill-rule="evenodd" d="{path(k)}"/><path fill="{c2 or c1}" d="{path(i)}"/>'
    open(fn,'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1080"><rect width="1080" height="1080" fill="{bg}"/>{s}</svg>')
F=[('#E01E2B','#F6EFE2'),('#14110F','#E01E2B'),('#1B0B3B','#FF3D2E','#FFB8E0'),('#E01E2B','#14110F','#F6EFE2'),('#2B1BE0','#F6EFE2'),('#FF4A1C','#1B0B3B'),('#E01E2B','#FFC9E3'),('#5A0014','#FF2D3A','#FFD9C2'),('#D9FF3D','#14110F')]
if __name__=='__main__':
    for n,E in((1,E1),(2,E2)):
        for j,f in enumerate(F): prof(*E,f'fb/{n}_{j}.svg',*f)
