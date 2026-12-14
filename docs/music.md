# Music and ambience

Status: **built 2026-10-25** (route A of the plan the user approved that day: the pack's music re-cast, a music
system that follows the game's state, an ambience made as it plays; route C, a soundtrack of our own, is being sampled
apart — §6). The runtime's side is `packages/runtime/src/audio/`; OpenWorld's table is `games/openworld/client/src/catalog.ts`
`music` with `loudness.json`.

## 1. Why

The pack's music is cheerful 8-bit made for another game. Each map played one short loop for ever, as loud as the
file happened to be (the pack's pieces span 14 dB), the same by day and by night, in a fight and out of it. Our
setting is a dark fairy tale of suffering and lengthening nights. The plan, from how other games pair their music:

| Game | What it does | What we took |
|---|---|---|
| Zelda: Breath of the Wild | the wilds almost silent, a few piano phrases; towns full themes, day and night versions | rests in the wilds; versions by the hour |
| Stardew Valley | a few pieces each morning, then the ambience; rain its own; quiet nights | the day has a rhythm |
| Minecraft (C418) | pieces minutes apart, silence between | the rests |
| Hollow Knight | a theme per area over its ambience; boss music by phase | areas, phases |
| Blasphemous | sacred chant, drones, strings for a religion of suffering | the palette of the soundtrack to come (§6) |
| Skyrim | music by kind (explore, town, dungeon, combat), combat on top, a sting out | the director's order |
| Elden Ring | field silence; boss's second phase its own piece | silence before the knight, his second phase |
| Octopath Traveler | a night version is the day's with fewer instruments | the versions |

## 2. The director (`audio/music.ts`)

One director decides what plays, first to last:

1. **the title**: its own cue (`title`) while the cover is up, whatever place shows behind it;
2. **a scene's music**: a scene's `music` command (engine `SceneCmd`, `story.ts`), a cue or `''` for silence, until the
   scene ends (`Frame.scene.music`);
3. **a boss fight**: while the camera holds over the arena, `boss:<kind>:<phase>`, `boss:<kind>`, `boss` (the kind's last
   segment also: `boss:alberic:2`);
4. **a fight**: `battle` (its `night` version by night) from the frame's `player.fighting` (the engine's `fightTick`,
   FIGHT_TICKS) and held 7 s past it, faded in in 0.6 s, out in 3 s. Maps in the catalogue's `noBattleMusic` list
   skip this cue and clear the fight's music hold on entry;
5. **the place**: the map's mood (`MapData.music`; a map naming none: `outdoor`, `indoor`, `dark` by its light) in the
   version for the moment.

The place's piece is **held** while anything plays over it and taken up again where it was. A change of the hour or
the weather **waits for the end of the piece playing** unless the current piece loops or the new cue is marked
`enterImmediately`. Changing maps crossfades if the destination resolves to a different cue. Maps sharing a cue
keep the same playback position or rest.
Death silences it all. The moment is the frame's: the hour and `night.dusk/dawn`, which move as the story's night
lengthens, so dusk music comes earlier as the seals fall.

**Cues** (`assets/types.ts` `MusicCue`): pieces (`tracks`, played in a shuffled round never repeating one), `rest`
(silence between pieces, `[least, most]` seconds: the wilds), `volume`, `like` (the same as another cue), `at` (the
versions: `dawn`, `day`, `dusk`, `night`, `rain`, `storm`, `snow`, `fog`; the weather's first). A plain string is a cue of
one piece, as before. A cue can select a matching version before falling back to its `like` cue.
A cue with `ignoreWeather` uses time-of-day versions throughout this lookup. Weather still affects ambience.

**Loudness**: every file's integrated loudness is measured (`npm run loudness`, ffmpeg EBU R128 → `loudness.json`) and
every piece is played at −16 LUFS (boosted by at most 9 dB). Pieces stream through `<audio>` elements into the music
bus, so nothing long is decoded into memory. A page not yet touched starts them on the first touch.

## 3. The ambience (`audio/ambience.ts`)

Made as it plays, WebAudio, no files: the **wind** (brown noise through a wandering band; keener over snow and in a
storm; a thin whistle on cold heights), the **rain** (hiss and drops; muffled under a roof), **running water** by how
much is near the middle of the view, a **fire's** roar and crackles by its nearness (indoors too: a hearth), **birds** by
day (four kinds of song, more at morning), **crickets** by night where it is not cold or wet, now and then an **owl**,
in the dark a **hum** and **drips** that ring, a **room's** quiet indoors, **thunder** rolling in after a strike's flash.
The scene tells it each second what is near (`render/scene.ts` `hearFrame`: terrain tagged `water` and `cold` within 7
cells, the nearest thing `lit` or `burning`).

## 4. Levels (`audio/soundscape.ts`)

Two buses, music and ambience, at the player's levels (Options and the title's settings: Music, Ambience; 0.8 by
default), into the sound manager's own way out, so its mute holds. A jingle (a level gained, a quest done, a seal's
power taken up) ducks the music under it. Measured from the game's own output (2026-10-25, defaults, RMS): music
−26.7 dB; the ambience by the title's fire −34.9, a day's or a night's bed −42, rain −36.6, a storm −32.7, a river −38.2,
a fire up close −35.5, a cave −41.8 — the ambience sits under the music, louder only where the world is (a storm).

## 5. OpenWorld's table

Since 2026-12-12, at the user's request (some places' music was loud and busy), the title and every place play soft
pieces from 喵法自然's music collection for the game *Depersonalization* (the README's credits). Their terms ask for the
line 音乐由【喵法自然】提供 in the game: it stands in the title's settings (`cover.credit`). The pack's brisk 8-bit pieces
are left to fights, bosses and scenes. `music.test.ts` holds that every place, at every hour and in every weather,
resolves only to `own/` files. The catalogue names a piece by its number in the collection (`DP(n)`):

| Number | The collection's tag (and its title) | Where |
|---|---|---|
| 3 | 蓝调_爵士_轻松_闲暇 (*Leisure Time*) | the shop |
| 5 | 雨夜_淡淡悲伤 (*Dust Rain*) | rain in the wilds and the village, storms |
| 11 | 极度悲伤的平静_回忆感_不可追 (*We Could Have...*) | dusk in the wilds and by the river, rain, ruins, Kneelfield |
| 17 | 八音盒_孤独感 (*Lonely Musicbox*) | the title, dawn, the village's dusk, interiors |
| 18 | 轻松_日常_静谧_空旷_巴赫风格 (*Relaxed Campus*) | the wilds, villages, the Held Ground, the mill, the river, the dell, the world map |
| 22 | 最轻松_旮旯game的菜单 (*Menu*) | the night themes below, dawn, the village's night, the river, interiors |
| 23 | 星夜_空旷_神远 (*Chrono Temple*) | the night themes below, Cloudtop, the forest, the temple |
| 24 | 纯钢琴_葬礼 (*Sad Piano*) | night in the wilds, the village and indoors, storms, Kneelfield |
| 26 | 心流_村庄夜晚_略鬼怪 (*Spiritual Moment*) | the barrow (below), the dark forest, the hollow, caves, crypts |
| 37 | 结尾曲的淡然感 (结尾曲) | dusk in the wilds, the village and by the river, the village's rain, the Ford |
| 38 | 找回记忆般却无可挽回的迷惘 (卡森德拉-回忆) | the title, Cloudtop, the forest, the dell |
| 39 | 悠扬的小提琴_淡淡悲伤 (卡森德拉-轻松平常-1) | the wilds, villages, Firstlight, the mill, the Ford, the world map |
| 40 | 都市蓝调 (卡森德拉-轻松平常-2) | villages, Firstlight, the Held Ground, the shop |
| 43 | 冥想_内省 (思考内省-1) | night in the wilds, the temple, dungeons |
| 47 | 下水道 | the hollow, ruins, caves, crypts, dungeons |

By cue (each keeps its rest as before): the title 17, 38; Cloudtop 23, 38; the wilds (`field`) 18, 39, at dawn 22, 17, at
dusk 37, 11, at night 24, 43, in rain 5, 11, in a storm 5, 24; a village 39, 18, 40, at dusk 37, 17, at night 22, 24, in
rain 5, 37; Firstlight 40, 39; the Held Ground (`haven`) 40, 18 throughout the day and weather, with a fixed five-second
rest after each play; the mill 39, 18; the river 18, 22, at dusk 37, 11; the Ford 39, 37; the forest 38, 23; the dark
forest 26; the hollow 26, 47; the dell 38, 18; ruins 47, 11; Kneelfield 24, 11; an interior 22, 17, at night 24, 22; the
shop 3, 40; the temple 43, 23; a cave 47, 26; a crypt 26, 47; a dungeon 47, 43; the world map 39, 18.

The first three taken (22, 23, 26) were encoded as Ogg Vorbis; the other twelve are kept as the AAC (`.m4a`) they came
in, with no second lossy pass (every browser plays AAC), their loudness measured by BS.1770 as `npm run loudness`
measures it. 车水马龙 (`lsw/Audio/Musics/che-shui-ma-long.ogg`), Firstlight's and the Held Ground's earlier theme, stays
in the assets, unused; the pack's music copies no cue names any more were dropped from `public/assets/na`, as
`npm run assets` drops them.

Firstlight keeps the village's 15–40 second daytime rests and its dusk cue. Rain and storms change the ambience,
while Firstlight's pieces still follow the hour. Firstlight's general store uses the same cue as the village: entering
or leaving keeps the current piece and its position (or its rest), including the square's dusk and night versions.
Weather-based cues use the world's weather indoors too, and the ambience follows the roof. The dragon uses `战斗爽.wav`,
encoded as `public/assets/lsw/Audio/Musics/battle-thrill.ogg` (about 61.5 seconds), looping without a rest;
the White Knight and other bosses keep their music. Rebuild the world after changing a map's cue; loaded saves fetch
the map data again, so the new cue also applies to existing characters.

At night, Vesper Ford, Firstlight, Dawn Hill, Woundstone Foot and Cloudtop play Depersonalization track 22.
Dusklea, Hushwood and Thornwood Hollow play track 23. These eight maps and Firstlight's general store select music
by time alone at all hours. Both tracks crossfade in at nightfall and loop without a rest.
Ordinary fights leave the place music playing in those locations. Scenes and bosses keep their priority.
Cricket chirps are disabled in Dusklea, Hushwood and Thornwood Hollow through the catalogue's `noCrickets` map list.

All three floors of Longsleep Barrow share Depersonalization track 26. It loops at all hours and continues across
the stairs. Ordinary fights on the first two floors keep it playing. In the Warden's Sanctum, normal fight music
takes over during combat and track 26 resumes afterward.

Moods: `cloudtop`, `field` (dawn, dusk, night, rain versions), `village` (dusk by the fire, an almost silent night,
rain), `millbrook`, `river` (the Reed Bend), `ford`, `forest` / `dark_forest`, `hollow`, `dell`, `ruins`, `kneelfield`,
`interior` (and its night), `shop`, `temple`, `cave`, `crypt` (the barrow, its crypts), `dungeon`, `worldmap`, `haven`.
The scenes': `severin` (the night of the flame, the grey man at the crown), `revelation` (the letter), `sorrow` (the
knight's death), `ending` (Part One's card, Chapter One's, the dragon's), `credits`; silence as one steps into the
knight's ring. `games/openworld/tools/test/music.test.ts` holds every map to a cue at every hour and weather, every cue
the runtime and the scenes ask for to the table, every file to the assets and a measured loudness.

## 6. A soundtrack of our own (route C)

The pack stays a stand-in. The direction: a small acoustic ensemble (string quartet, piano, guitar or lute, recorder,
accordion, harp, wordless choir, organ, bells), with motifs — *Firstlight* (warm, rising: title, village, campfire,
endings), *the Five Sufferings* (five descending notes, Phrygian: chapels, shrines, the Seal-bearers), *Lumi* (harp or
celesta), *the grey man* (cold, dissonant). Samples of ten core cues are made with an open model (ACE-Step) on
lmmslab-03 for the user to judge; the table takes them as they are chosen (`npm run loudness` measures them).
