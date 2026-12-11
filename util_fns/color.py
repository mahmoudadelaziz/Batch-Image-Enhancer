import cv2
import numpy as np


def white_balance(image: np.ndarray) -> np.ndarray:
    """
    Removes a color cast with the gray-world method.

    Assumes the average color of a scene should be neutral gray, so each
    channel is scaled until its mean matches the mean of all channels.
    Works well on varied scenes; can wrongly "correct" scenes dominated by
    one color (e.g. a forest or a sunset).

    Args:
        image (np.ndarray): The input image (BGR).

    Returns:
        np.ndarray: The color-balanced image.
    """
    channel_means = image.reshape(-1, 3).mean(axis=0)
    gray_mean = channel_means.mean()
    # Avoid dividing by zero on a channel that is completely black.
    scales = gray_mean / np.maximum(channel_means, 1e-6)
    balanced = image.astype(np.float32) * scales
    return np.clip(balanced, 0, 255).astype(np.uint8)


def gamma_correct(image: np.ndarray, gamma: float = 1.2) -> np.ndarray:
    """
    Brightens or darkens mid-tones while leaving pure black and white as
    they are: output = 255 * (pixel / 255) ** (1 / gamma).

    Args:
        image (np.ndarray): The input image (BGR).
        gamma (float): Above 1 brightens mid-tones, below 1 darkens them,
            1.0 means no change.

    Returns:
        np.ndarray: The corrected image.
    """
    if gamma <= 0:
        raise ValueError("gamma must be positive")
    # A lookup table maps each of the 256 possible values once, which is
    # much faster than computing the power for every pixel.
    table = (255 * (np.arange(256) / 255) ** (1 / gamma)).round().astype(np.uint8)
    return cv2.LUT(image, table)
