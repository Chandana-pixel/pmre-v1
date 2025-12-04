import numpy as np
import cv2

from pmre_v1 import PlanarMetricRectifier


def test_dummy():
    """
    Simple dummy test to check that the test file is running.
    """
    assert 1 + 1 == 2
def test_set_scale_basic():
    """
    Test that set_scale computes a reasonable mm-per-pixel value.
    """
    # Create a tiny dummy image (we won't actually use it here)
    image = np.zeros((10, 10, 3), dtype=np.uint8)

    # Dummy corners (just placeholders, not used directly in this test)
    corners = [
        [0, 0],
        [1, 0],
        [1, 1],
        [0, 1]
    ]

    pmre = PlanarMetricRectifier(image, corners)

    # Pretend that after rectification, the wall is 1000x500 pixels
    pmre.rectified_size = (1000, 500)

    # Real physical wall size: 2000mm wide, 1000mm tall
    scale = pmre.set_scale(real_width_mm=2000, real_height_mm=1000)

    # Expected mm per pixel:
    # width: 2000 / 1000 = 2.0 mm/px
    # height: 1000 / 500 = 2.0 mm/px
    # average = 2.0
    assert abs(scale - 2.0) < 1e-6
def test_measure_distance_basic():
    """
    Test that measure_distance converts pixel distance to mm correctly.
    """
    # Dummy image and corners again
    image = np.zeros((10, 10, 3), dtype=np.uint8)
    corners = [
        [0, 0],
        [1, 0],
        [1, 1],
        [0, 1]
    ]

    pmre = PlanarMetricRectifier(image, corners)

    # Pretend scale is already known: 2 mm per pixel
    pmre.scale = 2.0

    # Two points 100 pixels apart horizontally
    p1 = (10, 20)
    p2 = (110, 20)  # 100 px difference in x

    distance_mm = pmre.measure_distance(p1, p2)

    # 100 pixels * 2 mm/px = 200 mm
    assert abs(distance_mm - 200.0) < 1e-6