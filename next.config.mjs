/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  poweredByHeader: false,
  compress: true,
  images: {
    formats: ['image/avif', 'image/webp'],
  },
  // The Bioinformatics Research Internship site is a standalone static build
  // living in public/internship. This maps the clean /internship URL onto it;
  // its <base href="/internship/"> keeps the relative assets resolving.
  async rewrites() {
    return [
      { source: '/internship', destination: '/internship/index.html' },
      { source: '/3-in-one', destination: '/3-in-one/index.html' },
    ];
  },
  async headers() {
    return [
      {
        source: '/(.*)',
        headers: [
          { key: 'X-Content-Type-Options', value: 'nosniff' },
          { key: 'X-Frame-Options', value: 'SAMEORIGIN' },
          { key: 'Referrer-Policy', value: 'strict-origin-when-cross-origin' },
          { key: 'Permissions-Policy', value: 'camera=(), microphone=(), geolocation=()' },
        ],
      },
    ];
  },
};

export default nextConfig;
