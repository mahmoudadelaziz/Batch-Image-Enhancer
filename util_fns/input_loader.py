import os
import cv2
import numpy as np
from typing import Dict, Iterator, List, Optional, Tuple
from rich import print

SUPPORTED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif', '.webp'}


def find_image_files(directory: str, recursive: bool = False,
                     exclude: Optional[str] = None) -> List[str]:
    """
    Lists supported image files in a directory, without loading them.

    Args:
        directory (str): The directory to search.
        recursive (bool): Also search subdirectories.
        exclude (Optional[str]): A directory to skip while searching, e.g.
            the output directory when it sits inside the source directory.

    Returns:
        List[str]: Paths relative to `directory`, sorted.
    """
    excluded = os.path.abspath(exclude) if exclude else None
    found = []
    for root, subdirs, files in os.walk(directory):
        if recursive:
            # Editing subdirs in place tells os.walk not to enter them.
            subdirs[:] = [d for d in subdirs
                          if os.path.abspath(os.path.join(root, d)) != excluded]
        else:
            subdirs.clear()
        for file in files:
            if os.path.splitext(file)[1].lower() in SUPPORTED_EXTENSIONS:
                found.append(os.path.relpath(os.path.join(root, file), directory))
    return sorted(found)


def load_image(path: str) -> Optional[np.ndarray]:
    """Loads one image, or returns None if it can't be read."""
    return cv2.imread(path)


def iter_images_from_directory(directory: str, recursive: bool = False,
                               exclude: Optional[str] = None
                               ) -> Iterator[Tuple[str, np.ndarray]]:
    """
    Yields valid images from a directory one at a time.

    Unreadable files are skipped with a warning.

    Yields:
        Tuple[str, np.ndarray]: (relative path, image) for each image.
    """
    if not os.path.isdir(directory):
        print(f"Error: Directory not found at '{directory}'")
        return
    for relative_path in find_image_files(directory, recursive, exclude):
        image = load_image(os.path.join(directory, relative_path))
        if image is None:
            print(f"Warning: Could not read file, it might be corrupted: "
                  f"{relative_path}")
            continue
        yield relative_path, image


def load_images_from_directory(directory: str) -> Dict[str, np.ndarray]:
    """
    Loads all valid images from a directory into memory at once.

    Prefer iter_images_from_directory for large folders.

    Returns:
        Dict[str, np.ndarray]: {fileName: imageArray}, or an empty dict.
    """
    return dict(iter_images_from_directory(directory))
