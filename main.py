# Command-line entry point: parses arguments and runs the enhancement pipeline.
import argparse
import os
import sys
import time
from typing import List, Optional, Set, Tuple

from rich.console import Console
from rich.progress import (BarColumn, MofNCompleteColumn, Progress,
                           TextColumn, TimeElapsedColumn, TimeRemainingColumn)

from util_fns.input_loader import find_image_files, load_image
from util_fns.output_saver import OUTPUT_FORMATS, output_path, save_image
from util_fns.pipeline import (FLAG_ATTRIBUTES, STEP_NAMES, build_pipeline,
                               flag_selected_steps, is_enabled)
from util_fns.reduce_noise import DENOISE_METHODS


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


def quality_value(value: str) -> int:
    number = int(value)
    if not 1 <= number <= 100:
        raise argparse.ArgumentTypeError(f"{value} must be between 1 and 100")
    return number


def crop_box(value: str) -> Tuple[int, int, int, int]:
    try:
        x, y, width, height = (int(part) for part in value.split(","))
    except ValueError:
        raise argparse.ArgumentTypeError(
            f"'{value}' is not in the form X,Y,WIDTH,HEIGHT (e.g. 0,0,800,600)")
    if x < 0 or y < 0 or width < 1 or height < 1:
        raise argparse.ArgumentTypeError(
            "X and Y must be 0 or more; WIDTH and HEIGHT at least 1")
    return x, y, width, height


def step_list(value: str) -> List[str]:
    names = [name.strip() for name in value.split(",") if name.strip()]
    if not names:
        raise argparse.ArgumentTypeError("--ops needs at least one step name")
    return names


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Batch image enhancer.",
        epilog="Steps run in this default order: " + ", ".join(STEP_NAMES)
        + ". Use --ops to choose your own order.")

    steps = parser.add_argument_group(
        "enhancements", "Switch steps on. Combine freely.")
    steps.add_argument("-d", "--denoise", action="store_true",
                       help="Reduce image noise.")
    steps.add_argument("-w", "--white-balance", action="store_true",
                       help="Remove color casts (gray-world method).")
    steps.add_argument("-c", "--clahe", action="store_true",
                       help="Automatically boost local contrast (CLAHE).")
    steps.add_argument("-g", "--gamma-correct", action="store_true",
                       help="Brighten or darken mid-tones (see --gamma).")
    steps.add_argument("-b", "--adjust-bc", action="store_true",
                       help="Adjust the brightness and contrast.")
    steps.add_argument("-s", "--sharpen", action="store_true",
                       help="Sharpen the image with an unsharp mask.")
    steps.add_argument("--grayscale", action="store_true",
                       help="Convert to black and white.")

    transforms = parser.add_argument_group(
        "transforms", "Each of these switches its step on when given.")
    transforms.add_argument("--crop", type=crop_box, metavar="X,Y,W,H",
                            help="Crop to a rectangle, in pixels from the "
                            "top-left corner.")
    transforms.add_argument("--rotate", type=int, choices=(90, 180, 270),
                            help="Rotate clockwise by this many degrees.")
    transforms.add_argument("--max-width", type=positive_int, metavar="PX",
                            help="Shrink images wider than this, keeping "
                            "the aspect ratio.")
    transforms.add_argument("--max-height", type=positive_int, metavar="PX",
                            help="Shrink images taller than this, keeping "
                            "the aspect ratio.")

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
    settings.add_argument("--gamma", type=positive_float, default=1.2,
                          help="Above 1 brightens mid-tones, below 1 darkens. Default: %(default)s.")
    settings.add_argument("--contrast", type=float, default=1.25,
                          help="Contrast multiplier (1.0 = no change). Default: %(default)s.")
    settings.add_argument("--brightness", type=float, default=32.5,
                          help="Brightness offset (0 = no change). Default: %(default)s.")
    settings.add_argument("--sharpen-amount", type=float, default=1.0,
                          help="Sharpening strength (0 = no change). Default: %(default)s.")
    settings.add_argument("--sharpen-radius", type=positive_float, default=1.0,
                          help="Blur sigma used to find edges, in pixels. Default: %(default)s.")

    ordering = parser.add_argument_group("ordering")
    ordering.add_argument("--ops", type=step_list, metavar="STEP,STEP,...",
                          help="Run exactly these steps in this order, e.g. "
                          "'resize,denoise,clahe,sharpen'. Replaces the "
                          "on/off flags above; a step may appear twice.")

    output = parser.add_argument_group("input and output")
    output.add_argument("-r", "--recursive", action="store_true",
                        help="Also process images in subfolders; the output "
                        "keeps the same folder structure.")
    output.add_argument("--format", choices=OUTPUT_FORMATS,
                        help="Save in this format instead of the original one.")
    output.add_argument("--quality", type=quality_value, metavar="1-100",
                        help="JPEG/WebP quality; lower means smaller files. "
                        "Default: OpenCV's (95 for JPEG, 100 for WebP).")

    parser.add_argument("SourceDirectory", type=str,
                        help="The source directory containing the input images.")
    parser.add_argument("OutputDirectory", type=str,
                        help="The output directory to save the enhanced images into.")
    return parser


def choose_steps(parser: argparse.ArgumentParser,
                 args: argparse.Namespace) -> List[str]:
    """Works out which steps to run, and in what order."""
    if args.ops is None:
        names = flag_selected_steps(args)
        if not names:
            parser.error("no enhancement selected; switch on at least one "
                         "step (see -h) or use --ops")
        return names

    # With --ops, the on/off flags would be ambiguous, so reject them.
    flags_used = [name for name in FLAG_ATTRIBUTES if is_enabled(name, args)]
    if flags_used:
        parser.error("use either --ops or step flags, not both "
                     f"(also got: {', '.join(flags_used)})")
    # A transform option given without its step in --ops would be ignored
    # silently, which is almost certainly a mistake.
    for name in ("crop", "rotate", "resize"):
        if is_enabled(name, args) and name not in args.ops:
            parser.error(f"a setting for '{name}' was given, "
                         f"but '{name}' is not in --ops")
    return args.ops


def process_image(relative_path: str, args: argparse.Namespace,
                  pipeline: list, used_paths: Set[str]) -> Optional[str]:
    """
    Loads, enhances and saves one image.

    Returns:
        Optional[str]: None on success, or the reason the image was skipped.
    """
    destination = output_path(relative_path, args.OutputDirectory, args.format)
    # e.g. photo.png and photo.jpg would both become enhanced_photo.webp
    if destination in used_paths:
        return f"another image already saves to {destination}"
    used_paths.add(destination)

    image = load_image(os.path.join(args.SourceDirectory, relative_path))
    if image is None:
        return "could not read it (it might be corrupted)"
    try:
        for step in pipeline:
            image = step(image)  # each step builds on the previous result
    except ValueError as error:
        # One bad image (e.g. smaller than the crop box) shouldn't stop
        # the whole batch.
        return str(error)
    if not save_image(destination, image, args.quality):
        return f"could not write {destination}"
    return None


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    names = choose_steps(parser, args)
    try:
        pipeline = build_pipeline(names, args)
    except ValueError as error:
        parser.error(str(error))

    console = Console()
    if not os.path.isdir(args.SourceDirectory):
        console.print(f"[red]Error:[/red] source directory "
                      f"'{args.SourceDirectory}' not found")
        sys.exit(1)
    if args.quality is not None and (args.format or "jpg") not in ("jpg", "webp"):
        console.print("Note: --quality only affects JPEG and WebP files.")

    files = find_image_files(args.SourceDirectory, args.recursive,
                             exclude=args.OutputDirectory)
    console.print("Steps: " + " -> ".join(names))
    console.print(f"Found {len(files)} image(s) in '{args.SourceDirectory}'.")

    # Process one image at a time: load -> enhance -> save, to keep memory low.
    saved = skipped = 0
    used_paths: Set[str] = set()
    started = time.perf_counter()
    with Progress(TextColumn("Enhancing"), BarColumn(), MofNCompleteColumn(),
                  TimeElapsedColumn(), TextColumn("left:"),
                  TimeRemainingColumn(), console=console) as progress:
        task = progress.add_task("enhance", total=len(files))
        for relative_path in files:
            problem = process_image(relative_path, args, pipeline, used_paths)
            if problem:
                # Printing through the progress console keeps the bar intact.
                progress.console.print(f"[yellow]Skipped[/yellow] "
                                       f"{relative_path}: {problem}")
                skipped += 1
            else:
                saved += 1
            progress.advance(task)

    elapsed = time.perf_counter() - started
    console.print(f"[green]Done:[/green] {saved} saved, {skipped} skipped "
                  f"in {elapsed:.1f}s -> '{args.OutputDirectory}'")
    if skipped:
        sys.exit(1)

if __name__ == "__main__":
    main()
