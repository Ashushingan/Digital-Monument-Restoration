'use client';

import { useState, useEffect } from 'react';

const STAGES = [
  { label: 'Uploading image', icon: '📤' },
  { label: 'Analyzing damage', icon: '🔍' },
  { label: 'Detecting symmetry', icon: '🔄' },
  { label: 'Classifying style', icon: '🏛️' },
  { label: 'Generating restoration', icon: '🎨' },
  { label: 'Post-processing', icon: '✨' },
  { label: 'Finalizing results', icon: '📊' },
];

export default function ProcessingLoader({ status }) {
  const [currentStage, setCurrentStage] = useState(0);
  const [dots, setDots] = useState('');

  // Cycle through stages for visual feedback
  useEffect(() => {
    const interval = setInterval(() => {
      setCurrentStage((prev) => (prev + 1) % STAGES.length);
    }, 4000);
    return () => clearInterval(interval);
  }, []);

  // Animated dots
  useEffect(() => {
    const interval = setInterval(() => {
      setDots((prev) => (prev.length >= 3 ? '' : prev + '.'));
    }, 500);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="flex flex-col items-center gap-8" id="processing-loader">
      {/* Orbital animation */}
      <div className="relative w-40 h-40">
        {/* Center icon */}
        <div className="absolute inset-0 flex items-center justify-center">
          <div className="w-16 h-16 rounded-full bg-gradient-to-br from-accent-gold to-accent-copper flex items-center justify-center animate-pulse-slow shadow-xl shadow-accent-gold/30">
            <span className="text-2xl">🏛️</span>
          </div>
        </div>

        {/* Orbiting dots */}
        <div className="absolute inset-0">
          <div className="w-full h-full orbit-1">
            <div className="w-3 h-3 rounded-full bg-accent-gold shadow-lg shadow-accent-gold/50" />
          </div>
        </div>
        <div className="absolute inset-0">
          <div className="w-full h-full orbit-2">
            <div className="w-2 h-2 rounded-full bg-primary-400 shadow-lg shadow-primary-400/50" />
          </div>
        </div>
        <div className="absolute inset-0">
          <div className="w-full h-full orbit-3">
            <div className="w-2.5 h-2.5 rounded-full bg-accent-copper shadow-lg shadow-accent-copper/50" />
          </div>
        </div>

        {/* Ring */}
        <div className="absolute inset-2 rounded-full border border-accent-gold/20 animate-spin-slow" />
        <div className="absolute inset-6 rounded-full border border-accent-copper/15 animate-spin-slow" style={{ animationDirection: 'reverse' }} />
      </div>

      {/* Status text */}
      <div className="text-center">
        <h2 className="text-2xl font-display font-bold gradient-text mb-2">
          Restoring Your Monument
        </h2>
        <p className="text-gray-400 text-lg">
          {STAGES[currentStage].icon} {STAGES[currentStage].label}{dots}
        </p>
        <p className="text-gray-600 text-sm mt-3">
          Status: <span className="text-accent-gold capitalize">{status || 'processing'}</span>
        </p>
      </div>

      {/* Progress bar */}
      <div className="w-full max-w-sm">
        <div className="h-1 bg-white/5 rounded-full overflow-hidden">
          <div
            className="h-full bg-gradient-to-r from-accent-gold to-accent-copper rounded-full transition-all duration-1000"
            style={{
              width: `${((currentStage + 1) / STAGES.length) * 100}%`,
            }}
          />
        </div>
      </div>

      {/* Pipeline stages */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3 w-full max-w-xl">
        {STAGES.slice(0, 4).map((stage, i) => (
          <div
            key={i}
            className={`text-center p-3 rounded-xl transition-all duration-300 ${
              i <= currentStage
                ? 'bg-accent-gold/10 border border-accent-gold/20'
                : 'bg-white/5 border border-white/5'
            }`}
          >
            <span className="text-lg">{stage.icon}</span>
            <p className={`text-xs mt-1 ${i <= currentStage ? 'text-accent-gold' : 'text-gray-600'}`}>
              {stage.label}
            </p>
          </div>
        ))}
      </div>
    </div>
  );
}
