'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import Navbar from '@/components/Navbar';
import UploadZone from '@/components/UploadZone';
import ImagePreview from '@/components/ImagePreview';
import useJobStore from '@/store/useJobStore';
import { uploadImage, processImage } from '@/lib/api';

export default function UploadPage() {
  const router = useRouter();
  const [file, setFile] = useState(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState(null);
  const [mode, setMode] = useState('monument'); // 'monument' or 'object'
  const [objectType, setObjectType] = useState('');
  const [damageHint, setDamageHint] = useState('');
  const { setJobId, setOriginalUrl } = useJobStore();

  const handleFileAccepted = (acceptedFile) => {
    setFile(acceptedFile);
    setError(null);
  };

  const handleRemove = () => {
    setFile(null);
    setError(null);
  };

  const handleSubmit = async () => {
    if (!file) return;

    if (mode === 'object' && !objectType.trim()) {
      setError('Please provide an Object Type (e.g., wooden chair).');
      return;
    }

    setIsSubmitting(true);
    setError(null);

    try {
      // Step 1: Upload to Cloudinary via backend
      const uploadResult = await uploadImage(file);
      if (!uploadResult.success) throw new Error('Upload failed');

      setOriginalUrl(uploadResult.original_url);

      // Step 2: Create processing job
      const processResult = await processImage(
        uploadResult.original_url,
        mode === 'object' ? objectType : null,
        mode === 'object' ? damageHint : null
      );
      if (!processResult.success) throw new Error('Failed to create job');

      setJobId(processResult.job_id);

      // Navigate to processing page
      router.push(`/processing/${processResult.job_id}`);
    } catch (err) {
      console.error('Submit error:', err);
      setError(err.response?.data?.error || err.message || 'Something went wrong');
      setIsSubmitting(false);
    }
  };

  return (
    <>
      <Navbar />
      <main className="min-h-screen pt-24 pb-16 px-6">
        <div className="max-w-3xl mx-auto">
          {/* Hero */}
          <div className="text-center mb-10 animate-fade-in">
            <h1 className="text-4xl md:text-5xl lg:text-6xl font-display font-bold mb-4">
              <span className="gradient-text">Restore Damaged</span>
              <br />
              <span className="text-white">Assets Digitally</span>
            </h1>
            <p className="text-gray-400 text-lg max-w-xl mx-auto text-balance">
              Upload an image of a damaged monument or object, and our AI pipeline will reconstruct missing parts with photorealistic accuracy.
            </p>
          </div>

          {/* Mode Toggle */}
          <div className="flex justify-center mb-8 animate-fade-in">
            <div className="bg-white/5 p-1 rounded-xl flex gap-1 border border-white/10">
              <button
                onClick={() => setMode('monument')}
                className={`px-6 py-2.5 rounded-lg text-sm font-medium transition-all ${
                  mode === 'monument'
                    ? 'bg-accent-gold text-dark-bg shadow-lg shadow-accent-gold/20'
                    : 'text-gray-400 hover:text-white'
                }`}
              >
                🏛️ Monument Mode
              </button>
              <button
                onClick={() => setMode('object')}
                className={`px-6 py-2.5 rounded-lg text-sm font-medium transition-all ${
                  mode === 'object'
                    ? 'bg-accent-gold text-dark-bg shadow-lg shadow-accent-gold/20'
                    : 'text-gray-400 hover:text-white'
                }`}
              >
                🪑 Object Demo
              </button>
            </div>
          </div>

          {/* Upload zone */}
          <div className="space-y-6 animate-slide-up">
            <UploadZone onFileAccepted={handleFileAccepted} disabled={isSubmitting} />

            {/* Preview */}
            {file && <ImagePreview file={file} onRemove={handleRemove} />}

            {/* Error */}
            {error && (
              <div className="p-4 rounded-xl bg-red-500/10 border border-red-500/20 text-red-400 text-sm" id="upload-error">
                <p className="font-medium">Error</p>
                <p className="mt-1 text-red-400/80">{error}</p>
              </div>
            )}

            {/* Object Mode Fields */}
            {mode === 'object' && file && (
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 animate-fade-in">
                <div>
                  <label className="block text-sm font-medium text-gray-300 mb-1">Object Type</label>
                  <input
                    type="text"
                    value={objectType}
                    onChange={(e) => setObjectType(e.target.value)}
                    placeholder="e.g., wooden chair, vase, animal"
                    className="w-full bg-dark-card border border-white/10 rounded-lg px-4 py-3 text-white placeholder-gray-500 focus:outline-none focus:border-accent-gold/50 focus:ring-1 focus:ring-accent-gold/50 transition-all"
                    required
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-300 mb-1">Damage Description (Optional)</label>
                  <input
                    type="text"
                    value={damageHint}
                    onChange={(e) => setDamageHint(e.target.value)}
                    placeholder="e.g., broken front left leg"
                    className="w-full bg-dark-card border border-white/10 rounded-lg px-4 py-3 text-white placeholder-gray-500 focus:outline-none focus:border-accent-gold/50 focus:ring-1 focus:ring-accent-gold/50 transition-all"
                  />
                </div>
              </div>
            )}

            {/* Submit button */}
            {file && (
              <button
                onClick={handleSubmit}
                disabled={isSubmitting}
                className="btn-primary w-full flex items-center justify-center gap-3"
                id="submit-btn"
              >
                {isSubmitting ? (
                  <>
                    <svg className="w-5 h-5 animate-spin" viewBox="0 0 24 24" fill="none">
                      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                      <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
                    </svg>
                    Uploading & Processing...
                  </>
                ) : (
                  <>
                    <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                      <path strokeLinecap="round" strokeLinejoin="round" d="M9.813 15.904L9 18.75l-.813-2.846a4.5 4.5 0 00-3.09-3.09L2.25 12l2.846-.813a4.5 4.5 0 003.09-3.09L9 5.25l.813 2.846a4.5 4.5 0 003.09 3.09L15.75 12l-2.846.813a4.5 4.5 0 00-3.09 3.09zM18.259 8.715L18 9.75l-.259-1.035a3.375 3.375 0 00-2.455-2.456L14.25 6l1.036-.259a3.375 3.375 0 002.455-2.456L18 2.25l.259 1.035a3.375 3.375 0 002.455 2.456L21.75 6l-1.036.259a3.375 3.375 0 00-2.455 2.456z" />
                    </svg>
                    Begin Restoration
                  </>
                )}
              </button>
            )}
          </div>

          {/* Features grid */}
          <div className="mt-20 grid grid-cols-1 md:grid-cols-3 gap-4">
            {[
              { icon: '🔍', title: 'Damage Detection', desc: 'Multi-strategy analysis using segmentation, edges, and texture' },
              { icon: '🏛️', title: 'Style Recognition', desc: 'CLIP-powered identification of architectural styles' },
              { icon: '🎨', title: 'Deep Inpainting', desc: 'Stable Diffusion + ControlNet for photorealistic restoration' },
            ].map((f, i) => (
              <div key={i} className="glass-card-hover p-6 text-center">
                <span className="text-3xl mb-3 block">{f.icon}</span>
                <h3 className="text-white font-semibold mb-2">{f.title}</h3>
                <p className="text-gray-500 text-sm">{f.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </main>
    </>
  );
}
