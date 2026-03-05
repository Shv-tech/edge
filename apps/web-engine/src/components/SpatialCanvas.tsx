'use client';

import React, { useEffect, useRef, useState } from 'react';
import { visionPipeline } from '../ai/pipeline';
import { Canvas, useFrame } from '@react-three/fiber';
import { FluidShaderMaterial } from '../shaders/fluid.glsl';
import * as THREE from 'three';

const ShaderPlane = ({ targetCoords }: { targetCoords: React.MutableRefObject<[number, number]> }) => {
  const materialRef = useRef<THREE.ShaderMaterial>(null);

  useFrame((state) => {
    if (materialRef.current) {
      materialRef.current.uniforms.uTime.value = state.clock.elapsedTime;
      // Smoothly interpolate shader position to match AI tracking
      materialRef.current.uniforms.uMouse.value = [
        THREE.MathUtils.lerp(materialRef.current.uniforms.uMouse.value[0], targetCoords.current[0], 0.1),
        THREE.MathUtils.lerp(materialRef.current.uniforms.uMouse.value[1], 1.0 - targetCoords.current[1], 0.1)
      ];
    }
  });

  return (
    <mesh>
      <planeGeometry args={[2, 2]} />
      <shaderMaterial 
        ref={materialRef}
        args={[FluidShaderMaterial]} 
        transparent={true} 
        blending={THREE.AdditiveBlending}
      />
    </mesh>
  );
};

export default function SpatialCanvas() {
  const videoRef = useRef<HTMLVideoElement>(null);
  const aiCoords = useRef<[number, number]>([0.5, 0.5]);
  const [isReady, setIsReady] = useState(false);

  useEffect(() => {
    const initSystem = async () => {
      // 1. Boot up WebGPU Model
      await visionPipeline.initialize();
      
      // 2. Request Camera
      if (navigator.mediaDevices && navigator.mediaDevices.getUserMedia) {
        const stream = await navigator.mediaDevices.getUserMedia({ 
          video: { width: 640, height: 480, frameRate: { ideal: 60 } } 
        });
        if (videoRef.current) {
          videoRef.current.srcObject = stream;
          videoRef.current.play();
        }
      }
      setIsReady(true);
      
      // 3. Start Inference Loop
      const loop = async () => {
        if (videoRef.current) {
          await visionPipeline.processFrame(videoRef.current);
          // Assuming pipeline updates a shared state/store with coords
          // aiCoords.current = [newX, newY]; 
        }
        requestAnimationFrame(loop);
      };
      loop();
    };

    initSystem();
  }, []);

  return (
    <div className="relative w-full h-screen bg-black overflow-hidden">
      {/* Hidden camera feed used strictly for AI processing */}
      <video 
        ref={videoRef} 
        className="hidden" 
        playsInline 
        muted 
      />
      
      {/* High-end 3D visual layer */}
      {isReady && (
        <Canvas camera={{ position: [0, 0, 1] }}>
          <ShaderPlane targetCoords={aiCoords} />
        </Canvas>
      )}

      {/* Futuristic UI Overlay */}
      <div className="absolute top-8 left-8 text-white font-mono tracking-widest uppercase text-sm">
        <h1 className="text-blue-400 font-bold mb-2">Spatial Compute Layer</h1>
        <p>AI Engine: {isReady ? 'ONLINE [WebGPU]' : 'INITIALIZING...'}</p>
        <p>Daemon Link: ACTIVE</p>
      </div>
    </div>
  );
}