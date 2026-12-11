import numpy as np
from PIL import Image, ImageDraw

# Minimum share of teal pixels in the corner to treat it as a ScopeGuide overlay.
# The overlay fills most of the corner, while tissue is almost never teal.
SCOPE_GUIDE_MIN_FRACTION = 0.3

# Size of the searched bottom-left corner, as a fraction of image width and height.
# Proportions instead of pixels, because image sizes vary from 570 to 1348 px.
CORNER_FRACTION = 0.35


def find_scope_guide(image: Image.Image) -> tuple[int, int, int, int] | None:
    """Return the ScopeGuide overlay bounds as (xmin, ymin, xmax, ymax) in pixels, or None if absent."""
    # int16 instead of the default uint8, so comparisons cannot overflow the 0-255 range
    pixels = np.asarray(image.convert("RGB"), dtype=np.int16)
    # NumPy arrays are (height, width, channels), unlike PIL's (width, height)
    image_height_px, image_width_px, _ = pixels.shape

    # ScopeGuide is always rendered in the bottom-left corner, so only that area is searched
    corner_top_px = int(image_height_px * (1 - CORNER_FRACTION))
    corner_right_px = int(image_width_px * CORNER_FRACTION)
    corner = pixels[corner_top_px:, :corner_right_px]

    # Teal overlay: strong green, little red, medium blue. Colon tissue is the opposite (red dominates).
    red, green, blue = corner[..., 0], corner[..., 1], corner[..., 2]
    is_teal = (green > 120) & (red < 80) & (blue > 90) & (blue < 180)

    # mean() of a boolean mask is the share of True values
    if is_teal.mean() < SCOPE_GUIDE_MIN_FRACTION:
        return None

    # Row and column indices of every teal pixel; their extremes are the overlay edges
    teal_rows, teal_columns = np.nonzero(is_teal)

    # Indices are relative to the corner crop, so the vertical offset is added back
    # to get full-image coordinates. No horizontal offset: the crop starts at x = 0.
    # +1 makes xmax/ymax exclusive (one past the last pixel), matching the polyp box format.
    return (
        int(teal_columns.min()),
        corner_top_px + int(teal_rows.min()),
        int(teal_columns.max()) + 1,
        corner_top_px + int(teal_rows.max()) + 1,
    )


def mask_region(image: Image.Image, region: tuple[int, int, int, int]) -> Image.Image:
    """Return a copy of the image with the region filled in black, matching how other Kvasir images were masked."""
    # convert() returns a new image, so the original stays untouched
    masked_image = image.convert("RGB")
    ImageDraw.Draw(masked_image).rectangle(region, fill="black")
    return masked_image