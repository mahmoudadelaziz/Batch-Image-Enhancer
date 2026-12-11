# Batch Image Enhancer

A simple Python command-line tool for applying image enhancement operations to entire directories of images in one go.

---

## Features

- **Noise Reduction** — Gaussian blur (fast) or bilateral filter (keeps edges sharp)
- **White Balance** — Removes color casts with the gray-world method
- **CLAHE Auto Contrast** — Lifts dark areas region by region without blowing out bright ones
- **Gamma Correction** — Brightens or darkens mid-tones without clipping blacks and whites
- **Brightness & Contrast Adjustment** — Linear `alpha * pixel + beta` scaling with configurable values
- **Sharpening** — Unsharp mask with adjustable strength and radius
- **Transforms** — Crop, rotate, shrink to a maximum size, and convert to grayscale
- **Custom Order** — Run steps in any order with `--ops`
- **Format Conversion** — Save as JPEG, PNG, WebP, BMP or TIFF, with adjustable JPEG/WebP quality
- **Recursive Mode** — Process subfolders and keep the same folder structure in the output
- **Progress Bar** — Shows progress and time remaining, then a summary of saved and skipped images
- **Batch Processing** — Images are processed one at a time to keep memory low; one bad image doesn't stop the batch
- **Non-destructive Output** — Saves enhanced images with an `enhanced_` prefix to a separate output directory, leaving originals untouched

---

## Supported Formats

**Input:** `.jpg` · `.jpeg` · `.png` · `.bmp` · `.tiff` · `.tif` · `.webp`

**Output:** `jpg` · `png` · `webp` · `bmp` · `tiff`

---

## Requirements

- Python >= 3.9
- [uv](https://github.com/astral-sh/uv) (recommended) or pip

---

## Installation

**Clone the repository:**

```bash
git clone https://github.com/mahmoudadelaziz/Batch-Image-Enhancer.git
cd Batch-Image-Enhancer
```

**Install dependencies using `uv` (recommended):**

```bash
uv sync
```

**Or using pip:**

```bash
pip install opencv-python rich
```

---

## Usage

```bash
uv run main.py [OPTIONS] <SourceDirectory> <OutputDirectory>
```

or
```bash
python main.py [OPTIONS] <SourceDirectory> <OutputDirectory>
```


### Arguments

| Argument            | Description                                      |
|---------------------|--------------------------------------------------|
| `SourceDirectory`   | Path to the folder containing the input images   |
| `OutputDirectory`   | Path to the folder where enhanced images are saved |

### Enhancements

| Flag | Long form         | Description                                  |
|------|-------------------|----------------------------------------------|
| `-d` | `--denoise`       | Reduce noise                                 |
| `-w` | `--white-balance` | Remove color casts (gray-world)              |
| `-c` | `--clahe`         | Automatically boost local contrast (CLAHE)   |
| `-g` | `--gamma-correct` | Brighten or darken mid-tones (see `--gamma`) |
| `-b` | `--adjust-bc`     | Adjust brightness and contrast               |
| `-s` | `--sharpen`       | Sharpen edges with an unsharp mask           |
|      | `--grayscale`     | Convert to black and white                   |

### Transforms

Each of these switches its step on when given.

| Option                           | Description                                                      |
|----------------------------------|------------------------------------------------------------------|
| `--crop X,Y,W,H`                 | Crop to a rectangle, in pixels from the top-left corner          |
| `--rotate {90,180,270}`          | Rotate clockwise                                                 |
| `--max-width PX`, `--max-height PX` | Shrink larger images to fit, keeping the aspect ratio (never enlarges) |

### Step order

With flags, steps run in this fixed order:

**crop → rotate → resize → denoise → white-balance → clahe → gamma → adjust-bc → sharpen → grayscale**

Geometry comes first so later steps process fewer pixels, and sharpening comes near the end so nothing blurs it afterwards.

To choose your own order, list the steps with `--ops` instead of using the flags. A step can appear more than once:

```bash
python main.py --ops resize,denoise,clahe,sharpen --max-width 1920 ./input_images ./output_images
```

`--ops` can't be combined with the on/off flags. Transform steps in `--ops` still need their setting (e.g. `resize` needs `--max-width` or `--max-height`).

### Settings

| Option             | Default    | Description                                              |
|--------------------|------------|----------------------------------------------------------|
| `--denoise-method` | `gaussian` | `gaussian` (fast) or `bilateral` (keeps edges sharp)     |
| `--blur-kernel`    | `5`        | Denoise neighborhood size in pixels (odd number)         |
| `--clip-limit`     | `2.0`      | CLAHE strength; higher values also amplify noise         |
| `--tile-size`      | `8`        | CLAHE grid size (tiles per side)                         |
| `--gamma`          | `1.2`      | Above 1 brightens mid-tones, below 1 darkens them        |
| `--contrast`       | `1.25`     | Contrast multiplier (`1.0` = no change)                  |
| `--brightness`     | `32.5`     | Brightness offset (`0` = no change)                      |
| `--sharpen-amount` | `1.0`      | Sharpening strength (`0` = no change)                    |
| `--sharpen-radius` | `1.0`      | Blur sigma used to find edges, in pixels                 |

### Input and output

| Option              | Description                                                            |
|---------------------|------------------------------------------------------------------------|
| `-r`, `--recursive` | Also process subfolders; the output keeps the same folder structure    |
| `--format FORMAT`   | Save as `jpg`, `png`, `webp`, `bmp` or `tiff` instead of the original format |
| `--quality 1-100`   | JPEG/WebP quality; lower means smaller files                           |

Run `python main.py -h` for the full list.

### Exit codes

`0` if every image was saved, `1` if the source folder is missing or any image was skipped (unreadable, crop box outside the image, or an output name clash), `2` for invalid arguments.

---

## Examples

**Sharpen only:**
```bash
python main.py --sharpen ./input_images ./output_images
```

**Denoise and adjust brightness/contrast:**
```bash
python main.py --denoise --adjust-bc ./input_images ./output_images
```

**Edge-preserving denoise, auto contrast, then gentle sharpening:**
```bash
python main.py -d --denoise-method bilateral -c -s --sharpen-amount 0.6 ./input_images ./output_images
```

**Shrink a photo library to 1920px wide WebP files, keeping subfolders:**
```bash
python main.py -r -w -c -s --max-width 1920 --format webp --quality 80 ./photos ./web_photos
```

**Rotate scans and convert them to grayscale:**
```bash
python main.py --rotate 90 --grayscale ./scans ./scans_fixed
```

**Brighten without changing contrast:**
```bash
python main.py -b --contrast 1.0 --brightness 20 ./input_images ./output_images
```

Enhanced images are saved as `enhanced_<original_filename>` in the output directory (with the new extension if `--format` is used). The output directory is created automatically if it doesn't exist.

---

## Project Structure

```
Batch-Image-Enhancer/
├── util_fns/
│   ├── input_loader.py         # Finds and loads images (optionally recursive)
│   ├── output_saver.py         # Output paths, formats and quality
│   ├── adjust_brightness.py    # Brightness and contrast adjustment
│   ├── clahe.py                # CLAHE auto contrast
│   ├── color.py                # White balance and gamma correction
│   ├── pipeline.py             # Step names, default order, pipeline builder
│   ├── transforms.py           # Crop, rotate, resize, grayscale
│   ├── reduce_noise.py         # Gaussian / bilateral noise reduction
│   └── sharpen.py              # Unsharp-mask sharpening
├── main.py                     # Entry point — argument parsing and pipeline orchestration
├── pyproject.toml
├── uv.lock
└── README.md
```

---

## Dependencies

| Package          | Purpose                                 |
|------------------|-----------------------------------------|
| `opencv-python`  | Core image loading, processing, saving  |
| `rich`           | Formatted terminal output               |

---

## License


This project is open source. Feel free to use, modify, and distribute it.
