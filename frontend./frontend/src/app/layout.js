import './globals.css';

export const metadata = {
  title: 'MonuRestore — Digital Monument Restoration',
  description: 'Digital restoration of damaged monuments using advanced computer vision and deep learning techniques.',
  keywords: ['monument restoration', 'heritage', 'digital restoration', 'image restoration', 'cultural heritage'],
};

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="anonymous" />
      </head>
      <body className="min-h-screen bg-surface-500">
        <div className="relative min-h-screen">
          {/* Ambient background effects */}
          <div className="fixed inset-0 pointer-events-none overflow-hidden">
            <div className="absolute top-0 left-1/4 w-96 h-96 bg-accent-gold/5 rounded-full blur-[128px]" />
            <div className="absolute bottom-0 right-1/4 w-96 h-96 bg-primary-600/5 rounded-full blur-[128px]" />
            <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[600px] bg-accent-copper/3 rounded-full blur-[200px]" />
          </div>

          {/* Main content */}
          <div className="relative z-10">
            {children}
          </div>
        </div>
      </body>
    </html>
  );
}
