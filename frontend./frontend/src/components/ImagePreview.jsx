'use client';

export default function ImagePreview({ file, onRemove }) {
  if (!file) return null;

  const previewUrl = URL.createObjectURL(file);

  return (
    <div className="glass-card p-4 animate-slide-up" id="image-preview">
      <div className="flex items-start gap-4">
        {/* Thumbnail */}
        <div className="relative w-32 h-32 rounded-xl overflow-hidden flex-shrink-0 border border-white/10">
          <img
            src={previewUrl}
            alt="Preview"
            className="w-full h-full object-cover"
            onLoad={() => URL.revokeObjectURL(previewUrl)}
          />
          <div className="absolute inset-0 bg-gradient-to-t from-black/30 to-transparent" />
        </div>

        {/* File info */}
        <div className="flex-1 min-w-0">
          <h3 className="text-white font-semibold truncate">{file.name}</h3>
          <p className="text-gray-400 text-sm mt-1">
            {(file.size / (1024 * 1024)).toFixed(2)} MB
          </p>
          <p className="text-gray-500 text-xs mt-1 uppercase">
            {file.type.split('/')[1]}
          </p>

          <div className="flex items-center gap-2 mt-3">
            <span className="inline-flex items-center gap-1 px-2 py-1 rounded-full bg-green-500/10 text-green-400 text-xs">
              <svg className="w-3 h-3" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
              </svg>
              Ready to process
            </span>
          </div>
        </div>

        {/* Remove button */}
        <button
          onClick={onRemove}
          className="p-2 rounded-lg hover:bg-red-500/10 text-gray-400 hover:text-red-400 transition-colors"
          title="Remove image"
          id="remove-image-btn"
        >
          <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12" />
          </svg>
        </button>
      </div>
    </div>
  );
}
