import cv2
import numpy as np
import base64
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response, StreamingResponse
from pydantic import BaseModel
from typing import Dict, Any, List, Optional
import io

from app.color_engine.analyzer import ColorAnalyzer, AnalysisMetrics
from app.color_engine.scoring import ColorScorer, RecommendationOutput
from app.color_engine.simulator import ShirtSimulator
from app.color_engine.report import generate_pdf_report

app = FastAPI(
    title="ChromaticAI API",
    description="Scientific color analysis and clothing recommendation API.",
    version="1.0.0"
)

# Enable CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict this to the frontend origin
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Helper functions for Base64 encoding/decoding
def encode_img_to_base64(img_bgr: np.ndarray) -> str:
    _, buffer = cv2.imencode('.jpg', img_bgr, [int(cv2.IMWRITE_JPEG_QUALITY), 85])
    return base64.b64encode(buffer).decode('utf-8')

def decode_base64_to_img(base64_str: str) -> np.ndarray:
    if "," in base64_str:
        base64_str = base64_str.split(",")[1]
    img_data = base64.b64decode(base64_str)
    nparr = np.frombuffer(img_data, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    if img is None:
        raise HTTPException(status_code=400, detail="Invalid image base64 data.")
    return img

def decode_base64_to_mask(base64_str: str) -> np.ndarray:
    if "," in base64_str:
        base64_str = base64_str.split(",")[1]
    mask_data = base64.b64decode(base64_str)
    nparr = np.frombuffer(mask_data, np.uint8)
    mask = cv2.imdecode(nparr, cv2.IMREAD_GRAYSCALE)
    if mask is None:
        raise HTTPException(status_code=400, detail="Invalid mask base64 data.")
    return mask

# Pydantic models for request bodies
class RecolorRequest(BaseModel):
    image_base64: str
    mask_base64: str
    target_hex: str

class ReportRequest(BaseModel):
    metrics: AnalysisMetrics
    recommendations: RecommendationOutput

class AnalyzeResponse(BaseModel):
    metrics: AnalysisMetrics
    recommendations: RecommendationOutput
    image_base64: str
    mask_base64: str
    recolored_top_5: Dict[str, str] # maps hex code to base64 image

analyzer = ColorAnalyzer()

@app.get("/")
def read_root():
    return {"message": "Welcome to ChromaticAI API. Color analysis engine active."}

@app.post("/api/analyze", response_model=AnalyzeResponse)
async def analyze_image(file: UploadFile = File(...)):
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File uploaded is not an image.")
        
    try:
        contents = await file.read()
        nparr = np.frombuffer(contents, np.uint8)
        img_bgr = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if img_bgr is None:
            raise HTTPException(status_code=400, detail="Failed to decode image.")
            
        # Resize image if too large (max dimension 800px) to ensure fast processing
        h, w = img_bgr.shape[:2]
        max_dim = 800
        if max(h, w) > max_dim:
            if h > w:
                new_h = max_dim
                new_w = int(w * (max_dim / h))
            else:
                new_w = max_dim
                new_h = int(h * (max_dim / w))
            img_bgr = cv2.resize(img_bgr, (new_w, new_h), interpolation=cv2.INTER_AREA)
            h, w = img_bgr.shape[:2]
            
        # 1. Run core color analysis (CV Haar Cascades + Photometry)
        metrics = analyzer.analyze_image(img_bgr)
        
        # 2. Score all clothing colors in the database
        recommendations = ColorScorer.score_colors(metrics)
        
        # 3. Get the shirt mask using face detection
        gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
        faces = analyzer.face_cascade.detectMultiScale(gray, 1.1, 5, minSize=(100, 100))
        if len(faces) > 0:
            # Sort by size to get the main face
            faces = sorted(faces, key=lambda f: f[2] * f[3], reverse=True)
            face_box = faces[0]
            # Convert values to standard Python int
            face_box_tuple = (int(face_box[0]), int(face_box[1]), int(face_box[2]), int(face_box[3]))
            image_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
            shirt_mask = ShirtSimulator.get_shirt_mask(image_rgb, face_box_tuple, w, h)
        else:
            # Fallback
            shirt_mask = np.zeros(img_bgr.shape[:2], dtype=np.uint8)
            shirt_mask[int(h * 0.65):, :] = 255
            
        # 4. Pre-compute recolored images for top 5 recommendations
        recolored_top_5 = {}
        for sc in recommendations.top_5:
            hex_code = sc.color.hex_code
            rgb_val = sc.color.rgb
            recolored_bgr = ShirtSimulator.recolor_shirt(img_bgr, shirt_mask, rgb_val)
            recolored_top_5[hex_code] = encode_img_to_base64(recolored_bgr)
            
        # Base64 representations
        image_base64 = encode_img_to_base64(img_bgr)
        
        # Create a clean mask representation (binary image)
        _, mask_buffer = cv2.imencode('.png', shirt_mask)
        mask_base64 = base64.b64encode(mask_buffer).decode('utf-8')
        
        return AnalyzeResponse(
            metrics=metrics,
            recommendations=recommendations,
            image_base64=image_base64,
            mask_base64=mask_base64,
            recolored_top_5=recolored_top_5
        )
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")

@app.post("/api/recolor")
def recolor_image(req: RecolorRequest):
    try:
        img_bgr = decode_base64_to_img(req.image_base64)
        mask_grey = decode_base64_to_mask(req.mask_base64)
        
        # Parse Hex code
        hex_clean = req.target_hex.lstrip('#')
        target_rgb = (int(hex_clean[0:2], 16), int(hex_clean[2:4], 16), int(hex_clean[4:6], 16))
        
        # Recolor
        recolored_bgr = ShirtSimulator.recolor_shirt(img_bgr, mask_grey, target_rgb)
        recolored_base64 = encode_img_to_base64(recolored_bgr)
        
        return {"recolored_image": recolored_base64}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Recoloring failed: {str(e)}")

@app.post("/api/report")
def generate_report(req: ReportRequest):
    try:
        pdf_data = generate_pdf_report(req.metrics, req.recommendations)
        return Response(
            content=pdf_data,
            media_type="application/pdf",
            headers={"Content-Disposition": "attachment; filename=ChromaticAI_Personal_Report.pdf"}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"PDF generation failed: {str(e)}")
