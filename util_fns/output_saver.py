import os
import cv2
import numpy as np
from typing import Dict, List, Optional

OUTPUT_FORMATS = ("jpg", "png", "webp", "bmp", "tiff")


def output_path(relative_path: str, output_directory: str,
                output_format: Optional[str] = None) -> str:
    """
    Works out where an enhanced image is saved:
    <output_directory>/<same subfolders>/enhanced_<name>.<ext>

    Args:
        relative_path (str): The image's path relative to the source folder.
        output_directory (str): The output folder.
        output_format (Optional[str]): New file extension, or None to keep
            the original one.
    """
    folder, filename = os.path.split(relative_path)
    stem, extension = os.path.splitext(filename)
    if output_format:
        extension = "." + output_format
    return os.path.join(output_directory, folder, f"enhanced_{stem}{extension}")


def encoding_params(path: str, quality: Optional[int]) -> List[int]:
    """OpenCV write options for the file type, e.g. JPEG/WebP quality."""
    if quality is None:
        return []
    extension = os.path.splitext(path)[1].lower()
    if extension in (".jpg", ".jpeg"):
        return [cv2.IMWRITE_JPEG_QUALITY, quality]
    if extension == ".webp":
        return [cv2.IMWRITE_WEBP_QUALITY, quality]
    return []  # Other formats are lossless; quality doesn't apply.


def save_image(path: str, image: np.ndarray,
               quality: Optional[int] = None) -> bool:
    """
    Saves an image, creating its folder if needed.

    Args:
        path (str): Where to save; the extension picks the format.
        image (np.ndarray): The image to save.
        quality (Optional[int]): 1-100 for JPEG and WebP; ignored otherwise.

    Returns:
        bool: True if the file was written.
    """
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    return cv2.imwrite(path, image, encoding_params(path, quality))


def save_output_image(filename: str, image: np.ndarray,
                      output_directory: str) -> bool:
    """Saves one image as 'enhanced_<filename>' in the output directory."""
    return save_image(output_path(filename, output_directory), image)


def save_output_images(output_images: Dict[str, np.ndarray],
                       output_directory: str) -> None:
    """
    Saves several images to the output directory.

    Args:
        output_images (Dict[str, np.ndarray]): {fileName: imageArray}.
        output_directory (str): The path to the output directory.
    """
    for filename, image in output_images.items():
        save_output_image(filename, image, output_directory)
