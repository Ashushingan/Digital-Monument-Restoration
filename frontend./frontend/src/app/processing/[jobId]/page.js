'use client';

import { useEffect, useState, useCallback } from 'react';
import { useRouter, useParams } from 'next/navigation';
import Navbar from '@/components/Navbar';
import ProcessingLoader from '@/components/ProcessingLoader';
import useJobStore from '@/store/useJobStore';
import { getStatus } from '@/lib/api';

export default function ProcessingPage() {
  const router = useRouter();
  const params = useParams();
  const jobId = params.jobId;
  const { setStatus } = useJobStore();
  const [currentStatus, setCurrentStatus] = useState('pending');
  const [error, setError] = useState(null);
  const [pollCount, setPollCount] = useState(0);

  const pollStatus = useCallback(async () => {
    try {
      const data = await getStatus(jobId);
      const status = data.status;
      setCurrentStatus(status);
      setStatus(status);
      setPollCount((prev) => prev + 1);

      if (status === 'completed') {
        // Small delay for UX before navigating
        setTimeout(() => {
          router.push(`/result/${jobId}`);
        }, 1000);
        return true; // Stop polling
      }

      if (status === 'failed') {
        setError(data.error_message || 'Restoration failed. Please try again.');
        return true; // Stop polling
      }

      return false; // Continue polling
    } catch (err) {
      console.error('Polling error:', err);
      // Don't stop on transient errors
      return false;
    }
  }, [jobId, router, setStatus]);

  useEffect(() => {
    let intervalId;
    let mounted = true;

    const startPolling = async () => {
      // Initial check
      const done = await pollStatus();
      if (done || !mounted) return;

      // Poll every 3 seconds
      intervalId = setInterval(async () => {
        if (!mounted) return;
        const done = await pollStatus();
        if (done) clearInterval(intervalId);
      }, 3000);
    };

    startPolling();

    return () => {
      mounted = false;
      if (intervalId) clearInterval(intervalId);
    };
  }, [pollStatus]);

  const handleRetry = () => {
    router.push('/');
  };

  return (
    <>
      <Navbar />
      <main className="min-h-screen pt-24 pb-16 px-6 flex items-center justify-center">
        <div className="max-w-2xl w-full">
          {error ? (
            <div className="text-center animate-fade-in">
              <div className="w-20 h-20 rounded-full bg-red-500/10 flex items-center justify-center mx-auto mb-6">
                <svg className="w-10 h-10 text-red-400" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M12 9v3.75m9-.75a9 9 0 11-18 0 9 9 0 0118 0zm-9 3.75h.008v.008H12v-.008z" />
                </svg>
              </div>
              <h2 className="text-2xl font-display font-bold text-white mb-2">
                Restoration Failed
              </h2>
              <p className="text-gray-400 mb-6">{error}</p>
              <button onClick={handleRetry} className="btn-primary" id="retry-btn">
                Try Again
              </button>
            </div>
          ) : (
            <div className="glass-card p-10">
              <ProcessingLoader status={currentStatus} />
              <div className="text-center mt-6">
                <p className="text-gray-600 text-xs">
                  Job ID: <span className="font-mono text-gray-500">{jobId}</span>
                </p>
                <p className="text-gray-600 text-xs mt-1">
                  Poll #{pollCount} • Checking every 3 seconds
                </p>
              </div>
            </div>
          )}
        </div>
      </main>
    </>
  );
}
