'use client';

import { ReactCompareSlider, ReactCompareSliderImage } from 'react-compare-slider';

export default function BeforeAfterSlider({ originalUrl, restoredUrl }) {
  if (!originalUrl || !restoredUrl) return null;

  return (
    <div className="glass-card overflow-hidden" id="before-after-slider">
      <div className="p-4 border-b border-white/5">
        <h3 className="text-lg font-semibold text-white flex items-center gap-2">
          <svg className="w-5 h-5 text-accent-gold" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M7.5 21L3 16.5m0 0L7.5 12M3 16.5h13.5m0-13.5L21 7.5m0 0L16.5 12M21 7.5H7.5" />
          </svg>
          Before / After Comparison
        </h3>
      </div>
      <div className="relative">
        <ReactCompareSlider
          itemOne={
            <ReactCompareSliderImage
              src={originalUrl}
              alt="Original damaged monument"
              style={{ objectFit: 'contain', background: 'rgb(15 14 13)' }}
            />
          }
          itemTwo={
            <ReactCompareSliderImage
              src={restoredUrl}
              alt="Restored monument"
              style={{ objectFit: 'contain', background: 'rgb(15 14 13)' }}
            />
          }
          style={{ height: 'min(70vh, 520px)' }}
          handle={
            <div className="flex flex-col items-center">
              <div className="w-1 h-full bg-accent-gold shadow-lg shadow-accent-gold/50" />
              <div className="absolute top-1/2 -translate-y-1/2 w-10 h-10 rounded-full bg-accent-gold flex items-center justify-center shadow-xl shadow-accent-gold/40">
                <svg className="w-5 h-5 text-surface-500" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M15 8.25L18.75 12l-3.75 3.75M9 15.75L5.25 12 9 8.25" />
                </svg>
              </div>
            </div>
          }
        />
        {/* Labels */}
        <div className="absolute bottom-4 left-4 px-3 py-1 rounded-full bg-black/60 backdrop-blur text-xs text-gray-300 font-medium">
          Original
        </div>
        <div className="absolute bottom-4 right-4 px-3 py-1 rounded-full bg-accent-gold/80 backdrop-blur text-xs text-surface-500 font-medium">
          Restored
        </div>
      </div>
    </div>
  );
}
