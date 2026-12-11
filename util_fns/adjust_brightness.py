import cv2
import numpy as np


def adjust_brightness_contrast(imageObject: np.ndarray,
                               alpha: float = 1.25,
                               beta: float = 32.5) -> np.ndarray:
    """
    Adjusts brightness and contrast with a linear transform:
    output = alpha * pixel + beta, clipped to [0, 255].

    Args:
        imageObject (np.ndarray): The input image (BGR).
        alpha (float): Contrast multiplier. 1.0 means no change.
        beta (float): Brightness offset added to every pixel. 0 means no change.

    Returns:
        np.ndarray: The adjusted image.
    """
    return cv2.convertScaleAbs(imageObject, alpha=alpha, beta=beta)
