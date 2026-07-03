'use client';

import React, { useState } from 'react';
import { Shirt, RefreshCw } from 'lucide-react';

interface ColorItem {
  hex: string;
  name: string;
  score: number;
}

interface OutfitSimulatorProps {
  originalImageBase64: string;
  maskBase64: string;
  precomputedRecolored: Record<string, string>; // Maps hex to base64
  allColors: ColorItem[];
  apiUrl: string;
}

export default function OutfitSimulator({
  originalImageBase64,
  maskBase64,
  precomputedRecolored,
  allColors,
  apiUrl
}: OutfitSimulatorProps) {
  const [leftHex, setLeftHex] = useState<string>('original');
  const [rightHex, setRightHex] = useState<string>(allColors[0]?.hex || '');
  const [cache, setCache] = useState<Record<string, string>>({
    'original': originalImageBase64,
    ...precomputedRecolored
  });
  const [loadingHex, setLoadingHex] = useState<string | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const fetchRecoloredImage = async (hex: string) => {
    if (cache[hex]) return cache[hex];
    
    setLoadingHex(hex);
    setErrorMsg(null);
    try {
      const response = await fetch(`${apiUrl}/api/recolor`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          image_base64: originalImageBase64,
          mask_base64: maskBase64,
          target_hex: hex
        })
      });
      
      if (!response.ok) {
        throw new Error("Recoloring request failed.");
      }
      
      const data = await response.json();
      const newBase64 = data.recolored_image;
      
      setCache(prev => ({
        ...prev,
        [hex]: newBase64
      }));
      
      return newBase64;
    } catch (err: any) {
      console.error(err);
      setErrorMsg("Failed to recolor clothing. Backend server may be offline.");
      return null;
    } finally {
      setLoadingHex(null);
    }
  };

  const handleColorSelect = async (side: 'left' | 'right', hex: string) => {
    if (hex === 'original') {
      if (side === 'left') setLeftHex('original');
      else setRightHex('original');
      return;
    }

    if (cache[hex]) {
      if (side === 'left') setLeftHex(hex);
      else setRightHex(hex);
    } else {
      const result = await fetchRecoloredImage(hex);
      if (result) {
        if (side === 'left') setLeftHex(hex);
        else setRightHex(hex);
      }
    }
  };

  const leftImageSrc = cache[leftHex] ? `data:image/jpeg;base64,${cache[leftHex]}` : '';
  const rightImageSrc = cache[rightHex] ? `data:image/jpeg;base64,${cache[rightHex]}` : '';

  // Get name of active colors
  const getColName = (hex: string) => {
    if (hex === 'original') return 'Original Clothing';
    return allColors.find(c => c.hex === hex)?.name || hex;
  };

  return (
    <div className="flex flex-col w-full bg-zinc-950/40 rounded-3xl border border-zinc-900 backdrop-blur-xl p-6 h-full">
      <div className="flex flex-wrap items-center justify-between gap-4 mb-6">
        <h3 className="text-md font-semibold text-zinc-300 flex items-center gap-2">
          <Shirt className="w-5 h-5 text-violet-400" />
          Interactive Outfit Simulator
        </h3>
        {errorMsg && (
          <span className="text-xs text-rose-400 bg-rose-500/10 px-3 py-1 rounded-full border border-rose-500/20">
            {errorMsg}
          </span>
        )}
      </div>

      {/* Simulator Images Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
        {/* Left Simulator */}
        <div className="flex flex-col items-center">
          <div className="relative rounded-2xl overflow-hidden border border-zinc-800 bg-zinc-900 aspect-[3/4] w-full max-w-[280px]">
            {leftImageSrc ? (
              <img 
                src={leftImageSrc} 
                alt="Left simulation preview" 
                className="w-full h-full object-cover"
              />
            ) : (
              <div className="absolute inset-0 flex items-center justify-center">
                <RefreshCw className="w-8 h-8 text-zinc-600 animate-spin" />
              </div>
            )}
            {loadingHex === leftHex && (
              <div className="absolute inset-0 bg-black/50 flex items-center justify-center backdrop-blur-sm">
                <RefreshCw className="w-8 h-8 text-violet-400 animate-spin" />
              </div>
            )}
            <div className="absolute bottom-3 left-3 right-3 bg-black/75 backdrop-blur-md py-1.5 px-3 rounded-lg border border-zinc-800 text-center">
              <span className="text-xs font-medium text-white">{getColName(leftHex)}</span>
            </div>
          </div>
          
          {/* Left Controls */}
          <div className="mt-4 w-full max-w-[280px]">
            <label className="block text-xs text-zinc-400 mb-1.5 font-medium">Select Left Color:</label>
            <select
              value={leftHex}
              onChange={(e) => handleColorSelect('left', e.target.value)}
              className="w-full bg-zinc-900 border border-zinc-800 text-zinc-300 rounded-xl px-3 py-2 text-xs focus:outline-none focus:border-violet-500"
            >
              <option value="original">Original Photo</option>
              {allColors.map(c => (
                <option key={c.hex} value={c.hex}>
                  {c.name} ({Math.round(c.score)}%)
                </option>
              ))}
            </select>
          </div>
        </div>

        {/* Right Simulator */}
        <div className="flex flex-col items-center">
          <div className="relative rounded-2xl overflow-hidden border border-zinc-800 bg-zinc-900 aspect-[3/4] w-full max-w-[280px]">
            {rightImageSrc ? (
              <img 
                src={rightImageSrc} 
                alt="Right simulation preview" 
                className="w-full h-full object-cover"
              />
            ) : (
              <div className="absolute inset-0 flex items-center justify-center">
                <RefreshCw className="w-8 h-8 text-zinc-600 animate-spin" />
              </div>
            )}
            {loadingHex === rightHex && (
              <div className="absolute inset-0 bg-black/50 flex items-center justify-center backdrop-blur-sm">
                <RefreshCw className="w-8 h-8 text-violet-400 animate-spin" />
              </div>
            )}
            <div className="absolute bottom-3 left-3 right-3 bg-black/75 backdrop-blur-md py-1.5 px-3 rounded-lg border border-zinc-800 text-center">
              <span className="text-xs font-medium text-white">{getColName(rightHex)}</span>
            </div>
          </div>
          
          {/* Right Controls */}
          <div className="mt-4 w-full max-w-[280px]">
            <label className="block text-xs text-zinc-400 mb-1.5 font-medium">Select Right Color:</label>
            <select
              value={rightHex}
              onChange={(e) => handleColorSelect('right', e.target.value)}
              className="w-full bg-zinc-900 border border-zinc-800 text-zinc-300 rounded-xl px-3 py-2 text-xs focus:outline-none focus:border-violet-500"
            >
              <option value="original">Original Photo</option>
              {allColors.map(c => (
                <option key={c.hex} value={c.hex}>
                  {c.name} ({Math.round(c.score)}%)
                </option>
              ))}
            </select>
          </div>
        </div>
      </div>

      {/* Swatches Grid for Quick Comparison */}
      <div>
        <label className="block text-xs text-zinc-400 mb-3 font-semibold">Quick Palettes (Click to apply to right view):</label>
        <div className="flex flex-wrap gap-2.5 max-h-[140px] overflow-y-auto pr-1">
          {/* Original swatch */}
          <button
            onClick={() => handleColorSelect('right', 'original')}
            className={`group relative flex flex-col items-center justify-center w-11 h-11 rounded-xl border transition-all duration-200
              ${rightHex === 'original' ? 'border-white scale-105 shadow-lg' : 'border-zinc-800 hover:border-zinc-700'}`}
            title="Original Clothing"
          >
            <Shirt className="w-5 h-5 text-zinc-400" />
          </button>
          
          {allColors.slice(0, 16).map(c => (
            <button
              key={c.hex}
              onClick={() => handleColorSelect('right', c.hex)}
              className={`group relative w-11 h-11 rounded-xl border transition-all duration-200 active:scale-95
                ${rightHex === c.hex ? 'border-white scale-105 shadow-lg shadow-black/50' : 'border-black/20 hover:scale-105'}`}
              style={{ backgroundColor: c.hex }}
              title={`${c.name} (${Math.round(c.score)}%)`}
            >
              <span className="absolute inset-0 rounded-xl bg-white/0 group-hover:bg-white/10 transition-colors" />
              {loadingHex === c.hex && (
                <span className="absolute inset-0 flex items-center justify-center bg-black/30 rounded-xl">
                  <RefreshCw className="w-4 h-4 text-white animate-spin" />
                </span>
              )}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
