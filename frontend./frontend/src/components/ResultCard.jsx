'use client';

export default function ResultCard({ title, imageUrl, subtitle, badge }) {
  if (!imageUrl) return null;

  return (
    <div className="glass-card overflow-hidden group" id={`result-card-${title?.toLowerCase().replace(/\s/g, '-')}`}>
      <div className="relative aspect-square overflow-hidden">
        <img
          src={imageUrl}
          alt={title}
          className="w-full h-full object-cover transition-transform duration-500 group-hover:scale-105"
        />
        <div className="absolute inset-0 bg-gradient-to-t from-black/60 via-transparent to-transparent" />

        {/* Badge */}
        {badge && (
          <div className="absolute top-3 right-3 px-3 py-1 rounded-full bg-accent-gold/90 text-surface-500 text-xs font-bold">
            {badge}
          </div>
        )}

        {/* Title overlay */}
        <div className="absolute bottom-0 left-0 right-0 p-4">
          <h3 className="text-white font-semibold text-lg">{title}</h3>
          {subtitle && <p className="text-gray-300 text-sm">{subtitle}</p>}
        </div>
      </div>
    </div>
  );
}
