"""Base64 text to a denser text, losing nothing: 13 bits in every two printable letters (91 of them), 7.7% smaller. The published page turns it back (b64Bytes in
city/build_page.py). '~' + the bytes' count + ':' + the letters. b91.py FILE ... (each in place)"""
import base64, sys
import numpy as np
A = np.array([c for c in range(33, 127) if chr(c) not in '"\\<'], np.uint8)
def enc(b):
    n = len(b); m = -(-n // 13) * 13; x = np.unpackbits(np.frombuffer(b.ljust(m, b'\0'), np.uint8)).reshape(-1, 13); v = x @ (1 << np.arange(12, -1, -1)); o = np.empty(len(v) * 2, np.uint8)
    o[0::2] = A[v % 91]; o[1::2] = A[v // 91]; return b'~%d:' % n + o.tobytes()
if __name__ == '__main__':
    for p in sys.argv[1:]:
        t = open(p, 'rb').read().strip()
        if not t.startswith(b'~'): open(p, 'wb').write(enc(base64.b64decode(t)))
