# Miracleborn: Kingdom of the Never Ending Toll — Patch notes since launch

Game: browser RPG board game, Chapter 1: Caldoria. Free, no install. English, Thai and Chinese in game.
Play link (only live while the host PC runs `start-server.cmd`): https://plantstism.tail453247.ts.net:8443/
Launch = the 30 s promo build, 10 Nov 2026. Dates below come from the build history (backups and patch scripts).

---

## LATEST PATCH — "Season 0: The Hex Update" (22 Nov 2026)

The biggest change since launch. The road board is gone; Caldoria is now a hex map, and life jobs arrive.

### New map: hexes instead of roads
- The board is a hex grid: radius 9, 271 hexes, twelve terrains.
- Roll 1–6 and walk **exactly** that many hexes, in any direction; the path may turn. You stop short only when
  blocked: by a roaming villain, Deep Water, the edge of the board, or Water you can't afford with the steps left.
- Every hex your roll can reach is highlighted (any path of exactly the roll that never repeats a hex). Tap one and
  your hero walks that path.
- **Only the hex you stop on does anything.** Passing over a hex is safe.
- Terrains:
  - Plain, Forest, Highland, Desert, Ruin: normal ground with their region's monsters.
  - Water: costs 2 movement to enter.
  - Deep Water: blocked.
  - Poison Marsh: stop here and you are Poisoned.
  - Snow: stop here and your next roll is 2 shorter.
  - Lava: stop here and you are Burned.
  - Dungeon Floor: stronger monsters.
  - Town: safe, no combat.
- Towns are 7 hexes: the square plus Item shop, Equipment shop, Magic shop, Workshop, Guild Hall and Hotel.
  Crownhold, the palace, is 19 hexes. There are still 8 towns plus Crownhold.
- Special hexes: Portal ×2, Boss ×2, Chest ×9, Chaos Chest ×3, Loot Box ×3, Locked ×2, Event ×3, Stage ×2,
  Resource Node ×4, Camp ×3.
- The town's monster is now called the **Town Guardian**. You still have to beat it to take the town.
- Games saved on the old road board still load and play on the road board.

### New: life jobs
- 3 gathering jobs: **Botanist** (Plain/Forest), **Miner** (Highland), **Fisher** (Water).
- 8 crafting jobs: Carpenter, Blacksmith, Armorer, Goldsmith, Leatherworker, Weaver, Alchemist, Culinarian.
- Earn a **Guild License** at the Guild Hall by finishing a short quest. Without one, a life job caps at level 5.
- Ranks: Novice (Lv 1), Adept (10), Expert (20), Master (30), Grandmaster (40). Each rank adds Mastery.
- Skill checks mix percentage rolls, player choices and the **Timing Box**. A Perfect stop adds +25% High Grade chance.
- **High Grade** goods sell for up to 1.5×. A failed craft loses 50% of its materials.
- Selling at the market costs 12% tax.
- Gear now wears out: every fight wears it, and worn-out gear gives no stats. Repair it, or re-equip it to reset its wear.
- Life jobs are a side income. When life-job income goes past ~25% of combat income, buyers pay half.

### Monsters rebalanced
- Monster stats now follow three tiers: Low (Lv 1–5), Mid (6–12), High (13+).

### PvP: both players can crit
- In a 1v1 against another player, the challenged player's Attack also uses the timing bar, so **both** players can
  land a Critical.

### Your skin, in the game
- The skin you wear on your account now shows on your hero during the game, and online everyone sees it.
- Tap your portrait in game to open the **Wardrobe**.
- Heroes on the 3D board are 50% bigger and are drawn in front of buildings and labels, so skins are easy to see.

### A better-looking map
- Textured ground with bevelled hex rims, glossy moving water, glowing lava, richer colours.
- Terrain forms natural regions; no more one-hex lakes or specks of marsh.
- Cobblestones in towns and Crownhold, grass on the plains, stones in the desert, plants and rocks scattered naturally.
- Crownhold and the town buildings stand on their hexes, with no stone drums and no floating castle.
- A sandy shore around the island, so no hex sits in the sea.

### Tutorial and languages
- The tutorial and intro cards are rewritten for the hex map, with a new card for life jobs.
- New tips: Workshop, Guild Hall, life jobs, special hexes, PvP criticals, worn gear, Wardrobe.
- Every new screen is translated into Thai and Chinese, and the remaining English on the character sheet is now Thai.

---

## 17 Nov 2026 — "Season 0: Classes and Encounters"

### Classes
- Dreamer plus 13 combat classes, each with its own Battle Skill and Passive.
- **7 are playable now:** Brawler, Gladiator, Duelist, Artist, Bowman, Cleric, Wizard.
- 6 are shown as "later patch": Warrior, Warlock, Sorcerer, Guardian, Druid, Tinker.
- Renamed: Dream Wanderer → **Dreamer**, Caster → **Wizard**, Conjurer → **Cleric**. Old saves update automatically.
- Class change at Job Lv 10 is free, but you must pass a short trial: win one battle.
- Each class has three advancement paths listed for a future patch (not playable yet).

### Encounters
- Landing on a Wilds space: Monster 45% / Event or NPC 35% / Trap 15% / Nothing 5%.
- Event spaces: Positive 40% / Neutral 30% / NPC 20% / Negative 10%.
- Eight traps: Spike Trap, Poison Dart, Snare, Teleport Trap, Toll Drain, Burning Oil, Freezing Trap, Explosive Rune.
  Each region has a trap it is known for.
- Monsters have roles: Bruiser, Tank, Mage, Skirmisher, Balanced.
- Seasonal events join the event pool while their season is on.

### Towns
- Town owners get 5% off in every shop.
- Other players can challenge an owner for their town.
- A town that was just captured or freed is protected for a few rounds (3–5).

---

## 11 Nov 2026
- **Chinese** added as a third language (with Thai and English). Language picker on the language button; `?lang=zh`
  in the link, or a Chinese browser, picks it automatically.
- The redesigned hero sprites were rescaled to their correct size.

## 10 Nov 2026 (launch day, after the promo)
- **New battle system:** the attacker picks Attack / Strike / Magic / Escape; the defender picks Defend / Counter /
  Magic Def / Give Up. Classes have a Battle Skill (with a success chance), a Passive, level-up bonuses and bag sizes.
- Everyone starts with the same stats (HP 100, ATK/DEF/INT/SPD 2); characters are looks only.
- Critical check: faster cursor for everyone; Bowman's hit box is 1.5× wider (Keen Eye).
- **Potions in battle:** drink a Potion instead of attacking that round (heals half your max HP).
- **Foe intent tells:** before each round the foe shows its stance. It is usually honest but sometimes a feint.
- **Toll states:** the lower your Toll, the harder you hit, but the less you can trust the foe's tells.
  Steady (60+), Frayed (30–59, ATK +1), Breaking (1–29, ATK +2).
- **Stage mini-games:** perform a timing, memory or reaction act for coins, or take the old wager bout. You can try
  them from the main menu under "Practice the Stage acts" (no rewards there).
- **Gather & Craft (Botanist):** resource nodes on the map, monster drops (hide, bone, fang, venom) and a workshop in
  Crownhold.
- **Smart walk (🧭):** tap a place on the map and every fork on the way is chosen for you (the die still decides how far).
- Real recorded sound effects (Kenney, CC0) for coins, footsteps, hits, menus, chests, level-up and victory.
- Pixel item icons in the bag, gear slots, spells, shops and battle buttons.
- **Supporter tiers** via PromptPay: send a slip, get a supporter badge and Bell Shards (cosmetic skins only, never
  pay-to-win). An admin approves slips.

---

## FOR GLOXBOT: what to know about this patch

When you announce or answer questions about the 22 Nov patch, follow these facts:

1. **Headline:** the board is now a hex map. You walk exactly your roll, in any direction, and only the hex you stop
   on matters. Life jobs (gathering and crafting) are new.
2. **Link:** https://plantstism.tail453247.ts.net:8443/ — it only works while the host's PC and server are on. If
   players say the link is down, that is the cause; don't call it a game bug.
3. **Old saves:** a game saved before 22 Nov keeps the old road board. Start a new game to play on hexes.
4. **Playable classes:** only 7 (Brawler, Gladiator, Duelist, Artist, Bowman, Cleric, Wizard). Warrior, Warlock,
   Sorcerer, Guardian, Druid and Tinker are "later patch". Don't promise a date. Advancement paths are not playable yet.
5. **Not in Season 0:** player houses, farm plots, Clans, and walking on Deep Water.
6. **Balance is still being tuned.** Monster stats were converted to the new tier ranges, which changes difficulty;
   many numbers are starting values. Ask players for feedback on difficulty rather than defending the numbers.
7. **Design notes the dev may change later:** the map keeps 8 towns plus Crownhold (the Season 0 plan said 2–3);
   "Chaos Chest" stands in for the planned "High Stake Chest".
8. **Monetisation:** supporter Bell Shards buy cosmetic skins only. Say clearly that it is never pay-to-win.
9. **Languages:** English, Thai and Chinese. The chronicle (event log) stays in English for Thai players.
10. **Multiplayer:** host a private lobby (5-letter code), up to 5 players; AI fills empty seats and takes over for
    anyone who drops until they rejoin. If the host closes their tab, the lobby ends.
