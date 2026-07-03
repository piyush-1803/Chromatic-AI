import cv2
import numpy as np
from skimage.color import rgb2lab, lab2rgb
from typing import Tuple

class ShirtSimulator:
    @staticmethod
    def get_shirt_mask(image_rgb: np.ndarray, face_box: Tuple[int, int, int, int], w_img: int, h_img: int) -> np.ndarray:
        """
        Segments the shirt region below the face using CV GrabCut.
        """
        xf, yf, wf, hf = face_box
        
        # Bottom of the face box is the chin
        y_chin = yf + hf
        x_left = xf
        x_right = xf + wf
        
        # Define Bounding Box below the face box
        face_width = wf
        box_top = min(h_img - 5, y_chin + int(hf * 0.05))
        box_bottom = h_img - 1
        box_left = max(0, x_left - int(face_width * 0.55))
        box_right = min(w_img - 1, x_right + int(face_width * 0.55))
        
        # GrabCut initialization mask
        # 0 = cv2.GC_BGD (Sure Background)
        # 1 = cv2.GC_FGD (Sure Foreground)
        # 2 = cv2.GC_PR_BGD (Probable Background)
        # 3 = cv2.GC_PR_FGD (Probable Foreground)
        mask = np.zeros((h_img, w_img), dtype=np.uint8)
        
        box_w = box_right - box_left
        box_h = box_bottom - box_top
        
        if box_w <= 10 or box_h <= 10:
            # Fallback mask (simply a rectangle below chin)
            mask[y_chin:, :] = 1
            return mask
            
        mask[box_top:box_bottom, box_left:box_right] = cv2.GC_PR_FGD
        
        # Everything above the face chin is sure background
        mask[0:box_top, :] = cv2.GC_BGD
        
        # Exclude skin below chin (neck/chest/arms) using typical skin color range
        hsv_img = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2HSV)
        lower_skin = np.array([0, 20, 40], dtype=np.uint8)
        upper_skin = np.array([25, 170, 255], dtype=np.uint8)
        skin_mask = cv2.inRange(hsv_img, lower_skin, upper_skin)
        # Set probable skin areas in the box to probable background
        mask[(mask == cv2.GC_PR_FGD) & (skin_mask > 0)] = cv2.GC_PR_BGD
        
        # Run GrabCut (3 iterations for speed)
        bgd_model = np.zeros((1, 65), dtype=np.float64)
        fgd_model = np.zeros((1, 65), dtype=np.float64)
        
        try:
            cv2.grabCut(
                image_rgb, 
                mask, 
                (box_left, box_top, box_w, box_h), 
                bgd_model, 
                fgd_model, 
                3, 
                cv2.GC_INIT_WITH_MASK
            )
            # Final mask: pixels labeled as FGD (1) or PR_FGD (3) are the shirt
            shirt_mask = np.where((mask == 1) | (mask == 3), 255, 0).astype(np.uint8)
            
            # Morphological cleanup
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
            shirt_mask = cv2.morphologyEx(shirt_mask, cv2.MORPH_CLOSE, kernel)
            shirt_mask = cv2.morphologyEx(shirt_mask, cv2.MORPH_OPEN, kernel)
        except Exception:
            # Safe fallback: select a trapezoid below the chin
            shirt_mask = np.zeros((h_img, w_img), dtype=np.uint8)
            poly_points = np.array([
                [box_left + int(box_w * 0.2), box_top],
                [box_right - int(box_w * 0.2), box_top],
                [box_right, box_bottom],
                [box_left, box_bottom]
            ], dtype=np.int32)
            cv2.fillPoly(shirt_mask, [poly_points], 255)
            
        return shirt_mask

    @staticmethod
    def recolor_shirt(image_rgb: np.ndarray, shirt_mask: np.ndarray, target_rgb: Tuple[int, int, int]) -> np.ndarray:
        """
        Recolors the shirt region in CIELAB space, preserving texture, shadows, and folds.
        """
        if np.sum(shirt_mask) == 0:
            return image_rgb.copy()
            
        # Convert image to LAB
        image_lab = rgb2lab(image_rgb / 255.0)
        
        # Convert target RGB to LAB
        target_lab = rgb2lab(np.array([[target_rgb]], dtype=np.uint8) / 255.0)[0][0]
        t_l, t_a, t_b = target_lab
        
        # Extract original lightness of the shirt mask
        shirt_l = image_lab[:, :, 0][shirt_mask > 0]
        mean_l = np.mean(shirt_l) if len(shirt_l) > 0 else 50.0
        
        # Create output image
        recolored_lab = image_lab.copy()
        
        # Apply transformation to shirt pixels
        # New L = Target L + (Original L - Mean L)
        # We clamp L to [5.0, 95.0] to preserve highlights and shadow textures
        l_layer = recolored_lab[:, :, 0]
        a_layer = recolored_lab[:, :, 1]
        b_layer = recolored_lab[:, :, 2]
        
        l_diff = l_layer[shirt_mask > 0] - mean_l
        
        # Lightness scaling
        new_l = t_l + l_diff
        new_l = np.clip(new_l, 4.0, 96.0)
        
        l_layer[shirt_mask > 0] = new_l
        a_layer[shirt_mask > 0] = t_a
        b_layer[shirt_mask > 0] = t_b
        
        recolored_lab[:, :, 0] = l_layer
        recolored_lab[:, :, 1] = a_layer
        recolored_lab[:, :, 2] = b_layer
        
        # Convert back to RGB
        recolored_rgb = (lab2rgb(recolored_lab) * 255.0).astype(np.uint8)
        
        # Soft blend boundaries to prevent jagged edges
        blur_mask = cv2.GaussianBlur(shirt_mask, (5, 5), 0)
        alpha = blur_mask.astype(float) / 255.0
        alpha = np.expand_dims(alpha, axis=2)
        
        blended_rgb = (alpha * recolored_rgb + (1.0 - alpha) * image_rgb).astype(np.uint8)
        
        return blended_rgb
