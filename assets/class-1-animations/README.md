# Class 1 animation pack

Open preview.html to play all six characters. Each PNG is a 4-column, 4-row sprite atlas; frames progress left to right.

Rows: idle, fight, take damage, death. Divide image width and height by four for cell dimensions. Idle loops at 220 ms per frame. Other actions play at 160 ms per frame and hold their final frame. Death ends with a fallen character.

Generated with the built-in imagegen tool using the original class sheet as reference. Prompt summary: preserve each character's 16-bit design, clothing and weapons; create sixteen distinct articulated poses on a uniform 4x4 grid with transparent backgrounds, no text, no grid lines, idle breathing, class-specific attack, hit recoil, and non-graphic collapse.

These source sheets are integrated into the game's character selection, board and battles by `tools/import_class1_redesign.py`. The game uses normalized frames in its embedded atlases; the standalone preview reads the original sheets.
