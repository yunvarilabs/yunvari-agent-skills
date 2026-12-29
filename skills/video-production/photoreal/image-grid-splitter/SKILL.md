---
name: image-grid-splitter
description: "Cuts image grids (2x2, 3x3, 4x4) from image generators into single scene images by finding the real cell borders pixel by pixel, and warns about blurry, duplicate or empty cells. Use when asked to split a grid, contact sheet or collage into separate images."
license: MIT
compatibility: "Requires Python 3.9+, NumPy, OpenCV."
metadata:
  author: Yunvari Labs
  version: "0.1.0"
  requires: "python numpy opencv"
---

# Image grid splitter

```
python scripts/split_grid.py GRID.jpg OUT_DIR --rows 3 --cols 3 --aspect 16:9 --size 1920x1080 --name scene
```
Vertical: `--aspect 9:16 --size 1080x1920`. Without `--size` the original pixels are kept. The source is not modified and existing files are not replaced without `--overwrite`.

**Open `grid_check.jpg` every time.** It shows the cut lines.

- `seam` or `gutter`: the border was really found.
- `equal_split`: no visible border, the image was divided equally. Check it closely.
- `enlargement`: a cell of a 4x4 grid is small for full screen. Use it for a short shot or create that scene as a single image.
- `very blurry`, `almost identical`, `flat strip`: open the cell. If it is bad, create only that scene again, not the whole grid.

For cropping a single picture use `image-edit`.
