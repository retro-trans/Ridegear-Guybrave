# 0.8.0

- First public English patch for Japanese PlayStation disc SLPS-00905. Use the original Track 1 and retain Track 2.
- Rebuilt and verified the same disc content tested in 0.1.4. Added a matching CUE and installation instructions for Automatic and xdelta3.

# 0.1.4

- Switched the proportional Latin renderer, translated static cards and opening and ending captions to Fusion Pixel 12 px.
- Added a three-shade vertical gradient and a one-pixel diagonal shadow based on Getter Robo Daikessen. Fixed the separate equipment help palette and verified it after a cold boot.
- Verified 7,333 records, zero layout warnings, 12,087 changed sectors and the clean xdelta round trip. [Screenshots](../work/ui/fusion-014/index.html)

# 0.1.3

- Removed detached exclamation marks after padded opponent names in three Colosseum announcements. Checked all six solo opponents, both reward branches and the shop fixes on the final build.
- Re-extracted all message records and verified a clean Track 1 patch round trip. See the playtest (local file `work/playtests/Guybrave-20261230-184403/report.md`).

# 0.1.2

- Moved item and equipment quotes onto separate lines to avoid floating question marks in ITE1, HWE1, MOT1, SHI1 and SWE1. Retested purchases and sales, motor installation and ordinary card loading.
- Checked two-controller selection, arena combat and Duo startup. Verified the patch against clean Track 1.

# 0.1.1

- Added a variable-width English font and retained the BIOS path for ordinary glyphs. Corrected the shared file loader so it handles the relocated disc paths.
- Inserted all 6,988 text-bearing message IDs across the story, battle, training, shops, equipment, Colosseum, demo and system text. Preserved 345 control-only entries.
- Updated 453 fixed fields, six load labels, four embedded messages, 15 save titles and four graphics pages. Corrected the camera options and shortened lines around variable names and prices.
- Added 25 opening and 11 ending captions. Preserved original sound and sector positions.
- Added per-ID coverage, lookup, font previews, layout checks and a separate ending playback test. Verified the xdelta on clean Track 1 and tested ordinary saving and loading in muted DuckStation.

# 0.1.0

- Catalogued the Japanese disc and extracted 7,333 message table entries.
- Translated 61 memory-card messages and six fixed-width load labels.
- Added a card importer, sector checks, xdelta round-trip verification and a headless Load Game comparison.
- Drafted the Colosseum descriptions separately. Story and battle text remain in Japanese.



## Repository setup

- Added the contributor guide, noncommercial licenses, English export check and social preview. Verified a clean checkout rebuild with prepared movie streams against 0.1.4.
