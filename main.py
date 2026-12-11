# Command-line entry point: parses arguments and runs the enhancement pipeline.
import argparse
from util_fns.adjust_brightness import adjust_brightness_contrast
from util_fns.input_loader import iter_images_from_directory
from util_fns.output_saver import save_output_image
from util_fns.sharpen import sharpen_image
from util_fns.reduce_noise import reduce_noise

parser = argparse.ArgumentParser(description="Batch image enhancer.")

# Enhancement flags (combine freely; applied in the order listed below)
parser.add_argument("-d", "--denoise", action="store_true",
                    help="Reduce the image noise by applying Gaussian Blur.")
parser.add_argument("-b", "--adjust-bc", action="store_true",
                    help="Adjust the brightness and contrast.")
parser.add_argument("-s", "--sharpen", action="store_true",
                    help="Sharpen the image using a high-pass filter.")

# Positional arguments
parser.add_argument("SourceDirectory", type=str,
                    help="The source directory containing the input images.")
parser.add_argument("OutputDirectory", type=str,
                    help="The output directory to save the enhanced images into.")

args = parser.parse_args()

# Pipeline order matters: denoise first (so sharpening isn't blurred away),
# then brightness/contrast, then sharpen.
pipeline = []
if args.denoise:
    pipeline.append(reduce_noise)
if args.adjust_bc:
    pipeline.append(adjust_brightness_contrast)
if args.sharpen:
    pipeline.append(sharpen_image)

if not pipeline:
    parser.error("no enhancement selected; use at least one of "
                 "--denoise, --adjust-bc, --sharpen")

# Process one image at a time: load -> enhance -> save, to keep memory low.
count = 0
for filename, image in iter_images_from_directory(args.SourceDirectory):
    for step in pipeline:
        image = step(image)  # each step builds on the previous result
    save_output_image(filename, image, args.OutputDirectory)
    count += 1

print(f"Done: {count} image(s) saved to '{args.OutputDirectory}'.")
