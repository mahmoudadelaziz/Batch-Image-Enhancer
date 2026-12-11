"""
Builds the enhancement pipeline from parsed command-line arguments.

Each step has a name (used by --ops) and a builder that reads its settings
from the arguments and returns a function that takes and returns an image.
"""
import argparse
from functools import partial
from typing import Callable, Dict, List

import numpy as np

from util_fns.adjust_brightness import adjust_brightness_contrast
from util_fns.clahe import apply_clahe
from util_fns.color import gamma_correct, white_balance
from util_fns.reduce_noise import reduce_noise
from util_fns.sharpen import sharpen_image
from util_fns.transforms import crop, resize, rotate, to_grayscale

Step = Callable[[np.ndarray], np.ndarray]


def _crop(args: argparse.Namespace) -> Step:
    if args.crop is None:
        raise ValueError("the 'crop' step needs --crop X,Y,WIDTH,HEIGHT")
    return partial(crop, box=args.crop)


def _rotate(args: argparse.Namespace) -> Step:
    if args.rotate is None:
        raise ValueError("the 'rotate' step needs --rotate {90,180,270}")
    return partial(rotate, degrees=args.rotate)


def _resize(args: argparse.Namespace) -> Step:
    if not (args.max_width or args.max_height):
        raise ValueError("the 'resize' step needs --max-width and/or --max-height")
    return partial(resize, max_width=args.max_width, max_height=args.max_height)


# Step name -> builder. The order here is the default order, used when
# steps are chosen with flags instead of --ops. Geometry comes first (so
# later steps process fewer pixels), then cleanup, then tone, then
# sharpening, which should come last so nothing blurs it afterwards.
STEP_BUILDERS: Dict[str, Callable[[argparse.Namespace], Step]] = {
    "crop": _crop,
    "rotate": _rotate,
    "resize": _resize,
    "denoise": lambda a: partial(reduce_noise, method=a.denoise_method,
                                 kernel_size=a.blur_kernel),
    "white-balance": lambda a: white_balance,
    "clahe": lambda a: partial(apply_clahe, clip_limit=a.clip_limit,
                               tile_size=a.tile_size),
    "gamma": lambda a: partial(gamma_correct, gamma=a.gamma),
    "adjust-bc": lambda a: partial(adjust_brightness_contrast,
                                   alpha=a.contrast, beta=a.brightness),
    "sharpen": lambda a: partial(sharpen_image, amount=a.sharpen_amount,
                                 radius=a.sharpen_radius),
    "grayscale": lambda a: to_grayscale,
}

STEP_NAMES = list(STEP_BUILDERS)

# On/off steps -> the argparse attribute of the flag that switches them on.
FLAG_ATTRIBUTES = {
    "denoise": "denoise",
    "white-balance": "white_balance",
    "clahe": "clahe",
    "gamma": "gamma_correct",
    "adjust-bc": "adjust_bc",
    "sharpen": "sharpen",
    "grayscale": "grayscale",
}


def is_enabled(name: str, args: argparse.Namespace) -> bool:
    """Whether a step was switched on with its own flag or option."""
    if name == "crop":
        return args.crop is not None
    if name == "rotate":
        return args.rotate is not None
    if name == "resize":
        return bool(args.max_width or args.max_height)
    return getattr(args, FLAG_ATTRIBUTES[name])


def flag_selected_steps(args: argparse.Namespace) -> List[str]:
    """Names of the steps switched on with flags, in the default order."""
    return [name for name in STEP_NAMES if is_enabled(name, args)]


def build_pipeline(names: List[str], args: argparse.Namespace) -> List[Step]:
    """
    Turns a list of step names into a list of image functions.

    Raises:
        ValueError: If a name is unknown or a step is missing a setting.
    """
    unknown = [name for name in names if name not in STEP_BUILDERS]
    if unknown:
        raise ValueError(f"unknown step(s) {', '.join(unknown)}; "
                         f"choose from {', '.join(STEP_NAMES)}")
    return [STEP_BUILDERS[name](args) for name in names]
