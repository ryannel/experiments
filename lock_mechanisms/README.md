# Lock mechanisms

Open a lock in the explorer and you can follow the key from the keyhole to the part that holds the door shut. Each of the six locks has an animated cutaway and a 3D model you can turn in your browser. The Blender scenes and Python scripts are here too, if you want to take one apart or build your own.

![Cutaway of the pin tumbler lock](explorer/covers/pin.webp)

The complete checkout is about 101 MiB, including the films. For just the editable scenes, builders and skills (about 15 MiB), use `git sparse-checkout set lock_mechanisms/blender lock_mechanisms/.agents` in place of the sparse-checkout command below.

## Run the explorer

With Git and Python 3 installed, run these commands in a terminal.

```sh
git clone --filter=blob:none --sparse https://github.com/ryannel/experiments.git
cd experiments
git sparse-checkout set lock_mechanisms
cd lock_mechanisms
python3 serve.py
```

Open [the lock collection](http://127.0.0.1:8767/explorer.html). Select a lock, choose a chapter and play the film. **Show labels** pauses the film so you can inspect its parts. To embed the explorer in an article, follow the [embedding instructions](EMBED.md).

## Open a model

Open any of these scenes in Blender and press Space to play. Each has a matching input and a second scene where a different key or combination leaves the lock closed.

| Lock | Matching input | Mismatched input |
| --- | --- | --- |
| Pin tumbler | [Open scene](blender/models/pin-correct.blend) | [Open scene](blender/models/pin-wrong.blend) |
| Wafer | [Open scene](blender/models/wafer-correct.blend) | [Open scene](blender/models/wafer-wrong.blend) |
| Lever | [Open scene](blender/models/lever-correct.blend) | [Open scene](blender/models/lever-wrong.blend) |
| Disc detainer | [Open scene](blender/models/disc-correct.blend) | [Open scene](blender/models/disc-wrong.blend) |
| Warded | [Open scene](blender/models/warded-correct.blend) | [Open scene](blender/models/warded-wrong.blend) |
| Combination | [Open scene](blender/models/combination-correct.blend) | [Open scene](blender/models/combination-wrong.blend) |

The [study scenes](blender/studies/) let you inspect individual lessons, including the mushroom driver, toothed sidebar and detector lever. The [GLB files](explorer/models/) contain the models used for the browser parts view. The cutaways and enlarged clearances are for teaching. Dimensions in these scenes are illustrative.

## Build a scene from source

The opening scenes were tested with Blender 5.2.3. Put `blender` on your PATH or set `BLENDER` to its executable. From the experiment folder, build a fresh scene with:

```sh
cd blender
python3 run_blender.py -b --python-exit-code 1 -P build_whole_library.py -- --family pin --mode correct --no-preview
```

Open `generated/pin-correct.blend` to inspect the result. Try `wafer`, `disc`, `warded` or `combination` with the same command. The lever lock has its own builder:

```sh
python3 run_blender.py -b --python-exit-code 1 -P build_whole_lever.py -- --mode wrong --no-preview
```

Both builders accept `--mode correct` and `--mode wrong`. Use `--render` in place of `--no-preview` to render the frame sequence. On macOS, run Blender from a session with access to Metal. The built-in device check stops early if Blender has no GPU access.

### How the pin tumbler film works

In [whole_pin.py](blender/whole_pin.py), `key_profile` defines the cuts along the blade. As the key slides in, `pin_support` calculates where each rounded pin touches that profile. The same profile drives the visible key and the pin motion. In the wrong-key scene, one cut is lower, leaving its driver across the shear line.

[build_whole_library.py](blender/build_whole_library.py) samples that motion, sets keyframes and positions the camera. To adapt the lock, change the cut heights in `CODES`, rebuild both inputs and scrub the two scenes side by side. To make a movie of the matching input, render with `--render` and encode the frames with FFmpeg from the `blender` directory:

```sh
ffmpeg -framerate 24 -start_number 1 -i frames/whole-library/pin-correct/%04d.png -c:v libx264 -pix_fmt yuv420p -movflags +faststart generated/pin-correct.mp4
```

## Make and review your own lock

Open this experiment folder as your agent workspace. The skills also work as checklists you can read alongside Blender.

- [Lock modeling](.agents/skills/lock-modeling/SKILL.md) starts with a real lock and follows how its parts fit and move. Try “Use lock-modeling to build an animated cutaway of this cabinet lock from the attached drawings.”
- [Lock review](.agents/skills/lock-review/SKILL.md) checks the model and the film. Try “Use lock-review on my Blender scene. Inspect the key as it enters, find what stops a wrong key and check whether the front pin is visible in the exported film.”

## Reuse

You can use these files in personal and commercial projects. The code and skills use MIT. The models and films use CC BY 4.0. See the [licences and attribution example](LICENSE.md).
