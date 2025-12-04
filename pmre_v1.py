import numpy as np
import cv2

class PlanarMetricRectifier:
    """
    A class to perform planar metric rectification on wall images.
    """

    def __init__(self, image, corners):
        """
        Initialize with:
        - image: input wall image (numpy array)
        - corners: list of 4 corner points (in image pixel coordinates)
        """
        self.image = image
        self.corners = np.array(corners, dtype=np.float32)
        self.H = None          # Homography matrix
        self.scale = None      # mm per pixel
        self.rectified_image = None

    def compute_homography(self):
        """
        Computes the homography matrix that rectifies the wall.
        """
        def compute_homography(self):
        """
        Computes the homography matrix that rectifies the wall.

        Assumes corners are given in this order:
        top-left, top-right, bottom-right, bottom-left.
        """
        # Source points: the 4 corners in the original image (pixels)
        src = self.corners.astype(np.float32)

        # Compute approximate width of the wall in the image
        width_top = np.linalg.norm(src[1] - src[0])      # distance between top-left and top-right
        width_bottom = np.linalg.norm(src[2] - src[3])   # distance between bottom-right and bottom-left
        rect_width = int(max(width_top, width_bottom))

        # Compute approximate height of the wall in the image
        height_left = np.linalg.norm(src[3] - src[0])    # distance between bottom-left and top-left
        height_right = np.linalg.norm(src[2] - src[1])   # distance between bottom-right and top-right
        rect_height = int(max(height_left, height_right))

        # Destination points: corners of the "flat" rectangle
        dst = np.array([
            [0, 0],                          # top-left
            [rect_width - 1, 0],             # top-right
            [rect_width - 1, rect_height - 1],  # bottom-right
            [0, rect_height - 1]             # bottom-left
        ], dtype=np.float32)

        # Compute the homography matrix using OpenCV
        self.H = cv2.getPerspectiveTransform(src, dst)

        # Remember the rectified image size for later use
        self.rectified_size = (rect_width, rect_height)

        return self.H

    def apply_rectification(self):
        """
        Applies the homography to produce the flattened image.
        """
        def apply_rectification(self):
        """
        Applies the homography to produce the flattened (rectified) image.
        """
        if self.H is None:
            raise ValueError("Homography has not been computed. Call compute_homography() first.")

        if not hasattr(self, "rectified_size"):
            raise ValueError("Rectified size not set. compute_homography() should define rectified_size.")

        # OpenCV expects size as (width, height)
        width, height = self.rectified_size

        # Warp the original image using the homography
        self.rectified_image = cv2.warpPerspective(self.image, self.H, (width, height))

        return self.rectified_image

    def set_scale(self, real_width_mm, real_height_mm):
        """
        Computes pixel-to-mm scale after rectification.
        """
        def set_scale(self, real_width_mm, real_height_mm):
        """
        Computes pixel-to-mm scale after rectification.

        real_width_mm:  real physical width of the wall in millimeters
        real_height_mm: real physical height of the wall in millimeters
        """
        if not hasattr(self, "rectified_size"):
            raise ValueError("Rectified size unknown. Call compute_homography() first.")

        width_px, height_px = self.rectified_size

        if width_px == 0 or height_px == 0:
            raise ValueError("Rectified dimensions are zero; cannot compute scale.")

        # mm per pixel along width and height
        scale_x = real_width_mm / float(width_px)
        scale_y = real_height_mm / float(height_px)

        # Use the average as a single isotropic scale (assuming square pixels)
        self.scale = (scale_x + scale_y) / 2.0

        return self.scale

    def measure_distance(self, p1, p2):
        """
        Measures real distance (mm) between two rectified points.
        """
        def measure_distance(self, p1, p2):
        """
        Measures real distance (in millimeters) between two points
        in the rectified image.

        p1, p2: (x, y) pixel coordinates in the rectified image.
        """
        if self.scale is None:
            raise ValueError("Scale has not been set. Call set_scale() first.")

        # Convert to numpy arrays
        p1 = np.array(p1, dtype=np.float32)
        p2 = np.array(p2, dtype=np.float32)

        # Euclidean distance in pixels
        pixel_distance = np.linalg.norm(p2 - p1)

        # Convert to millimeters
        real_distance_mm = pixel_distance * self.scale

        return real_distance_mm
if __name__ == "__main__":
    import cv2

    # Example: load an image
    image_path = "data/wall1.jpg"   # you will replace this with the real file name
    image = cv2.imread(image_path)

    if image is None:
        print("Image path is wrong or file not found.")
    else:
        # Example corners (replace with real values later)
        corners = [
            [100, 200],  # top-left
            [800, 220],  # top-right
            [820, 900],  # bottom-right
            [90, 880]    # bottom-left
        ]

        # Create PMRE object
        pmre = PlanarMetricRectifier(image, corners)

        # Compute homography & rectify
        pmre.compute_homography()
        rectified = pmre.apply_rectification()

        # Save rectified output
        cv2.imwrite("output/rectified_example.jpg", rectified)

        print("Rectification complete. Saved to output/rectified_example.jpg")