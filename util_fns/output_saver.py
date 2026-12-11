import os
import cv2
import numpy as np
from typing import Dict
from rich import print


def save_output_image(filename: str, image: np.ndarray,
                      output_directory: str) -> None:
    """
    Saves one image as 'enhanced_<filename>' in the output directory,
    creating the directory if it doesn't exist.

    Args:
        filename (str): The original file name.
        image (np.ndarray): The enhanced image.
        output_directory (str): The path to the output directory.
    """
    os.makedirs(output_directory, exist_ok=True)
    full_path = os.path.join(output_directory, "enhanced_" + filename)
    if not cv2.imwrite(full_path, image):
        print(f"Warning: Failed to save '{full_path}'")


def save_output_images(output_images: Dict[str, np.ndarray],
                       output_directory: str) -> None:
    """
    Saves several images to the output directory.

    Args:
        output_images (Dict[str, np.ndarray]): {fileName: imageArray}.
        output_directory (str): The path to the output directory.
    """
    print(f"Saving the images in '{output_directory}'...")
    for filename, image in output_images.items():
        save_output_image(filename, image, output_directory)
