import json
import cv2
from pmre_v1 import PlanarMetricRectifier

# Configuration for each wall image.
# You already know: wall1 width = 3329 mm, height = 2495 mm.
# Fill in the others later using the key images.
WALL_CONFIG = {
    "wall1.jpg": {"width_mm": 3329, "height_mm": 2495},
    "wall2.jpg": {"width_mm": None, "height_mm": None},
    "wall3.jpg": {"width_mm": None, "height_mm": None},
    "wall4.jpg": {"width_mm": None, "height_mm": None},
    "wall5.jpg": {"width_mm": None, "height_mm": None},
    "wall6.jpg": {"width_mm": None, "height_mm": None},
    "wall7.jpg": {"width_mm": None, "height_mm": None},
    "wall8.jpg": {"width_mm": None, "height_mm": None},
}


def process_wall(filename: str, cfg: dict):
    """
    Process a single wall:
    - load image
    - compute homography using full image as wall
    - rectify
    - set scale
    - measure width & height
    - save rectified image
    - return a result dict
    """
    image_path = f"data/{filename}"
    print(f"\nProcessing {image_path} ...")

    image = cv2.imread(image_path)
    if image is None:
        print(f"  [SKIP] Could not load image: {image_path}")
        return None

    width_mm = cfg.get("width_mm")
    height_mm = cfg.get("height_mm")

    if width_mm is None or height_mm is None:
        print(f"  [SKIP] No physical dimensions set for {filename}. "
              f"Fill them in WALL_CONFIG first.")
        return None

    # Use the full image as the wall quadrilateral.
    h, w = image.shape[:2]
    corners = [
        [0, 0],          # top-left
        [w - 1, 0],      # top-right
        [w - 1, h - 1],  # bottom-right
        [0, h - 1],      # bottom-left
    ]

    # Build rectifier
    pmre = PlanarMetricRectifier(image, corners)

    # Rectify
    pmre.compute_homography()
    rectified = pmre.apply_rectification()

    # Set scale using real wall dimensions (from key)
    pmre.set_scale(width_mm, height_mm)

    # Measure full width and full height on rectified image
    rect_w_px, rect_h_px = pmre.rectified_size

    # Width: horizontal line across the vertical middle
    p1 = (0, rect_h_px // 2)
    p2 = (rect_w_px - 1, rect_h_px // 2)
    width_measured_mm = pmre.measure_distance(p1, p2)

    # Height: vertical line across the horizontal middle
    p3 = (rect_w_px // 2, 0)
    p4 = (rect_w_px // 2, rect_h_px - 1)
    height_measured_mm = pmre.measure_distance(p3, p4)

    print(f"  Measured width (mm):  {width_measured_mm:.2f}")
    print(f"  Measured height (mm): {height_measured_mm:.2f}")

    # Save rectified image
    output_image_path = f"output/{filename.replace('.jpg', '')}_rectified.jpg"
    cv2.imwrite(output_image_path, rectified)
    print(f"  Rectified image saved to: {output_image_path}")

    # Build result entry for JSON
    result = {
        "image": image_path,
        "wall_dimensions_mm_ground_truth": {
            "width": width_mm,
            "height": height_mm,
        },
        "wall_dimensions_mm_measured": {
            "width": float(width_measured_mm),
            "height": float(height_measured_mm),
        },
        "rectified_image_path": output_image_path,
    }

    return result


def main():
    all_results = []

    for filename, cfg in WALL_CONFIG.items():
        result = process_wall(filename, cfg)
        if result is not None:
            all_results.append(result)

    # Write all wall results into a single JSON file
    if all_results:
        with open("output/results.json", "w") as f:
            json.dump({"walls": all_results}, f, indent=4)
        print("\nAll results written to output/results.json")
    else:
        print("\nNo walls were processed. Check dimensions and image paths.")


if __name__ == "__main__":
    main()