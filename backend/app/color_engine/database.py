import colorsys
import numpy as np
from skimage.color import rgb2lab
from pydantic import BaseModel
from typing import List, Tuple

class ClothingColor(BaseModel):
    name: str
    hex_code: str
    rgb: Tuple[int, int, int]
    lab: Tuple[float, float, float]
    hsv: Tuple[float, float, float]
    temperature: str  # "Warm", "Cool", "Neutral"
    brightness: str   # "Light", "Medium", "Dark"
    chroma: str       # "Bright", "Muted", "Neutral"
    saturation: float  # 0.0 to 1.0
    classification: str  # "Warm Accent", "Cool Accent", "Warm Neutral", "Cool Neutral", "Neutral"

# Static raw database of 160 clothing colors
RAW_COLORS = [
    # --- COOL NEUTRALS ---
    ("Charcoal Grey", "#36454F"),
    ("Slate Grey", "#708090"),
    ("Light Slate Grey", "#778899"),
    ("Steel Grey", "#71797E"),
    ("Cool Grey", "#909090"),
    ("Silver", "#C0C0C0"),
    ("Platinum", "#E5E4E2"),
    ("Navy Blue", "#000080"),
    ("Midnight Blue", "#191970"),
    ("Dark Navy", "#181E2E"),
    ("Ink Blue", "#1D2951"),
    ("Black", "#000000"),
    ("Jet Black", "#0A0A0A"),
    ("Soft Black", "#1C1C1C"),
    ("Pure White", "#FFFFFF"),
    ("Stark White", "#F5F6F8"),
    ("Ice Blue Neutral", "#E0EEEE"),
    ("Ice Grey", "#E2E5DE"),

    # --- WARM NEUTRALS ---
    ("Camel", "#C19A6B"),
    ("Beige", "#F5F5DC"),
    ("Taupe", "#483C32"),
    ("Khaki", "#C3B091"),
    ("Dark Khaki", "#B7A382"),
    ("Sand", "#C2B280"),
    ("Desert Sand", "#EDC9AF"),
    ("Cream", "#FFFDD0"),
    ("Ivory", "#FFFFF0"),
    ("Off-White", "#FAF9F6"),
    ("Alabaster", "#F2F0EA"),
    ("Warm White", "#EFEFE8"),
    ("Tan", "#D2B48C"),
    ("Cognac", "#8B4513"),
    ("Chocolate Brown", "#3D2314"),
    ("Espresso", "#301F15"),
    ("Coffee", "#6F4E37"),
    ("Caramel", "#AF6E4D"),
    ("Toast", "#A67B5B"),
    ("Bronze", "#CD7F32"),
    ("Mahogany", "#C04000"),
    ("Chestnut", "#954535"),

    # --- REDS (Warm & Cool) ---
    ("Ruby Red", "#9B111E"),
    ("Crimson", "#DC143C"),
    ("Scarlet", "#FF2400"),
    ("Cardinal Red", "#C41E3A"),
    ("Burgundy", "#800020"),
    ("Wine Red", "#722F37"),
    ("Claret", "#7F1734"),
    ("Oxblood", "#4A0404"),
    ("Brick Red", "#8B0000"),
    ("Terracotta", "#E2725B"),
    ("Rust", "#B7410E"),
    ("Coral Red", "#FF4040"),
    ("Tomato Red", "#FF6347"),
    ("Cherry Red", "#D21F3C"),
    ("Rose Red", "#C21E56"),

    # --- PINKS ---
    ("Soft Pink", "#FFB6C1"),
    ("Light Pink", "#FFC0CB"),
    ("Dusty Rose", "#DCAE96"),
    ("Mauve Pink", "#C8A2C8"),
    ("Blush Pink", "#FE8C8C"),
    ("Salmon Pink", "#FF8C69"),
    ("Coral Pink", "#F88379"),
    ("Peach Pink", "#F8B195"),
    ("Hot Pink", "#FF69B4"),
    ("Rose Gold", "#B76E79"),
    ("Magenta", "#FF00FF"),
    ("Fuchsia", "#FF007F"),
    ("Bubblegum Pink", "#FFC1CC"),
    ("Raspberry", "#E30B5D"),
    ("Deep Pink", "#FF1493"),

    # --- ORANGES & PEACH ---
    ("Tangerine", "#F28500"),
    ("Burnt Orange", "#CC5500"),
    ("Rust Orange", "#C46210"),
    ("Pumpkin Orange", "#FF7518"),
    ("Apricot", "#FBCEB1"),
    ("Peach", "#FFE5B4"),
    ("Papaya Whip", "#FFEFD5"),
    ("Melon", "#FDBCB4"),
    ("Coral", "#FF7F50"),
    ("Amber", "#FFBF00"),
    ("Marigold", "#EAA221"),
    ("Saffron", "#F4C430"),

    # --- YELLOWS ---
    ("Mustard Yellow", "#E1AD01"),
    ("Goldenrod", "#DAA520"),
    ("Gold", "#FFD700"),
    ("Lemon Yellow", "#FFF700"),
    ("Butter Yellow", "#FFFD74"),
    ("Canary Yellow", "#FFEF00"),
    ("Daffodil", "#FFFF31"),
    ("Pale Gold", "#E6D7B9"),
    ("Honey", "#EBA937"),
    ("Sulphur Yellow", "#C1F80A"),
    ("Flax", "#EEDC82"),
    ("Banana Yellow", "#FFE135"),

    # --- GREENS ---
    ("Emerald Green", "#50C878"),
    ("Forest Green", "#228B22"),
    ("Olive Green", "#808000"),
    ("Sage Green", "#87A96B"),
    ("Mint Green", "#98FF98"),
    ("Seafoam Green", "#9FE2BF"),
    ("Kelly Green", "#4CBB17"),
    ("Lime Green", "#32CD32"),
    ("Jade Green", "#00A86B"),
    ("Pine Green", "#01796F"),
    ("Hunter Green", "#355E3B"),
    ("Moss Green", "#8A9A5B"),
    ("Army Green", "#4B5320"),
    ("Khaki Green", "#78866B"),
    ("Pistachio", "#93C572"),
    ("Teal Green", "#00563B"),
    ("Chartreuse", "#7FFF00"),
    ("Olive Drab", "#6B8E23"),
    ("Fern Green", "#4F7942"),
    ("Celadon", "#ACE1AF"),

    # --- BLUES ---
    ("Royal Blue", "#4169E1"),
    ("Cobalt Blue", "#0047AB"),
    ("Sapphire Blue", "#0F52BA"),
    ("Ultramarine", "#120A8F"),
    ("Sky Blue", "#87CEEB"),
    ("Baby Blue", "#89CFF0"),
    ("Powder Blue", "#B0E0E6"),
    ("Ice Blue", "#AFEEEE"),
    ("Turquoise", "#40E0D0"),
    ("Teal", "#008080"),
    ("Dark Teal", "#004C54"),
    ("Aquamarine", "#7FFFD4"),
    ("Cerulean", "#007BA7"),
    ("Steel Blue", "#4682B4"),
    ("Slate Blue", "#6A5ACD"),
    ("Cornflower Blue", "#6495ED"),
    ("Periwinkle", "#CCCCFF"),
    ("Denim Blue", "#1560BD"),
    ("Electric Blue", "#7DF9FF"),
    ("Ocean Blue", "#0077BE"),

    # --- PURPLES & LAVENDERS ---
    ("Plum", "#8E4585"),
    ("Eggplant", "#614051"),
    ("Amethyst", "#9966CC"),
    ("Lavender", "#E6E6FA"),
    ("Lilac", "#C8A2C8"),
    ("Wisteria", "#C9A0DC"),
    ("Orchid", "#DA70D6"),
    ("Violet", "#8F00FF"),
    ("Grape", "#6F2DA8"),
    ("Magenta Purple", "#D10056"),
    ("Mulberry", "#C54B8C"),
    ("Mauve", "#E0B0FF"),
    ("Thistle", "#D8BFD8"),
    ("Heather", "#9E7BFF"),
    ("Deep Purple", "#300130"),
    ("Boysenberry", "#873260"),
    ("Royal Purple", "#7851A9"),
]

def hex_to_rgb(hex_str: str) -> Tuple[int, int, int]:
    hex_str = hex_str.lstrip('#')
    return int(hex_str[0:2], 16), int(hex_str[2:4], 16), int(hex_str[4:6], 16)

def build_database() -> List[ClothingColor]:
    db = []
    for name, hex_code in RAW_COLORS:
        rgb = hex_to_rgb(hex_code)
        
        # Convert RGB to LAB using scikit-image
        rgb_normalized = np.array([[rgb]], dtype=np.uint8)
        lab_arr = rgb2lab(rgb_normalized)[0][0]
        lab = (float(lab_arr[0]), float(lab_arr[1]), float(lab_arr[2]))
        
        # Convert RGB to HSV
        r, g, b = [x / 255.0 for x in rgb]
        h, s, v = colorsys.rgb_to_hsv(r, g, b)
        hsv = (float(h * 360.0), float(s), float(v))
        
        # Temperature Classification
        # High b* indicates warm (yellow), low/negative b* indicates cool (blue)
        # We also check the HSV Hue: generally [120, 300] is cool (greens/blues/purples)
        # and [300, 360], [0, 80] is warm (reds/oranges/yellows).
        l_val, a_val, b_val = lab
        sat = s
        
        if sat < 0.12:
            temp = "Neutral"
        elif b_val > 4.0:
            temp = "Warm"
        elif b_val < -4.0:
            temp = "Cool"
        else:
            # Borderline b*, check hue
            if 100.0 < hsv[0] < 290.0:
                temp = "Cool"
            else:
                temp = "Warm"
                
        # Brightness Classification
        if l_val >= 68.0:
            brightness = "Light"
        elif l_val <= 36.0:
            brightness = "Dark"
        else:
            brightness = "Medium"
            
        # Chroma Classification
        # Chroma C* = sqrt(a*^2 + b*^2)
        chroma_val = np.sqrt(a_val**2 + b_val**2)
        if sat < 0.12:
            chroma = "Neutral"
        elif chroma_val >= 38.0 or sat >= 0.55:
            chroma = "Bright"
        elif chroma_val <= 18.0 or sat <= 0.25:
            chroma = "Muted"
        else:
            chroma = "Moderate"
            
        # Neutral / Accent classification
        is_neutral = False
        neutral_names = ["grey", "gray", "silver", "platinum", "black", "white", "ivory", "cream", 
                         "alabaster", "beige", "taupe", "khaki", "sand", "camel", "tan", "chocolate", 
                         "espresso", "coffee", "toast", "bronze", "navy", "slate", "charcoal"]
        
        if sat < 0.18:
            is_neutral = True
        else:
            name_lower = name.lower()
            if any(n in name_lower for n in neutral_names):
                is_neutral = True
                
        if is_neutral:
            if temp == "Warm":
                classification = "Warm Neutral"
            elif temp == "Cool":
                classification = "Cool Neutral"
            else:
                # Neutral temp
                # Look at b* to break tie
                if b_val > 1.0:
                    classification = "Warm Neutral"
                elif b_val < -1.0:
                    classification = "Cool Neutral"
                else:
                    classification = "Neutral"
        else:
            classification = "Warm Accent" if temp == "Warm" else "Cool Accent"
            
        db.append(ClothingColor(
            name=name,
            hex_code=hex_code,
            rgb=rgb,
            lab=lab,
            hsv=hsv,
            temperature=temp,
            brightness=brightness,
            chroma=chroma,
            saturation=float(sat),
            classification=classification
        ))
    return db

# Instantiate database
COLOR_DATABASE = build_database()
