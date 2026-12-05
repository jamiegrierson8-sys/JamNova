# worlds/

One folder per environment, created by the environment-artist skill:

```
worlds/<slug>/
  brief.md          what the space is for, constraints, budget
  style-bible.md    palette, shape language, scale chart, prompt prefix
  asset-plan.md     every distinct asset: tier, size, budget, source, count
  cameras.json      fixed capture views used for every review round
  captures/         NN-<view>.png from Studio's screen_capture
  layout.json       (World Builder flow) instance positions exported from Blender
  log.md            what was built, asset IDs, generations spent, global settings changed
```

Contents are git-ignored; only this README is tracked.
