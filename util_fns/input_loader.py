import os
import cv2
import numpy as np
from typing import Dict, Iterator, Tuple
from rich import print

SUPPORTED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff'}


def iter_images_from_directory(directory: str) -> Iterator[Tuple[str, np.ndarray]]:
    """
    Yields valid images from a directory one at a time.

    Only files with a supported extension (.jpg, .jpeg, .png, .bmp, .tiff)
    are read. Unreadable files are skipped with a warning.

    Args:
        directory (str): The path to the directory containing images.

    Yields:
        Tuple[str, np.ndarray]: (fileName, imageArray) for each loaded image.
    """
    if not os.path.isdir(directory):
        print(f"Error: Directory not found at '{directory}'")
        return

    print(f"Scanning for images in '{directory}'...")
    for file in sorted(os.listdir(directory)):
        extension = os.path.splitext(file)[1].lower()
        if extension not in SUPPORTED_EXTENSIONS:
            continue

        image_path = os.path.join(directory, file)
        image = cv2.imread(image_path)
        if image is None:
            print(f"Warning: Could not read file, it might be corrupted: {image_path}")
            continue
        yield file, image


def load_images_from_directory(directory: str) -> Dict[str, np.ndarray]:
    """
    Loads all valid images from a directory into memory at once.

    Prefer iter_images_from_directory for large folders.

    Returns:
        Dict[str, np.ndarray]: {fileName: imageArray}, or an empty dict.
    """
    return dict(iter_images_from_directory(directory))
