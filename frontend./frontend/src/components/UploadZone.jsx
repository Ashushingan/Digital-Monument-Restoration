'use client';

import { useCallback } from 'react';
import { useDropzone } from 'react-dropzone';

export default function UploadZone({ onFileAccepted, disabled }) {
  const onDrop = useCallback(
    (acceptedFiles) => {
      if (acceptedFiles.length > 0) {
        onFileAccepted(acceptedFiles[0]);
      }
    },
    [onFileAccepted]
  );

  const { getRootProps, getInputProps, isDragActive, isDragReject } = useDropzone({
    onDrop,
    accept: {
      'image/jpeg': ['.jpg', '.jpeg'],
      'image/png': ['.png'],
    },
    maxFiles: 1,
    maxSize: 10 * 1024 * 1024, // 10MB
    disabled,
  });

  return (
    <div
      {...getRootProps()}
      id="upload-dropzone"
      className={`
        relative w-full min-h-[320px] rounded-2xl border-2 border-dashed
        flex flex-col items-center justify-center gap-4 p-8
        cursor-pointer transition-all duration-300
        ${disabled ? 'opacity-50 cursor-not-allowed' : ''}
        ${isDragActive && !isDragReject
          ? 'border-accent-gold bg-accent-gold/10 scale-[1.02]'
          : isDragReject
            ? 'border-red-500 bg-red-500/10'
            : 'border-white/20 bg-white/5 hover:border-accent-gold/40 hover:bg-white/8'
        }
      `}
    >
      <input {...getInputProps()} />

      {/* Upload icon */}
      <div className={`
        w-20 h-20 rounded-full flex items-center justify-center
        transition-all duration-300
        ${isDragActive ? 'bg-accent-gold/20 scale-110' : 'bg-white/5'}
      `}>
        <svg
          className={`w-10 h-10 transition-colors ${isDragActive ? 'text-accent-gold' : 'text-gray-400'}`}
          fill="none"
          viewBox="0 0 24 24"
          stroke="currentColor"
          strokeWidth={1.5}
        >
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            d="M3 16.5v2.25A2.25 2.25 0 005.25 21h13.5A2.25 2.25 0 0021 18.75V16.5m-13.5-9L12 3m0 0l4.5 4.5M12 3v13.5"
          />
        </svg>
      </div>

      {/* Text */}
      {isDragActive && !isDragReject ? (
        <div className="text-center">
          <p className="text-lg font-semibold text-accent-gold">Drop your image here</p>
          <p className="text-sm text-accent-gold/70 mt-1">Release to upload</p>
        </div>
      ) : isDragReject ? (
        <div className="text-center">
          <p className="text-lg font-semibold text-red-400">Invalid file type</p>
          <p className="text-sm text-red-400/70 mt-1">Only JPG and PNG images are accepted</p>
        </div>
      ) : (
        <div className="text-center">
          <p className="text-lg font-semibold text-gray-200">
            Drag & drop your monument image
          </p>
          <p className="text-sm text-gray-500 mt-1">
            or <span className="text-accent-gold underline underline-offset-2">browse files</span>
          </p>
          <p className="text-xs text-gray-600 mt-3">
            Supports JPG, PNG • Max 10MB
          </p>
        </div>
      )}

      {/* Corner accents */}
      <div className="absolute top-3 left-3 w-6 h-6 border-l-2 border-t-2 border-accent-gold/30 rounded-tl-lg" />
      <div className="absolute top-3 right-3 w-6 h-6 border-r-2 border-t-2 border-accent-gold/30 rounded-tr-lg" />
      <div className="absolute bottom-3 left-3 w-6 h-6 border-l-2 border-b-2 border-accent-gold/30 rounded-bl-lg" />
      <div className="absolute bottom-3 right-3 w-6 h-6 border-r-2 border-b-2 border-accent-gold/30 rounded-br-lg" />
    </div>
  );
}
