'use client';

import React, { useState } from 'react';
import { Camera, Download, RefreshCw, Sparkles, AlertCircle, FileText, CheckCircle, Info } from 'lucide-react';
import ImageUploader from '@/components/ImageUploader';
import OutfitSimulator from '@/components/OutfitSimulator';
import ColorWheel from '@/components/ColorWheel';
import MetricsDashboard from '@/components/MetricsDashboard';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

interface ColorItem {
  color: {
    name: string;
    hex_code: string;
    rgb: [number, number, number];
    lab: [number, number, number];
    hsv: [number, number, number];
    temperature: string;
    brightness: string;
    chroma: string;
    saturation: number;
    classification: string;
  };
  score: number;
  reasons: string[];
  explanation: string;
}

interface AnalysisResult {
  metrics: {
    skin_hex: string;
    hair_hex: string;
    eye_hex: string;
    skin_rgb: [number, number, number];
    skin_lab: [number, number, number];
    skin_hsv: [number, number, number];
    skin_xyz: [number, number, number];
    hair_rgb: [number, number, number];
    hair_lab: [number, number, number];
    hair_hsv: [number, number, number];
    eye_rgb: [number, number, number];
    eye_lab: [number, number, number];
    eye_hsv: [number, number, number];
    undertone_score: number;
    undertone: string;
    brightness: number;
    chroma: number;
    contrast: number;
    season_4: string;
    season_12: string;
    explanation: string;
  };
  recommendations: {
    top_5: ColorItem[];
    top_20: ColorItem[];
    avoid: ColorItem[];
    neutrals: ColorItem[];
    accents: ColorItem[];
    monochromatic_combos: Array<[ColorItem, ColorItem]>;
    complementary_combos: Array<[ColorItem, ColorItem]>;
  };
  image_base64: string;
  mask_base64: string;
  recolored_top_5: Record<string, string>;
}

export default function Home() {
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<'palettes' | 'simulator' | 'metrics'>('palettes');
  const [isPdfLoading, setIsPdfLoading] = useState(false);

  const handleImageSelected = async (file: File) => {
    setIsLoading(true);
    setError(null);
    setResult(null);

    const formData = new FormData();
    formData.append('file', file);

    try {
      const res = await fetch(`${API_URL}/api/analyze`, {
        method: 'POST',
        body: formData,
      });

      if (!res.ok) {
        const errorData = await res.json();
        throw new Error(errorData.detail || "Image analysis failed.");
      }

      const data = await res.json();
      setResult(data);
    } catch (err: any) {
      console.error(err);
      setError(err.message || "Something went wrong during the analysis. Please check your backend is running.");
    } finally {
      setIsLoading(false);
    }
  };

  const handleDownloadPdf = async () => {
    if (!result) return;
    setIsPdfLoading(true);
    try {
      const res = await fetch(`${API_URL}/api/report`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          metrics: result.metrics,
          recommendations: result.recommendations,
        }),
      });

      if (!res.ok) throw new Error("Failed to download PDF.");

      const blob = await res.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `ChromaticAI_${result.metrics.season_12.replace(/\s+/g, '_')}_Report.pdf`;
      document.body.appendChild(a);
      a.click();
      a.remove();
    } catch (err) {
      console.error(err);
      alert("Failed to generate PDF report.");
    } finally {
      setIsPdfLoading(false);
    }
  };

  const handleReset = () => {
    setResult(null);
    setError(null);
  };

  // Get seasonal background styles dynamically based on 12-season classification
  const getSeasonBannerClass = (season12: string) => {
    const defaultBanner = "from-zinc-900 to-zinc-950 border-zinc-800";
    const banners: Record<string, string> = {
      "Deep Autumn": "from-amber-950/80 via-orange-950/50 to-amber-900/60 border-amber-800/40 shadow-amber-950/20",
      "Warm Autumn": "from-amber-900/80 via-orange-900/50 to-amber-800/60 border-amber-700/40 shadow-amber-900/20",
      "Soft Autumn": "from-yellow-950/80 via-stone-900/50 to-amber-950/60 border-stone-800/40 shadow-stone-950/20",
      "Deep Winter": "from-indigo-950/80 via-slate-900/50 to-purple-950/60 border-indigo-900/40 shadow-indigo-950/20",
      "Cool Winter": "from-blue-950/80 via-indigo-950/50 to-zinc-900/60 border-blue-900/40 shadow-blue-950/20",
      "Clear Winter": "from-sky-950/80 via-black/50 to-indigo-950/60 border-sky-900/40 shadow-sky-950/20",
      "Light Spring": "from-amber-900/60 via-rose-900/50 to-yellow-900/50 border-yellow-800/40 shadow-yellow-900/20",
      "Warm Spring": "from-orange-900/80 via-yellow-900/50 to-red-900/60 border-orange-800/40 shadow-orange-900/20",
      "Clear Spring": "from-emerald-950/80 via-cyan-950/50 to-teal-950/60 border-emerald-900/40 shadow-emerald-950/20",
      "Light Summer": "from-sky-900/60 via-indigo-900/50 to-pink-900/50 border-indigo-800/40 shadow-indigo-900/20",
      "Cool Summer": "from-blue-900/80 via-indigo-900/50 to-slate-900/60 border-blue-800/40 shadow-blue-900/20",
      "Soft Summer": "from-stone-900/80 via-violet-950/50 to-slate-900/60 border-slate-800/40 shadow-slate-950/20",
    };
    return banners[season12] || defaultBanner;
  };

  return (
    <div className="flex flex-col min-h-screen bg-black text-zinc-100 font-sans selection:bg-violet-600/30 selection:text-white">
      {/* Background Gradients */}
      <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_top_right,rgba(124,58,237,0.06),transparent_50%)] pointer-events-none" />
      <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_bottom_left,rgba(59,130,246,0.05),transparent_50%)] pointer-events-none" />

      {/* HEADER */}
      <header className="sticky top-0 z-40 w-full border-b border-zinc-900 bg-black/60 backdrop-blur-xl">
        <div className="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="relative w-8 h-8 rounded-xl bg-gradient-to-tr from-violet-600 to-pink-500 shadow-md shadow-violet-600/25 flex items-center justify-center overflow-hidden">
              <span className="text-white font-extrabold text-sm tracking-wider">C</span>
            </div>
            <span className="font-bold text-xl tracking-tight text-white">Chromatic<span className="text-transparent bg-clip-text bg-gradient-to-r from-violet-400 to-pink-400">AI</span></span>
          </div>

          <div className="flex items-center gap-4">
            <span className="text-xs text-zinc-500 hidden sm:inline-block">Engine v1.0.0 (Local Science Mode)</span>
            {result && (
              <button
                onClick={handleReset}
                className="px-4 py-1.5 rounded-full text-xs font-semibold bg-zinc-900 border border-zinc-800 hover:bg-zinc-800 hover:border-zinc-700 text-zinc-300 transition-all flex items-center gap-2"
              >
                <RefreshCw className="w-3.5 h-3.5" />
                New Analysis
              </button>
            )}
          </div>
        </div>
      </header>

      {/* MAIN CONTAINER */}
      <main className="flex-1 max-w-7xl w-full mx-auto px-6 py-10 flex flex-col items-center justify-center">
        {error && (
          <div className="w-full max-w-3xl mb-8 flex items-start gap-3 bg-rose-500/10 border border-rose-500/20 p-4 rounded-2xl text-rose-300">
            <AlertCircle className="w-5 h-5 mt-0.5 flex-shrink-0" />
            <div>
              <h5 className="font-semibold text-white">Analysis Failed</h5>
              <p className="text-xs text-rose-300/80 leading-relaxed mt-1">{error}</p>
            </div>
          </div>
        )}

        {!result ? (
          /* UPLOAD LANDING PAGE */
          <div className="w-full max-w-3xl flex flex-col items-center">
            <div className="text-center max-w-xl mb-10">
              <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-violet-600/10 border border-violet-500/20 text-violet-400 text-xs font-medium mb-4">
                <Sparkles className="w-3.5 h-3.5" />
                Color Analysis & Computervision Engine
              </div>
              <h1 className="text-4xl md:text-5xl font-extrabold tracking-tight text-white mb-4">
                Discover the Colors That Define Your Glow
              </h1>
              <p className="text-md text-zinc-400 leading-relaxed">
                ChromaticAI analyzes your facial photometry (skin tone, hair, and iris values) to construct your perfect clothing palette using color physics.
              </p>
            </div>
            
            <ImageUploader onImageSelected={handleImageSelected} isLoading={isLoading} />
          </div>
        ) : (
          /* RESULTS DASHBOARD */
          <div className="w-full grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
            
            {/* LEFT PROFILE PANEL (4 cols) */}
            <div className="lg:col-span-4 flex flex-col gap-6">
              
              {/* Photo & Color Swatches */}
              <div className="bg-zinc-950/40 rounded-3xl border border-zinc-900 backdrop-blur-xl p-6 flex flex-col items-center">
                <div className="relative rounded-2xl overflow-hidden border border-zinc-800 bg-zinc-900 aspect-[3/4] w-full max-w-[200px] mb-6">
                  <img 
                    src={`data:image/jpeg;base64,${result.image_base64}`} 
                    alt="Analyzed portrait" 
                    className="w-full h-full object-cover"
                  />
                </div>

                <div className="w-full flex items-center justify-between mb-4 border-b border-zinc-900 pb-3">
                  <h4 className="text-sm font-semibold text-zinc-300">Feature Colors</h4>
                  <span className="text-2xs text-zinc-500">HEX COORDINATES</span>
                </div>

                {/* Swatches List */}
                <div className="w-full flex flex-col gap-3">
                  <div className="flex items-center justify-between bg-zinc-900/50 p-2 rounded-xl border border-zinc-900">
                    <div className="flex items-center gap-2.5">
                      <div className="w-8 h-8 rounded-lg border border-zinc-800" style={{ backgroundColor: result.metrics.skin_hex }} />
                      <span className="text-xs font-semibold text-white">Skin tone</span>
                    </div>
                    <span className="text-xs font-mono text-zinc-400">{result.metrics.skin_hex}</span>
                  </div>
                  
                  <div className="flex items-center justify-between bg-zinc-900/50 p-2 rounded-xl border border-zinc-900">
                    <div className="flex items-center gap-2.5">
                      <div className="w-8 h-8 rounded-lg border border-zinc-800" style={{ backgroundColor: result.metrics.hair_hex }} />
                      <span className="text-xs font-semibold text-white">Hair color</span>
                    </div>
                    <span className="text-xs font-mono text-zinc-400">{result.metrics.hair_hex}</span>
                  </div>

                  <div className="flex items-center justify-between bg-zinc-900/50 p-2 rounded-xl border border-zinc-900">
                    <div className="flex items-center gap-2.5">
                      <div className="w-8 h-8 rounded-lg border border-zinc-800" style={{ backgroundColor: result.metrics.eye_hex }} />
                      <span className="text-xs font-semibold text-white">Iris/Eyes</span>
                    </div>
                    <span className="text-xs font-mono text-zinc-400">{result.metrics.eye_hex}</span>
                  </div>
                </div>
              </div>

              {/* Dynamic Seasonal Banner */}
              <div className={`rounded-3xl border p-6 bg-gradient-to-r transition-all duration-500 shadow-xl ${getSeasonBannerClass(result.metrics.season_12)}`}>
                <div className="flex items-center gap-2 mb-3">
                  <Sparkles className="w-4 h-4 text-amber-400" />
                  <span className="text-2xs font-bold text-amber-400 tracking-wider uppercase">Personal Season Profile</span>
                </div>
                <h2 className="text-3xl font-extrabold text-white mb-2">{result.metrics.season_12}</h2>
                <div className="text-xs text-zinc-300 font-semibold mb-4 opacity-90">
                  Dominant: {result.metrics.season_4} Flow
                </div>
                
                <div className="bg-black/40 backdrop-blur-md p-4 rounded-2xl border border-white/5 text-xs text-zinc-300 leading-relaxed">
                  <div className="font-bold text-white mb-1.5 flex items-center gap-1">
                    <Info className="w-3.5 h-3.5 text-violet-400" />
                    Color Scientist Rationale:
                  </div>
                  <span dangerouslySetInnerHTML={{ __html: result.metrics.explanation }} />
                </div>
              </div>

              {/* Action Buttons */}
              <div className="flex flex-col gap-3">
                <button
                  onClick={handleDownloadPdf}
                  disabled={isPdfLoading}
                  className="w-full py-3.5 rounded-2xl bg-zinc-900 hover:bg-zinc-800 border border-zinc-800 text-white font-medium shadow-md transition-all active:scale-98 flex items-center justify-center gap-2 text-sm"
                >
                  {isPdfLoading ? (
                    <RefreshCw className="w-4 h-4 animate-spin" />
                  ) : (
                    <FileText className="w-4 h-4 text-violet-400" />
                  )}
                  {isPdfLoading ? "Compiling Report PDF..." : "Download Full PDF Report"}
                </button>
              </div>

            </div>

            {/* RIGHT DASHBOARD BODY (8 cols) */}
            <div className="lg:col-span-8 flex flex-col gap-6">
              
              {/* Tab Navigation */}
              <div className="flex border-b border-zinc-900 gap-6">
                <button
                  onClick={() => setActiveTab('palettes')}
                  className={`pb-3 text-sm font-semibold tracking-wide transition-colors relative
                    ${activeTab === 'palettes' ? 'text-white' : 'text-zinc-500 hover:text-zinc-300'}`}
                >
                  Recommended Palettes
                  {activeTab === 'palettes' && (
                    <span className="absolute bottom-0 left-0 right-0 h-0.5 bg-violet-600 rounded-full" />
                  )}
                </button>
                <button
                  onClick={() => setActiveTab('simulator')}
                  className={`pb-3 text-sm font-semibold tracking-wide transition-colors relative
                    ${activeTab === 'simulator' ? 'text-white' : 'text-zinc-500 hover:text-zinc-300'}`}
                >
                  Outfit Simulator
                  {activeTab === 'simulator' && (
                    <span className="absolute bottom-0 left-0 right-0 h-0.5 bg-violet-600 rounded-full" />
                  )}
                </button>
                <button
                  onClick={() => setActiveTab('metrics')}
                  className={`pb-3 text-sm font-semibold tracking-wide transition-colors relative
                    ${activeTab === 'metrics' ? 'text-white' : 'text-zinc-500 hover:text-zinc-300'}`}
                >
                  Scientific Metrics
                  {activeTab === 'metrics' && (
                    <span className="absolute bottom-0 left-0 right-0 h-0.5 bg-violet-600 rounded-full" />
                  )}
                </button>
              </div>

              {/* TAB CONTENTS */}
              {activeTab === 'palettes' && (
                <div className="flex flex-col gap-8">
                  {/* Top 5 Colors Detail */}
                  <div className="bg-zinc-950/40 rounded-3xl border border-zinc-900 backdrop-blur-xl p-6">
                    <h3 className="text-md font-semibold text-zinc-300 mb-6 flex items-center gap-2">
                      <Sparkles className="w-5 h-5 text-violet-400" />
                      Top 5 Colors & Scientific Rationale
                    </h3>
                    
                    <div className="flex flex-col gap-4">
                      {result.recommendations.top_5.map((sc, i) => (
                        <div key={i} className="flex flex-col md:flex-row md:items-center justify-between gap-4 p-4 bg-zinc-900/30 border border-zinc-900 rounded-2xl">
                          <div className="flex items-center gap-4">
                            <div className="w-14 h-14 rounded-xl border border-zinc-800 shadow-md flex-shrink-0" style={{ backgroundColor: sc.color.hex_code }} />
                            <div>
                              <div className="flex items-center gap-2">
                                <h4 className="font-semibold text-white text-sm">{sc.color.name}</h4>
                                <span className="text-[10px] font-mono text-zinc-500">{sc.color.hex_code}</span>
                              </div>
                              <p className="text-2xs text-zinc-500 mt-0.5">
                                Temp: {sc.color.temperature} | Brightness: {sc.color.brightness} | Chroma: {sc.color.chroma}
                              </p>
                              <p className="text-xs text-zinc-400 mt-2 leading-relaxed">
                                {sc.explanation}
                              </p>
                            </div>
                          </div>
                          <div className="text-right md:flex-shrink-0 flex items-center md:flex-col gap-2 md:gap-0 justify-between border-t border-zinc-900 md:border-t-0 pt-2 md:pt-0">
                            <span className="text-3xs text-zinc-500 font-bold uppercase tracking-wider">Harmony Match</span>
                            <span className="text-xl font-black text-violet-400">{Math.round(sc.score)}%</span>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>

                  {/* Quick Sections Grid */}
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    {/* Neutrals */}
                    <div className="bg-zinc-950/40 rounded-3xl border border-zinc-900 backdrop-blur-xl p-6">
                      <h4 className="text-sm font-semibold text-zinc-300 mb-4 border-b border-zinc-900 pb-2">Best Harmonious Neutrals</h4>
                      <div className="grid grid-cols-2 gap-3">
                        {result.recommendations.neutrals.slice(0, 6).map((sc, i) => (
                          <div key={i} className="flex items-center gap-2 p-1.5 bg-zinc-900/20 border border-zinc-900/60 rounded-xl">
                            <div className="w-7 h-7 rounded-lg border border-black/20 flex-shrink-0" style={{ backgroundColor: sc.color.hex_code }} />
                            <div className="overflow-hidden">
                              <div className="text-[10px] font-bold text-white truncate">{sc.color.name}</div>
                              <div className="text-[9px] text-zinc-500 font-mono">{sc.color.hex_code}</div>
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>

                    {/* Colors to Avoid */}
                    <div className="bg-zinc-950/40 rounded-3xl border border-zinc-900 backdrop-blur-xl p-6">
                      <h4 className="text-sm font-semibold text-zinc-300 mb-4 border-b border-zinc-900 pb-2 text-rose-400">Colors to Avoid</h4>
                      <div className="grid grid-cols-2 gap-3">
                        {result.recommendations.avoid.slice(0, 6).map((sc, i) => (
                          <div key={i} className="flex items-center gap-2 p-1.5 bg-zinc-900/20 border border-zinc-900/60 rounded-xl">
                            <div className="w-7 h-7 rounded-lg border border-black/20 flex-shrink-0" style={{ backgroundColor: sc.color.hex_code }} />
                            <div className="overflow-hidden">
                              <div className="text-[10px] font-bold text-zinc-300 truncate">{sc.color.name}</div>
                              <div className="text-[9px] text-rose-500/80 font-mono">{Math.round(sc.score)}% Score</div>
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>
                  </div>

                  {/* Harmonious Combinations */}
                  <div className="bg-zinc-950/40 rounded-3xl border border-zinc-900 backdrop-blur-xl p-6">
                    <h3 className="text-sm font-semibold text-zinc-300 mb-6 border-b border-zinc-900 pb-3">Recommended Styling Combinations</h3>
                    
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                      {/* Monochromatic */}
                      <div>
                        <h4 className="text-xs font-bold text-zinc-400 mb-4 uppercase tracking-wider">Monochromatic Harmonious Pairs</h4>
                        <div className="flex flex-col gap-3">
                          {result.recommendations.monochromatic_combos.slice(0, 3).map((pair, idx) => (
                            <div key={idx} className="flex items-center justify-between p-2.5 bg-zinc-900/25 border border-zinc-900 rounded-xl">
                              <div className="flex items-center gap-1.5">
                                <div className="w-6 h-6 rounded-md" style={{ backgroundColor: pair[0].color.hex_code }} title={pair[0].color.name} />
                                <div className="w-6 h-6 rounded-md" style={{ backgroundColor: pair[1].color.hex_code }} title={pair[1].color.name} />
                              </div>
                              <div className="text-right">
                                <span className="text-[10px] font-semibold text-white">{pair[0].color.name} + {pair[1].color.name}</span>
                              </div>
                            </div>
                          ))}
                        </div>
                      </div>

                      {/* Complementary */}
                      <div>
                        <h4 className="text-xs font-bold text-zinc-400 mb-4 uppercase tracking-wider">Complementary Accent Pairs</h4>
                        <div className="flex flex-col gap-3">
                          {result.recommendations.complementary_combos.slice(0, 3).map((pair, idx) => (
                            <div key={idx} className="flex items-center justify-between p-2.5 bg-zinc-900/25 border border-zinc-900 rounded-xl">
                              <div className="flex items-center gap-1.5">
                                <div className="w-6 h-6 rounded-md" style={{ backgroundColor: pair[0].color.hex_code }} title={pair[0].color.name} />
                                <div className="w-6 h-6 rounded-md" style={{ backgroundColor: pair[1].color.hex_code }} title={pair[1].color.name} />
                              </div>
                              <div className="text-right">
                                <span className="text-[10px] font-semibold text-white">{pair[0].color.name} + {pair[1].color.name}</span>
                              </div>
                            </div>
                          ))}
                        </div>
                      </div>
                    </div>
                  </div>

                </div>
              )}

              {activeTab === 'simulator' && (
                <OutfitSimulator
                  originalImageBase64={result.image_base64}
                  maskBase64={result.mask_base64}
                  precomputedRecolored={result.recolored_top_5}
                  allColors={result.recommendations.top_20.map(sc => ({
                    hex: sc.color.hex_code,
                    name: sc.color.name,
                    score: sc.score
                  }))}
                  apiUrl={API_URL}
                />
              )}

              {activeTab === 'metrics' && (
                <div className="flex flex-col gap-6">
                  {/* Recharts Photometry Graph */}
                  <MetricsDashboard
                    skinL={result.metrics.skin_lab[0]}
                    hairL={result.metrics.hair_lab[0]}
                    eyeL={result.metrics.eye_lab[0]}
                    skinChroma={result.metrics.chroma}
                    hairChroma={Math.sqrt(result.metrics.hair_lab[1]**2 + result.metrics.hair_lab[2]**2)}
                    eyeChroma={Math.sqrt(result.metrics.eye_lab[1]**2 + result.metrics.eye_lab[2]**2)}
                    contrast={result.metrics.contrast}
                    undertoneScore={result.metrics.undertone_score}
                  />

                  {/* SVG Color Wheel */}
                  <ColorWheel
                    skin={{
                      name: 'Skin tone',
                      hex: result.metrics.skin_hex,
                      hue: result.metrics.skin_hsv[0],
                      saturation: result.metrics.skin_hsv[1]
                    }}
                    hair={{
                      name: 'Hair color',
                      hex: result.metrics.hair_hex,
                      hue: result.metrics.hair_hsv[0],
                      saturation: result.metrics.hair_hsv[1]
                    }}
                    eye={{
                      name: 'Eye color',
                      hex: result.metrics.eye_hex,
                      hue: result.metrics.eye_hsv[0],
                      saturation: result.metrics.eye_hsv[1]
                    }}
                    recommendations={result.recommendations.top_20.map(sc => ({
                      hex: sc.color.hex_code,
                      name: sc.color.name,
                      hsv: sc.color.hsv
                    }))}
                  />
                </div>
              )}

            </div>
          </div>
        )}
      </main>

      {/* FOOTER */}
      <footer className="w-full border-t border-zinc-900 bg-black py-8 mt-auto">
        <div className="max-w-7xl mx-auto px-6 flex flex-col md:flex-row items-center justify-between gap-4 text-xs text-zinc-500">
          <span>&copy; {new Date().getFullYear()} ChromaticAI. Scientific Personal Color Analysis.</span>
          <div className="flex items-center gap-6">
            <span>Powered by MediaPipe Face Mesh & scikit-image</span>
            <span>MIT License</span>
          </div>
        </div>
      </footer>
    </div>
  );
}
