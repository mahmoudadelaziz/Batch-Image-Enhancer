import cv2
import numpy as np


def sharpen_image(image: np.ndarray,
                  amount: float = 1.0,
                  radius: float = 1.0) -> np.ndarray:
    """
    Sharpens an image with an unsharp mask.

    A blurred copy is subtracted from the original to isolate the edges,
    and those edges are added back scaled by `amount`:
        output = image + amount * (image - blurred)

    Args:
        image (np.ndarray): The input image (BGR).
        amount (float): Sharpening strength. 0 means no change; 0.5-2 is typical.
        radius (float): Gaussian blur sigma in pixels. Larger values
            emphasize broader edges; smaller values emphasize fine detail.

    Returns:
        np.ndarray: The sharpened image.
    """
    if radius <= 0:
        raise ValueError("radius must be positive")
    blurred = cv2.GaussianBlur(image, (0, 0), radius)
    # addWeighted computes (1 + amount) * image - amount * blurred,
    # and saturates the result to the 0-255 range.
    return cv2.addWeighted(image, 1.0 + amount, blurred, -amount, 0)
