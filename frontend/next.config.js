/** @type {import('next').NextConfig} */
const nextConfig = {
  env: {
    TRIAL_MESSAGE_LIMIT: process.env.TRIAL_MESSAGE_LIMIT,
  },
  async rewrites() {
    return [
      {
        source: '/api/:path*',
        destination: 'http://backend:8000/api/:path*',
      },
      {
        source: '/auth/:path*',
        destination: 'http://backend:8000/auth/:path*',
      },
    ]
  },
  // プロキシタイムアウトを5分に延長
  experimental: {
    proxyTimeout: 300000, // 5分 (300秒)
  },
}

module.exports = nextConfig
