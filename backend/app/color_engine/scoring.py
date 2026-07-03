import numpy as np
from typing import Dict, Any, List, Tuple
from pydantic import BaseModel
from .database import COLOR_DATABASE, ClothingColor
from .analyzer import AnalysisMetrics

class ScoredColor(BaseModel):
    color: ClothingColor
    score: float
    reasons: List[str]
    explanation: str

class RecommendationOutput(BaseModel):
    top_5: List[ScoredColor]
    top_20: List[ScoredColor]
    avoid: List[ScoredColor]
    neutrals: List[ScoredColor]
    accents: List[ScoredColor]
    monochromatic_combos: List[Tuple[ScoredColor, ScoredColor]]
    complementary_combos: List[Tuple[ScoredColor, ScoredColor]]

class ColorScorer:
    @staticmethod
    def calculate_delta_e(lab1: Tuple[float, float, float], lab2: Tuple[float, float, float]) -> float:
        """CIELAB Delta E (CIE76) color distance."""
        return float(np.sqrt((lab1[0] - lab2[0])**2 + (lab1[1] - lab2[1])**2 + (lab1[2] - lab2[2])**2))

    @staticmethod
    def score_colors(metrics: AnalysisMetrics) -> RecommendationOutput:
        scored_list = []
        
        # User variables
        u_undertone_val = metrics.undertone_score # -1 to 1
        u_contrast = metrics.contrast             # 0 to 1
        u_l, u_a, u_b = metrics.skin_lab
        u_chroma = metrics.chroma
        u_season_4 = metrics.season_4
        u_season_12 = metrics.season_12
        
        # Hues
        u_eye_hue = metrics.eye_hsv[0]
        u_hair_hue = metrics.hair_hsv[0]
        u_hair_l = metrics.hair_lab[0]
        
        for c in COLOR_DATABASE:
            reasons = []
            
            # --- 1. Temperature / Undertone Score (30%) ---
            # Map clothing temperature
            c_temp_val = 0.0
            if c.temperature == "Warm":
                c_temp_val = 0.8
            elif c.temperature == "Cool":
                c_temp_val = -0.8
            # If neutral temp, c_temp_val is 0.0
            
            # Under tone matching score (closer is better)
            # If user is neutral, they harmonize with all temperatures, but we give a slight preference to softer warm/cool or true neutrals
            if metrics.undertone == "Neutral":
                temp_score = 1.0 - abs(c_temp_val) * 0.2
                reasons.append("Neutral undertones pair well with both warm and cool shades.")
            else:
                # User has clear warm or cool
                # Diff from -1..1 range: max diff is 2
                diff = abs(c_temp_val - u_undertone_val)
                temp_score = 1.0 - (diff / 2.0)
                if temp_score >= 0.75:
                    reasons.append(f"Cool temperature matches your cool complexion." if metrics.undertone == "Cool" else f"Warm temperature enhances your golden skin undertones.")
                else:
                    reasons.append("Temperature clash with your natural undertones.")
                    
            # --- 2. Chroma / Saturation Compatibility (20%) ---
            # Standardize skin chroma (typically ranges 10 to 30)
            u_chroma_norm = np.clip((u_chroma - 10.0) / 20.0, 0.0, 1.0)
            c_chroma_val = np.sqrt(c.lab[1]**2 + c.lab[2]**2)
            c_chroma_norm = np.clip(c_chroma_val / 65.0, 0.0, 1.0)
            
            # Match clothing chroma to user skin chroma
            # Muted skin looks washed out in neon colors, bright skin looks dull in greyish colors
            chroma_score = 1.0 - abs(u_chroma_norm - c_chroma_norm)
            
            if chroma_score >= 0.75:
                if c.chroma == "Muted":
                    reasons.append("Soft, muted chroma matches your blended, low-chroma features.")
                elif c.chroma == "Bright":
                    reasons.append("Bright, clear chroma matches your high-chroma, vivid coloring.")
                else:
                    reasons.append("Moderate chroma harmonizes with your skin clarity.")
                    
            # --- 3. Contrast & Lightness Compatibility (20%) ---
            c_l = c.lab[0]
            lightness_diff = abs(c_l - u_l)
            
            # Luminosity enhancement: Avoid matching skin lightness exactly (washout)
            # We apply a penalty if the lightness difference is within 12 units
            washout_penalty = 0.0
            if lightness_diff < 12.0:
                washout_penalty = 0.35 * (1.0 - (lightness_diff / 12.0))
                reasons.append("Lightness is too close to your skin tone, causing a washout effect.")
                
            # Contrast match:
            # High contrast individuals look best in high contrast clothing relative to skin
            # Low contrast individuals look best in medium/low contrast clothing
            c_contrast_val = lightness_diff / 100.0 # 0 to 1
            contrast_diff = abs(c_contrast_val - u_contrast)
            contrast_score = 1.0 - contrast_diff
            
            if contrast_score >= 0.75:
                if u_contrast >= 0.4:
                    reasons.append("High value-contrast matches your high facial contrast.")
                else:
                    reasons.append("Medium value-contrast complements your soft, blended facial contrast.")
                    
            # --- 4. CIELAB Color Distance Penalty (Avoid skin/hair matching) ---
            # If clothing is too close to skin color (Delta E < 18), we penalize heavily
            delta_e_skin = ColorScorer.calculate_delta_e(c.lab, metrics.skin_lab)
            skin_match_penalty = 0.0
            if delta_e_skin < 18.0:
                skin_match_penalty = 0.40 * (1.0 - (delta_e_skin / 18.0))
                reasons.append("Color is too close to your skin, creating a nude, low-contrast silhouette.")
                
            # If color matches hair too closely, we penalize accent colors, but give neutral browns/greys a pass
            delta_e_hair = ColorScorer.calculate_delta_e(c.lab, metrics.hair_lab)
            hair_match_penalty = 0.0
            if delta_e_hair < 12.0 and "Neutral" not in c.classification:
                hair_match_penalty = 0.20 * (1.0 - (delta_e_hair / 12.0))
                reasons.append("Color is too close to your hair color, reducing facial distinction.")

            # --- 5. Harmony Bonuses (10%) ---
            harmony_bonus = 0.0
            # Eye Pop: complementary hue to iris (180 degrees apart)
            c_hue = c.hsv[0]
            hue_diff_eye = min(abs(c_hue - u_eye_hue), 360.0 - abs(c_hue - u_eye_hue))
            if abs(hue_diff_eye - 180.0) < 35.0:
                harmony_bonus += 0.08
                reasons.append("Complementary contrast makes your eye color stand out.")
                
            # Hair Cohesion: analogous hue to hair or matching undertone (0-30 degrees)
            hue_diff_hair = min(abs(c_hue - u_hair_hue), 360.0 - abs(c_hue - u_hair_hue))
            if hue_diff_hair < 30.0 and c.brightness == ("Dark" if u_hair_l < 40.0 else "Light" if u_hair_l > 60.0 else "Medium"):
                harmony_bonus += 0.05
                reasons.append("Analogous harmony coordinates elegantly with your hair color.")

            # --- 6. Seasonal Flow Compatibility (20%) ---
            # Add seasonal bonus if the color fits the user's specific season
            seasonal_bonus = 0.0
            # Broad mapping:
            # Winter: Cool, Dark, Bright
            # Summer: Cool, Light, Muted
            # Spring: Warm, Light, Bright
            # Autumn: Warm, Dark, Muted
            
            c_is_cool = c.temperature == "Cool"
            c_is_warm = c.temperature == "Warm"
            c_is_light = c.brightness == "Light"
            c_is_dark = c.brightness == "Dark"
            c_is_bright = c.chroma == "Bright"
            c_is_muted = c.chroma == "Muted"
            
            if u_season_4 == "Winter":
                if c_is_cool: seasonal_bonus += 0.08
                if c_is_dark or c.lab[0] < 30.0: seasonal_bonus += 0.04
                if c_is_bright: seasonal_bonus += 0.04
            elif u_season_4 == "Summer":
                if c_is_cool: seasonal_bonus += 0.08
                if c_is_light or c.lab[0] > 70.0: seasonal_bonus += 0.04
                if c_is_muted: seasonal_bonus += 0.04
            elif u_season_4 == "Spring":
                if c_is_warm: seasonal_bonus += 0.08
                if c_is_light: seasonal_bonus += 0.04
                if c_is_bright: seasonal_bonus += 0.04
            elif u_season_4 == "Autumn":
                if c_is_warm: seasonal_bonus += 0.08
                if c_is_dark: seasonal_bonus += 0.04
                if c_is_muted: seasonal_bonus += 0.04
                
            # Extra bonus for 12-season dominant trait flow
            if u_season_12 in ["Deep Autumn", "Deep Winter"] and c_is_dark:
                seasonal_bonus += 0.04
            elif u_season_12 in ["Light Spring", "Light Summer"] and c_is_light:
                seasonal_bonus += 0.04
            elif u_season_12 in ["Warm Spring", "Warm Autumn"] and c_is_warm:
                seasonal_bonus += 0.04
            elif u_season_12 in ["Cool Summer", "Cool Winter"] and c_is_cool:
                seasonal_bonus += 0.04
            elif u_season_12 in ["Clear Spring", "Clear Winter"] and c_is_bright:
                seasonal_bonus += 0.04
            elif u_season_12 in ["Soft Summer", "Soft Autumn"] and c_is_muted:
                seasonal_bonus += 0.04

            # --- Calculate Overall Score ---
            raw_score = (0.30 * temp_score + 
                         0.20 * chroma_score + 
                         0.20 * contrast_score + 
                         0.10 * harmony_bonus + 
                         0.20 * seasonal_bonus - 
                         washout_penalty - 
                         skin_match_penalty - 
                         hair_match_penalty)
            
            # Normalize to 0-100
            final_score = float(np.clip(raw_score * 100.0, 0.0, 100.0))
            
            # Form explanation
            explain_parts = []
            explain_parts.append(f"Ranks high because its {c.temperature.lower()} temperature matches your {metrics.undertone.lower()} undertones, ")
            if c_is_bright:
                explain_parts.append("its clear brightness highlights your skin, ")
            elif c_is_muted:
                explain_parts.append("its soft muted finish mirrors your facial blending, ")
            explain_parts.append(f"and its value contrast of {lightness_diff:.1f} units prevents washouts.")
            explanation = "".join(explain_parts)
            
            # Clean reasons
            clean_reasons = [r for r in reasons if "too close" not in r.lower() and "clash" not in r.lower()]
            if not clean_reasons:
                clean_reasons = ["Good color harmony with skin tones."]
                
            scored_list.append(ScoredColor(
                color=c,
                score=round(final_score, 1),
                reasons=clean_reasons[:3],
                explanation=explanation
            ))
            
        # Sort by score descending
        scored_list.sort(key=lambda x: x.score, reverse=True)
        
        # Segment into categories
        top_5 = scored_list[:5]
        top_20 = scored_list[:20]
        
        # Colors to Avoid: lowest scores
        # We sort ascending to find worst
        worst_sorted = sorted(scored_list, key=lambda x: x.score)
        avoid = worst_sorted[:15]
        
        # Neutrals
        neutrals = [sc for sc in scored_list if "Neutral" in sc.color.classification][:15]
        
        # Accents
        accents = [sc for sc in scored_list if "Accent" in sc.color.classification][:15]
        
        # Combos
        # Monochromatic combos: top scoring colors in same hue family (e.g. Navy and Sky Blue)
        # Complementary combos: top scoring color paired with a matching contrast color
        monochromatic_combos = []
        complementary_combos = []
        
        # Find monochromatic pairs
        for i in range(min(12, len(top_20))):
            col1 = top_20[i]
            for j in range(i+1, min(15, len(top_20))):
                col2 = top_20[j]
                h_diff = min(abs(col1.color.hsv[0] - col2.color.hsv[0]), 360.0 - abs(col1.color.hsv[0] - col2.color.hsv[0]))
                l_diff = abs(col1.color.lab[0] - col2.color.lab[0])
                # Same hue family (diff < 40 deg), distinct lightness (diff > 20)
                if h_diff < 40.0 and l_diff > 22.0:
                    monochromatic_combos.append((col1, col2))
                    if len(monochromatic_combos) >= 5:
                        break
            if len(monochromatic_combos) >= 5:
                break
                
        # Find complementary pairs
        for i in range(min(10, len(top_20))):
            col1 = top_20[i]
            # Exclude neutrals for the active complementary pairing
            if "Neutral" in col1.color.classification:
                continue
            for j in range(i+1, min(20, len(top_20))):
                col2 = top_20[j]
                if "Neutral" in col2.color.classification:
                    continue
                h_diff = min(abs(col1.color.hsv[0] - col2.color.hsv[0]), 360.0 - abs(col1.color.hsv[0] - col2.color.hsv[0]))
                # Close to complementary (180 deg, diff in [120, 240])
                if 120.0 < h_diff < 240.0:
                    complementary_combos.append((col1, col2))
                    if len(complementary_combos) >= 5:
                        break
            if len(complementary_combos) >= 5:
                break
                
        return RecommendationOutput(
            top_5=top_5,
            top_20=top_20,
            avoid=avoid,
            neutrals=neutrals,
            accents=accents,
            monochromatic_combos=monochromatic_combos,
            complementary_combos=complementary_combos
        )
