import cv2
import numpy as np

DENOISE_METHODS = ("gaussian", "bilateral")


def reduce_noise(imageObject: np.ndarray,
                 method: str = "gaussian",
                 kernel_size: int = 5) -> np.ndarray:
    """
    Reduces image noise.

    Methods:
        gaussian:  Fast, but blurs edges along with the noise.
        bilateral: Averages only pixels that are close in both position and
                   color, so flat areas are smoothed while edges stay sharp.
                   Slower than gaussian.

    Args:
        imageObject (np.ndarray): The input image (BGR).
        method (str): "gaussian" or "bilateral".
        kernel_size (int): Neighborhood size in pixels. Must be odd for
            gaussian; used as the filter diameter for bilateral.

    Returns:
        np.ndarray: The denoised image.
    """
    if method == "gaussian":
        if kernel_size < 1 or kernel_size % 2 == 0:
            raise ValueError("kernel_size must be a positive odd number")
        return cv2.GaussianBlur(imageObject, (kernel_size, kernel_size), 0)
    if method == "bilateral":
        # sigmaColor/sigmaSpace of 75 are common defaults for 8-bit images.
        return cv2.bilateralFilter(imageObject, kernel_size, 75, 75)
    raise ValueError(f"unknown denoise method '{method}', "
                     f"expected one of {DENOISE_METHODS}")
