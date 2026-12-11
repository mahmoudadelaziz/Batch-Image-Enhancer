import cv2
import numpy as np


def apply_clahe(image: np.ndarray,
                clip_limit: float = 2.0,
                tile_size: int = 8) -> np.ndarray:
    """
    Boosts local contrast with CLAHE (Contrast Limited Adaptive
    Histogram Equalization).

    The image is split into a grid of tiles and contrast is equalized in
    each tile separately, so dark regions are lifted without blowing out
    bright ones. Only the lightness channel (L in LAB color space) is
    changed, so colors don't shift.

    Args:
        image (np.ndarray): The input image (BGR).
        clip_limit (float): Caps how much contrast each tile can gain.
            Higher values give stronger contrast but amplify noise.
        tile_size (int): Number of tiles along each side of the grid.

    Returns:
        np.ndarray: The contrast-enhanced image.
    """
    lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
    l_channel, a_channel, b_channel = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=clip_limit,
                            tileGridSize=(tile_size, tile_size))
    lab = cv2.merge((clahe.apply(l_channel), a_channel, b_channel))
    return cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
