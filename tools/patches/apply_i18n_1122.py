# 22 Nov 2026: the tutorial for the hex map update, and the update itself, in Thai and Chinese.
#   - Tutorial: the intro cards and tips describe the hex board (move up to the roll, terrain, towns of 7 hexes, the Town
#     Guardian), and new tips cover the Workshop, Guild Hall, life jobs, special hexes, PvP criticals, worn gear and the
#     Wardrobe. Every tip is written in English, Thai and Chinese.
#   - The new screens (hex move hint, terrain, Workshop, recipes, Timing Box, Guild Hall, Resource Nodes, special hexes,
#     Wardrobe) and the main sheet's remaining English are translated: Thai in a block next to TH, Chinese in zh/zh5.tsv.
#   - Thai now handles "icon + phrase" and "a · b · c" text the way Chinese already did.
# Run after apply_shore.py: python tools/patches/apply_i18n_1122.py   (it re-runs tools/patches/zh/apply_zh.py itself)
import json, os, re, subprocess, sys

f = 'index.html'
s = open(f, encoding='utf8', newline='').read()
if 'TH-1122' in s:
    raise SystemExit('already applied')


def rep(a, b, count=1, src=None):
    global s
    n = s.count(a)
    assert n == count, (n, a[:120])
    s = s.replace(a, b)


# (English, Thai, Chinese); {0}, {1}… are the parts that change. None = that language already has it.
T = [
    # terrain, places, special hexes
    ('Plain', 'ที่ราบ', '平原'), ('Forest', 'ป่า', '森林'), ('Highland', 'ที่สูง', '高地'), ('Desert', 'ทะเลทราย', '沙漠'),
    ('Water', 'น้ำ', '水域'), ('Deep Water', 'น้ำลึก', '深水'), ('Poison Marsh', 'บึงพิษ', '毒沼'), ('Snow', 'หิมะ', '雪地'),
    ('Lava', 'ลาวา', '熔岩'), ('Ruin', 'ซากปรักหักพัง', '遗迹'), ('Dungeon Floor', 'พื้นดันเจียน', '地牢'), ('Town', 'เมือง', '城镇'),
    ('Workshop', 'โรงช่าง', '工坊'), ('Guild Hall', 'หอกิลด์', '公会大厅'), ('Camp', 'แคมป์', '营地'), ('Magic Loot Box', 'กล่องสมบัติเวทมนตร์', '魔法宝盒'),
    ('Locked Chest', 'หีบที่ถูกล็อก', '上锁的宝箱'), ('Boss Lair', 'รังบอส', '首领巢穴'), ('Resource Node', 'จุดทรัพยากร', '资源点'), ('Portal', 'ประตูมิติ', '传送门'),
    ('You can walk up to {0} hexes (Water costs 2). Tap a glowing hex to go there.', 'เดินได้สูงสุด {0} ช่อง (น้ำใช้ 2 แต้ม) แตะช่องที่เรืองแสงเพื่อไปที่นั่น', '最多可走 {0} 格（走进水域消耗 2 点）。点击发光的格子前往。'),
    ('You can walk up to {0} hex (Water costs 2). Tap a glowing hex to go there.', 'เดินได้สูงสุด {0} ช่อง (น้ำใช้ 2 แต้ม) แตะช่องที่เรืองแสงเพื่อไปที่นั่น', '最多可走 {0} 格（走进水域消耗 2 点）。点击发光的格子前往。'),
    ('{0} is choosing where to go…', '{0} กำลังเลือกว่าจะไปไหน…', '{0} 正在选择去处…'),
    ('You landed', 'คุณหยุดที่นี่', None), ('{0} landed', '{0} หยุดที่นี่', None),
    ('{0}, the Town Guardian, holds this town', '{0} ผู้พิทักษ์เมือง ยึดเมืองนี้อยู่', '城镇守护者{0}占据着这座城镇'),
    # life jobs, ranks, materials, goods
    ('Botanist', 'นักพฤกษศาสตร์', '植物学家'), ('Miner', 'นักขุดแร่', '矿工'), ('Fisher', 'ชาวประมง', '渔夫'), ('Carpenter', 'ช่างไม้', '木匠'),
    ('Blacksmith', 'ช่างตีเหล็ก', '铁匠'), ('Armorer', 'ช่างเกราะ', '甲匠'), ('Goldsmith', 'ช่างทอง', '金匠'), ('Leatherworker', 'ช่างหนัง', '皮匠'),
    ('Weaver', 'ช่างทอผ้า', '织工'), ('Alchemist', 'นักเล่นแร่แปรธาตุ', '炼金术士'), ('Culinarian', 'พ่อครัว', '厨师'),
    ('Novice', 'มือใหม่', '新手'), ('Adept', 'ชำนาญ', '熟练'), ('Expert', 'ผู้เชี่ยวชาญ', '专家'), ('Master', 'ปรมาจารย์', '大师'), ('Grandmaster', 'ยอดปรมาจารย์', '宗师'),
    ('Ore', None, '矿石'), ('Stone', None, '石头'), ('Gem', None, '宝石'), ('Ingot', None, '金属锭'), ('Fish', None, '鱼'), ('Shell', None, '贝壳'), ('Pearl', None, '珍珠'),
    ('Log', None, '原木'), ('Sap', None, '树液'), ('Heartwood', None, '心材'), ('Moonleaf', None, '月叶'), ('Raw Hide', None, '生皮'), ('Bone', None, '骨头'), ('Fang', None, '獠牙'), ('Venom', None, '毒液'),
    ('Log or Sap', 'ท่อนไม้ หรือ ยางไม้', '原木或树液'), ('Cotton or Herb', 'ฝ้าย หรือ สมุนไพร', '棉花或草药'), ('Herb or Sap', 'สมุนไพร หรือ ยางไม้', '草药或树液'),
    ('Ore or Stone', 'แร่ หรือ หิน', '矿石或石头'), ('Fish or Shell', 'ปลา หรือ เปลือกหอย', '鱼或贝壳'),
    ('Timber', 'ไม้ซุง', '木材'), ('Cotton field', 'ไร่ฝ้าย', '棉田'), ('Herb patch', 'แปลงสมุนไพร', '药草丛'), ('Ore vein', 'สายแร่', '矿脉'), ('Fishing spot', 'จุดตกปลา', '钓鱼点'),
    ('Oak Stool', 'ม้านั่งไม้โอ๊ก', '橡木凳'), ('Carved Chest', 'หีบไม้แกะสลัก', '雕花木箱'), ('Riveted Bracers', 'ปลอกแขนหมุดย้ำ', '铆钉护腕'), ('Copper Ring', 'แหวนทองแดง', '铜戒指'),
    ('Pearl Brooch', 'เข็มกลัดไข่มุก', '珍珠胸针'), ('Leather Satchel', 'กระเป๋าหนัง', '皮挎包'), ('Silk Scarf', 'ผ้าพันคอไหม', '丝巾'), ('Bottled Elixir', 'ยาวิเศษบรรจุขวด', '瓶装灵药'),
    ('Grilled Fish', 'ปลาย่าง', '烤鱼'), ('Herb Stew', 'สตูว์สมุนไพร', '草药炖菜'), ('Bell Feast', 'งานเลี้ยงระฆัง', '钟声盛宴'),
    ("Artisan's Tools", 'เครื่องมือช่างฝีมือ', '工匠工具'), ("Harvester's Kit", 'ชุดเครื่องมือเก็บเกี่ยว', '采集者工具包'),
    ('Bronze Blade', 'ดาบสำริด', None), ('Brass Knuckles', 'สนับมือทองเหลือง', None), ('Oak Staff', 'ไม้เท้าโอ๊ก', None), ('Iron Sword', 'ดาบเหล็ก', None),
    ('Light Crossbow', 'หน้าไม้เบา', None), ('Padded Coat', 'เสื้อบุนวม', None), ('Chain Vest', 'เสื้อเกราะโซ่', None), ('Tower Shield', 'โล่หอคอย', None),
    ('Swift Charm', 'เครื่องรางความเร็ว', None), ('Bell Pendant', 'จี้ระฆัง', None), ('Lotus Ring', 'แหวนบัว', None), ('Lock pick', 'ที่สะเดาะกุญแจ', None),
    # Workshop and crafting
    ('Craft, sell and repair', 'ประดิษฐ์ ขาย และซ่อม', '制作、出售与修理'), ('Your materials:', 'วัตถุดิบของคุณ:', '你的材料：'),
    ('none yet. Gather on the map and hunt monsters.', 'ยังไม่มี เก็บวัตถุดิบบนแผนที่และล่ามอนสเตอร์', '还没有。到地图上采集，或去狩猎怪物。'),
    ('Mastery {0}', 'ความชำนาญ {0}', '精通 {0}'), ('Mastery', 'ความชำนาญ', '精通'),
    ('{0} recipes you can make now', 'ทำได้ตอนนี้ {0} สูตร', '现在可制作 {0} 个配方'), ('{0} recipe you can make now', 'ทำได้ตอนนี้ {0} สูตร', '现在可制作 {0} 个配方'),
    ('Sell goods', 'ขายสินค้า', '出售货物'), ('{0} to sell', 'มีของขาย {0} ชิ้น', '可出售 {0} 件'), ('market tax {0}%', 'ภาษีตลาด {0}%', '市场税 {0}%'),
    ('Nothing to sell yet. Craft trade goods first.', 'ยังไม่มีของขาย ประดิษฐ์สินค้าก่อน', '还没有可卖的东西。先制作一些货物。'),
    ('Repair gear', 'ซ่อมอุปกรณ์', '修理装备'), ('Fights wear your weapon and armor; worn out, they give nothing.', 'การต่อสู้ทำให้อาวุธและชุดเกราะสึกหรอ ถ้าสึกจนหมดจะไม่ให้ค่าสถานะ', '战斗会磨损你的武器和护甲；磨损殆尽后不再提供属性。'),
    ('Your gear is in good shape.', 'อุปกรณ์ของคุณยังอยู่ในสภาพดี', '你的装备状况良好。'),
    ('Commission: {0} {1} for {2}', 'งานจ้าง: {1} {0} ชิ้น ค่าจ้าง {2}', '委托：{0} 个{1}，报酬 {2}'),
    ('Paid work left this game: {0}.', 'งานจ้างที่เหลือในเกมนี้: {0}', None), ('The town has no more paid work for you this game.', 'เมืองไม่มีงานจ้างให้คุณอีกแล้วในเกมนี้', None),
    ('Recipes', 'สูตรประดิษฐ์', '配方'), ('{0} · licensed.', '{0} · มีใบอนุญาต', '{0} · 已获执照。'),
    ('No Guild License: recipes up to Lv 5, and the job stops at Lv 5. Take the license quest at any Guild Hall.', 'ยังไม่มีใบอนุญาตกิลด์: ทำได้แค่สูตรถึงเลเวล 5 และอาชีพหยุดที่เลเวล 5 รับเควสต์ใบอนุญาตได้ที่หอกิลด์ทุกแห่ง', '没有公会执照：只能制作 5 级以下的配方，职业也停在 5 级。到任意公会大厅接取执照任务。'),
    ('Quick Craft', 'ประดิษฐ์ด่วน', '快速制作'), ('Quick Craft or Timing Box', 'ประดิษฐ์ด่วน หรือ กล่องจังหวะ', '快速制作或计时框'), ('Timing Box', 'กล่องจังหวะ', '计时框'),
    ('Quick Craft (Mastery)', 'ประดิษฐ์ด่วน (ความชำนาญ)', '快速制作（精通）'), ('needs the license', 'ต้องมีใบอนุญาต', '需要执照'), ('needs Lv {0}', 'ต้องเลเวล {0}', '需要 {0} 级'), ('you have one', 'คุณมีแล้ว', '你已经有了'),
    ('Craft {0}', 'ประดิษฐ์ {0}', None), ('Recipe Lv {0} · difficulty {1}.', 'สูตรเลเวล {0} · ความยาก {1}', '配方等级 {0} · 难度 {1}。'),
    ('A failed craft loses half the materials.', 'ถ้าประดิษฐ์ล้มเหลวจะเสียวัตถุดิบครึ่งหนึ่ง', '制作失败会损失一半材料。'),
    ('Quick Craft · {0}%', 'ประดิษฐ์ด่วน · {0}%', '快速制作 · {0}%'), ('A percentage roll.', 'สุ่มตามเปอร์เซ็นต์', '按百分比判定。'),
    ('Your Mastery is high enough to skip the Timing Box.', 'ความชำนาญของคุณสูงพอที่จะข้ามกล่องจังหวะ', '你的精通足够高，可以跳过计时框。'),
    ('Stop the marker in the box.', 'หยุดตัวชี้ในกรอบ', '把指针停在框内。'), ('Try for High Grade', 'ลุ้นเกรดสูง', '挑战高品质'),
    ('Always a Timing Box. A Perfect stop adds +25% to the High Grade chance. High Grade sells for 1.5×.', 'ใช้กล่องจังหวะเสมอ ถ้าหยุดได้สมบูรณ์แบบ โอกาสได้เกรดสูง +25% ของเกรดสูงขายได้ 1.5 เท่า', '总是使用计时框。停在“完美”处，高品质几率 +25%。高品质可卖 1.5 倍价钱。'),
    ('Always a Timing Box. A Perfect stop adds +25% to the High Grade chance. High Grade makes two.', 'ใช้กล่องจังหวะเสมอ ถ้าหยุดได้สมบูรณ์แบบ โอกาสได้เกรดสูง +25% ของเกรดสูงจะได้สองชิ้น', '总是使用计时框。停在“完美”处，高品质几率 +25%。高品质会做出两份。'),
    ('The craft fails', 'ประดิษฐ์ล้มเหลว', '制作失败'), ('Half the materials are lost:', 'เสียวัตถุดิบครึ่งหนึ่ง:', '损失了一半材料：'),
    ('Tap to stop the marker in the box. The bright middle is Perfect.', 'แตะเพื่อหยุดตัวชี้ในกรอบ ตรงกลางที่สว่างคือสมบูรณ์แบบ', '点击，让指针停在框内。中间的亮处是“完美”。'),
    ('Perfect!', 'สมบูรณ์แบบ!', '完美！'), ('In the box.', 'อยู่ในกรอบ', '在框内。'), ('Missed.', 'พลาด', '没停中。'),
    ('Market', 'ตลาด', '市场'), ('Market tax {0}%. High Grade (✨) sells for 1.5×.', 'ภาษีตลาด {0}% ของเกรดสูง (✨) ขายได้ 1.5 เท่า', '市场税 {0}%。高品质（✨）可卖 1.5 倍价钱。'),
    ('Market tax {0}%. High Grade (✨) sells for 1.5×. The market is flooded with your goods: buyers pay half until you earn more from fighting.', 'ภาษีตลาด {0}% ของเกรดสูง (✨) ขายได้ 1.5 เท่า ตลาดเต็มไปด้วยสินค้าของคุณ ผู้ซื้อจะจ่ายครึ่งราคาจนกว่าคุณจะหาเงินจากการต่อสู้ได้มากกว่านี้', '市场税 {0}%。高品质（✨）可卖 1.5 倍价钱。市场上你的货物太多了：在你从战斗中赚到更多钱之前，买家只付一半价钱。'),
    ('Sell one for {0}', 'ขายหนึ่งชิ้นได้ {0}', '卖一件得 {0}'),
    # gathering
    ('Fine', 'ชั้นดี', '精品'), ('Quantity', 'จำนวนมาก', '数量'), ('{0} common', 'ธรรมดา {0} ชิ้น', '{0} 个普通'),
    ('One rare material, for the better recipes.', 'วัตถุดิบหายากหนึ่งชิ้น สำหรับสูตรที่ดีกว่า', '一份稀有材料，用于更好的配方。'),
    ('Needs the {0} Guild License (any Guild Hall).', 'ต้องมีใบอนุญาตกิลด์{0} (หอกิลด์ทุกแห่ง)', '需要{0}的公会执照（任意公会大厅）。'),
    ('A rich Resource Node. Gather here instead of exploring the hex? {0} uses left.', 'จุดทรัพยากรชั้นดี เก็บของที่นี่แทนการสำรวจช่องไหม? เหลือ {0} ครั้ง', '丰富的资源点。在这里采集，代替探索这个格子？还剩 {0} 次。'),
    ('A rich Resource Node. Gather here instead of exploring the hex? {0} use left.', 'จุดทรัพยากรชั้นดี เก็บของที่นี่แทนการสำรวจช่องไหม? เหลือ {0} ครั้ง', '丰富的资源点。在这里采集，代替探索这个格子？还剩 {0} 次。'),
    ('Gather here? {0} uses left.', 'เก็บของที่นี่ไหม? เหลือ {0} ครั้ง', '在这里采集？还剩 {0} 次。'), ('Explore the hex instead', 'สำรวจช่องแทน', '改为探索这个格子'),
    # Guild Hall and licenses
    ('Guild Licenses', 'ใบอนุญาตกิลด์', '公会执照'), ('Job', 'อาชีพ', None), ('Level', 'เลเวล', '等级'), ('Rank', 'ยศ', '段位'), ('License', 'ใบอนุญาต', '执照'),
    ('A license quest is short and free; you can have one at a time. Without a license a job stops at Lv 5 and makes only basic recipes. Ranks: Novice (Lv 1) → Adept (Lv 10) → Expert (Lv 20) → Master (Lv 30) → Grandmaster (Lv 40).',
     'เควสต์ใบอนุญาตสั้นและฟรี รับได้ทีละเควสต์ ถ้าไม่มีใบอนุญาต อาชีพจะหยุดที่เลเวล 5 และทำได้แค่สูตรพื้นฐาน ยศ: มือใหม่ (เลเวล 1) → ชำนาญ (เลเวล 10) → ผู้เชี่ยวชาญ (เลเวล 20) → ปรมาจารย์ (เลเวล 30) → ยอดปรมาจารย์ (เลเวล 40)',
     '执照任务很短，而且免费；一次只能接一个。没有执照的职业最高只能到 5 级，只能做基础配方。段位：新手（1 级）→ 熟练（10 级）→ 专家（20 级）→ 大师（30 级）→ 宗师（40 级）。'),
    ('Current quest:', 'เควสต์ปัจจุบัน:', '当前任务：'), ('Drop the current quest', 'ยกเลิกเควสต์ปัจจุบัน', '放弃当前任务'), ('{0} license quest', 'เควสต์ใบอนุญาต{0}', '{0}执照任务'),
    ('Plain or Forest', 'ที่ราบหรือป่า', '平原或森林'),
    ('gather {0} times as a {1} ({2}, or a Resource Node)', 'เก็บวัตถุดิบ {0} ครั้งในฐานะ{1} ({2} หรือจุดทรัพยากร)', '以{1}身份采集 {0} 次（{2}，或资源点）'),
    ('gather {0} times as a {1} ({2}, or a Resource Node) ({3}/{4}).', 'เก็บวัตถุดิบ {0} ครั้งในฐานะ{1} ({2} หรือจุดทรัพยากร) ({3}/{4})', '以{1}身份采集 {0} 次（{2}，或资源点）（{3}/{4}）。'),
    ('craft {0} recipes as a {1} (any Workshop)', 'ประดิษฐ์ {0} สูตรในฐานะ{1} (โรงช่างทุกแห่ง)', '以{1}身份制作 {0} 个配方（任意工坊）'),
    ('craft {0} recipes as an {1} (any Workshop)', 'ประดิษฐ์ {0} สูตรในฐานะ{1} (โรงช่างทุกแห่ง)', '以{1}身份制作 {0} 个配方（任意工坊）'),
    ('craft {0} recipes as a {1} (any Workshop) ({2}/{3}).', 'ประดิษฐ์ {0} สูตรในฐานะ{1} (โรงช่างทุกแห่ง) ({2}/{3})', '以{1}身份制作 {0} 个配方（任意工坊）（{2}/{3}）。'),
    ('craft {0} recipes as an {1} (any Workshop) ({2}/{3}).', 'ประดิษฐ์ {0} สูตรในฐานะ{1} (โรงช่างทุกแห่ง) ({2}/{3})', '以{1}身份制作 {0} 个配方（任意工坊）（{2}/{3}）。'),
    ('{0} license quest: {1}/{2}', 'เควสต์ใบอนุญาต{0}: {1}/{2}', '{0}执照任务：{1}/{2}'),
    ('Life-job levels, ranks and Guild License quests.', 'เลเวลอาชีพเสริม ยศ และเควสต์ใบอนุญาตกิลด์', '生活职业等级、段位和公会执照任务。'),
    ('Craft with your life jobs, sell goods, repair gear, take a paid commission.', 'ประดิษฐ์ด้วยอาชีพเสริม ขายสินค้า ซ่อมอุปกรณ์ และรับงานจ้าง', '用生活职业制作、出售货物、修理装备、接取有偿委托。'),
    # special hexes
    ('A fire, a bedroll and a quiet night. +{0} HP, Toll +5.', 'กองไฟ ที่นอน และค่ำคืนอันเงียบสงบ พลังชีวิต +{0} สติ +5', '一堆篝火、一卷铺盖、一个安静的夜晚。生命 +{0}，理智 +5。'),
    ('The box clicks open', 'กล่องเปิดออกดังกริ๊ก', '宝盒咔嗒一声打开了'), ('A spell scroll: {0}. {1}', 'ม้วนคาถา: {0} {1}', '一张法术卷轴：{0}。{1}'),
    ('A warm glow: {0} up for {1} turns.', 'แสงอุ่น ๆ: {0} เพิ่มขึ้น {1} ตา', '一阵暖光：{0} 提升，持续 {1} 回合。'),
    ('A locked chest', 'หีบที่ถูกล็อก', None),
    ('Iron bands and a heavy lock. You need a Lock pick (the Item Shop sells them, and a Blacksmith can make one).', 'แถบเหล็กและกุญแจหนัก คุณต้องใช้ที่สะเดาะกุญแจ (ร้านไอเทมมีขาย และช่างตีเหล็กทำได้)', '铁箍和一把沉重的锁。你需要开锁器（道具店有卖，铁匠也能打造）。'),
    ('Use your Lock pick?', 'ใช้ที่สะเดาะกุญแจไหม?', '使用开锁器？'), ('The lock pick breaks either way. Locked chests hold more than ordinary ones.', 'ที่สะเดาะกุญแจจะหักไม่ว่ายังไง หีบที่ถูกล็อกมีของมากกว่าหีบธรรมดา', '无论如何开锁器都会断。上锁的宝箱比普通宝箱装得更多。'),
    ('Pick the lock', 'สะเดาะกุญแจ', '撬锁'), ('Leave it', 'ปล่อยไว้', '不管它'), ('Inside: {0} and a {1}.', 'ข้างในมี {0} และ{1}', '里面有：{0}和一个{1}。'),
    ('{0}, Lair Boss', '{0} บอสประจำรัง', '{0}（巢穴首领）'), ('Low', 'ต่ำ', '低'), ('Mid', 'กลาง', '中'), ('High', 'สูง', '高'),
    ('Tank', 'แทงก์', '坦克'), ('Bruiser', 'นักบู๊', '重击者'), ('Mage', 'จอมเวท', '法师'), ('Skirmisher', 'นักจู่โจม', '游击者'), ('Balanced', 'สมดุล', '均衡'),
    ('A {0} of the {1} tier (Lv {2}). HP {3}, ATK {4}, DEF {5}. Win for a double reward and +2 Renown.', '{0} ระดับ{1} (เลเวล {2}) พลังชีวิต {3} โจมตี {4} ป้องกัน {5} ชนะแล้วได้รางวัลสองเท่าและชื่อเสียง +2', '{1}级的{0}（等级 {2}）。生命 {3}，攻击 {4}，防御 {5}。获胜可得双倍奖励和 +2 声望。'),
    ("Bones and cold ashes. The lair's master returns in {0} rounds.", 'มีแต่กระดูกและเถ้าเย็นชืด เจ้าของรังจะกลับมาในอีก {0} รอบ', '只剩白骨和冷灰。巢穴的主人 {0} 回合后回来。'),
    ("Bones and cold ashes. The lair's master returns in {0} round.", 'มีแต่กระดูกและเถ้าเย็นชืด เจ้าของรังจะกลับมาในอีก {0} รอบ', '只剩白骨和冷灰。巢穴的主人 {0} 回合后回来。'),
    ('The lair boss rises from its bones.', 'บอสประจำรังลุกขึ้นจากกองกระดูก', '巢穴首领从白骨堆中站了起来。'),
    ('Fight', 'สู้', None), ('Back away', 'ถอยออกมา', None), ('Back', 'กลับ', None), ('Leave', 'ออกไป', None),
    ('A gate of humming light', 'ประตูแสงที่ส่งเสียงหึ่ง', '一道嗡嗡作响的光之门'),
    ('It leads to the other portal, {0} hexes away, on the edge of the dungeon.', 'มันพาไปยังประตูมิติอีกบาน ห่างไป {0} ช่อง ตรงขอบดันเจียน', '它通往 {0} 格外的另一个传送门，就在地牢边缘。'),
    ('It leads to the other portal, {0} hexes away.', 'มันพาไปยังประตูมิติอีกบาน ห่างไป {0} ช่อง', '它通往 {0} 格外的另一个传送门。'),
    ('Step through', 'ก้าวผ่านไป', '穿过去'), ('Stay here', 'อยู่ที่นี่', '留在这里'),
    ('{0} Your {1} is worn out and gives nothing. Repair it at a Workshop.', '{0} {1} ของคุณสึกหรอจนไม่ให้ค่าสถานะแล้ว ซ่อมได้ที่โรงช่าง', '{0} 你的{1}已经磨损殆尽，不再提供属性。到工坊修理吧。'),
    ('{0} Sign in from the main menu to collect and wear skins.', '{0} เข้าสู่ระบบจากเมนูหลักเพื่อสะสมและสวมสกิน', '{0} 在主菜单登录，即可收集和穿戴皮肤。'),
    ('Wardrobe: change your skin', 'ตู้เสื้อผ้า: เปลี่ยนสกิน', '衣橱：更换皮肤'), ('Life jobs, materials and goods', 'อาชีพเสริม วัตถุดิบ และสินค้า', '生活职业、材料和货物'),
    ('A normal hit. Stop the timing bar in the box for a Critical.', 'โจมตีปกติ หยุดแถบจังหวะในกรอบเพื่อคริติคอล', '普通攻击。让计时条停在框内即可打出会心一击。'),
    # the main sheet (Thai had these in English)
    ('Renown', 'ชื่อเสียง', None), ('+{0} Renown', 'ชื่อเสียง +{0}', None), ('Toll +{0}', 'สติ +{0}', None), ('Toll -{0}', 'สติ -{0}', None), ('Toll −{0}', 'สติ −{0}', None), ('Job Lv {0}', 'เลเวลอาชีพ {0}', None), ('Your mind is clear.', 'จิตใจของคุณแจ่มใส', '你的头脑很清醒。'),
    ('The most Renown wins the Crown. You have {0} from deeds and {1} from coins.', 'ผู้มีชื่อเสียงมากที่สุดได้มงกุฎ คุณมี {0} จากวีรกรรม และ {1} จากเหรียญ', None),
    ('1st', 'อันดับ 1', None), ('2nd', 'อันดับ 2', None), ('3rd', 'อันดับ 3', None), ('4th', 'อันดับ 4', None), ('5th', 'อันดับ 5', None), ('leading by {0}', 'นำอยู่ {0}', None),
    ('Base', 'เลเวล', None), ('Townsfolk ({0})', 'ชาวเมือง ({0})', None),
    ('Autumn', 'ใบไม้ร่วง', None), ('Winter', 'ฤดูหนาว', None), ('Spring', 'ใบไม้ผลิ', None), ('Summer', 'ฤดูร้อน', None), ('Dawn', 'รุ่งอรุณ', None), ('Day', 'กลางวัน', None), ('Dusk', 'พลบค่ำ', None), ('Night', 'กลางคืน', None),
    ('Storm the palace', 'บุกพระราชวัง', None), ('Free a town', 'ปลดปล่อยเมือง', None), ('Beat Cadenza', 'ชนะคาเดนซา', None), ('beat Cadenza', 'ชนะคาเดนซา', None), ('Clear the Labyrinth', 'พิชิตเขาวงกต', None),
    ('Finish a quest', 'ทำเควสต์สำเร็จ', None), ('Win a challenge vs a player', 'ชนะการท้าดวลกับผู้เล่น', None), ('Every 1,000 coins held', 'ทุก 1,000 เหรียญที่ถือไว้', None),
    ('freed {0}', 'ปลดปล่อย{0}', '解放了{0}'),
    ('Seaside Village', 'หมู่บ้านริมทะเล', None), ('Checkpoint Town', 'เมืองด่านตรวจ', None), ('Refugee Town', 'เมืองผู้ลี้ภัย', None), ('Market Town', 'เมืองตลาด', None),
    ('Bell Town', 'เมืองระฆัง', None), ('Ruin Town', 'เมืองซากปรักหักพัง', None), ('Restored Town', 'เมืองที่ฟื้นฟู', None), ('Far Town', 'เมืองไกลโพ้น', None),
    # the classes' skills and passives (shown on your sheet and in battle)
    ('Second Wind', 'ลมหายใจที่สอง', None), ('Heal 25% of max HP.', 'ฟื้นพลังชีวิต 25% ของพลังชีวิตสูงสุด', None), ('Hope', 'ความหวัง', None),
    ('Once per battle, when HP falls below 30%: ATK, DEF, INT and SPD +10% until the end of your next turn.', 'ครั้งเดียวต่อการต่อสู้ เมื่อพลังชีวิตต่ำกว่า 30%: โจมตี ป้องกัน เวท และความเร็ว +10% จนจบตาถัดไปของคุณ', '每场战斗一次，生命低于 30% 时：攻击、防御、智力和速度 +10%，持续到你的下个回合结束。'),
    ('The starting class. Fights bare-handed.', 'อาชีพเริ่มต้น ต่อสู้ด้วยมือเปล่า', None), ('Bare hands', 'มือเปล่า', None),
    ('Slip Away', 'หลบหนี', None), ('Escape from the fight, with no Toll cost. You are Surrendered (no one can challenge you) until your next turn.', 'หนีออกจากการต่อสู้โดยไม่เสียสติ คุณจะอยู่ในสถานะยอมแพ้ (ไม่มีใครท้าดวลได้) จนถึงตาถัดไป', '脱离战斗，不消耗理智。直到你的下个回合，你处于投降状态（没人能挑战你）。'),
    ('Counter Instinct', 'สัญชาตญาณสวนกลับ', '反击本能'), ('After a successful Counter, SPD +20% until the end of your next turn.', 'หลังสวนกลับสำเร็จ ความเร็ว +20% จนจบตาถัดไปของคุณ', '反击成功后，速度 +20%，持续到你的下个回合结束。'),
    ('Close-quarters fighter.', 'นักสู้ระยะประชิด', '近身格斗者。'), ('Fists', 'กำปั้น', '拳头'),
    ('Power Charge', 'ชาร์จพลัง', None), ('ATK ×1.5 until you attack or the fight ends. Stacks.', 'โจมตี ×1.5 จนกว่าคุณจะโจมตีหรือการต่อสู้จบ ซ้อนได้', '攻击 ×1.5，直到你出手攻击或战斗结束。可叠加。'),
    ('Battle Ready', 'พร้อมรบ', '整装待战'), ('On the map, use 1 item and 1 field spell in the same turn.', 'บนแผนที่ ใช้ไอเทม 1 ชิ้นและเวทภาคสนาม 1 ครั้งในตาเดียวกันได้', '在地图上，同一回合可使用 1 件道具和 1 个场地魔法。'),
    ('Physical front line.', 'แนวหน้าสายกายภาพ', None), ('Feather Foot', 'เท้าขนนก', None),
    ('SPD ×1.5 (harder to hit) until you attack or the fight ends. Stacks.', 'ความเร็ว ×1.5 (โดนตีได้ยากขึ้น) จนกว่าคุณจะโจมตีหรือการต่อสู้จบ ซ้อนได้', None),
    ('Precise Strike', 'การโจมตีแม่นยำ', '精准打击'), ('Critical hits deal +25% more damage.', 'คริติคอลแรงขึ้นอีก 25%', '会心一击的伤害再提高 25%。'), ('Fast fighter.', 'นักสู้ความเร็วสูง', None),
    ('Encore', 'อังกอร์', '安可'), ('ATK and SPD +25% for 2 turns. Below half HP it heals 15% of max HP instead.', 'โจมตีและความเร็ว +25% เป็นเวลา 2 ตา ถ้าพลังชีวิตต่ำกว่าครึ่ง จะฟื้นพลังชีวิต 15% ของสูงสุดแทน', '攻击和速度 +25%，持续 2 回合。生命低于一半时改为恢复 15% 最大生命。'),
    ('Inspiration', 'แรงบันดาลใจ', '灵感'), ('Once per battle, when HP falls below 50%: ATK, DEF, INT and SPD +10% for 2 turns.', 'ครั้งเดียวต่อการต่อสู้ เมื่อพลังชีวิตต่ำกว่า 50%: โจมตี ป้องกัน เวท และความเร็ว +10% เป็นเวลา 2 ตา', '每场战斗一次，生命低于 50% 时：攻击、防御、智力和速度 +10%，持续 2 回合。'),
    ('Performer and support.', 'นักแสดงและสายสนับสนุน', '表演者与辅助。'),
    ('Arrow Shower', 'ห่าธนู', '箭雨'), ("The foe loses half its current HP at the start of its next 3 turns. Can't be cured.", 'ศัตรูเสียพลังชีวิตครึ่งหนึ่งของที่เหลือ ตอนเริ่มตาของมันอีก 3 ตา รักษาไม่ได้', None),
    ('Keen Eye', 'สายตาเฉียบคม', None), ('The Critical box is 1.5× wider.', 'กรอบคริติคอลกว้างขึ้น 1.5 เท่า', None), ('Ranged fighter.', 'นักสู้ระยะไกล', None),
    ('Rejuvenation', 'ฟื้นฟูชีวิต', None), ('Heal all HP.', 'ฟื้นพลังชีวิตทั้งหมด', None), ('Auto-Recovery', 'ฟื้นฟูอัตโนมัติ', None),
    ('Recover 2 × Base Lv HP at the start of every turn, before damage over time.', 'ฟื้นพลังชีวิต 2 × เลเวลหลัก ตอนเริ่มทุกตา ก่อนความเสียหายต่อเนื่อง', None),
    ('Healer.', 'ผู้รักษา', None), ('One-handed magic staff', 'คทาเวทมือเดียว', None),
    ('Mind Concentration', 'สมาธิจิต', None), ('MAG ×1.5 on your next attack spell. Stacks.', 'พลังเวท ×1.5 สำหรับเวทโจมตีครั้งถัดไป ซ้อนได้', '下一次攻击法术的魔力 ×1.5。可叠加。'),
    ('Multi-cast', 'ร่ายซ้อน', None), ('On the map, cast 2 field spells in one turn.', 'บนแผนที่ ร่ายเวทภาคสนาม 2 ครั้งในตาเดียว', None), ('Magic.', 'สายเวท', None),
    ('Blood Frenzy', 'คลั่งโลหิต', '血之狂热'), ('Spend 20% of max HP: ATK +50% for the rest of the fight. Repeatable.', 'ใช้พลังชีวิต 20% ของสูงสุด: โจมตี +50% จนจบการต่อสู้ ใช้ซ้ำได้', '消耗 20% 最大生命：本场战斗剩余时间攻击 +50%。可重复使用。'),
    ('Rage', 'โทสะ', '狂怒'), ('Below 20% HP, ATK, DEF, INT and SPD are ×1.5.', 'เมื่อพลังชีวิตต่ำกว่า 20% โจมตี ป้องกัน เวท และความเร็ว ×1.5', None), ('Reckless front line.', 'แนวหน้าบ้าบิ่น', '鲁莽的前锋。'),
    ('Dark Bargain', 'ข้อตกลงมืด', '黑暗交易'), ('A dark spell at INT ×1.5 that also restores 10% of max HP.', 'เวทมืดแรงเวท ×1.5 และฟื้นพลังชีวิต 10% ของสูงสุดด้วย', '以智力 ×1.5 施放的黑暗法术，并恢复 10% 最大生命。'),
    ('Soul Pact', 'พันธะวิญญาณ', '灵魂契约'), ('15% of your spells echo with a weaker second hit.', '15% ของเวทที่คุณร่ายจะสะท้อนเป็นการโจมตีครั้งที่สองที่อ่อนกว่า', '你的法术有 15% 几率回响出一次较弱的第二击。'), ('Dark magic.', 'เวทมืด', '黑暗魔法。'),
    ('Elemental Surge', 'ธาตุทะลัก', '元素涌动'), ('An elemental blast at MAG ×1.75.', 'ระเบิดธาตุแรงเวท ×1.75', '魔力 ×1.75 的元素爆发。'),
    ('Wild Magic', 'เวทป่าเถื่อน', '狂野魔法'), ('25% of your successful spells also heal 8% of max HP.', '25% ของเวทที่สำเร็จจะฟื้นพลังชีวิต 8% ของสูงสุดด้วย', '成功施放的法术有 25% 几率同时恢复 8% 最大生命。'), ('Elemental magic.', 'เวทธาตุ', '元素魔法。'),
    ('Adamant', 'ไม่หวั่นไหว', '坚不可摧'), ('Block Attacks, Strikes and Counters for 2–3 turns. Magic still gets through.', 'กันการโจมตี Strike และการสวนกลับได้ 2–3 ตา เวทยังทะลุได้', '在 2–3 回合内挡下攻击、重击和反击。魔法仍会穿透。'),
    ('Guardian Aura', 'ออร่าผู้พิทักษ์', '守护灵光'), ('Once per battle, when HP falls below 50%: damage taken −20% for 2 turns.', 'ครั้งเดียวต่อการต่อสู้ เมื่อพลังชีวิตต่ำกว่า 50%: ความเสียหายที่ได้รับ −20% เป็นเวลา 2 ตา', '每场战斗一次，生命低于 50% 时：受到的伤害 −20%，持续 2 回合。'), ('Protector.', 'ผู้ปกป้อง', '守护者。'),
    ('Verdant Growth', 'พฤกษางอกงาม', '翠绿生长'), ('Heal 10% of max HP a turn for 3 turns. Above 70% HP it slows the foe instead (SPD −30% for 2 turns).', 'ฟื้นพลังชีวิต 10% ของสูงสุดทุกตาเป็นเวลา 3 ตา ถ้าพลังชีวิตมากกว่า 70% จะทำให้ศัตรูช้าลงแทน (ความเร็ว −30% เป็นเวลา 2 ตา)', '3 回合内每回合恢复 10% 最大生命。生命高于 70% 时改为让敌人减速（速度 −30%，持续 2 回合）。'),
    ("Nature's Bond", 'พันธะธรรมชาติ', '自然之契'), ('After gathering or chewing a herb sprig, INT or SPD +10% for 2 turns.', 'หลังเก็บวัตถุดิบหรือเคี้ยวกิ่งสมุนไพร เวทหรือความเร็ว +10% เป็นเวลา 2 ตา', '采集或嚼食香草后，智力或速度 +10%，持续 2 回合。'), ('Nature magic.', 'เวทธรรมชาติ', '自然魔法。'),
    ('Electric Current', 'กระแสไฟฟ้า', None), ("A shock that deals damage, then lowers the foe's DEF or stuns it (it loses its next turn).", 'ช็อตสร้างความเสียหาย แล้วลดป้องกันของศัตรู หรือทำให้มันมึน (เสียตาถัดไป)', '一次电击，造成伤害，然后降低敌人的防御或使其眩晕（失去下一回合）。'),
    ('Tinkerer', 'นักประดิษฐ์', None), ('On the map, use 2 items in one turn.', 'บนแผนที่ ใช้ไอเทม 2 ชิ้นในตาเดียว', None), ('Devices.', 'อุปกรณ์กลไก', None), ('Hammer', 'ค้อน', None),
    ('· {0}', '· {0}', '· {0}'), ('Lv {0}/{1}', 'เลเวล {0}/{1}', None), ('Sunscorch Oasis', 'โอเอซิสสุริยะแผดเผา', None),
    # the chronicle (Chinese translates it; Thai keeps the chronicle in English like before)
    ('{0} ({1}) gathers {2}.', None, '{0}（{1}）采集到了{2}。'), ('{0} ({1}) crafts {2}.', None, '{0}（{1}）制作了{2}。'),
    ("{0}'s {1} fails. Half the materials are lost.", None, '{0}制作{1}失败，损失了一半材料。'), ('{0} reaches {1} Lv {2}.', None, '{0}的{1}升到了 {2} 级。'),
    ('📜 {0} earns the {1} Guild License.', None, '📜 {0}获得了{1}公会执照。'), ('{0} takes the {1} license quest.', None, '{0}接取了{1}执照任务。'),
    ('{0} stops in the {1} and is Poisoned.', None, '{0}停在{1}，中毒了。'), ('{0} stops in the {1} and is Burned.', None, '{0}停在{1}，被灼伤了。'),
    ('{0} sinks into the Snow: the next roll is {1} shorter.', None, '{0}陷进了雪地：下次掷骰少 {1} 格。'), ('{0} is still wading out of the Snow (−{1}).', None, '{0}还在雪地里跋涉（−{1}）。'),
    ('{0} rests at a camp (+{1} HP, Toll +5).', None, '{0}在营地休息（生命 +{1}，理智 +5）。'), ('{0} opens a Magic Loot Box.', None, '{0}打开了一个魔法宝盒。'),
    ('{0} steps through a portal.', None, '{0}穿过了传送门。'), ('{0} finds a quiet spot.', None, '{0}找到了一处安静的地方。'), ('{0} has nowhere to go.', None, '{0}无处可去。'),
    ("{0}'s {1} is worn out.", None, '{0}的{1}磨损殆尽了。'), ('{0} pays {1} to repair their gear.', None, '{0}花了 {1} 修理装备。'), ('sold a {0}', None, '卖出{0}'),
    ('{0} finds a Locked Chest but has no Lock pick.', None, '{0}找到了一个上锁的宝箱，但没有开锁器。'), ('The Boss Lair is empty. Its master returns in {0} rounds.', None, '首领巢穴空无一物。它的主人 {0} 回合后回来。'),
    ('{0} meets a {1} in the {2}.', None, '{0}在{2}遇到了{1}。'), ('{0} steps on {1}.', None, None),
]

# ---------------------------------------------------------------- 1. a few sentences that markup split into pieces, rewritten so they translate whole
rep("const licText = (job) => (LIFE_JOBS[job].kind === 'gather' ? `gather ${LIFE.licenseGoal.gather} times as a ${LIFE_JOBS[job].name} (${LIFE_JOBS[job].where}, or a Resource Node)` : `craft ${LIFE.licenseGoal.craft} recipes as a ${LIFE_JOBS[job].name} (any Workshop)`);",
    "const aJob = (job) => `${/^[AEIOU]/.test(LIFE_JOBS[job].name) ? 'an' : 'a'} ${LIFE_JOBS[job].name}`;\nconst licText = (job) => (LIFE_JOBS[job].kind === 'gather' ? `gather ${LIFE.licenseGoal.gather} times as ${aJob(job)} (${LIFE_JOBS[job].where}, or a Resource Node)` : `craft ${LIFE.licenseGoal.craft} recipes as ${aJob(job)} (any Workshop)`);")
rep("<p>Tap to stop the marker in the <b>box</b>. The bright middle is <b>Perfect</b>.</p>", "<p>Tap to stop the marker in the box. The bright middle is Perfect.</p>")
rep("if (isMe(x)) toastMsg(`🔧 Your <b>${nm}</b> is worn out and gives nothing. Repair it at a Workshop.`);", "if (isMe(x)) { toastMsg(`🔧 Your ${nm} is worn out and gives nothing. Repair it at a Workshop.`); tip('wear', true); }")
rep("text = `A spell scroll: <b>${SPELLS[id].name}</b>. ${SPELLS[id].text}`;", "text = `A spell scroll: ${SPELLS[id].name}. ${SPELLS[id].text}`;")
rep("      body: `<p class=\"hint\">Recipe Lv ${r.lv} · difficulty ${difficulty(r)} · ${needText(r.need)}. A failed craft loses half the materials.</p>`,",
    "      body: `<p class=\"hint\">Recipe Lv ${r.lv} · difficulty ${difficulty(r)}.</p><p class=\"hint\">${needText(r.need)}</p><p class=\"hint\">A failed craft loses half the materials.</p>`,")
rep("    if (p.human) await tell('The craft fails', `You lose ${needText(lost)}.`, J.name);", "    if (p.human) await tell('The craft fails', `Half the materials are lost: ${needText(lost)}`, J.name);")
rep("if (++q.have < q.need) { if (isMe(p)) toastMsg(`📜 ${LIFE_JOBS[job].name} license quest: ${q.have}/${q.need}`); return; }",
    "if (++q.have < q.need) { if (isMe(p)) toastMsg(`📜 ${LIFE_JOBS[job].name} license quest: ${q.have}/${q.need}`); return; } // (translated whole)")
# tutorial triggers for the new things
rep("  log(`<b>${esc(p.name)}</b> (${LIFE_JOBS[K.job].name}) gathers ${got.map(matName).join(', ')}.`);\n",
    "  log(`<b>${esc(p.name)}</b> (${LIFE_JOBS[K.job].name}) gathers ${got.map(matName).join(', ')}.`);\n  if (isMe(p)) tip('gather', true);\n")
rep("  const foe = { ...other, items: other.items.slice(), kind: 'pvp', seat: S.players.indexOf(other) };\n",
    "  const foe = { ...other, items: other.items.slice(), kind: 'pvp', seat: S.players.indexOf(other) };\n  if (isMe(human)) await tip('pvp', true);\n")
rep("async function tip(key, force = false) {\n", "async function tip(key, force = false) {\n  if (key === 'space-plaza') key = 'space-capital'; // Crownhold's 19 hexes share one tip\n")
rep("    const th = LANG === 'th';\n    c.innerHTML = `<p class=\"kicker\">${th ? 'บทสอน' : 'Tutorial'}</p><h4>${title}</h4><p>${html}</p><div class=\"row\"><button type=\"button\" class=\"primary\" data-ok>${th ? 'เข้าใจแล้ว' : 'Got it'}</button><button type=\"button\" data-end>${th ? 'จบบทสอน' : 'End tutorial'}</button></div>`;",
    "    const L3 = (en, th, zh) => (LANG === 'th' ? th : LANG === 'zh' ? zh : en);\n    c.innerHTML = `<p class=\"kicker\">${L3('Tutorial', 'บทสอน', '教程')}</p><h4>${title}</h4><p>${html}</p><div class=\"row\"><button type=\"button\" class=\"primary\" data-ok>${L3('Got it', 'เข้าใจแล้ว', '明白了')}</button><button type=\"button\" data-end>${L3('End tutorial', 'จบบทสอน', '结束教程')}</button></div>`;")

rep("      g.fillStyle = color; g.fillText(text, 256, 49, 458);\n    });\n    const s = new T.Sprite(new T.SpriteMaterial({ map: t, transparent: true, depthWrite: false, fog: false }));\n    s.scale.set(170, 32, 1);",
    "      g.fillStyle = color; g.fillText(text, 256, 49, 458);\n    });\n    const s = new T.Sprite(new T.SpriteMaterial({ map: t, transparent: true, depthWrite: false, fog: false }));\n    s.scale.set(170, 32, 1);")
rep("  function labelSprite(text, size = 26, color = '#f2ebdd') {\n", "  function labelSprite(text, size = 26, color = '#f2ebdd') {\n    if (LANG !== 'en') text = trText(text) || text; // map labels in the player's language\n")
# ---------------------------------------------------------------- 2. the tutorial tips, in English and Thai (Chinese: zh_runtime.js below)
TIPS_EN = {
    'sheet': ['Your character', "<b>HP</b> is your health in battle. <b>Toll</b> is your sanity: below 0 you start borrowing, and too far down you become Fallen. <b>Coins</b> buy things and win the game. Your perk is the ✦ line under your name. <b>Tap your portrait</b> to change your skin in the Wardrobe.", '#sheet'],
    'villains': ['Roaming villains', "Three monsters with a pink glow wander the map, one hex after every turn. <b>Stop on one and you must fight it</b>, and you can't walk through them. Beating one pays well; it comes back a few rounds later."],
    'roll': ['Your turn', 'Press <b>Roll and move</b>. The die gives you up to that many hexes to walk, in any direction. <b>Only the hex you stop on does something</b>, so pick where you want to end up.', '#rollBtn'],
    'fork': ['Choose where to go', 'The <b>glowing hexes</b> are the ones you can reach; the rest of the map dims. Walking into <b>Water</b> costs 2, and <b>Deep Water</b> is blocked. <b>Tap a hex</b> to walk there.'],
    'space-battle': ['The wilds', 'Open land. Stopping here rolls an encounter: a monster (45%), an event or a traveller (35%), a trap (15%) or nothing (5%). The land matters: <b>Poison Marsh</b> poisons you, <b>Lava</b> burns you, <b>Snow</b> makes your next roll 2 shorter, and <b>Dungeon Floor</b> has stronger monsters. On Plain, Forest, Highland or Water you may also gather a material.'],
    'space-town': ['A town', 'A town is 7 hexes: the <b>square</b> in the middle and six around it (Item Shop, Equipment Shop, Magic Shop, <b>Workshop</b>, <b>Guild Hall</b> and Hotel). The <b>Town Guardian</b> holds the square: beat it and the town is yours. It pays you every round, and others who stop on your square pay a fee or gamble it on Rock-Paper-Scissors. Town hexes are safe: no fights.'],
    'space-capital': ['Crownhold', 'The safe capital, 19 hexes in the middle of the map. Stop anywhere on it to use the Merchant, Workshop, <b>Guild Hall</b>, Tavern, Chapel (Toll) and Bank. <b>Storm the palace</b> here to start the chapter.'],
    'space-chest': ['Treasure Chest', 'Free coins. <b>Locked Chests</b> are separate hexes with more inside, and need a Lock pick.'],
    'space-workshop': ['Workshop', 'Craft with your <b>8 crafting jobs</b>, sell the goods you make (12% market tax; High Grade sells for 1.5×), and <b>repair</b> gear that fights have worn out. Easy recipes are a quick percentage roll; harder ones use the <b>Timing Box</b>: stop the marker in the box, and the bright middle (<b>Perfect</b>) raises the High Grade chance. A failed craft loses half the materials.'],
    'space-guild': ['Guild Hall', 'Your <b>11 life jobs</b> level up on their own. Take a free <b>Guild License</b> quest here (one at a time): without a license a job stops at Lv 5 and makes only basic recipes. Licensed jobs earn ranks from Novice to Grandmaster. <b>Mastery</b> = job level × 2 + tools + rank: higher Mastery means better gathering and safer crafts.'],
    'space-resource': ['Resource Node', "A rich spot for gathering. Gather here <b>instead of</b> exploring the hex: lots of common materials, or one rare one if you hold that job's Guild License."],
    'space-camp': ['Camp', 'A free rest: some HP back and Toll +5.'],
    'space-lootbox': ['Magic Loot Box', 'A random spell scroll, or a short boost to one of your stats.'],
    'space-locked': ['Locked Chest', 'Bigger treasure, but you need a <b>Lock pick</b>. The Item Shop sells them, and a Blacksmith can make one.'],
    'space-boss': ['Boss Lair', 'A strong monster lives here. Win for a double reward and +2 Renown; it returns after 5 rounds. You can back away, or call friends to help.'],
    'space-portal': ['Portal', 'Step through to the other portal, far across the map. One of them opens onto the <b>Dungeon Floor</b>, where monsters are stronger.'],
    'gather': ['Life jobs', 'You gathered a material. <b>Botanists</b> gather on Plain and Forest, <b>Miners</b> on Highland, <b>Fishers</b> on Water. Materials go on your sheet; turn them into items, gear and goods at a <b>Workshop</b>.'],
    'pvp': ['A challenge', "A 1v1 against another player. You take turns to attack and defend. When you attack, <b>stop the bar in the box for a Critical</b>; your rival gets the same chance on their turn. The winner takes 10% of the loser's coins."],
    'wear': ['Worn-out gear', 'Every fight wears your weapon and armor. Worn out, they give no stats until you <b>repair</b> them at a Workshop.'],
}
TIPS_TH = {
    'sheet': ['ตัวละครของคุณ', '<b>พลังชีวิต</b> คือเลือดของคุณในการต่อสู้ <b>สติ</b> คือความมั่นคงของจิตใจ ถ้าต่ำกว่า 0 คุณจะเริ่มติดหนี้ และถ้าต่ำเกินไปจะกลายเป็นผู้หลงทาง <b>เหรียญ</b> ใช้ซื้อของและตัดสินผู้ชนะ ความสามารถพิเศษของคุณคือบรรทัด ✦ ใต้ชื่อ <b>แตะรูปตัวละคร</b> เพื่อเปลี่ยนสกินในตู้เสื้อผ้า'],
    'villains': ['วายร้ายพเนจร', 'ปีศาจสามตัวที่มีแสงสีชมพูเดินเตร่ไปทั่วแผนที่ ขยับหนึ่งช่องทุกครั้งที่จบตา <b>ถ้าคุณหยุดบนช่องของมัน คุณต้องสู้</b> และเดินผ่านมันไม่ได้ ชนะแล้วได้รางวัลงาม มันจะกลับมาอีกในอีกไม่กี่รอบ'],
    'roll': ['ตาของคุณ', 'กด <b>ทอยลูกเต๋าแล้วเดิน</b> แต้มลูกเต๋าคือจำนวนช่องสูงสุดที่คุณเดินได้ ไปทางไหนก็ได้ <b>มีเพียงช่องที่คุณหยุดเท่านั้นที่มีผล</b> เลือกให้ดีว่าจะไปหยุดที่ไหน'],
    'fork': ['เลือกที่จะไป', '<b>ช่องที่เรืองแสง</b> คือช่องที่คุณไปถึงได้ ส่วนที่เหลือของแผนที่จะมืดลง การเดินลง<b>น้ำ</b>ใช้ 2 แต้ม และ<b>น้ำลึก</b>ผ่านไม่ได้ <b>แตะช่อง</b>เพื่อเดินไปที่นั่น'],
    'space-battle': ['ดินแดนรกร้าง', 'ผืนดินโล่ง หยุดที่นี่แล้วจะสุ่มเหตุการณ์: มอนสเตอร์ (45%) เหตุการณ์หรือนักเดินทาง (35%) กับดัก (15%) หรือไม่มีอะไร (5%) ภูมิประเทศมีผล: <b>บึงพิษ</b>ทำให้ติดพิษ <b>ลาวา</b>ทำให้ไฟไหม้ <b>หิมะ</b>ทำให้ทอยครั้งหน้าน้อยลง 2 และ<b>พื้นดันเจียน</b>มีมอนสเตอร์ที่แข็งแกร่งกว่า บนที่ราบ ป่า ที่สูง หรือน้ำ คุณอาจเก็บวัตถุดิบได้ด้วย'],
    'space-town': ['เมือง', 'เมืองหนึ่งมี 7 ช่อง: <b>จัตุรัส</b>ตรงกลางและอีกหกช่องรอบ ๆ (ร้านไอเทม ร้านอุปกรณ์ ร้านเวทมนตร์ <b>โรงช่าง</b> <b>หอกิลด์</b> และโรงแรม) <b>ผู้พิทักษ์เมือง</b>ยึดจัตุรัสไว้ ชนะมันแล้วเมืองจะเป็นของคุณ ได้เหรียญทุกรอบ และใครที่หยุดบนจัตุรัสของคุณต้องจ่ายค่าผ่านทาง (หรือเสี่ยงดวงด้วยเป่ายิ้งฉุบ) ช่องในเมืองปลอดภัย ไม่มีการต่อสู้'],
    'space-capital': ['คราวน์โฮลด์', 'เมืองหลวงที่ปลอดภัย 19 ช่องกลางแผนที่ หยุดตรงไหนก็ได้เพื่อใช้พ่อค้า โรงช่าง <b>หอกิลด์</b> โรงเตี๊ยม โบสถ์ (ฟื้นสติ) และธนาคาร <b>บุกพระราชวัง</b>ที่นี่เพื่อเริ่มบทใหม่'],
    'space-chest': ['หีบสมบัติ', 'เหรียญฟรี! <b>หีบที่ถูกล็อก</b>เป็นช่องแยกต่างหาก มีของมากกว่า และต้องใช้ที่สะเดาะกุญแจ'],
    'space-workshop': ['โรงช่าง', 'ประดิษฐ์ของด้วย<b>อาชีพช่าง 8 อาชีพ</b> ขายสินค้าที่ทำได้ (ภาษีตลาด 12% ของเกรดสูงขายได้ 1.5 เท่า) และ<b>ซ่อม</b>อุปกรณ์ที่สึกจากการต่อสู้ สูตรง่ายใช้การสุ่มเปอร์เซ็นต์ สูตรยากใช้<b>กล่องจังหวะ</b>: หยุดตัวชี้ในกรอบ ถ้าหยุดตรงกลางที่สว่าง (<b>สมบูรณ์แบบ</b>) โอกาสได้ของเกรดสูงจะเพิ่มขึ้น ถ้าประดิษฐ์ล้มเหลวจะเสียวัตถุดิบครึ่งหนึ่ง'],
    'space-guild': ['หอกิลด์', '<b>อาชีพเสริม 11 อาชีพ</b>ของคุณเลเวลอัปแยกกัน รับเควสต์<b>ใบอนุญาตกิลด์</b>ได้ฟรีที่นี่ (ทีละเควสต์) ถ้าไม่มีใบอนุญาต อาชีพจะหยุดที่เลเวล 5 และทำได้แค่สูตรพื้นฐาน อาชีพที่มีใบอนุญาตจะได้ยศตั้งแต่มือใหม่ถึงยอดปรมาจารย์ <b>ความชำนาญ</b> = เลเวลอาชีพ × 2 + เครื่องมือ + ยศ ยิ่งสูงยิ่งเก็บของได้ดีและประดิษฐ์ได้ปลอดภัยขึ้น'],
    'space-resource': ['จุดทรัพยากร', 'จุดเก็บวัตถุดิบชั้นดี เก็บของที่นี่<b>แทน</b>การสำรวจช่อง: ได้วัตถุดิบธรรมดาจำนวนมาก หรือวัตถุดิบหายากหนึ่งชิ้นถ้าคุณมีใบอนุญาตกิลด์ของอาชีพนั้น'],
    'space-camp': ['แคมป์', 'พักฟรี ได้พลังชีวิตคืนบางส่วนและสติ +5'],
    'space-lootbox': ['กล่องสมบัติเวทมนตร์', 'ได้ม้วนคาถาแบบสุ่ม หรือค่าสถานะเพิ่มขึ้นชั่วคราว'],
    'space-locked': ['หีบที่ถูกล็อก', 'สมบัติก้อนใหญ่กว่า แต่ต้องใช้<b>ที่สะเดาะกุญแจ</b> ร้านไอเทมมีขาย และช่างตีเหล็กทำได้'],
    'space-boss': ['รังบอส', 'มอนสเตอร์ตัวแกร่งอาศัยอยู่ที่นี่ ชนะแล้วได้รางวัลสองเท่าและชื่อเสียง +2 มันจะกลับมาอีกใน 5 รอบ คุณถอยออกมาหรือเรียกเพื่อนมาช่วยก็ได้'],
    'space-portal': ['ประตูมิติ', 'ก้าวผ่านไปยังประตูมิติอีกบานที่อยู่ไกลออกไปบนแผนที่ บานหนึ่งเปิดสู่<b>พื้นดันเจียน</b> ที่มอนสเตอร์แข็งแกร่งกว่า'],
    'gather': ['อาชีพเสริม', 'คุณเก็บวัตถุดิบได้แล้ว <b>นักพฤกษศาสตร์</b>เก็บบนที่ราบและป่า <b>นักขุดแร่</b>บนที่สูง <b>ชาวประมง</b>บนน้ำ วัตถุดิบจะอยู่ในแผ่นตัวละคร นำไปทำเป็นไอเทม อุปกรณ์ และสินค้าได้ที่<b>โรงช่าง</b>'],
    'pvp': ['การท้าดวล', 'ดวลตัวต่อตัวกับผู้เล่นอีกคน ผลัดกันโจมตีและป้องกัน เมื่อโจมตี <b>หยุดแถบในกรอบเพื่อคริติคอล</b> คู่แข่งก็มีโอกาสแบบเดียวกันในตาของเขา ผู้ชนะได้เหรียญ 10% ของผู้แพ้'],
    'wear': ['อุปกรณ์สึกหรอ', 'ทุกการต่อสู้ทำให้อาวุธและชุดเกราะสึกหรอ เมื่อสึกจนหมด จะไม่ให้ค่าสถานะจนกว่าคุณจะ<b>ซ่อม</b>ที่โรงช่าง'],
}
TIPS_ZH = {
    'sheet': ['你的角色', '<b>生命</b>是你在战斗中的血量。<b>理智</b>代表你的神志：低于 0 就开始透支，降得太低就会成为堕落者。<b>钱币</b>用来购物，也决定胜负。你的特长是名字下方的 ✦ 一行。<b>点击头像</b>可以在衣橱里更换皮肤。'],
    'villains': ['游荡的恶徒', '三只带粉色光芒的怪物在地图上游荡，每个回合结束后移动一格。<b>停在它所在的格子上就必须与它战斗</b>，而且无法从它身边穿过。击败它报酬丰厚；几回合后它会回来。'],
    'roll': ['你的回合', '按下<b>掷骰并移动</b>。骰子点数就是你最多能走的格数，方向随意。<b>只有你停下的格子才会触发效果</b>，所以想好要停在哪里。'],
    'fork': ['选择去处', '<b>发光的格子</b>是你能到达的地方，地图其余部分会变暗。走进<b>水域</b>要消耗 2 点，<b>深水</b>无法通过。<b>点击一个格子</b>即可走过去。'],
    'space-battle': ['荒野', '一片开阔的土地。停在这里会触发遭遇：怪物（45%）、事件或旅人（35%）、陷阱（15%）或什么也没有（5%）。地形也有影响：<b>毒沼</b>会让你中毒，<b>熔岩</b>会让你灼伤，<b>雪地</b>会让下次掷骰少 2 格，<b>地牢</b>里的怪物更强。在平原、森林、高地或水域上，你还可能采集到材料。'],
    'space-town': ['城镇', '一座城镇占 7 个格子：中间的<b>广场</b>和周围的六个格子（道具店、装备店、魔法店、<b>工坊</b>、<b>公会大厅</b>和旅馆）。<b>城镇守护者</b>占据着广场：击败它，城镇就归你，每回合为你带来钱币，其他人停在你的广场上要付过路费（或用石头剪刀布赌一把）。城镇格子是安全的，不会发生战斗。'],
    'space-capital': ['王冠堡', '安全的首都，位于地图中央，占 19 个格子。停在其中任意一格即可使用商人、工坊、<b>公会大厅</b>、酒馆、礼拜堂（恢复理智）和银行。在这里<b>攻入皇宫</b>即可开启本章。'],
    'space-chest': ['宝箱', '免费的钱币！<b>上锁的宝箱</b>是单独的格子，里面的东西更多，但需要开锁器。'],
    'space-workshop': ['工坊', '用你的<b>8 种制作职业</b>制作物品，出售你做的货物（市场税 12%，高品质可卖 1.5 倍价钱），并<b>修理</b>在战斗中磨损的装备。简单的配方用百分比判定；难的配方要用<b>计时框</b>：把指针停在框内，停在中间亮处（<b>完美</b>）能提高高品质的几率。制作失败会损失一半材料。'],
    'space-guild': ['公会大厅', '你的<b>11 种生活职业</b>各自升级。在这里免费接取<b>公会执照</b>任务（一次一个）：没有执照的职业最高只能到 5 级，只能做基础配方。有执照的职业可以获得从新手到宗师的段位。<b>精通</b> = 职业等级 × 2 + 工具 + 段位：精通越高，采集越好，制作越稳。'],
    'space-resource': ['资源点', '丰富的采集点。在这里采集<b>代替</b>探索这个格子：可获得大量普通材料；如果你拥有该职业的公会执照，也可以选一份稀有材料。'],
    'space-camp': ['营地', '免费休息：恢复一些生命，理智 +5。'],
    'space-lootbox': ['魔法宝盒', '随机获得一张法术卷轴，或让你的某项属性短暂提升。'],
    'space-locked': ['上锁的宝箱', '宝藏更多，但需要<b>开锁器</b>。道具店有卖，铁匠也能打造。'],
    'space-boss': ['首领巢穴', '这里住着一只强大的怪物。获胜可得双倍奖励和 +2 声望；它会在 5 回合后回来。你可以退开，也可以呼叫朋友帮忙。'],
    'space-portal': ['传送门', '穿过它就能到达地图另一端的另一个传送门。其中一个通往<b>地牢</b>，那里的怪物更强。'],
    'gather': ['生活职业', '你采集到了材料。<b>植物学家</b>在平原和森林采集，<b>矿工</b>在高地，<b>渔夫</b>在水域。材料会放在你的角色面板上；到<b>工坊</b>把它们做成道具、装备和货物。'],
    'pvp': ['挑战', '与另一名玩家一对一对决。双方轮流进攻和防守。进攻时<b>让指针停在框内即可打出会心一击</b>；对手在自己的回合也有同样的机会。胜者拿走败者 10% 的钱币。'],
    'wear': ['装备磨损', '每场战斗都会磨损你的武器和护甲。磨损殆尽后，它们不再提供属性，直到你在工坊<b>修理</b>。'],
}
js = lambda v: json.dumps(v, ensure_ascii=False)


def set_tips(text, table_name, tips, close_marker):
    """Replace or add entries in a TIPS-like object literal that starts with `const <table_name> = {` and ends at close_marker."""
    i = text.index('const %s = {' % table_name)
    j = text.index(close_marker, i)
    body = text[i:j]
    for k, v in tips.items():
        line = '  %s: %s,' % (js(k) if '-' in k else k, js(v))
        rx = re.compile(r"^  (?:'%s'|%s): \[.*\],$" % (re.escape(k), re.escape(k)), re.M)
        if rx.search(body):
            body = rx.sub(lambda m: line, body, count=1)
        else:
            body = body.rstrip('\n') + '\n' + line + '\n'
    return text[:i] + body + text[j:]


s = set_tips(s, 'TIPS', TIPS_EN, '\n};')
s = set_tips(s, 'TIPS_TH', TIPS_TH, '\n};')
zr_path = 'tools/patches/zh/zh_runtime.js'
zr = open(zr_path, encoding='utf8').read()
zr = set_tips(zr, 'TIPS_ZH', TIPS_ZH, '\n};')
open(zr_path, 'w', encoding='utf8').write(zr)

# ---------------------------------------------------------------- 3. the intro cards: the hex board, and a card for life jobs
INTRO = {
    'en': [('A board game of roads, battles and coins. Each turn you roll, move, and the space you stop on does something.',
            'A board game of hexes, battles and coins. Each turn you roll, walk up to that many hexes in any direction, and the hex you stop on does something.'),
           ('<p class="big">Watch the roads</p><p>Villains roam the map. Land on one and you must fight. Normal monsters wait on the ⚔ battle spaces.</p>',
            '<p class="big">Read the land</p><p>Villains roam the map: stop on one and you must fight. Open land rolls encounters, and the land matters: marsh poisons, lava burns, snow slows you down. Towns are safe.</p>'),
           ('<p class="big">Life jobs</p><p>Gather materials on the land, craft at a town\'s Workshop, and earn Guild Licenses at the Guild Hall. Crafted goods sell for coins.</p>')],
    'th': [('เกมกระดานแห่งเส้นทาง การต่อสู้ และเหรียญ ทุกตาคุณทอยลูกเต๋า เดิน แล้วช่องที่คุณหยุดจะมีเรื่องเกิดขึ้น',
            'เกมกระดานแห่งช่องหกเหลี่ยม การต่อสู้ และเหรียญ ทุกตาคุณทอยลูกเต๋า เดินได้สูงสุดตามแต้มไปทางไหนก็ได้ แล้วช่องที่คุณหยุดจะมีเรื่องเกิดขึ้น'),
           ('<p class="big">ระวังบนถนน</p><p>วายร้ายเดินเตร่อยู่บนแผนที่ ถ้าหยุดบนช่องของมันต้องสู้ มอนสเตอร์ทั่วไปรออยู่ที่ช่องต่อสู้ ⚔</p>',
            '<p class="big">อ่านภูมิประเทศ</p><p>วายร้ายเดินเตร่อยู่บนแผนที่ ถ้าหยุดบนช่องของมันต้องสู้ ผืนดินโล่งจะสุ่มเหตุการณ์ และภูมิประเทศมีผล: บึงพิษทำให้ติดพิษ ลาวาทำให้ไฟไหม้ หิมะทำให้เดินช้าลง ส่วนในเมืองปลอดภัย</p>'),
           ('<p class="big">อาชีพเสริม</p><p>เก็บวัตถุดิบจากผืนดิน ประดิษฐ์ของที่โรงช่างในเมือง และรับใบอนุญาตกิลด์ที่หอกิลด์ สินค้าที่ทำได้ขายเป็นเหรียญได้</p>')],
    'zh': [('一款关于道路、战斗和钱币的棋盘游戏。每回合掷骰、移动，停下的格子会触发效果。',
            '一款关于六角格、战斗和钱币的棋盘游戏。每回合掷骰，向任意方向最多走相应的格数，停下的格子会触发效果。'),
           ('<p class="big">留意道路</p><p>恶徒在地图上游荡，停在它所在的格子上就必须战斗。普通怪物守在 ⚔ 战斗格上。</p>',
            '<p class="big">看清地形</p><p>恶徒在地图上游荡，停在它所在的格子上就必须战斗。空地会触发遭遇，地形也有影响：毒沼让你中毒，熔岩让你灼伤，雪地让你变慢。城镇是安全的。</p>'),
           ('<p class="big">生活职业</p><p>在大地上采集材料，在城镇的工坊里制作，在公会大厅取得公会执照。制作的货物可以卖钱。</p>')],
}


def fix_intro(text, lang):
    (a1, b1), (a2, b2), card = INTRO[lang]
    assert text.count(a1) == 1 and text.count(a2) == 1, (lang, text.count(a1), text.count(a2))
    text = text.replace(a1, b1).replace(a2, b2)
    k = text.index(b2)
    end = text.index('` },\n', k) + len('` },\n')
    return text[:end] + '    { html: `%s` },\n' % card + text[end:]


i = s.index('async function tutorialIntro() {')
j = s.index('\n}\n', i)
intro = s[i:j]
for lang in ['en', 'th', 'zh']:
    intro = fix_intro(intro, lang)
s = s[:i] + intro + s[j:]
az_path = 'tools/patches/zh/apply_zh.py'
az = open(az_path, encoding='utf8').read()
a = az.index('ZH_INTRO = """'); b = az.index('"""', a + 14)
az = az[:a] + 'ZH_INTRO = """' + fix_intro(az[a + 14:b], 'zh') + az[b:]
open(az_path, 'w', encoding='utf8').write(az)

# ---------------------------------------------------------------- 4. Thai: the new table and a smarter lookup
th_exact = {e: t for e, t, z in T if t and '{' not in e}
th_pat = [[e, t] for e, t, z in T if t and '{' in e]
rep("function trText(k) { if (LANG === 'zh') return zhText(k); if (TH[k]) return TH[k]; for (const [rx, rep] of TH_RX) if (rx.test(k)) return k.replace(rx, rep); return null; }",
    '''/*TH-1122*/ // Thai for the Season 0 update: the hex map, life jobs, special hexes and more of the main sheet (tools/patches/apply_i18n_1122.py)
Object.assign(TH, %s);
const TH_PAT = %s.map(([en, th]) => [new RegExp('^' + en.split(/\\{\\d+\\}/).map((x) => x.replace(/[.*+?^${}()|[\\]\\\\]/g, '\\\\$&')).join('([\\\\s\\\\S]+?)') + '$'), th, en.replace(/\\{\\d+\\}/g, '').length]).sort((a, b) => b[2] - a[2]);
function thLookup(k, depth) {
  if (TH[k]) return TH[k];
  for (const [rx, rep] of TH_RX) if (rx.test(k)) return k.replace(rx, rep);
  for (const [rx, th] of TH_PAT) { const m = rx.exec(k); if (m) return th.replace(/\\{(\\d+)\\}/g, (_, i) => { const v = m[+i + 1] ?? ''; const t = depth < 3 && /[A-Za-z]/.test(v) ? thText(v.trim(), depth + 1) : null; return t == null ? v : t; }); }
  return null;
}
// like the Chinese layer: an icon or number around a known phrase ("🌿 Botanist", "Iron Sword 🔧"), or a list of them ("a · b")
function thText(k, depth = 0) {
  if (!k || !/[A-Za-z]/.test(k)) return null;
  let out = thLookup(k, depth);
  for (const rx of [/^([^A-Za-z]*)([\\s\\S]*?)([^A-Za-z]*)$/, /^([^A-Za-z0-9]*)([\\s\\S]*?)([^A-Za-z0-9]*)$/]) { if (out != null) break; const m = rx.exec(k); if (m && (m[1] || m[3]) && m[2]) { const t = thLookup(m[2], depth); if (t != null) out = m[1] + t + m[3]; } } // '🌿 Botanist', '👑 1st'
  if (out == null && depth < 3) for (const sep of [' · ', ' → ', ', ']) {
    if (!k.includes(sep)) continue;
    let hit = 0; const tr = k.split(sep).map((x) => { const t = thText(x.trim(), depth + 1); if (t != null) hit++; return t == null ? x : t; });
    // like Chinese: only when what stays English is short (a name), so long English sentences are left whole
    if (hit && tr.every((x) => !/[A-Za-z]{4,}/.test(x) || x.length < 24)) { out = tr.filter((x, i) => i === 0 || x !== tr[i - 1]).join(sep); break; }
  }
  return out;
}
/*TH-1122-END*/
function trText(k) { if (LANG === 'zh') return zhText(k); if (TH[k]) return TH[k]; return thText(k); }''' % (js(th_exact), js(th_pat)))

open(f, 'w', encoding='utf8', newline='').write(s)

# ---------------------------------------------------------------- 5. Chinese: zh5.tsv, then rebuild the Chinese layer
lines = ['# Season 0 update (22 Nov 2026): hex map, life jobs, special hexes, tutorial. Written by tools/patches/apply_i18n_1122.py']
for e, t, z in T:
    if z:
        lines.append('P\t%s\t%s' % (e, z))
open('tools/patches/zh/zh5.tsv', 'w', encoding='utf8').write('\n'.join(lines) + '\n')
r = subprocess.run([sys.executable, 'tools/patches/zh/apply_zh.py'], capture_output=True, text=True, encoding='utf8')
print(r.stdout[-600:], r.stderr[-600:])
assert r.returncode == 0
print('ok')
