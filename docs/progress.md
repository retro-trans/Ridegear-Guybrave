# Ridegear Guybrave English 0.8.0

Local PlayStation build for Japan SLPS-00905. Match both source hashes in [disc.json](disc.json). No separate revision marker confirmed.

Open `work/output/Guybrave-0.8.0.cue` with both BIN files alongside. To recreate the disc from the patch, run the following from the project root with xdelta3 available and a new destination directory.

```powershell
New-Item -ItemType Directory replay
xdelta3 -d -s 'Ridegear Guybrave (Japan) (Track 1).bin' work/output/Guybrave-0.8.0.xdelta replay/Guybrave-0.8.0.bin
Copy-Item 'Ridegear Guybrave (Japan) (Track 2).bin' replay
Copy-Item work/output/Guybrave-0.8.0.cue replay
(Get-FileHash replay/Guybrave-0.8.0.bin).Hash
```

Verified Track 1 SHA-256 is `eead8b205f9b1c9f83ab707ff7b9ab0536ee9d93ad177954cf2f2b586baa0ace`. Track 2 stays unchanged. Keep OFL.txt and LICENSES with the patch. LICENSE_DEJAVU.txt applies to earlier versions. The first public patch uses the same Track 1 bytes as local build 0.1.4.

## Translation coverage

[Disc checks](coverage.json) and [record assignments](../work/translation/en/records.en.json) account for 7,333 IDs. All 6,988 text IDs including 61 card messages matched the importer after extraction. The other 345 contain controls or variables only and stayed byte-identical. Shared records count once per ID. [Glossary](../work/glossary/en.json) uses the English cast credits and in-game graphics where available. Secondary names remain provisional.

Separate edits cover 453 static fields across the main program and five overlays, six load labels, four demo/error lines, 15 BIOS save titles and four indexed graphics pages including CAUTION.TIM and YOKOKU.DAT. The bilingual title logo, English credits and two kana sample arrays at SLPS_009.05 offsets 0x5188 and 0x519c remain intact. Unrecognized packed textures and unused graphics may contain additional text.

[Movie timings](../work/translation/en/clips.en.json) cover GB2OP.STR (25 cues, 904 captioned frames) and GB_END.STR (11 cues, 445 frames). AXELA.STR has no speech to translate. Overlapping radio chatter is condensed. The encoder replaces lower MDEC macroblocks and trims high frequencies as needed to fit the original frames. An earlier DejaVu opening patch measured 14,261,242 bytes. The complete patch measures 20,945,003 bytes. Japanese audio remains intact. Real-time DRM01–09 scenes rely on existing timed messages. Spoken lines outside those messages have not been independently confirmed against every audio stream.

## Rebuild

Use Python 3.11, Pillow 13.0.0, NumPy, keystone-engine 0.9.2 and xdelta3. Keep the original two BINs and CUE in the root. The build reads the English JSON files directly. The local [FFmpeg tables](https://raw.githubusercontent.com/FFmpeg/FFmpeg/master/libavcodec/mpeg12data.c) are a build input only. The hash check below guards against upstream changes. See also [PlayStation CD formats](https://psx-spx.consoledev.net/cdromfileformats/).

```powershell
py -3.11 tools/disc.py --write
py -3.11 tools/messages.py --write
py -3.11 tools/clips.py --write
if (!(Test-Path work/source/mpeg12data.c)) {
    Invoke-WebRequest https://raw.githubusercontent.com/FFmpeg/FFmpeg/master/libavcodec/mpeg12data.c -OutFile work/source/mpeg12data.c
}
if ((Get-FileHash work/source/mpeg12data.c).Hash -ne 'E4978317D2AE308E6326B18151436ABC977037F3A86D229A43E38718F45C8AE3') { throw 'Unexpected MPEG tables' }
py -3.11 tools/subtitles.py --all --write
py -3.11 tools/audit.py --write
py -3.11 tools/build.py
py -3.11 tools/build.py --write
py -3.11 tools/check.py --write
py -3.11 tools/patch.py xdelta3 --write
```

## Editing and diagnosis

Use `py -3.11 tools/audit.py --find "memory card"` to locate visible text, `py -3.11 tools/script.py MSG_04 0 5` to see local source context and `py -3.11 tools/check.py MSGDAT/CARDMSG.DAT:0:149` to inspect the built record. IDs encode file path, zero-based group and native message number. Source records preserve CP932 bytes, aliases, group-relative pointers and control arguments. Keep Japanese source and drafts local. Edit the corresponding English JSON, preserving ~ between text runs and | for explicit breaks. Regenerate records.en.json with the audit. The tightest archive has just three bytes free.

[Renderer](../tools/font/render.s) hooks 0x800674EC. It packs up to two symbols from an 80-character alphabet in an unused lead range, advances by pixel width and draws 16 by 15 strips. Other codes fall back to Krom2RawAdd. The 1,280-byte table starts at 0x80012100, code at 0x80012600 and the shared loader guard at 0x80012800. Three loaders use shortened disc paths in place of the old development prefixes. Fusion Pixel 12 px proportional Latin is bundled with its [license](../tools/font/fusion12/OFL.txt) and component notices. The build copies both automatically.

[Layout audit](layout.json) returned zero warnings. Normal pages allow 14 cells by three lines and card pages allow 15 by three. Variable estimates include five cells for D0 and eight for DW and DS. Longer runtime substitutions still need visual checks. Compare [simulation](../work/ui/vwf-sim.png) with [live loading](../work/ui/fusion-014/screenshots/0009.png). Shadows and backgrounds are approximate in the simulation.

## Playtesting and limits

Muted, isolated DuckStation tests during 0.1.1 included opening playback, options, character selection, lab dialogue, training, solo play, equipment, shop and insufficient funds, map, field combat, Colosseum Harpy versus Brave and a normal slot 1 save. A fresh process loaded slot 1 on the 0.1.1 image and returned to [the map](../work/ui/map.png). The separate disposable image made by tools/ending_test.py --write redirected opening playback to the ending for early and late caption checks. The production disc keeps normal movie order. See [screenshots](../work/ui/).

```powershell
py -3.11 work/emulator/duck.py status
py -3.11 work/emulator/duck.py start (Resolve-Path work/output/Guybrave-0.8.0.cue).Path --wait 8000
py -3.11 work/emulator/duck.py act --fast wait:3000
py -3.11 work/emulator/duck.py act start wait:900 down circle wait:5500
py -3.11 work/emulator/duck.py stop
```

Inspect work/emulator/latest.png between inputs. Timing varies. The optional local controller is excluded from Git. Use the project controller with Null audio and zero volume.

The sector comparison checked 12,087 changed sectors, file bounds, EDC/ECC and unchanged audio. File positions and RAM limits remain those of the original disc. Physical PS1 loader behavior, DMA and video timing, font rendering and compatibility with pre-patch saves remain unverified. No continuous run through the ending, exhaustive route test or complete two-player test has been performed.


## Fusion Pixel 0.1.4

[Live comparisons](../work/ui/fusion-014/index.html) include the first pass e6e53eea and corrected build eead8b20. The local reference was E:/Projects/Getter Robo Daikessen/tools/font.py and the white FNT_CLUT ramp. The font and notices came from the local Guybrave II project. Only the W has a compact design for the eight-bit mask. [Shading code](../tools/font/shade.s) at 0x80012840 draws the shadow one pixel right and down, carrying the previous column across strip boundaries. White text uses 5-bit levels 31, 28 and 24 with a level 5 shadow. Other ink retains its game index. The three text palettes at executable file offsets 0xA5BF4, 0xA5C14 and 0xA5C34 use entries 2, 5 and 7 for shading. Untested uses of these shared indices may look different. Native numeric sprites, button art, logos and BIOS fallback remain separate. Static text cards and both movies use Fusion Pixel too.

The first pass left low-contrast lower rows on the middle palette (frames 6–8). Replayed from a cold boot with a regular slot 1 save. Frames 9–18 cover load, Fringe dialogue, corrected main weapon and skill help, map and shopping. The movie caption at frame 1 used the same encoded stream. No physical hardware test or full route replay on this build.

## Field playtest and quote fixes

The local report (local file `work/playtests/Guybrave-20261230-184403/report.md`) covers the Fringe, Wreck event, desert and jungle through Debris Town on 0.1.1. Both the shop fixes and the arena fixes were replayed after cold boots on 0.1.3. See the gallery (local file `work/playtests/Guybrave-20261230-184403/index.html`) for comparisons and assisted combat results.
