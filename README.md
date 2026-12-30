# Ridegear Guybrave — translation project

An English fan translation of the Japanese PlayStation game **Ridegear Guybrave** (SLPS-00905). The project supports the two-track Japanese disc identified below. Japanese voices are preserved.

## Contribute

Help us proofread dialogue, check names and playtest later areas. Join the [Retro Trans Discord](https://discord.gg/nZBZfTDfCP) and include the build number, pilot, location and a screenshot. For a crash or progression problem, describe the last few inputs and whether you loaded a memory card or a save state.

## Play it

**No patch has been published yet.** The latest tested local build is **0.1.4**. It includes English story and battle text, menus, equipment descriptions, translated graphics, opening and ending captions, and a proportional Fusion Pixel font.

![Three-line shop dialogue in the English build](work/ui/fusion-014/screenshots/0016.png)
![Equipment help in the English build](work/ui/fusion-014/screenshots/0012.png)

### Apply

| Source | Locally built patch | Target |
| --- | --- | --- |
| Japan, SLPS-00905, original raw Track 1 BIN | `Guybrave-0.1.4.xdelta` | `Guybrave-0.1.4.bin` |

Use a clean dump of your own disc. The patch takes the original Track 1, even if you have already played an earlier build. Keep Track 2 unchanged. A merged BIN, ISO or CHD cannot be passed directly to this command.

| File | SHA-256 |
| --- | --- |
| Ridegear Guybrave (Japan) (Track 1).bin | `f51281d02de7a6484676036971337b31ae25e064d0d3da9548811fd77b2f7a0e` |
| Ridegear Guybrave (Japan) (Track 2).bin | `1d639339c8c83ef05a30a27774d00cf837422dd6be4c3c2b34340d7bc1aaab8a` |
| Guybrave-0.1.4.bin | `eead8b205f9b1c9f83ab707ff7b9ab0536ee9d93ad177954cf2f2b586baa0ace` |

After building the patch, run this PowerShell example from the repository root. Use a fresh destination folder.

```powershell
New-Item -ItemType Directory replay
xdelta3 -d -s 'Ridegear Guybrave (Japan) (Track 1).bin' work/output/Guybrave-0.1.4.xdelta replay/Guybrave-0.1.4.bin
Copy-Item 'Ridegear Guybrave (Japan) (Track 2).bin' replay
Copy-Item work/output/Guybrave-0.1.4.cue replay
(Get-FileHash replay/Guybrave-0.1.4.bin).Hash
```

Check the output hash and open `replay/Guybrave-0.1.4.cue` in your emulator. Back up your memory card first. Earlier English project saves loaded during testing. Original Japanese save compatibility is unverified. Avoid carrying emulator save states across builds.

## Check the translation

After extraction, find the record IDs that contain an English phrase and display the first five source lines of a scene locally.

```powershell
py -3.11 tools/audit.py --find "memory card"
py -3.11 tools/script.py MSG_04 0 5
```

Compare the output with the [English scene](work/translation/en/MSG_04.en.json) and the [glossary](work/glossary/en.json). Include the record ID when reporting wording issues.

## Translate it

Follow the [build and editing guide](docs/progress.md) to extract your two BINs and CUE, prepare the video tables and encode the captions. Edit the `en` fields in [the English files](work/translation/en), keeping control boundaries and source hashes intact. After setup, rebuild a script edit with these commands.

```powershell
py -3.11 tools/audit.py --write
py -3.11 tools/build.py --write
py -3.11 tools/check.py --write
```

Regenerate the movies after editing captions. The audit regenerates `records.en.json`, so edit the scene files directly.

## What is here

| Path | Purpose |
| --- | --- |
| [tools](tools) | Disc extraction, script packing, font rendering, movie captions and verification |
| [work/translation/en](work/translation/en) | English messages, labels, graphics copy and timed captions |
| [work/glossary](work/glossary) | Names and terminology |
| [work/ui/fusion-014](work/ui/fusion-014) | Font test captures and comparison gallery |
| [docs](docs) | Disc manifest, coverage, build guide and changelog |

## Using these tools

Use Python 3.11 and xdelta3. The verified Python dependencies are listed in [requirements.txt](requirements.txt). Run from the project root with assertions enabled.

```powershell
py -3.11 -m pip install -r requirements.txt
py -3.11 tools/disc.py --write
py -3.11 tools/messages.py --write
py -3.11 tools/clips.py --write
```

Continue with [movie setup and patch verification](docs/progress.md#rebuild). Before committing, run `py -3.11 tools/strip_jp.py`. Keep extracted text, local drafts, game images, saves and patch binaries out of Git.

## Do not sell this

Supply your own game. Noncommercial forks, improvements and further translations are welcome with credit. Original code uses PolyForm Noncommercial 1.0.0. Original translation material and documentation use CC BY-NC 4.0. See [LICENSE.md](LICENSE.md) for attribution and exclusions.

## Credits

- **pow** — project lead
- OpenAI Codex assisted with translation, editing, tooling and emulator testing.
- [Fusion Pixel Font](https://github.com/TakWolf/fusion-pixel-font) by TakWolf. The font and its components retain their [own licenses](tools/font/fusion12).
- [DuckStation](https://github.com/stenzek/duckstation) for testing, [xdelta](https://github.com/jmacd/xdelta) for binary patches, and [FFmpeg](https://github.com/FFmpeg/FFmpeg) and [PSX-SPX](https://psx-spx.consoledev.net/cdromfileformats/) for video and disc format references.
- Japanese [box art](https://psxdatacenter.com/images/hires/J/R/SLPS-00905/SLPS-00905-F-ALL.html) via PSX DataCenter.

## Status

All 6,988 identified text-bearing archive entries matched the rebuilt disc. Another 345 entries contain controls or variables only. The project also covers 453 static fields and 36 movie cues. See the [coverage report](docs/coverage.json) and [changelog](docs/CHANGELOG.md).

The layout audit has no warnings under the tested width assumptions. Human proofreading is still needed. Assisted playtesting reached Debris Town and covered three field crossings. Later checks included two-controller input, card loading, arena rewards and the new font. A complete playthrough, all variants of the graphics and physical console testing remain outstanding.
