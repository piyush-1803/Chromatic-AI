import cv2
import numpy as np
from skimage.color import rgb2lab, rgb2xyz
from pydantic import BaseModel
from typing import Dict, Any, List, Tuple, Optional

class AnalysisMetrics(BaseModel):
    # Colors as Hex strings
    skin_hex: str
    hair_hex: str
    eye_hex: str
    
    # Coordinates in different spaces
    skin_rgb: Tuple[int, int, int]
    skin_lab: Tuple[float, float, float]
    skin_hsv: Tuple[float, float, float]
    skin_xyz: Tuple[float, float, float]
    
    hair_rgb: Tuple[int, int, int]
    hair_lab: Tuple[float, float, float]
    hair_hsv: Tuple[float, float, float]
    
    eye_rgb: Tuple[int, int, int]
    eye_lab: Tuple[float, float, float]
    eye_hsv: Tuple[float, float, float]
    
    # Computed metrics
    undertone_score: float  # -1.0 (very cool) to +1.0 (very warm)
    undertone: str          # "Warm", "Cool", "Neutral"
    brightness: float       # skin L* (0 to 100)
    chroma: float           # skin C* = sqrt(a*^2 + b*^2)
    contrast: float         # contrast score (0.0 to 1.0)
    
    # Classifications
    season_4: str           # "Spring", "Summer", "Autumn", "Winter"
    season_12: str          # e.g., "Deep Autumn", "Cool Winter", etc.
    explanation: str

def rgb_to_hex(rgb: Tuple[int, int, int]) -> str:
    return "#{:02X}{:02X}{:02X}".format(*rgb)

def rgb_to_xyz_tuple(rgb: Tuple[int, int, int]) -> Tuple[float, float, float]:
    rgb_norm = np.array([[rgb]], dtype=np.uint8)
    xyz_arr = rgb2xyz(rgb_norm)[0][0]
    return float(xyz_arr[0]), float(xyz_arr[1]), float(xyz_arr[2])

def rgb_to_lab_tuple(rgb: Tuple[int, int, int]) -> Tuple[float, float, float]:
    rgb_norm = np.array([[rgb]], dtype=np.uint8)
    lab_arr = rgb2lab(rgb_norm)[0][0]
    return float(lab_arr[0]), float(lab_arr[1]), float(lab_arr[2])

def rgb_to_hsv_tuple(rgb: Tuple[int, int, int]) -> Tuple[float, float, float]:
    import colorsys
    r, g, b = [x / 255.0 for x in rgb]
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    return float(h * 360.0), float(s), float(v)

class ColorAnalyzer:
    def __init__(self):
        # Load OpenCV pre-trained Haar Cascades
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        self.eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')

    def analyze_image(self, image_bgr: np.ndarray) -> AnalysisMetrics:
        h_img, w_img, _ = image_bgr.shape
        gray = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2GRAY)
        image_rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)
        
        # 1. Detect Face
        faces = self.face_cascade.detectMultiScale(gray, 1.1, 5, minSize=(100, 100))
        if len(faces) == 0:
            raise ValueError("No face detected in the image. Please upload a clear photo of your face under good lighting.")
            
        # Get the largest face detected
        faces = sorted(faces, key=lambda f: f[2] * f[3], reverse=True)
        xf, yf, wf, hf = faces[0]
        
        # 2. Segment Skin Regions (Excluding hair, eyes, eyebrows, beard, lips)
        # We do this geometrically by sampling from Cheeks and Forehead, 
        # and applying a scientific color threshold in HSV + YCrCb color spaces.
        
        # Define Regions of Interest (ROIs) relative to the face box:
        # Forehead box
        forehead_y1 = yf + int(hf * 0.08)
        forehead_y2 = yf + int(hf * 0.28)
        forehead_x1 = xf + int(wf * 0.25)
        forehead_x2 = xf + int(wf * 0.75)
        
        # Left Cheek box
        l_cheek_y1 = yf + int(hf * 0.45)
        l_cheek_y2 = yf + int(hf * 0.65)
        l_cheek_x1 = xf + int(wf * 0.15)
        l_cheek_x2 = xf + int(wf * 0.40)
        
        # Right Cheek box
        r_cheek_y1 = yf + int(hf * 0.45)
        r_cheek_y2 = yf + int(hf * 0.65)
        r_cheek_x1 = xf + int(wf * 0.60)
        r_cheek_x2 = xf + int(wf * 0.85)
        
        # Skin sampling mask
        skin_sampling_mask = np.zeros((h_img, w_img), dtype=np.uint8)
        cv2.rectangle(skin_sampling_mask, (forehead_x1, forehead_y1), (forehead_x2, forehead_y2), 255, -1)
        cv2.rectangle(skin_sampling_mask, (l_cheek_x1, l_cheek_y1), (l_cheek_x2, l_cheek_y2), 255, -1)
        cv2.rectangle(skin_sampling_mask, (r_cheek_x1, r_cheek_y1), (r_cheek_x2, r_cheek_y2), 255, -1)
        
        # Skin Color Filter (HSV + YCrCb combined for accuracy)
        hsv_img = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2HSV)
        ycrcb_img = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2YCrCb)
        
        # HSV Skin range
        lower_hsv = np.array([0, 15, 40], dtype=np.uint8)
        upper_hsv = np.array([20, 150, 255], dtype=np.uint8)
        mask_hsv = cv2.inRange(hsv_img, lower_hsv, upper_hsv)
        
        # YCrCb Skin range (Cr in [133, 173], Cb in [77, 127])
        lower_ycrcb = np.array([0, 133, 77], dtype=np.uint8)
        upper_ycrcb = np.array([255, 173, 127], dtype=np.uint8)
        mask_ycrcb = cv2.inRange(ycrcb_img, lower_ycrcb, upper_ycrcb)
        
        color_skin_mask = cv2.bitwise_and(mask_hsv, mask_ycrcb)
        final_skin_mask = cv2.bitwise_and(skin_sampling_mask, color_skin_mask)
        
        # Sample Skin Pixels
        skin_pixels = image_rgb[final_skin_mask > 0]
        if len(skin_pixels) == 0:
            # Fallback to direct geometric boxes if color filter is too strict
            skin_pixels = image_rgb[skin_sampling_mask > 0]
            
        # Statistical outlier removal in CIELAB
        skin_lab_pixels = rgb2lab(skin_pixels.reshape(-1, 1, 3) / 255.0).reshape(-1, 3)
        l_mean = np.mean(skin_lab_pixels[:, 0])
        l_std = np.std(skin_lab_pixels[:, 0])
        valid_indices = (skin_lab_pixels[:, 0] >= l_mean - l_std) & (skin_lab_pixels[:, 0] <= l_mean + l_std)
        filtered_skin_pixels = skin_pixels[valid_indices]
        
        if len(filtered_skin_pixels) > 0:
            avg_skin_rgb = tuple(np.median(filtered_skin_pixels, axis=0).astype(int))
        else:
            avg_skin_rgb = tuple(np.median(skin_pixels, axis=0).astype(int))
            
        # 3. Detect Iris (Eye) Color
        # Crop eye search region (upper half of face box)
        eye_search_y1 = yf + int(hf * 0.22)
        eye_search_y2 = yf + int(hf * 0.52)
        eye_search_gray = gray[eye_search_y1:eye_search_y2, xf:xf+wf]
        eye_search_rgb = image_rgb[eye_search_y1:eye_search_y2, xf:xf+wf]
        
        eyes = self.eye_cascade.detectMultiScale(eye_search_gray, 1.1, 3, minSize=(15, 15))
        eye_pixels_list = []
        
        if len(eyes) >= 1:
            # Sort eyes left-to-right
            eyes = sorted(eyes, key=lambda e: e[0])
            for xe, ye, we, he in eyes[:2]:
                # Center 30% of eye contains the iris
                iris_x1 = xe + int(we * 0.35)
                iris_x2 = xe + int(we * 0.65)
                iris_y1 = ye + int(he * 0.35)
                iris_y2 = ye + int(he * 0.65)
                
                crop = eye_search_rgb[iris_y1:iris_y2, iris_x1:iris_x2].reshape(-1, 3)
                if len(crop) > 0:
                    eye_pixels_list.append(crop)
                    
        if len(eye_pixels_list) > 0:
            eye_pixels = np.vstack(eye_pixels_list)
            # Filter out pupil (black) and sclera (white)
            valid_eye = []
            for px in eye_pixels:
                val = max(px)
                # Exclude too dark (pupil) and too light (sclera)
                if 20 < val < 230:
                    valid_eye.append(px)
            if len(valid_eye) > 0:
                avg_eye_rgb = tuple(np.median(valid_eye, axis=0).astype(int))
            else:
                avg_eye_rgb = tuple(np.median(eye_pixels, axis=0).astype(int))
        else:
            # Fallback to dark brown
            avg_eye_rgb = (90, 75, 60)
            
        # 4. Detect Dominant Hair Color
        # Sample box above the forehead
        hair_y1 = max(0, yf - int(hf * 0.22))
        hair_y2 = yf + int(hf * 0.05)
        hair_x1 = xf + int(wf * 0.15)
        hair_x2 = xf + int(wf * 0.85)
        
        # Left/Right temple boxes
        l_temple_x1 = max(0, xf - int(wf * 0.15))
        l_temple_x2 = xf + int(wf * 0.05)
        l_temple_y1 = yf + int(hf * 0.1)
        l_temple_y2 = yf + int(hf * 0.4)
        
        r_temple_x1 = xf + int(wf * 0.95)
        r_temple_x2 = min(w_img - 1, xf + wf + int(wf * 0.15))
        r_temple_y1 = yf + int(hf * 0.1)
        r_temple_y2 = yf + int(hf * 0.4)
        
        hair_pixels_list = []
        if (hair_x2 - hair_x1) > 5 and (hair_y2 - hair_y1) > 5:
            hair_pixels_list.append(image_rgb[hair_y1:hair_y2, hair_x1:hair_x2].reshape(-1, 3))
        if (l_temple_x2 - l_temple_x1) > 5 and (l_temple_y2 - l_temple_y1) > 5:
            hair_pixels_list.append(image_rgb[l_temple_y1:l_temple_y2, l_temple_x1:l_temple_x2].reshape(-1, 3))
        if (r_temple_x2 - r_temple_x1) > 5 and (r_temple_y2 - r_temple_y1) > 5:
            hair_pixels_list.append(image_rgb[r_temple_y1:r_temple_y2, r_temple_x1:r_temple_x2].reshape(-1, 3))
            
        if len(hair_pixels_list) > 0:
            hair_pixels = np.vstack(hair_pixels_list)
            # Remove extremely bright background pixels (e.g. max channel > 230)
            hair_filtered = [px for px in hair_pixels if max(px) < 235]
            if len(hair_filtered) > 10:
                # K-means to get hair color vs background
                data = np.array(hair_filtered, dtype=np.float32)
                criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 10, 1.0)
                flags = cv2.KMEANS_RANDOM_CENTERS
                _, labels, centers = cv2.kmeans(data, 2, None, criteria, 5, flags)
                
                c0_lab = rgb_to_lab_tuple(tuple(centers[0].astype(int)))
                c1_lab = rgb_to_lab_tuple(tuple(centers[1].astype(int)))
                # Keep the darker cluster (hair is usually darker than backgrounds)
                if c0_lab[0] < c1_lab[0]:
                    avg_hair_rgb = tuple(centers[0].astype(int))
                else:
                    avg_hair_rgb = tuple(centers[1].astype(int))
            else:
                avg_hair_rgb = tuple(np.median(hair_pixels, axis=0).astype(int))
        else:
            avg_hair_rgb = (45, 40, 35) # Dark brown fallback
            
        # 5. Color conversions
        skin_rgb = avg_skin_rgb
        skin_lab = rgb_to_lab_tuple(skin_rgb)
        skin_hsv = rgb_to_hsv_tuple(skin_rgb)
        skin_xyz = rgb_to_xyz_tuple(skin_rgb)
        
        hair_rgb = avg_hair_rgb
        hair_lab = rgb_to_lab_tuple(hair_rgb)
        hair_hsv = rgb_to_hsv_tuple(hair_rgb)
        
        eye_rgb = avg_eye_rgb
        eye_lab = rgb_to_lab_tuple(eye_rgb)
        eye_hsv = rgb_to_hsv_tuple(eye_rgb)
        
        # 6. Compute characteristics
        l_s, a_s, b_s = skin_lab
        
        # Standardized warmth score based on skin b* (yellow/blue) and a* (red/green)
        h_rad = np.arctan2(b_s, a_s)
        h_deg = np.degrees(h_rad) # typically 45 (pink/red-yellow) to 75 (golden-yellow)
        
        # Standardized warmth score range [-1.0, 1.0]
        warmth_from_b = (b_s - 13.0) / 7.0 # centered around 13.0
        warmth_from_hue = (h_deg - 58.0) / 10.0 # centered around 58 degrees
        
        undertone_score = float(np.clip((warmth_from_b * 0.6 + warmth_from_hue * 0.4), -1.0, 1.0))
        
        if undertone_score > 0.18:
            undertone = "Warm"
        elif undertone_score < -0.18:
            undertone = "Cool"
        else:
            undertone = "Neutral"
            
        brightness = float(l_s)
        chroma = float(np.sqrt(a_s**2 + b_s**2))
        
        # Contrast: standardized Michelson contrast of L*
        l_h = hair_lab[0]
        l_e = eye_lab[0]
        
        max_l = max(l_s, l_h, l_e)
        min_l = min(l_s, l_h, l_e)
        
        if (max_l + min_l) == 0:
            contrast = 0.0
        else:
            contrast = float((max_l - min_l) / 100.0)
            
        # 7. Seasonal Color Classification
        # 4 Seasons
        if undertone == "Cool" or (undertone == "Neutral" and b_s < 12.0):
            # Cool seasons: Summer or Winter
            if contrast >= 0.38 or l_h < 30.0:
                season_4 = "Winter"
            else:
                season_4 = "Summer"
        else:
            # Warm seasons: Spring or Autumn
            if contrast >= 0.36 or chroma > 21.0:
                season_4 = "Spring"
            else:
                season_4 = "Autumn"
                
        # 12 Seasons (Flow seasons)
        is_light_features = (l_s > 64.0 and l_h > 50.0 and l_e > 45.0)
        is_dark_features = (l_h < 26.0 or l_e < 30.0)
        is_high_chroma = (chroma > 22.0 or skin_hsv[1] > 0.32)
        
        if season_4 == "Spring":
            if is_light_features:
                season_12 = "Light Spring"
            elif undertone_score > 0.45:
                season_12 = "Warm Spring"
            else:
                season_12 = "Clear Spring"
                
        elif season_4 == "Summer":
            if is_light_features:
                season_12 = "Light Summer"
            elif undertone_score < -0.45:
                season_12 = "Cool Summer"
            else:
                season_12 = "Soft Summer"
                
        elif season_4 == "Autumn":
            if is_dark_features:
                season_12 = "Deep Autumn"
            elif undertone_score > 0.45:
                season_12 = "Warm Autumn"
            else:
                season_12 = "Soft Autumn"
                
        else: # Winter
            if is_dark_features:
                season_12 = "Deep Winter"
            elif undertone_score < -0.45:
                season_12 = "Cool Winter"
            else:
                season_12 = "Clear Winter"
                
        # Generates scientific explanation
        exp_parts = []
        exp_parts.append(f"Your skin has a **{undertone.lower()}** undertone (warmth score: {undertone_score:+.2f}), ")
        exp_parts.append(f"with a **{'high' if chroma > 20 else 'muted'}** chroma ({chroma:.1f} C*) ")
        exp_parts.append(f"and a **{'high' if contrast > 0.4 else 'soft' if contrast < 0.26 else 'medium'}** facial contrast value of {contrast:.2f} ")
        exp_parts.append(f"computed between your skin (L* {l_s:.1f}), hair (L* {l_h:.1f}), and eyes (L* {l_e:.1f}).")
        
        if season_12 == "Deep Autumn":
            exp_parts.append(" This classifies you as a **Deep Autumn**. You look best in rich, dark, warm shades (like forest green, terracotta, espresso) that match the intensity of your dark hair/eyes and warm skin undertones.")
        elif season_12 == "Soft Autumn":
            exp_parts.append(" This classifies you as a **Soft Autumn**. Your features are blended and muted, meaning low-saturation, warm, earthy tones (like olive, sage, camel, dusty rose) will look elegant and harmonious on you without washing you out.")
        elif season_12 == "Warm Autumn":
            exp_parts.append(" This classifies you as a **Warm Autumn**. The golden glow of your undertones is your dominant trait. Rich, warm colors like mustard, rust, gold, and warm browns highlight this warmth beautifully.")
        elif season_12 == "Light Spring":
            exp_parts.append(" This classifies you as a **Light Spring**. Your light hair, skin, and eyes have warm undertones, meaning soft, delicate, bright pastel warm shades (like peach, butter yellow, warm pink, mint) will make you look radiant.")
        elif season_12 == "Warm Spring":
            exp_parts.append(" This classifies you as a **Warm Spring**. You have highly warm, saturated coloring. Saturated, clear, warm colors (like coral, marigold, emerald green, warm orange) will look vibrant and matches your natural energy.")
        elif season_12 == "Clear Spring":
            exp_parts.append(" This classifies you as a **Clear Spring**. You have high contrast combined with warm undertones. Clean, striking, bright warm colors (like hot turquoise, scarlet red, kelly green) will make your skin and eyes pop.")
        elif season_12 == "Light Summer":
            exp_parts.append(" This classifies you as a **Light Summer**. Your light features have cool undertones. Soft, cool, delicate pastels (like baby blue, lavender, powder pink, soft grey) will make your skin appear bright and healthy.")
        elif season_12 == "Cool Summer":
            exp_parts.append(" This classifies you as a **Cool Summer**. Your coloring is dominated by cool temperatures. Slate blue, baby blue, heather, and charcoal grey will match your cool tone and enhance skin clarity.")
        elif season_12 == "Soft Summer":
            exp_parts.append(" This classifies you as a **Soft Summer**. Your low-contrast, cool features are beautifully complemented by soft, muted, cool colors (like dusty rose, sage, slate grey, lavender) which create a sophisticated, blurred harmony.")
        elif season_12 == "Deep Winter":
            exp_parts.append(" This classifies you as a **Deep Winter**. Your dark hair/eyes contrast with your cool skin. You look stunning in deep, dark, saturated cool colors (like navy, dark teal, plum, burgundy) which anchor your features.")
        elif season_12 == "Cool Winter":
            exp_parts.append(" This classifies you as a **Cool Winter**. Your skin is purely cool-toned. Vivid cool colors like cobalt blue, royal purple, magenta, and pure white look stunning, creating a crisp, clear frame for your face.")
        else: # Clear Winter
            exp_parts.append(" This classifies you as a **Clear Winter**. You have striking high contrast between your dark hair/eyes and light, clear cool skin. Extremely bright, clear cool colors (like electric blue, fuchsia, emerald, black) maximize your natural contrast.")
            
        explanation = "".join(exp_parts)
        
        return AnalysisMetrics(
            skin_hex=rgb_to_hex(skin_rgb),
            hair_hex=rgb_to_hex(hair_rgb),
            eye_hex=rgb_to_hex(eye_rgb),
            skin_rgb=skin_rgb,
            skin_lab=skin_lab,
            skin_hsv=skin_hsv,
            skin_xyz=skin_xyz,
            hair_rgb=hair_rgb,
            hair_lab=hair_lab,
            hair_hsv=hair_hsv,
            eye_rgb=eye_rgb,
            eye_lab=eye_lab,
            eye_hsv=eye_hsv,
            undertone_score=undertone_score,
            undertone=undertone,
            brightness=brightness,
            chroma=chroma,
            contrast=contrast,
            season_4=season_4,
            season_12=season_12,
            explanation=explanation
        )
