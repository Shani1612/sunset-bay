# syntax check of the game's main script: python3 tools/test/syn.py city/index.html  (prints 0 when OK)
import re, sys, subprocess, tempfile, os
s = open(sys.argv[1], encoding='utf-8').read()
big = max(re.findall(r'<script(?![^>]*src)[^>]*>(.*?)</script>', s, re.S), key=len)
f = os.path.join(tempfile.gettempdir(), '_sb_main.mjs'); open(f, 'w').write(big)
r = subprocess.run(['node', '--check', f], capture_output=True, text=True)
print(r.returncode); print(r.stderr[:2000], end='')
