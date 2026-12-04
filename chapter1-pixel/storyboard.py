# Lays the nine key frames out as one storyboard sheet with shot, framing, timing and the Thai line.
from PIL import Image, ImageDraw, ImageFont
import os
F = lambda w, s: ImageFont.truetype({'r': 'C:/Windows/Fonts/LeelawUI.ttf', 'b': 'C:/Windows/Fonts/leelawdb.ttf'}[w], s)
SHOTS = [
 ('4.8', 'WIDE · slow push in', '0:00–0:07', 'เรียนหนังสืออยู่…', 'Morning at school. "CHAPTER 1" rises over the roof.'),
 ('11.47', 'SIDE-SCROLL · tracking', '0:07–0:13', 'เรียนเที่ยวๆ ไปเรื่อยๆ', 'Night rides with a friend past neon shophouses.'),
 ('18.13', 'CLOSE TWO-SHOT · locked', '0:13–0:20', 'แล้วก็เพื่อนสอนให้เล่นพนันฟุตบอล', 'A small room lit only by the match on TV. The friend shows the odds.'),
 ('24.8', 'LOCKED · game UI as narration', '0:20–0:27', 'ได้เงินได้ไปได้มา 2-3 ปี รวมประมาณล้านนึง', 'Calendar pages: Year 1, 2, 3. Coins stack; the counter climbs to ฿1,000,000.'),
 ('28.0', 'LOW ANGLE · tilt up (scale reveal)', '0:27–0:33', 'ทำเรือประมงลากต่างประเทศ เรือเหล็กลำใหญ่', 'Dawn harbour. From a tiny figure on the dock, up the steel trawler TR-01.'),
 ('38.13', 'MEDIUM TWO-SHOT', '0:33–0:40', 'หุ้นกับเขา แล้วเขาให้เราดูแล', 'Container port. A handshake: "PARTNERS".'),
 ('44.8', 'WIDE · open sea', '0:40–0:47', 'จากลำหนึ่ง กลายเป็น 2 ลำ', 'Boat 01 at sea; boat 02 sails into frame. BOATS 1 to 2.'),
 ('51.47', 'TOP-DOWN · pull out (signature shot)', '0:47–0:53', 'จาก 2 ลำ เป็น 4 ลำ… ขยายจนสุดเป็น 20 ลำ', 'The fleet doubles in a V: 2, 4, 8, 12, 16, then 20.'),
 ('58.13', 'BACK VIEW at the threshold · end card', '0:53–1:00', 'ก็สร้างตัวมาเรื่อยๆ', 'Sunset. Twenty boats at anchor, lights coming on. CHAPTER 1.'),
]
PW, PH, CAP, GAP, M = 600, 338, 132, 24, 48
cols, rows = 3, 3
Wd = M * 2 + cols * PW + (cols - 1) * GAP; Hd = 190 + rows * (PH + CAP) + (rows - 1) * GAP + M
sheet = Image.new('RGB', (Wd, Hd), (12, 20, 58)); d = ImageDraw.Draw(sheet)
d.rectangle((14, 14, Wd - 15, Hd - 15), outline=(248, 200, 64), width=6)
d.text((M, 40), 'บทที่ 1  ·  CHAPTER 1', font=F('b', 54), fill=(248, 200, 64))
d.text((M, 110), 'Storyboard · 16-bit pixel film · about 60 seconds · 9 shots', font=F('r', 28), fill=(201, 214, 255))
d.text((Wd - M, 52), 'จากเงินล้านแรก สู่เรือ 20 ลำ', font=F('b', 36), fill=(255, 244, 220), anchor='ra')
d.text((Wd - M, 110), 'From the first million to twenty boats', font=F('r', 26), fill=(201, 214, 255), anchor='ra')
for i, (t, frame, time, th, en) in enumerate(SHOTS):
    r, c = divmod(i, cols); x = M + c * (PW + GAP); y = 190 + r * (PH + CAP + GAP)
    im = Image.open(f'stills/t_{t}.jpg').resize((PW, PH), Image.Resampling.NEAREST)
    d.rectangle((x - 5, y - 5, x + PW + 4, y + PH + 4), fill=(5, 6, 12)); sheet.paste(im, (x, y))
    d.rectangle((x + PW - 48, y + PH - 40, x + PW, y + PH), fill=(248, 200, 64)); d.text((x + PW - 24, y + PH - 20), str(i + 1), font=F('b', 28), fill=(5, 6, 12), anchor='mm')
    cy = y + PH + 12
    d.text((x, cy), frame, font=F('b', 20), fill=(248, 200, 64)); d.text((x + PW, cy), time, font=F('r', 20), fill=(139, 155, 200), anchor='ra')
    d.text((x, cy + 30), th, font=F('b', 25), fill=(255, 244, 220))
    d.text((x, cy + 70), en, font=F('r', 18), fill=(184, 196, 234))
sheet.save('storyboard.png'); print(sheet.size)
