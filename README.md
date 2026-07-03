# 🎨 ChromaticAI

> **Scientific Personal Color Analysis & Outfit Simulation Engine**

[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Next.js](https://img.shields.io/badge/Next.js-000000?style=for-the-badge&logo=nextdotjs&logoColor=white)](https://nextjs.org)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-38B2AC?style=for-the-badge&logo=tailwind-css&logoColor=white)](https://tailwindcss.com)
[![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com)
[![MIT License](https://img.shields.io/badge/License-MIT-green.svg?style=for-the-badge)](LICENSE)

ChromaticAI is a production-ready web application that recommends the best clothing color palettes for individuals using computer vision, skin photometry, and color science instead of rigid, arbitrary rules. By uploading a portrait, the application isolates the user's features, computes skin warmth indexes, and models shirt previews in recommended shades.

---

## 🚀 Key Features

* **🔬 Computer Vision Feature Isolation**: Auto-detects the face, extracts cheek and forehead skin regions, locates eye centers to sample the iris color, and targets hair pixels using OpenCV.
* **🌡️ Multi-Space Color Conversion**: Translates RGB values into HSV (hue angles), XYZ, and CIELAB ($L^*, a^*, b^*$) coordinates for precise photometric analysis.
* **📊 12-Season Classification**: Leverages flow color theory (4 broad seasons subdivided into 12 detailed profiles, e.g., *Deep Autumn*, *Cool Winter*, *Light Spring*) to determine color compatibility.
* **🧥 Realistic Outfit Simulator**: Uses GrabCut image segmentation and CIELAB color space shifting to recolor the user's shirt, preserving fabric textures, shadows, folds, and details.
* **⚖️ Scientific Scoring Model**: Evaluates candidate colors in a 160+ color database using:
  - Undertone/temperature harmony (Warm vs Cool)
  - Chroma alignment (Bright vs Muted)
  - Contrast matching (Michelson Lightness index)
  - Color pop (complementary iris pairing)
  - Washout & Nude penalties ($\Delta E < 18.0$)
* **📈 Rich Visualizations**: Displays color space distributions on a 360° circular wheel and plots facial lightness/chroma values via interactive Recharts.
* **📄 Downloadable PDF Reports**: Generates in-memory vector PDFs containing personalized color swatches and scientific summaries.

---

## 🧪 Scientific Formulas Applied

### 1. Individual Typology Angle (ITA)
Used in skin dermatology to categorize skin color from very light to dark, computed from CIELAB $L^*$ and $b^*$:
$$\text{ITA} = \arctan\left(\frac{L^* - 50}{b^*}\right) \times \frac{180}{\pi}$$

### 2. Facial Contrast
Evaluates value contrast between skin ($L^*_s$), hair ($L^*_h$), and eyes ($L^*_e$) using a normalized contrast range:
$$\text{Contrast} = \frac{\max(L^*_s, L^*_h, L^*_e) - \min(L^*_s, L^*_h, L^*_e)}{100.0}$$

### 3. CIELAB Color Distance (CIE76)
Computes color distance ($\Delta E$) to prevent recommending clothes that blend too closely with the skin (preventing the "nude washout" effect):
$$\Delta E = \sqrt{(L^*_c - L^*_s)^2 + (a^*_c - a^*_s)^2 + (b^*_c - b^*_s)^2}$$
*(Penalties are applied if $\Delta E < 18.0$)*

---

## 📁 Repository Structure

```
Colorimeter/
├── backend/
│   ├── app/
│   │   ├── color_engine/
│   │   │   ├── analyzer.py   # OpenCV face, eye, and skin parser
│   │   │   ├── database.py   # 160+ clothing color database
│   │   │   ├── report.py     # reportlab PDF report compiler
│   │   │   ├── scoring.py    # Science-based scoring algorithms
│   │   │   └── simulator.py  # GrabCut shirt segmenter and recolorer
│   │   └── main.py           # FastAPI routes (/analyze, /recolor, /report)
│   ├── tests/
│   │   └── test_color_engine.py  # Backend pytest unit tests
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   │   ├── layout.tsx    # Next.js layout metadata
│   │   │   └── page.tsx      # Main state manager and dashboard
│   │   └── components/
│   │       ├── ColorWheel.tsx      # Angular conic-gradient wheel
│   │       ├── ImageUploader.tsx   # Drag-drop & Webcam stream handler
│   │       ├── MetricsDashboard.tsx # Recharts photometry visualizer
│   │       └── OutfitSimulator.tsx  # Side-by-side comparison pre-viewer
│   └── Dockerfile
├── .github/
│   └── workflows/
│       └── ci.yml            # CI test and compilation pipeline
├── docker-compose.yml        # Orchestration file
└── README.md
```

---

## 🛠️ How to Run & Use the Application

### 🐳 Quick Start: Running via Docker Compose (Recommended)

Docker Compose automatically spins up the Python FastAPI server and the Next.js frontend, handling environment variables and container port mappings.

1. Ensure **Docker** and **Docker Compose** are installed and running.
2. In the project root directory, run:
   ```bash
   docker-compose up --build
   ```
3. Once the build finishes:
   - **Frontend Dashboard**: Access [http://localhost:3000](http://localhost:3000)
   - **Backend API Docs**: Access [http://localhost:8000/docs](http://localhost:8000/docs)

---

### 💻 Option 2: Running Services Locally (Manual Setup)

#### 1. Running the Backend (FastAPI)
1. Navigate to the `backend` folder:
   ```bash
   cd backend
   ```
2. Create and activate a Python virtual environment:
   ```bash
   # On Windows
   python -m venv venv
   .\venv\Scripts\activate
   
   # On macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the development server:
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```
   The backend API will be available at `http://localhost:8000`.

#### 2. Running the Frontend (Next.js)
1. Navigate to the `frontend` folder:
   ```bash
   cd ../frontend
   ```
2. Install npm packages:
   ```bash
   npm install
   ```
3. Start the Next.js development server:
   ```bash
   npm run dev
   ```
   Open your browser and navigate to [http://localhost:3000](http://localhost:3000).

---

## 🧪 Running Unit Tests

The backend test suite covers color space conversions, database counts, and scoring accuracy. Run them using pytest in the activated virtual environment:

```bash
cd backend
python -m pytest
```

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
