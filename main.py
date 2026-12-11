# Command-line entry point: parses arguments and runs the enhancement pipeline.
import argparse
from functools import partial
from util_fns.adjust_brightness import adjust_brightness_contrast
from util_fns.clahe import apply_clahe
from util_fns.input_loader import iter_images_from_directory
from util_fns.output_saver import save_output_image
from util_fns.reduce_noise import DENOISE_METHODS, reduce_noise
from util_fns.sharpen import sharpen_image


def positive_odd_int(value: str) -> int:
    number = int(value)
    if number < 1 or number % 2 == 0:
        raise argparse.ArgumentTypeError(f"{value} is not a positive odd number")
    return number


def positive_float(value: str) -> float:
    number = float(value)
    if number <= 0:
        raise argparse.ArgumentTypeError(f"{value} must be greater than 0")
    return number


def positive_int(value: str) -> int:
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError(f"{value} must be at least 1")
    return number


parser = argparse.ArgumentParser(description="Batch image enhancer.")

# Enhancement flags (combine freely; applied in the order listed below)
steps = parser.add_argument_group(
    "enhancements", "Applied in this order: denoise, CLAHE, "
    "brightness/contrast, sharpen.")
steps.add_argument("-d", "--denoise", action="store_true",
                   help="Reduce image noise.")
steps.add_argument("-c", "--clahe", action="store_true",
                   help="Automatically boost local contrast (CLAHE).")
steps.add_argument("-b", "--adjust-bc", action="store_true",
                   help="Adjust the brightness and contrast.")
steps.add_argument("-s", "--sharpen", action="store_true",
                   help="Sharpen the image with an unsharp mask.")

# Settings for each enhancement
settings = parser.add_argument_group("settings")
settings.add_argument("--denoise-method", choices=DENOISE_METHODS,
                      default="gaussian",
                      help="gaussian is fast; bilateral keeps edges sharp. Default: %(default)s.")
settings.add_argument("--blur-kernel", type=positive_odd_int, default=5,
                      help="Denoise neighborhood size in pixels (odd). Default: %(default)s.")
settings.add_argument("--clip-limit", type=positive_float, default=2.0,
                      help="CLAHE strength; higher also amplifies noise. Default: %(default)s.")
settings.add_argument("--tile-size", type=positive_int, default=8,
                      help="CLAHE grid size (tiles per side). Default: %(default)s.")
settings.add_argument("--contrast", type=float, default=1.25,
                      help="Contrast multiplier (1.0 = no change). Default: %(default)s.")
settings.add_argument("--brightness", type=float, default=32.5,
                      help="Brightness offset (0 = no change). Default: %(default)s.")
settings.add_argument("--sharpen-amount", type=float, default=1.0,
                      help="Sharpening strength (0 = no change). Default: %(default)s.")
settings.add_argument("--sharpen-radius", type=positive_float, default=1.0,
                      help="Blur sigma used to find edges, in pixels. Default: %(default)s.")

# Positional arguments
parser.add_argument("SourceDirectory", type=str,
                    help="The source directory containing the input images.")
parser.add_argument("OutputDirectory", type=str,
                    help="The output directory to save the enhanced images into.")

args = parser.parse_args()

# Build the pipeline. partial() fixes each filter's settings so every
# step can be called as step(image).
pipeline = []
if args.denoise:
    pipeline.append(partial(reduce_noise, method=args.denoise_method,
                            kernel_size=args.blur_kernel))
if args.clahe:
    pipeline.append(partial(apply_clahe, clip_limit=args.clip_limit,
                            tile_size=args.tile_size))
if args.adjust_bc:
    pipeline.append(partial(adjust_brightness_contrast,
                            alpha=args.contrast, beta=args.brightness))
if args.sharpen:
    pipeline.append(partial(sharpen_image, amount=args.sharpen_amount,
                            radius=args.sharpen_radius))

if not pipeline:
    parser.error("no enhancement selected; use at least one of "
                 "--denoise, --clahe, --adjust-bc, --sharpen")

# Process one image at a time: load -> enhance -> save, to keep memory low.
count = 0
for filename, image in iter_images_from_directory(args.SourceDirectory):
    for step in pipeline:
        image = step(image)  # each step builds on the previous result
    save_output_image(filename, image, args.OutputDirectory)
    count += 1

print(f"Done: {count} image(s) saved to '{args.OutputDirectory}'.")
