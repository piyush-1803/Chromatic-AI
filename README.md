# ChromaticAI

ChromaticAI is a production-ready personal color analysis and clothing recommendation application. Instead of relying on rigid, pre-defined fashion lookup tables, ChromaticAI uses computer vision, facial photometry, and color science to analyze a user's unique skin tone, hair, and eye colors, recommending clothing colors that maximize complexion brightness and harmony.

---

## Technical Stack & Architecture

### Backend (Python FastAPI)
* **API Framework**: FastAPI for high-performance stateless endpoints.
* **Computer Vision & Face Parsing**: MediaPipe Face Mesh (478-landmark refined model) for face silhouette masking and precise iris coordinate extraction.
* **Color Conversions & Photometry**: OpenCV and `scikit-image` for translations between RGB, HSV, CIELAB, and XYZ color spaces.
* **Image Segmentation**: Automatic GrabCut segmentation initialized by facial landmarks to isolate clothing.
* **Recoloring Engine**: Realistic CIELAB color space recoloring (preserving clothing texture, shadows, and folds by shifting $a^*, b^*$ and adjusting relative lightness $L^*$).
* **Report Generation**: Vector-based PDF report generation using `reportlab`.

### Frontend (Next.js & React)
* **Core Framework**: Next.js 15 (App Router) with TypeScript.
* **Styling**: Tailwind CSS for rich modern aesthetics and responsive layouts.
* **Data Visualization**: Recharts for interactive plotting of facial lightness and chroma profiles.
* **Interactive UI**: Components for webcam capture, color-space mapping (circular conic gradients), and side-by-side outfit previewing.

---

## Scientific Color Methodology

ChromaticAI computes color recommendations using objective metrics rather than arbitrary fashion advice:
1. **Undertone Estimation (Warm / Cool / Neutral)**: Calculated using the Individual Typology Angle (ITA) and LCH Hue angle $h^\circ = \arctan2(b^*, a^*)$. Warm complexions exhibit positive $b^*$ values (yellow-golden) and higher hue angles, whereas cool complexions feature higher $a^*$ values (pink-red) and lower hue angles.
2. **Skin Brightness**: Quantified using the CIELAB lightness coordinate ($L^* \in [0, 100]$).
3. **Skin Chroma**: Quantified by $C^* = \sqrt{a^{*2} + b^{*2}}$, representing the saturation/clarity of the complexion.
4. **Facial Contrast**: Measured as a standardized Michelson contrast of lightness values ($L^*$) between the skin, hair, and eyes. High-contrast features trigger recommendations for clear, saturated colors, whereas low-contrast features recommend muted, blended seasonal palettes.
5. **Luminosity Enhancement**: The scoring model penalizes clothing colors whose lightness value ($L^*$) is too close to the user's skin lightness to prevent "washout" effects.
6. **Color Distance Penalty**: The engine computes the CIEDE76 distance ($\Delta E$) between candidate colors and the user's skin. Colors with a $\Delta E < 18.0$ are classified as "Colors to Avoid" (nude/blending silhouette).
7. **Harmonic Match**: A complementary bonus is applied to colors opposite to the user's iris hue ($180^\circ$ difference on the color wheel) to make the eyes stand out, and an analogous bonus coordinates clothing with hair hue.

---

## Folder Structure

```
Colorimeter/
├── backend/
│   ├── app/
│   │   ├── color_engine/
│   │   │   ├── __init__.py
│   │   │   ├── analyzer.py   # CV, MediaPipe skin/hair/eye color extraction
│   │   │   ├── database.py   # 160+ clothing color database
│   │   │   ├── report.py     # PDF Report generator
│   │   │   ├── scoring.py    # Color scoring algorithms
│   │   │   └── simulator.py  # GrabCut and CIELAB recoloring engine
│   │   ├── __init__.py
│   │   └── main.py           # FastAPI application & router endpoints
│   ├── tests/
│   │   └── test_color_engine.py  # Unit tests
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   │   ├── layout.tsx
│   │   │   └── page.tsx      # Main state controller page
│   │   └── components/
│   │       ├── ColorWheel.tsx      # Vector circular conic color wheel
│   │       ├── ImageUploader.tsx   # Drag-and-drop & Webcam stream handler
│   │       ├── MetricsDashboard.tsx # Recharts bar charts
│   │       └── OutfitSimulator.tsx  # Side-by-side cached shirt recolor view
│   ├── Dockerfile
│   └── package.json
├── .github/
│   └── workflows/
│       └── ci.yml            # GitHub Actions CI pipeline
├── docker-compose.yml        # Service orchestration file
└── README.md
```

---

## Installation & Local Execution

### Option 1: Quick Start via Docker Compose (Recommended)
Orchestrates both frontend and backend automatically.
Ensure you have Docker and Docker Compose installed:

```bash
# Clone the repository
git clone https://github.com/your-username/ChromaticAI.git
cd ChromaticAI

# Spin up the containers
docker-compose up --build
```
* **Frontend Web Application**: [http://localhost:3000](http://localhost:3000)
* **Backend API Documentation**: [http://localhost:8000/docs](http://localhost:8000/docs)

---

### Option 2: Running Services Manually

#### Backend setup:
1. Ensure Python 3.10+ is installed.
2. Install dependencies:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```
3. Start the FastAPI development server:
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```

#### Frontend setup:
1. Ensure Node.js 18+ is installed.
2. Install dependencies:
   ```bash
   cd frontend
   npm install
   ```
3. Start the Next.js development server:
   ```bash
   npm run dev
   ```
   Open [http://localhost:3000](http://localhost:3000) in your browser.

---

## Running Unit Tests
Backend tests cover color conversions, database attributes, and the color scoring engine:
```bash
cd backend
pytest
```

---

## LICENSE
This project is licensed under the MIT License - see the LICENSE file for details.
