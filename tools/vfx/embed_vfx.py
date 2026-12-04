# Puts tools/vfx/sf-vfx.js (built by build_vfx.js) into index.html, between the SFVFX BEGIN/END markers.
# The first time, it replaces the earlier hand-ported block (slash, impact, heal) that sat before slashOn().
import io, os, re
root = os.path.join(os.path.dirname(__file__), '..', '..')
p = os.path.join(root, 'index.html')
s = io.open(p, encoding='utf-8').read()
js = io.open(os.path.join(os.path.dirname(__file__), 'sf-vfx.js'), encoding='utf-8').read()
a, b = '// ==== SFVFX BEGIN', '// ==== SFVFX END ====\n'
if a in s:
    i = s.index(a); j = s.index(b, i) + len(b)
else:
    i = s.index("// ---- pixel-art VFX from Sprite Fusion's open source library")
    j = s.index('})();\n', i) + len('})();\n')
    assert s[j:].startswith('function slashOn'), s[j:j + 40]
s = s[:i] + js + s[j:]
assert '</script>' not in js
io.open(p, 'w', encoding='utf-8', newline='').write(s)
print('embedded', len(js), 'bytes')
