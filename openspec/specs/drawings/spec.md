# drawings Specification

## Purpose
TBD - created by archiving change add-drawn-images. Update Purpose after archive.

## Requirements

### Requirement: Scripted images with an exact answer key

The authoring scripts SHALL draw candidate images from a seed, SHALL return the answer key computed from
the drawing's own construction, and SHALL reject layouts that fail the legibility checks.

#### Scenario: reproducible image
- **WHEN** a generator runs twice with the same arguments
- **THEN** it writes identical images and the same answer key

#### Scenario: illegible layout
- **WHEN** a sampled layout has strings running together, three strings meeting at one point or rings that almost coincide
- **THEN** the generator discards it and tries the next seed
