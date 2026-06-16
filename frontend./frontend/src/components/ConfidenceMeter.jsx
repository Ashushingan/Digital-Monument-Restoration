'use client';

import { useEffect, useState } from 'react';

export default function ConfidenceMeter({ confidence }) {
  const [animatedValue, setAnimatedValue] = useState(0);
  const percentage = Math.round((confidence || 0) * 100);

  useEffect(() => {
    const timer = setTimeout(() => setAnimatedValue(percentage), 300);
    return () => clearTimeout(timer);
  }, [percentage]);

  // Color based on confidence
  const getColor = () => {
    if (animatedValue >= 70) return { stroke: '#22c55e', bg: 'rgba(34, 197, 94, 0.1)', text: 'text-green-400', label: 'High' };
    if (animatedValue >= 40) return { stroke: '#f59e0b', bg: 'rgba(245, 158, 11, 0.1)', text: 'text-amber-400', label: 'Moderate' };
    return { stroke: '#ef4444', bg: 'rgba(239, 68, 68, 0.1)', text: 'text-red-400', label: 'Low' };
  };

  const color = getColor();
  const circumference = 2 * Math.PI * 54;
  const offset = circumference - (animatedValue / 100) * circumference;

  return (
    <div className="glass-card p-6" id="confidence-meter">
      <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
        <svg className="w-5 h-5 text-accent-gold" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
          <path strokeLinecap="round" strokeLinejoin="round" d="M9 12.75L11.25 15 15 9.75M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
        </svg>
        Restoration Confidence
      </h3>

      <div className="flex items-center justify-center">
        <div className="relative w-36 h-36">
          <svg className="w-full h-full -rotate-90" viewBox="0 0 120 120">
            {/* Background circle */}
            <circle
              cx="60" cy="60" r="54"
              fill="none"
              stroke="rgba(255,255,255,0.05)"
              strokeWidth="8"
            />
            {/* Progress circle */}
            <circle
              cx="60" cy="60" r="54"
              fill="none"
              stroke={color.stroke}
              strokeWidth="8"
              strokeLinecap="round"
              strokeDasharray={circumference}
              strokeDashoffset={offset}
              style={{ transition: 'stroke-dashoffset 1.5s ease-out' }}
            />
          </svg>
          {/* Center text */}
          <div className="absolute inset-0 flex flex-col items-center justify-center">
            <span className={`text-3xl font-bold ${color.text}`}>
              {animatedValue}%
            </span>
            <span className={`text-xs font-medium ${color.text} opacity-70`}>
              {color.label}
            </span>
          </div>
        </div>
      </div>

      <p className="text-center text-gray-500 text-xs mt-4">
        Based on SSIM structural similarity analysis
      </p>
    </div>
  );
}
