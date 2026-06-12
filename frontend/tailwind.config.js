export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        void: '#020711',
        cyanCore: '#35d8ff',
        cobalt: '#0a5cff',
        glass: 'rgba(7, 22, 38, 0.58)'
      },
      fontFamily: {
        display: ['Rajdhani', 'Segoe UI', 'sans-serif'],
        body: ['Inter', 'Segoe UI', 'sans-serif']
      },
      boxShadow: {
        neon: '0 0 22px rgba(53, 216, 255, 0.42)',
        panel: '0 24px 80px rgba(0, 0, 0, 0.45)'
      }
    }
  },
  plugins: []
};
