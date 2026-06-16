'use client';

import { useEffect, useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import Navbar from '@/components/Navbar';
import BeforeAfterSlider from '@/components/BeforeAfterSlider';
import ConfidenceMeter from '@/components/ConfidenceMeter';
import ResultCard from '@/components/ResultCard';
import { getResult } from '@/lib/api';

export default function ResultPage() {
  const params = useParams();
  const router = useRouter();
  const jobId = params.jobId;
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchResult = async () => {
      try {
        const data = await getResult(jobId);
        if (data.success) {
          setResult(data.data);
        } else {
          setError('Failed to load results');
        }
      } catch (err) {
        console.error('Result fetch error:', err);
        setError(err.response?.data?.error || 'Failed to load results');
      } finally {
        setLoading(false);
      }
    };

    fetchResult();
  }, [jobId]);

  if (loading) {
    return (
      <>
        <Navbar />
        <main className="min-h-screen pt-24 flex items-center justify-center">
          <div className="animate-pulse text-gray-400">Loading results...</div>
        </main>
      </>
    );
  }

  if (error || !result) {
    return (
      <>
        <Navbar />
        <main className="min-h-screen pt-24 flex items-center justify-center">
          <div className="text-center">
            <p className="text-red-400 mb-4">{error || 'No results found'}</p>
            <button onClick={() => router.push('/')} className="btn-primary">
              Start Over
            </button>
          </div>
        </main>
      </>
    );
  }

  return (
    <>
      <Navbar />
      <main className="min-h-screen pt-24 pb-16 px-6">
        <div className="max-w-6xl mx-auto">
          {/* Header */}
          <div className="text-center mb-10 animate-fade-in">
            <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-green-500/10 border border-green-500/20 text-green-400 text-sm font-medium mb-4">
              <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
              </svg>
              Restoration Complete
            </div>
            <h1 className="text-3xl md:text-4xl font-display font-bold gradient-text mb-2">
              Your {result.style?.includes('Object') ? 'Asset' : 'Monument'} Has Been Restored
            </h1>
            <p className="text-gray-400">
              {result.style?.includes('Object') ? 'Asset Type' : 'Architectural Style'}: <span className="text-accent-gold font-semibold">{result.style}</span>
              {result.processing_time_ms && (
                <span className="ml-3 text-gray-600">• Processed in {(result.processing_time_ms / 1000).toFixed(1)}s</span>
              )}
            </p>
          </div>

          {/* Before/After Slider */}
          <div className="mb-8 animate-slide-up">
            <BeforeAfterSlider
              originalUrl={result.original_url}
              restoredUrl={result.restored_url}
            />
          </div>

          {/* Results grid */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
            <div className="animate-slide-up" style={{ animationDelay: '0.1s' }}>
              <ResultCard
                title="Original Image"
                imageUrl={result.original_url}
                subtitle={`Damaged ${result.style?.includes('Object') ? 'asset' : 'monument'}`}
                badge="Input"
              />
            </div>
            <div className="animate-slide-up" style={{ animationDelay: '0.2s' }}>
              <ResultCard
                title="Damage Mask"
                imageUrl={result.mask_url}
                subtitle="Detected damage regions"
                badge="Analysis"
              />
            </div>
            <div className="animate-slide-up" style={{ animationDelay: '0.3s' }}>
              <ResultCard
                title="Restored Image"
                imageUrl={result.restored_url}
                subtitle={`${result.style} architecture`}
                badge="Output"
              />
            </div>
          </div>

          {/* Bottom row: Confidence + Actions */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="animate-slide-up" style={{ animationDelay: '0.4s' }}>
              <ConfidenceMeter confidence={result.confidence} />
            </div>

            <div className="glass-card p-6 animate-slide-up" style={{ animationDelay: '0.5s' }}>
              <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
                <svg className="w-5 h-5 text-accent-gold" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M11.25 11.25l.041-.02a.75.75 0 011.063.852l-.708 2.836a.75.75 0 001.063.853l.041-.021M21 12a9 9 0 11-18 0 9 9 0 0118 0zm-9-3.75h.008v.008H12V8.25z" />
                </svg>
                Restoration Details
              </h3>

              <div className="space-y-3 text-sm">
                <div className="flex justify-between py-2 border-b border-white/5">
                  <span className="text-gray-400">{result.style?.includes('Object') ? 'Asset Type' : 'Style Detected'}</span>
                  <span className="text-accent-gold font-medium">{result.style}</span>
                </div>
                <div className="flex justify-between py-2 border-b border-white/5">
                  <span className="text-gray-400">Confidence</span>
                  <span className="text-white font-medium">{Math.round(result.confidence * 100)}%</span>
                </div>
                <div className="flex justify-between py-2 border-b border-white/5">
                  <span className="text-gray-400">Status</span>
                  <span className="text-green-400 font-medium capitalize">{result.status}</span>
                </div>
                <div className="flex justify-between py-2">
                  <span className="text-gray-400">Created</span>
                  <span className="text-gray-300 text-xs">{new Date(result.created_at).toLocaleString()}</span>
                </div>
              </div>

              <div className="flex gap-3 mt-6">
                <a
                  href={result.restored_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="btn-primary flex-1 text-center text-sm"
                  id="download-btn"
                >
                  Download Restored
                </a>
                <button
                  onClick={() => router.push('/')}
                  className="btn-secondary flex-1 text-sm"
                  id="new-restoration-btn"
                >
                  New Restoration
                </button>
              </div>
            </div>
          </div>
        </div>
      </main>
    </>
  );
}
