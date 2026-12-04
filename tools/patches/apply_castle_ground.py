# 22 Nov 2026: Crownhold (and the town buildings) stand on the ground. A building's shadow now sits right under its base
# instead of being pushed aside (on the old board the stone drum hid that offset; on hexes it made the castle look like it
# was floating), and the castle is set a little into its hex. Run after apply_hexlook3.py.
f = 'index.html'
s = open(f, encoding='utf8', newline='').read()
if 'CASTLE_GROUND' in s:
    raise SystemExit('already applied')


def rep(a, b):
    global s
    assert s.count(a) == 1, a[:100]
    s = s.replace(a, b)


rep("        shade.forEach(([px, py, pz, s], j) => { mx.makeScale(s * 1.05, 1, s * 0.7); mx.setPosition(px + s * 0.12, Math.max(py, H(px + s * 0.12, pz - s * 0.1)) + 2.2, pz - s * 0.1); im.setMatrixAt(j, mx); });",
    "        const bld = name === 'buildings'; // CASTLE_GROUND: a building's shadow hugs its base; trees keep the soft offset shadow\n"
    "        shade.forEach(([px, py, pz, s], j) => { if (bld) { mx.makeScale(s * 0.8, 1, s * 0.36); mx.setPosition(px, py + 0.8, pz + s * 0.06); } else { mx.makeScale(s * 1.05, 1, s * 0.7); mx.setPosition(px + s * 0.12, Math.max(py, H(px + s * 0.12, pz - s * 0.1)) + 2.2, pz - s * 0.1); } im.setMatrixAt(j, mx); });")
rep("        cards('buildings', 23, [[p.x, p.y + (n.hex ? 0 : 12), p.z - 10, 150 * aspect('buildings', 23), 150]], castle.group.parent);",
    "        cards('buildings', 23, [[p.x, p.y + (n.hex ? -3 : 12), p.z - 10, 150 * aspect('buildings', 23), 150]], castle.group.parent); // on hexes, set into the plaza")
open(f, 'w', encoding='utf8', newline='').write(s)
print('ok')
