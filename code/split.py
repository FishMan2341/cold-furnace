import hashlib
R={'NE':'Connecticut,Maine,Massachusetts,New Hampshire,Rhode Island,Vermont,New Jersey,New York,Pennsylvania',
'MW':'Illinois,Indiana,Michigan,Ohio,Wisconsin,Iowa,Kansas,Minnesota,Missouri,Nebraska,North Dakota,South Dakota',
'S':'Delaware,District Of Columbia,Florida,Georgia,Maryland,North Carolina,South Carolina,Virginia,West Virginia,Alabama,Kentucky,Mississippi,Tennessee,Arkansas,Louisiana,Oklahoma,Texas',
'W':'Arizona,Colorado,Idaho,Montana,Nevada,New Mexico,Utah,Wyoming,California,Oregon,Washington,Alaska,Hawaii'}
h=lambda s:hashlib.sha256(('sensors-split-v1|'+s).encode()).hexdigest()
DISC=set();HOLD=set()
for r,l in R.items():
    for i,s in enumerate(sorted(l.split(','),key=h)): (DISC if i%2==0 else HOLD).add(s)
def fac_disc(fid): return int(h('fac'+str(fid)),16)%2==0
if __name__=='__main__': print('DISC',sorted(DISC));print('HOLD',sorted(HOLD))
