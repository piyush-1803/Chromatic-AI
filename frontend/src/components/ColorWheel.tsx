'use client';

import React from 'react';

interface ColorPoint {
  name: string;
  hex: string;
  hue: number;
  saturation: number;
}

interface ColorWheelProps {
  skin: ColorPoint;
  hair: ColorPoint;
  eye: ColorPoint;
  recommendations: Array<{ hex: string; name: string; hsv: [number, number, number] }>;
}

export default function ColorWheel({ skin, hair, eye, recommendations }: ColorWheelProps) {
  const size = 260;
  const center = size / 2;
  const maxRadius = size / 2 - 15;

  const getCoordinates = (hue: number, saturation: number) => {
    // Hue 0 is usually red, rotating counter-clockwise.
    // Convert to radians. We subtract 90 degrees to align 0 (Red) to the top or keep standard right-aligned.
    // Let's use standard right-aligned: 0 is on the positive X axis.
    const angleRad = (hue * Math.PI) / 180;
    
    // Normalize saturation to make points visible even if saturation is low
    // e.g. skin saturation is often around 0.3-0.5, we scale it to show clear separation.
    const radius = Math.max(30, saturation * maxRadius);
    
    const x = center + radius * Math.cos(angleRad);
    const y = center + radius * Math.sin(angleRad);
    
    return { x, y };
  };

  const skinPos = getCoordinates(skin.hue, skin.saturation);
  const hairPos = getCoordinates(hair.hue, hair.saturation);
  const eyePos = getCoordinates(eye.hue, eye.saturation);

  return (
    <div className="flex flex-col items-center justify-center p-6 bg-zinc-950/40 rounded-3xl border border-zinc-900 backdrop-blur-xl w-full h-full">
      <h3 className="text-md font-semibold text-zinc-300 mb-6 flex items-center gap-2">
        <span className="w-2.5 h-2.5 rounded-full bg-violet-500 animate-pulse" />
        Color Space Distribution
      </h3>

      <div className="relative" style={{ width: size, height: size }}>
        {/* CSS Conic Gradient Color Wheel */}
        <div 
          className="absolute inset-2.5 rounded-full shadow-inner opacity-80"
          style={{
            background: 'conic-gradient(from 0deg, #ff0000, #ffff00, #00ff00, #00ffff, #0000ff, #ff00ff, #ff0000)',
          }}
        />
        
        {/* White core overlay to make it look like a HSV color picker wheel (saturated outer, white center) */}
        <div 
          className="absolute inset-2.5 rounded-full"
          style={{
            background: 'radial-gradient(circle, rgba(255,255,255,0.85) 0%, rgba(255,255,255,0) 80%)',
            pointerEvents: 'none'
          }}
        />

        {/* SVG plotting lines and nodes */}
        <svg 
          className="absolute inset-0 z-10 w-full h-full"
          width={size}
          height={size}
        >
          {/* Grid Circles */}
          <circle cx={center} cy={center} r={maxRadius * 0.4} fill="none" stroke="white/10" strokeDasharray="3,3" />
          <circle cx={center} cy={center} r={maxRadius * 0.75} fill="none" stroke="white/10" strokeDasharray="3,3" />
          <circle cx={center} cy={center} r={maxRadius} fill="none" stroke="white/20" />
          
          {/* Axis lines */}
          <line x1={center} y1={15} x2={center} y2={size-15} stroke="white/10" strokeWidth="1" strokeDasharray="2,4" />
          <line x1={15} y1={center} x2={size-15} y2={center} stroke="white/10" strokeWidth="1" strokeDasharray="2,4" />

          {/* Plot Recommendations as smaller dots */}
          {recommendations.slice(0, 8).map((rec, i) => {
            const h = rec.hsv[0];
            const s = rec.hsv[1];
            const pos = getCoordinates(h, s);
            return (
              <g key={i}>
                <circle 
                  cx={pos.x} 
                  cy={pos.y} 
                  r="7" 
                  fill={rec.hex} 
                  stroke="white" 
                  strokeWidth="1.5"
                  className="shadow-md"
                />
              </g>
            );
          })}

          {/* Lines connecting center to main colors */}
          <line x1={center} y1={center} x2={skinPos.x} y2={skinPos.y} stroke="white/30" strokeWidth="1.5" strokeDasharray="1,2" />
          <line x1={center} y1={center} x2={hairPos.x} y2={hairPos.y} stroke="white/30" strokeWidth="1.5" strokeDasharray="1,2" />
          <line x1={center} y1={center} x2={eyePos.x} y2={eyePos.y} stroke="white/30" strokeWidth="1.5" strokeDasharray="1,2" />

          {/* Main Coordinates Dots */}
          {/* Skin Point */}
          <g>
            <circle 
              cx={skinPos.x} 
              cy={skinPos.y} 
              r="10" 
              fill={skin.hex} 
              stroke="white" 
              strokeWidth="2.5" 
              className="drop-shadow-lg"
            />
            <text x={skinPos.x + 13} y={skinPos.y + 4} fill="white" fontSize="9" fontWeight="bold" fontFamily="sans-serif" className="drop-shadow">
              Skin
            </text>
          </g>

          {/* Hair Point */}
          <g>
            <circle 
              cx={hairPos.x} 
              cy={hairPos.y} 
              r="10" 
              fill={hair.hex} 
              stroke="white" 
              strokeWidth="2.5" 
              className="drop-shadow-lg"
            />
            <text x={hairPos.x + 13} y={hairPos.y + 4} fill="white" fontSize="9" fontWeight="bold" fontFamily="sans-serif" className="drop-shadow">
              Hair
            </text>
          </g>

          {/* Eye Point */}
          <g>
            <circle 
              cx={eyePos.x} 
              cy={eyePos.y} 
              r="10" 
              fill={eye.hex} 
              stroke="white" 
              strokeWidth="2.5" 
              className="drop-shadow-lg"
            />
            <text x={eyePos.x + 13} y={eyePos.y + 4} fill="white" fontSize="9" fontWeight="bold" fontFamily="sans-serif" className="drop-shadow">
              Eye
            </text>
          </g>
        </svg>
      </div>
      
      {/* Legend */}
      <div className="flex items-center justify-center gap-6 mt-6 w-full text-xs text-zinc-400">
        <div className="flex items-center gap-1.5">
          <div className="w-2.5 h-2.5 rounded-full border border-white" style={{ backgroundColor: skin.hex }} />
          <span>Skin</span>
        </div>
        <div className="flex items-center gap-1.5">
          <div className="w-2.5 h-2.5 rounded-full border border-white" style={{ backgroundColor: hair.hex }} />
          <span>Hair</span>
        </div>
        <div className="flex items-center gap-1.5">
          <div className="w-2.5 h-2.5 rounded-full border border-white" style={{ backgroundColor: eye.hex }} />
          <span>Eye</span>
        </div>
        <div className="flex items-center gap-1.5">
          <div className="w-2.5 h-2.5 rounded-full border border-white bg-violet-600" />
          <span>Palette</span>
        </div>
      </div>
    </div>
  );
}
