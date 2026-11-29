---
title: Glitcher
description: "Open-source glitch / datamosh tool for VFX: digital hallucination effects on keyed people, image sequences and EXR, with a DaVinci Resolve plugin and Fusion node."
featureimage:
weight: 10
draft: false
---
[Link here.](https://github.com/RobinPeutlschmid/Glitcher)

**"Digital hallucination" glitch for VFX: transparent cut-outs and image sequences in, temporally coherent, re-renderable glitch out.**

Glitcher takes a keyed person (PNG with alpha, or EXR) and breaks them apart with JPEG rot, block shifts, slices, pixel sorting, smears, RGB splits, echoes, frame holds and datamosh. It does this in a way that holds up in a shot: the glitch is deterministic (same seed, same pixels), follows the subject, can turn with them in fake 3D, and can be timed to keyframes, to the subject's motion or to a soundtrack.

## Features

[](https://github.com/RobinPeutlschmid/Glitcher#features)

- **Native engine (2.0).** Frames are rendered by `glitch_core`, a multithreaded Rust engine, in the editor's preview and playback, in renders and on the command line. Measured on 2 cores: about 3x faster than the Python renderer at 4K, 2x at HD; more cores help it more. Without the engine Glitcher falls back to the Python renderer (see _Run from source_).
- **A Fusion node.** The same engine as a node on Resolve's Fusion page and in Fusion Studio (`fusion/`): live in the comp, with pose estimation, body parts, plates, hits, appear / vanish, a follow box, motion-reactive timing and a glitch matte output.
- **13 effects**, each with its own strength: `jpeg`, `blocks`, `slices`, `wave`, `sort`, `smear`, `split`, `tint`, `scanlines`, `noise`, plus the time effects `echo` (ghost trails), `stutter` (frame hold) and `mosh` (datamosh motion bleed). The wave warp is off unless you tick it (or `--gain wave=1`). Each also has a **size** (the × box next to it, `--scale blocks=2,scanlines=3`): bigger blocks, tears, wave bands, sorted columns, smears, RGB offset, scanline spacing, JPEG macroblocks (8 × n px), grain (n px), echo and freeze areas.
- **Low resolution.** Draw the person as if they were only so many pixels tall (_Low res_, `--lowres 64`), steadily, and/or in short **resolution drops** (`--drops 1`) that snap to a much coarser grid and back. The glitch effects still draw sharp on top; parts kept clean stay sharp. The size is relative to the layout box, so the preview and the 4K render match.
- **Layout and canvas per axis.** _Box grow X / Y_ (`--grow 0.3,0`) spreads the glitch further from the body sideways and up / down separately; _Canvas padding X / Y_ (`--pad 0.2,0.05`) gives it room past the frame edge.
- **Frame-exact and deterministic.** Rendering frames 40–60 alone gives exactly the same pixels as a full render, time effects included, so you can fix one section without re-rendering the whole shot.
- **Fake 3D.** The glitch volume turns with the subject (yaw / pitch / roll / camera distance). The angles come from `estimate_pose.py` (MediaPipe) or from a CSV.
- **Body-part targeting.** Glitch only the head, keep the face clean, or send datamosh to the arms only (`--only`, `--protect`, `--target`).
- **Timing.**
    - Keyframe curves and forced hits.
    - Materialise / dematerialise transitions.
    - Motion-reactive intensity: the glitch calms down when the subject holds still.
- **Sound-reactive.** Load a WAV or MP3 and pick the passage. Loudness drives the glitch and detected beats fire bursts.
- **Background plate.** Composite over the clean plate and let the glitch spill into it.
- **Glitch pass.** A matte of where the glitch is, rendered alongside every frame, so the comp can glow, grade or regrain just the glitch.
- **DaVinci Resolve plugin.** Send the clip under the playhead to Glitcher. The glitch, its pass and a ready Fusion comp come back.
- **Editor (GUI).**
    - Live preview, playback and a timeline.
    - A Pose tab with hint keyframes and an Audio tab.
    - Undo / redo.
    - Presets (Ctrl+S / Ctrl+O, with autosave).
    - Dark and light themes.
- **Pipeline-friendly.**
    - Linear or display EXR in and out, half or float, premultiplied or straight alpha.
    - The editor's **Copy CLI command** button gives the exact command line for what you see, for batch renders and render farms.

