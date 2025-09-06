# PTT System - Zello Work API Integration

A comprehensive Push-to-Talk system that integrates with the Zello Work API, featuring a Python backend, React web frontend, and Flutter mobile app. This system provides real-time voice communication capabilities for police and emergency services.

![PTT System Architecture](docs/images/architecture.png)

## 🚀 Features

- **🔐 Zello Work API Integration**: Full authentication and audio streaming
- **⚡ Real-time Communication**: WebSocket-based audio transmission
- **📱 Cross-platform**: Web and mobile interfaces
- **🎯 Production Ready**: Clean, modular, and well-documented code
- **🔊 High-Quality Audio**: 16kHz audio recording and transmission
- **👥 Multi-User Support**: Channel-based communication
- **🔄 Live Updates**: Real-time user presence and status
- **🛡️ Secure**: JWT authentication and encrypted communications

## 📁 Project Structure

```
ptt-system/
├── backend/                 # Python FastAPI backend
│   ├── api/                # REST API routes
│   ├── services/           # Business logic and external integrations
│   ├── models/             # Data models and schemas
│   ├── utils/              # Utility functions
│   └── main.py            # Application entry point
├── web-frontend/           # ReactJS web application
│   ├── src/
│   │   ├── components/     # Reusable UI components
│   │   ├── pages/          # Page components
│   │   ├── services/       # API and WebSocket services
│   │   ├── store/          # State management
│   │   └── types/          # TypeScript definitions
│   └── public/            # Static assets
├── mobile-app/             # Flutter mobile application
│   ├── lib/
│   │   ├── models/         # Data models
│   │   ├── providers/      # State management
│   │   ├── screens/        # Screen widgets
│   │   ├── widgets/        # Reusable widgets
│   │   └── services/       # API services
│   └── assets/            # Mobile assets
├── docs/                   # Comprehensive documentation
├── docker-compose.yml      # Docker setup for development
└── README.md              # This file
```

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- Flutter 3.0+
- Redis (for session management)
- Zello Work API credentials

### 1. Backend Setup

```bash
cd backend
pip install -r requirements.txt
cp .env.example .env  # Configure your Zello API credentials
python main.py
```

The backend will start on `http://localhost:8000`

### 2. Web Frontend Setup

```bash
cd web-frontend
npm install
cp .env.example .env  # Configure API URL
npm run dev
```

The web app will start on `http://localhost:3000`

### 3. Mobile App Setup

```bash
cd mobile-app
flutter pub get
flutter run
```

## 🔧 Configuration

### Backend Environment Variables

Create a `.env` file in the backend directory:

```bash
# Zello Work API Configuration
ZELLO_API_URL=https://zellowork.io/api
ZELLO_API_KEY=your_api_key
ZELLO_USERNAME=your_username
ZELLO_PASSWORD=your_password

# Backend Configuration
SECRET_KEY=your_secret_key_for_jwt
DEBUG=True
CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000

# Database Configuration
REDIS_URL=redis://localhost:6379

# Audio Configuration
MAX_AUDIO_DURATION=30
AUDIO_SAMPLE_RATE=16000
AUDIO_CHANNELS=1
```

### Frontend Environment Variables

Create a `.env` file in the web-frontend directory:

```bash
VITE_API_URL=http://localhost:8000
```

## 🐳 Docker Deployment

Run the entire system with Docker Compose:

```bash
# Copy environment files
cp backend/.env.example backend/.env
cp web-frontend/.env.example web-frontend/.env

# Configure your environment variables
# Edit backend/.env and web-frontend/.env

# Start all services
docker-compose up -d
```

This will start:

- Backend API on `http://localhost:8000`
- Web frontend on `http://localhost:3000`
- Redis on `localhost:6379`

## 🎯 Sample Users (Development)

For development and testing, you can use these sample users:

- **Username**: `toto` - Toto Bernal (User)
- **Username**: `jacky` - Maam Jacky (User)
- **Username**: `chris` - Christian (User)

_Password_: Any password (development mode)

## 📚 Documentation

- [📖 Backend API Documentation](./docs/backend-api.md)
- [🌐 Frontend Setup Guide](./docs/frontend-setup.md)
- [📱 Mobile App Guide](./docs/mobile-setup.md)
- [🚀 Deployment Guide](./docs/deployment.md)

## 🏗️ Architecture

The PTT System follows a modern microservices architecture:

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Mobile App    │    │  Web Frontend   │    │     Backend     │
│   (Flutter)     │    │    (React)      │    │   (FastAPI)     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 │
                    ┌─────────────────┐    ┌─────────────────┐
                    │     Redis       │    │   Zello Work    │
                    │   (Sessions)    │    │      API        │
                    └─────────────────┘    └─────────────────┘
```

## 🛠️ Technology Stack

### Backend

- **FastAPI** - Modern Python web framework
- **WebSockets** - Real-time communication
- **Redis** - Session management and caching
- **Pydantic** - Data validation
- **JWT** - Authentication
- **Docker** - Containerization

### Web Frontend

- **React 18** - UI framework
- **TypeScript** - Type safety
- **Vite** - Build tool
- **Tailwind CSS** - Styling
- **Zustand** - State management
- **WebSocket API** - Real-time updates

### Mobile App

- **Flutter** - Cross-platform framework
- **Dart** - Programming language
- **Provider** - State management
- **HTTP** - API communication
- **Audio Recording** - Native audio capture

## 🔊 Audio Features

- **High-Quality Recording**: 16kHz WAV format
- **Real-time Transmission**: Low-latency audio streaming
- **Push-to-Talk**: Hold-to-speak functionality
- **Audio Processing**: Noise reduction and normalization
- **Cross-Platform**: Consistent audio experience

## 🔒 Security Features

- **JWT Authentication**: Secure token-based auth
- **CORS Protection**: Configured for production
- **Input Validation**: Comprehensive data validation
- **Rate Limiting**: API abuse prevention
- **HTTPS Support**: SSL/TLS encryption
- **Permission Management**: Microphone access control

## 🧪 Testing

### Backend Tests

```bash
cd backend
pytest
```

### Frontend Tests

```bash
cd web-frontend
npm test
```

### Mobile Tests

```bash
cd mobile-app
flutter test
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

For support and questions:

- 📧 Email: support@ptt-system.com
- 📖 Documentation: [docs/](./docs/)
- 🐛 Issues: [GitHub Issues](https://github.com/your-repo/ptt-system/issues)

## 🙏 Acknowledgments

- Zello Work API for communication infrastructure
- FastAPI community for excellent documentation
- React and Flutter teams for amazing frameworks
- Open source contributors
