# 22 Nov 2026: the hex board stays on land. The island's ground reaches past the last ring of hexes (a sandy shore), so no
# hex tile sits in the sea; Deep Water at the edge is hidden under the beach. Run after apply_castle_ground.py.
f = 'index.html'
s = open(f, encoding='utf8', newline='').read()
if 'SHORE_LAND' in s:
    raise SystemExit('already applied')
a = "    { const k = 1 - ss(BOARD_FLAT - 40, BOARD_FLAT + 70, r); if (k > 0) h = h * (1 - k) + Math.min(h, 3) * k; }"
b = "    { const k = 1 - ss(BOARD_FLAT, BOARD_FLAT + 80, r); if (k > 0) h = h * (1 - k) + Math.min(3, Math.max(h, 2.5)) * k; } // SHORE_LAND: flat land under every hex, the sea starts past the board"
assert s.count(a) == 1
s = s.replace(a, b)
open(f, 'w', encoding='utf8', newline='').write(s)
print('ok')
