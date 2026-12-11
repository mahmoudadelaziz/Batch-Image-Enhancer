from typing import Optional, Tuple

import cv2
import numpy as np

ROTATIONS = {
    90: cv2.ROTATE_90_CLOCKWISE,
    180: cv2.ROTATE_180,
    270: cv2.ROTATE_90_COUNTERCLOCKWISE,
}


def crop(image: np.ndarray, box: Tuple[int, int, int, int]) -> np.ndarray:
    """
    Crops an image to a rectangle.

    Args:
        image (np.ndarray): The input image.
        box (Tuple[int, int, int, int]): (x, y, width, height) in pixels,
            measured from the top-left corner. Parts outside the image
            are ignored.

    Returns:
        np.ndarray: The cropped image.

    Raises:
        ValueError: If the rectangle doesn't overlap the image.
    """
    x, y, width, height = box
    image_height, image_width = image.shape[:2]
    x0, y0 = max(x, 0), max(y, 0)
    x1, y1 = min(x + width, image_width), min(y + height, image_height)
    if x0 >= x1 or y0 >= y1:
        raise ValueError(f"crop box {box} is outside the "
                         f"{image_width}x{image_height} image")
    return image[y0:y1, x0:x1].copy()


def rotate(image: np.ndarray, degrees: int) -> np.ndarray:
    """
    Rotates an image clockwise by 90, 180 or 270 degrees (lossless).
    """
    if degrees not in ROTATIONS:
        raise ValueError("degrees must be 90, 180 or 270")
    return cv2.rotate(image, ROTATIONS[degrees])


def resize(image: np.ndarray,
           max_width: Optional[int] = None,
           max_height: Optional[int] = None) -> np.ndarray:
    """
    Shrinks an image to fit within max_width x max_height, keeping its
    aspect ratio. Images that already fit are returned unchanged; images
    are never enlarged.

    Args:
        image (np.ndarray): The input image.
        max_width (Optional[int]): Maximum width in pixels, or None.
        max_height (Optional[int]): Maximum height in pixels, or None.

    Returns:
        np.ndarray: The resized image.
    """
    height, width = image.shape[:2]
    scale = 1.0
    if max_width:
        scale = min(scale, max_width / width)
    if max_height:
        scale = min(scale, max_height / height)
    if scale >= 1.0:
        return image
    new_size = (max(1, round(width * scale)), max(1, round(height * scale)))
    # INTER_AREA averages pixels when shrinking, which avoids jagged edges.
    return cv2.resize(image, new_size, interpolation=cv2.INTER_AREA)


def to_grayscale(image: np.ndarray) -> np.ndarray:
    """
    Converts an image to grayscale.

    The result keeps 3 identical channels so that any later step (such
    as CLAHE, which expects color) still works on it.
    """
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    return cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
