from farb import *
prof(*E1,'1_profil.svg','#E01E2B','#F6EFE2'); prof(*E2,'2_profil.svg','#1B0B3B','#FF5030','#FFC2E6')
for n,E in((1,E1),(2,E2)):
    g=U(list(E))
    for w in(45,90): svg(AF.scale(AF.rotate(g,w,origin=(500,500)),.9,.9,origin=(500,500)),f'dreh_{n}_{w}.svg')
    svg(AF.scale(g,-1,1,origin=(500,500)),f'dreh_{n}_sp.svg')
