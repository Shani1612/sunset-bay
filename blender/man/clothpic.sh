$BP - <<'P'
import numpy as np,os;W=os.environ['MAN_WORK']
for n in('shirt','jeans'):
    if os.path.exists(W+f'/cloth_{n}.npz'):
        Z=np.load(W+f'/cloth_{n}.npz');np.savez(W+f'/_{n}.npz',v=Z['v'],f=Z['f']);np.savez(W+'/_b.npz',v=Z['body'],f=Z['bf'])
P
$BP look.py $MAN_WORK/c.png 560 800 $MAN_WORK/_b.npz:.7,.5,.4 $MAN_WORK/_shirt.npz:.5,.55,.6 $MAN_WORK/_jeans.npz:.15,.2,.35 -- '0 .95 0 5.2 0 3 22 | 0 .95 0 5.2 90 3 22 | 0 1.3 0 2.2 25 3 22 | 0 .5 0 2.6 20 3 22' 2>&1 | grep -i "error"
