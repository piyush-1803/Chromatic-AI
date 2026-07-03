'use client';

import React from 'react';
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, Cell, CartesianGrid } from 'recharts';
import { BarChart3, Activity } from 'lucide-react';

interface MetricsDashboardProps {
  skinL: number;
  hairL: number;
  eyeL: number;
  skinChroma: number;
  hairChroma: number;
  eyeChroma: number;
  contrast: number;
  undertoneScore: number;
}

export default function MetricsDashboard({
  skinL,
  hairL,
  eyeL,
  skinChroma,
  hairChroma,
  eyeChroma,
  contrast,
  undertoneScore
}: MetricsDashboardProps) {
  // Chart 1 data: Lightness (L*)
  const lightnessData = [
    { name: 'Skin Lightness', value: Math.round(skinL), color: '#8884d8' },
    { name: 'Hair Lightness', value: Math.round(hairL), color: '#82ca9d' },
    { name: 'Eye Lightness', value: Math.round(eyeL), color: '#ffc658' }
  ];

  // Chart 2 data: Chroma (C*)
  const chromaData = [
    { name: 'Skin Chroma', value: Math.round(skinChroma), color: '#ec4899' },
    { name: 'Hair Chroma', value: Math.round(hairChroma), color: '#f59e0b' },
    { name: 'Eye Chroma', value: Math.round(eyeChroma), color: '#10b981' }
  ];

  return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 w-full">
      {/* Lightness Profile */}
      <div className="bg-zinc-950/40 rounded-3xl border border-zinc-900 backdrop-blur-xl p-6 flex flex-col">
        <h3 className="text-md font-semibold text-zinc-300 mb-4 flex items-center gap-2">
          <BarChart3 className="w-5 h-5 text-violet-400" />
          Luminance Contrast Profile (L*)
        </h3>
        <p className="text-xs text-zinc-400 mb-6 leading-relaxed">
          Comparing the perceived lightness values (CIELAB L*) of your skin, hair, and eyes. Your computed contrast is{' '}
          <strong className="text-white">{(contrast * 100).toFixed(0)}%</strong>.
        </p>
        
        <div className="h-[200px] w-full mt-auto">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={lightnessData} margin={{ top: 10, right: 10, left: -25, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#27272a" vertical={false} />
              <XAxis dataKey="name" stroke="#71717a" fontSize={11} tickLine={false} />
              <YAxis domain={[0, 100]} stroke="#71717a" fontSize={11} tickLine={false} />
              <Tooltip 
                cursor={{ fill: 'rgba(255,255,255,0.03)' }}
                contentStyle={{ backgroundColor: '#18181b', borderColor: '#27272a', borderRadius: '12px' }}
                labelClassName="text-white font-semibold text-xs"
                itemStyle={{ color: '#a78bfa', fontSize: '11px' }}
              />
              <Bar dataKey="value" radius={[8, 8, 0, 0]} barSize={45}>
                {lightnessData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.color} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Chroma Profile */}
      <div className="bg-zinc-950/40 rounded-3xl border border-zinc-900 backdrop-blur-xl p-6 flex flex-col">
        <h3 className="text-md font-semibold text-zinc-300 mb-4 flex items-center gap-2">
          <Activity className="w-5 h-5 text-violet-400" />
          Color Intensity / Saturation (C*)
        </h3>
        <p className="text-xs text-zinc-400 mb-6 leading-relaxed">
          Comparing color saturation (CIELAB C*) across features. Muted features suggest soft, blended seasonal palettes, while high values suggest bright, clear palettes.
        </p>
        
        <div className="h-[200px] w-full mt-auto">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={chromaData} margin={{ top: 10, right: 10, left: -25, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#27272a" vertical={false} />
              <XAxis dataKey="name" stroke="#71717a" fontSize={11} tickLine={false} />
              <YAxis domain={[0, 80]} stroke="#71717a" fontSize={11} tickLine={false} />
              <Tooltip 
                cursor={{ fill: 'rgba(255,255,255,0.03)' }}
                contentStyle={{ backgroundColor: '#18181b', borderColor: '#27272a', borderRadius: '12px' }}
                labelClassName="text-white font-semibold text-xs"
                itemStyle={{ color: '#a78bfa', fontSize: '11px' }}
              />
              <Bar dataKey="value" radius={[8, 8, 0, 0]} barSize={45}>
                {chromaData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.color} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}
