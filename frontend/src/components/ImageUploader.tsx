'use client';

import React, { useState, useRef, useEffect } from 'react';
import { Upload, Camera, RefreshCw, AlertCircle } from 'lucide-react';

interface ImageUploaderProps {
  onImageSelected: (file: File) => void;
  isLoading: boolean;
}

export default function ImageUploader({ onImageSelected, isLoading }: ImageUploaderProps) {
  const [dragActive, setDragActive] = useState(false);
  const [isCameraActive, setIsCameraActive] = useState(false);
  const [cameraError, setCameraError] = useState<string | null>(null);
  
  const videoRef = useRef<HTMLVideoElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const streamRef = useRef<MediaStream | null>(null);

  // Clean up camera stream on unmount
  useEffect(() => {
    return () => {
      stopCamera();
    };
  }, []);

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      const file = e.dataTransfer.files[0];
      if (file.type.startsWith('image/')) {
        onImageSelected(file);
      }
    }
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      onImageSelected(e.target.files[0]);
    }
  };

  const startCamera = async () => {
    setCameraError(null);
    setIsCameraActive(true);
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { width: 640, height: 480, facingMode: 'user' }
      });
      streamRef.current = stream;
      if (videoRef.current) {
        videoRef.current.srcObject = stream;
      }
    } catch (err: any) {
      console.error("Camera access error:", err);
      setCameraError("Could not access webcam. Please check permissions or upload a file.");
      setIsCameraActive(false);
    }
  };

  const stopCamera = () => {
    if (streamRef.current) {
      streamRef.current.getTracks().forEach(track => track.stop());
      streamRef.current = null;
    }
    setIsCameraActive(false);
  };

  const capturePhoto = () => {
    if (videoRef.current && canvasRef.current) {
      const video = videoRef.current;
      const canvas = canvasRef.current;
      const context = canvas.getContext('2d');
      
      if (context) {
        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;
        // Flip horizontally to match mirror preview
        context.translate(canvas.width, 0);
        context.scale(-1, 1);
        context.drawImage(video, 0, 0, canvas.width, canvas.height);
        
        canvas.toBlob((blob) => {
          if (blob) {
            const file = new File([blob], "webcam_capture.jpg", { type: "image/jpeg" });
            onImageSelected(file);
            stopCamera();
          }
        }, 'image/jpeg', 0.9);
      }
    }
  };

  return (
    <div className="w-full">
      <div 
        className={`relative flex flex-col items-center justify-center p-8 rounded-3xl border-2 border-dashed transition-all duration-300 min-h-[350px]
          ${dragActive ? 'border-violet-500 bg-violet-500/5' : 'border-zinc-800 bg-zinc-900/30 hover:border-zinc-700'} 
          backdrop-blur-xl`}
        onDragEnter={handleDrag}
        onDragOver={handleDrag}
        onDragLeave={handleDrag}
        onDrop={handleDrop}
      >
        <input 
          ref={fileInputRef}
          type="file" 
          className="hidden" 
          accept="image/*"
          onChange={handleFileChange}
          disabled={isLoading}
        />
        
        {isCameraActive ? (
          <div className="flex flex-col items-center w-full max-w-md">
            <div className="relative rounded-2xl overflow-hidden border border-zinc-800 bg-black aspect-video w-full scale-x-[-1]">
              <video 
                ref={videoRef} 
                autoPlay 
                playsInline 
                className="w-full h-full object-cover"
              />
            </div>
            
            <div className="flex items-center gap-4 mt-6">
              <button
                onClick={capturePhoto}
                disabled={isLoading}
                className="px-6 py-2.5 rounded-full bg-violet-600 hover:bg-violet-500 text-white font-medium shadow-lg shadow-violet-500/20 active:scale-95 transition-all duration-200"
              >
                Capture Frame
              </button>
              <button
                onClick={stopCamera}
                disabled={isLoading}
                className="px-6 py-2.5 rounded-full bg-zinc-800 hover:bg-zinc-700 text-zinc-300 font-medium active:scale-95 transition-all duration-200"
              >
                Cancel
              </button>
            </div>
          </div>
        ) : (
          <div className="flex flex-col items-center text-center">
            <div className="flex items-center justify-center w-16 h-16 rounded-2xl bg-zinc-900 border border-zinc-800 text-zinc-400 mb-6 group-hover:scale-110 transition-transform duration-300">
              <Upload className="w-8 h-8 text-violet-400" />
            </div>
            
            <h3 className="text-xl font-semibold text-white mb-2">Upload Portrait Image</h3>
            <p className="text-sm text-zinc-400 max-w-sm mb-6 leading-relaxed">
              Drag & drop your face photo, browse files, or snap a webcam photo. For best results, use neutral natural lighting.
            </p>
            
            <div className="flex flex-wrap items-center justify-center gap-4">
              <button
                onClick={() => fileInputRef.current?.click()}
                disabled={isLoading}
                className="px-6 py-3 rounded-xl bg-violet-600 hover:bg-violet-500 text-white font-medium shadow-lg shadow-violet-500/20 active:scale-95 transition-all duration-200 flex items-center gap-2"
              >
                <Upload className="w-4 h-4" />
                Browse Photo
              </button>
              <button
                onClick={startCamera}
                disabled={isLoading}
                className="px-6 py-3 rounded-xl bg-zinc-800 hover:bg-zinc-700 border border-zinc-700 text-zinc-200 font-medium active:scale-95 transition-all duration-200 flex items-center gap-2"
              >
                <Camera className="w-4 h-4" />
                Use Camera
              </button>
            </div>
            
            {cameraError && (
              <div className="flex items-center gap-2 text-rose-400 text-xs mt-6 bg-rose-500/10 border border-rose-500/20 px-4 py-2.5 rounded-xl">
                <AlertCircle className="w-4 h-4" />
                <span>{cameraError}</span>
              </div>
            )}
          </div>
        )}
        
        {isLoading && (
          <div className="absolute inset-0 bg-black/75 rounded-3xl flex flex-col items-center justify-center backdrop-blur-md z-10">
            <RefreshCw className="w-10 h-10 text-violet-400 animate-spin mb-4" />
            <h4 className="text-lg font-semibold text-white">Analyzing Features...</h4>
            <p className="text-xs text-zinc-400 mt-2 max-w-[250px] text-center">
              MediaPipe is scanning face coordinates, segmenting skin, and running color photometry.
            </p>
          </div>
        )}
      </div>
      <canvas ref={canvasRef} className="hidden" />
    </div>
  );
}
