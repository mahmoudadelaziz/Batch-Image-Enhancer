# Batch Image Enhancer

A simple Python command-line tool for applying image enhancement operations to entire directories of images in one go.

---

## Features

- **Noise Reduction** — Gaussian blur (fast) or bilateral filter (keeps edges sharp)
- **CLAHE Auto Contrast** — Lifts dark areas region by region without blowing out bright ones
- **Brightness & Contrast Adjustment** — Linear `alpha * pixel + beta` scaling with configurable values
- **Sharpening** — Unsharp mask with adjustable strength and radius
- **Configurable** — Every filter setting can be changed from the command line
- **Batch Processing** — Processes all supported images in a directory, one at a time to keep memory low
- **Non-destructive Output** — Saves enhanced images with an `enhanced_` prefix to a separate output directory, leaving originals untouched

---

## Supported Formats

`.jpg` · `.jpeg` · `.png` · `.bmp` · `.tiff`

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

| Flag | Long form     | Description                                  |
|------|---------------|----------------------------------------------|
| `-d` | `--denoise`   | Reduce noise                                 |
| `-c` | `--clahe`     | Automatically boost local contrast (CLAHE)   |
| `-b` | `--adjust-bc` | Adjust brightness and contrast               |
| `-s` | `--sharpen`   | Sharpen edges with an unsharp mask           |

Flags can be combined freely. Selected enhancements are chained in a fixed order: **denoise → CLAHE → brightness/contrast → sharpen** (denoising after sharpening would blur the sharpening away). At least one flag is required.

### Settings

| Option             | Default    | Description                                              |
|--------------------|------------|----------------------------------------------------------|
| `--denoise-method` | `gaussian` | `gaussian` (fast) or `bilateral` (keeps edges sharp)     |
| `--blur-kernel`    | `5`        | Denoise neighborhood size in pixels (odd number)         |
| `--clip-limit`     | `2.0`      | CLAHE strength; higher values also amplify noise         |
| `--tile-size`      | `8`        | CLAHE grid size (tiles per side)                         |
| `--contrast`       | `1.25`     | Contrast multiplier (`1.0` = no change)                  |
| `--brightness`     | `32.5`     | Brightness offset (`0` = no change)                      |
| `--sharpen-amount` | `1.0`      | Sharpening strength (`0` = no change)                    |
| `--sharpen-radius` | `1.0`      | Blur sigma used to find edges, in pixels                 |

Run `python main.py -h` for the full list.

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

**Brighten without changing contrast:**
```bash
python main.py -b --contrast 1.0 --brightness 20 ./input_images ./output_images
```

Enhanced images will be saved as `enhanced_<original_filename>` in the output directory. The output directory is created automatically if it doesn't exist.

---

## Project Structure

```
Batch-Image-Enhancer/
├── util_fns/
│   ├── input_loader.py         # Loads supported images from a directory
│   ├── output_saver.py         # Saves processed images to the output directory
│   ├── adjust_brightness.py    # Brightness and contrast adjustment
│   ├── clahe.py                # CLAHE auto contrast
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
