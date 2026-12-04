# 22 Nov 2026: hex decorations are scattered instead of standing in rows. Every wild hex gets a mix of plants and rocks for
# its terrain, a random number of each, at random spots and sizes (fixed per hex, so they don't move when the board
# redraws); the front of each hex stays clear so the pieces are visible. Run after apply_hexlook2.py.
f = 'index.html'
s = open(f, encoding='utf8', newline='').read()
if 'HEXLOOK3' in s:
    raise SystemExit('already applied')
start = "      const DECOR = { plain: [NAT.grass, 1, 11],"
end = "    const flatTiles = new Set("
assert s.count(start) == 1
i = s.index(start); j = s.index(end, i)
k = s.rindex('    }\n', i, j)  # the end of the hex-board block
s = s[:i] + r'''      // HEXLOOK3 · decorations for each terrain: [sprites, fewest, most, height]
      const DECOR = {
        plain: [[NAT.grass, 1, 3, 14], [NAT.small, 0, 2, 10], [NAT.bush, 0, 1, 15], [NAT.fancy, 0, 1, 26]],
        forest: [[NAT.oak, 2, 4, 30], [NAT.bush, 0, 2, 12], [NAT.grass, 0, 1, 9]],
        snow: [[NAT.pine, 1, 3, 30]],
        highland: [[NAT.rock, 1, 2, 13], [NAT.grass, 0, 1, 9], [NAT.pine, 0, 1, 26]],
        ruin: [[NAT.rock, 1, 3, 14], [NAT.wood, 0, 1, 10]],
        marsh: [[NAT.bush, 1, 2, 12], [NAT.grass, 1, 2, 10]],
        desert: [[NAT.rock, 0, 2, 9]],
        dungeon: [[NAT.rock, 1, 2, 12]],
      };
      const hr = (n, k) => { const h = Math.sin(n.q * 127.1 + n.r * 311.7 + k * 74.7) * 43758.5453; return h - Math.floor(h); }; // random, fixed per hex
      for (const n of S.nodes) {
        const sets = DECOR[n.terrain]; if (!sets || n.type !== 'battle') continue;
        const spots = []; let k = 0;
        for (const [pool, lo, hi, hgt] of sets) {
          const count = lo + Math.floor(hr(n, k++) * (hi - lo + 1));
          for (let c = 0; c < count; c++) {
            // a spot off the centre, clear of the front (where the pieces stand) and of the other decorations here
            let x = 0, z = 0;
            for (let t = 0; t < 10; t++) {
              const a = hr(n, k++) * Math.PI * 2, rr = HEX.size * (0.38 + hr(n, k++) * 0.42);
              x = Math.cos(a) * rr; z = Math.sin(a) * rr * 0.9;
              if (z > HEX.size * 0.2 && Math.abs(x) < HEX.size * 0.4) continue;
              if (spots.every(([sx, sz]) => Math.hypot(sx - x, sz - z) > 9)) break;
            }
            spots.push([x, z]);
            put('nature', pool[Math.floor(hr(n, k++) * pool.length)], n.x - 500 + x, hexTop(n), n.y - 500 + z, hgt * (0.7 + hr(n, k++) * 0.6));
          }
        }
      }
''' + s[k:]
open(f, 'w', encoding='utf8', newline='').write(s)
print('ok', len(s))
