## Why

The tech paper puts position, direction, path and counting with occlusion first (docs/DESIGN.md D9), and
the organisers reject AI-generated images (D7). Drawing the images with our own scripts gives every
answer key by construction, lets each variant get a fresh image, and lets a script reject layouts a
person could misread (near-parallel strings, three strings meeting at one point, rings that almost
coincide).

## What Changes

- `scripts/drawings/`: generators for tangled strings (kites, balloons; C3), an arrow to one house in a
  row (A2) and overlapping cup rings on a napkin (A1, drawn). Each takes a seed, searches forward to the
  first layout that passes its legibility checks, and returns the image with its answer key.
- `scripts/draw.py <kind> ... --out <png>`: writes the image and prints the key and the checks as JSON.
  The command line goes into the candidate's `notes`, so every image can be rebuilt.
- Unit tests: same seed gives the same image and key; checks hold on the output.

## Non-goals

No photos (the owner takes those later), no AI-generated or traced images, no new hfe26 layer: the
drawings are authoring tools, not part of the screening pipeline.

## Falsified by

A human check where an adult reads a drawn image differently from its key, or the remote screen solving
every drawn family on all draws.

## Cost

Local CPU only. Screening the resulting families uses the remote route already approved (D10).
