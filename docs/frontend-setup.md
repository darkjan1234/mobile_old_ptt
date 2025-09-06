# PTT System Web Frontend Setup Guide

## Overview

The web frontend is built with React, TypeScript, Vite, and Tailwind CSS. It provides a responsive web interface for the PTT system with real-time communication capabilities.

## Prerequisites

- Node.js 18+ and npm
- Backend API running on `http://localhost:8000`

## Installation

1. **Navigate to the web frontend directory:**
   ```bash
   cd web-frontend
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Create environment file:**
   ```bash
   cp .env.example .env
   ```

4. **Configure environment variables:**
   ```bash
   # .env
   VITE_API_URL=http://localhost:8000
   ```

## Development

1. **Start the development server:**
   ```bash
   npm run dev
   ```

2. **Open your browser:**
   Navigate to `http://localhost:3000`

3. **Login with sample credentials:**
   - Username: `toto`
   - Password: (any password for development)

## Build for Production

1. **Build the application:**
   ```bash
   npm run build
   ```

2. **Preview the build:**
   ```bash
   npm run preview
   ```

## Docker Deployment

1. **Build the Docker image:**
   ```bash
   docker build -t ptt-web-frontend .
   ```

2. **Run the container:**
   ```bash
   docker run -p 3000:3000 ptt-web-frontend
   ```

## Features

### Authentication
- Login with Zello Work credentials
- JWT token management
- Automatic token refresh
- Protected routes

### Channel Management
- View available channels
- Join/leave channels
- Real-time channel status
- User presence indicators

### Push-to-Talk
- Hold-to-speak functionality
- Audio recording and transmission
- Real-time audio streaming
- Visual feedback during transmission

### User Interface
- Responsive design
- Modern UI with Tailwind CSS
- Real-time updates via WebSocket
- Error handling and notifications

## Project Structure

```
web-frontend/
├── src/
│   ├── components/          # Reusable UI components
│   │   ├── ChannelList.tsx
│   │   ├── UserList.tsx
│   │   ├── PTTButton.tsx
│   │   └── ...
│   ├── pages/              # Page components
│   │   ├── LoginPage.tsx
│   │   └── DashboardPage.tsx
│   ├── services/           # API and WebSocket services
│   │   ├── api.ts
│   │   └── websocket.ts
│   ├── store/              # State management (Zustand)
│   │   ├── authStore.ts
│   │   └── channelStore.ts
│   ├── types/              # TypeScript type definitions
│   │   └── index.ts
│   ├── hooks/              # Custom React hooks
│   │   └── useAudioRecorder.ts
│   └── utils/              # Utility functions
├── public/                 # Static assets
├── index.html             # HTML template
├── package.json           # Dependencies and scripts
├── tailwind.config.js     # Tailwind CSS configuration
├── vite.config.ts         # Vite configuration
└── Dockerfile            # Docker configuration
```

## Key Technologies

- **React 18** - UI framework
- **TypeScript** - Type safety
- **Vite** - Build tool and dev server
- **Tailwind CSS** - Utility-first CSS framework
- **Zustand** - State management
- **React Router** - Client-side routing
- **Axios** - HTTP client
- **WebSocket API** - Real-time communication

## Browser Compatibility

- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

## Audio Requirements

The application requires:
- Microphone access permission
- Modern browser with WebRTC support
- HTTPS in production (for microphone access)

## Troubleshooting

### Common Issues

1. **Microphone not working:**
   - Ensure microphone permissions are granted
   - Check browser security settings
   - Use HTTPS in production

2. **WebSocket connection fails:**
   - Verify backend is running
   - Check CORS configuration
   - Ensure WebSocket URL is correct

3. **Audio not transmitting:**
   - Check network connectivity
   - Verify channel selection
   - Check browser console for errors

### Development Tips

1. **Hot reload:**
   Vite provides fast hot module replacement for development

2. **TypeScript errors:**
   Run `npm run build` to check for type errors

3. **Linting:**
   Run `npm run lint` to check code quality

## Environment Variables

```bash
# API Configuration
VITE_API_URL=http://localhost:8000

# Optional: WebSocket URL (defaults to API URL)
VITE_WS_URL=ws://localhost:8000
```

## Performance Optimization

- Code splitting with React.lazy()
- Image optimization
- Bundle size analysis with `npm run build`
- Service worker for caching (production)

## Security Considerations

- JWT tokens stored in localStorage
- HTTPS required for production
- CORS properly configured
- Input validation and sanitization
