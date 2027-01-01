p='w/q.py'; s=open(p).read()
s=s.replace("box('bg',(8,8,.1),(0,0,-.2),G['BG'])","lathe('bg',[(6,-.15,0),(.95,-.15,0)],[G['BG']])").replace("'#620a15'","'#7a0d1a'")
open(p,'w').write(s)
