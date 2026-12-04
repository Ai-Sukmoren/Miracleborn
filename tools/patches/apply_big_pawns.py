# Players' characters on the 3D board were ~15px tall and hidden behind town buildings and labels, so a worn skin
# could not be seen. Make them half again bigger and draw them in front of the scenery (PAWN_FRONT).
import shutil, os
os.chdir(os.path.join(os.path.dirname(__file__), '..', '..'))
P = 'index.html'
s = open(P, encoding='utf8').read()
assert 'PAWN_FRONT' not in s
shutil.copy(P, 'backups/index-before-big-pawns.html')

def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80])
    s = s.replace(a, b)

rep("""      const spr = new T.Sprite(new T.SpriteMaterial({ map: spriteTex('chars', avatar, skin), alphaTest: 0.5 }));
      const hgt = 30; spr.center.set(0.5, 0.02);""",
"""      const spr = new T.Sprite(new T.SpriteMaterial({ map: spriteTex('chars', avatar, skin), alphaTest: 0.5, depthTest: false }));
      spr.renderOrder = 30; // PAWN_FRONT: your character (and its skin) is never hidden behind a building or a town name
      const hgt = 46; spr.center.set(0.5, 0.02);""")
rep("""      lbl.scale.set(13, 13, 1); lbl.position.y = 38; g.add(lbl);
      g.scale.setScalar(1.2);""",
"""      lbl.scale.set(13, 13, 1); lbl.position.y = hgt + 8; lbl.material.depthTest = false; lbl.renderOrder = 31; g.add(lbl);
      g.scale.setScalar(1.2);""")
open(P, 'w', encoding='utf8').write(s)
print('ok')
