# PTT System Backend API Documentation

## Overview

The PTT System backend is built with FastAPI and provides RESTful APIs and WebSocket connections for real-time communication. It integrates with the Zello Work API for push-to-talk functionality.

## Base URL

- Development: `http://localhost:8000`
- Production: Configure in environment variables

## Authentication

All API endpoints (except login and health check) require Bearer token authentication:

```
Authorization: Bearer <your_jwt_token>
```

## API Endpoints

### Authentication

#### POST /api/auth/login
Login with Zello credentials.

**Request Body:**
```json
{
  "username": "string",
  "password": "string",
  "remember_me": false
}
```

**Response:**
```json
{
  "access_token": "string",
  "token_type": "bearer",
  "expires_in": 86400,
  "user": {
    "id": "string",
    "username": "string",
    "display_name": "string",
    "email": "string",
    "status": "online"
  }
}
```

#### POST /api/auth/logout
Logout and invalidate session.

#### GET /api/auth/me
Get current user information.

#### GET /api/auth/status
Check authentication status.

### Channels

#### GET /api/channels/
Get list of available channels.

**Response:**
```json
{
  "channels": [
    {
      "id": "string",
      "name": "string",
      "description": "string",
      "type": "group",
      "users_count": 0,
      "is_active": true,
      "created_at": "2023-01-01T00:00:00Z",
      "updated_at": "2023-01-01T00:00:00Z"
    }
  ],
  "total": 1
}
```

#### GET /api/channels/{channel_id}
Get channel details.

#### GET /api/channels/{channel_id}/users
Get users in a channel.

#### POST /api/channels/{channel_id}/join
Join a channel.

#### POST /api/channels/{channel_id}/leave
Leave a channel.

#### GET /api/channels/{channel_id}/status
Get channel status.

### Audio

#### POST /api/audio/transmit
Transmit audio to a channel.

**Request Body:**
```json
{
  "channel_id": "string",
  "audio_data": "base64_encoded_audio",
  "duration": 5.2,
  "format": "wav"
}
```

#### POST /api/audio/upload
Upload and transmit audio file.

#### GET /api/audio/info
Get audio information.

#### GET /api/audio/recent/{channel_id}
Get recent transmissions for a channel.

#### GET /api/audio/transmission/{transmission_id}
Get transmission details.

### Health Check

#### GET /health
Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "service": "PTT System Backend"
}
```

## WebSocket Connection

### Connection URL
`ws://localhost:8000/ws/connect?token=<jwt_token>`

### Message Types

#### Client to Server

**Join Channel:**
```json
{
  "type": "join_channel",
  "channel_id": "string"
}
```

**Leave Channel:**
```json
{
  "type": "leave_channel"
}
```

**Audio Stream:**
```json
{
  "type": "audio_stream",
  "audio_data": "base64_encoded_chunk",
  "chunk_index": 0,
  "total_chunks": 10,
  "transmission_id": "string"
}
```

**Ping:**
```json
{
  "type": "ping",
  "timestamp": "2023-01-01T00:00:00Z"
}
```

#### Server to Client

**Connection Established:**
```json
{
  "type": "connection_established",
  "user_id": "string",
  "username": "string",
  "timestamp": "2023-01-01T00:00:00Z"
}
```

**User Joined:**
```json
{
  "type": "user_joined",
  "user_id": "string",
  "username": "string",
  "channel_id": "string",
  "timestamp": "2023-01-01T00:00:00Z"
}
```

**Audio Stream:**
```json
{
  "type": "audio_stream",
  "channel_id": "string",
  "user_id": "string",
  "username": "string",
  "audio_data": "base64_encoded_chunk",
  "chunk_index": 0,
  "total_chunks": 10,
  "transmission_id": "string",
  "timestamp": "2023-01-01T00:00:00Z"
}
```

**Error:**
```json
{
  "type": "error",
  "message": "Error description"
}
```

## Environment Variables

```bash
# Zello API Configuration
ZELLO_API_URL=https://zellowork.io/api
ZELLO_API_KEY=your_api_key
ZELLO_USERNAME=your_username
ZELLO_PASSWORD=your_password

# Backend Configuration
SECRET_KEY=your_secret_key
DEBUG=True
CORS_ORIGINS=http://localhost:3000

# Database
REDIS_URL=redis://localhost:6379

# Audio Configuration
MAX_AUDIO_DURATION=30
AUDIO_SAMPLE_RATE=16000
AUDIO_CHANNELS=1
```

## Error Handling

All endpoints return appropriate HTTP status codes:

- `200` - Success
- `400` - Bad Request
- `401` - Unauthorized
- `404` - Not Found
- `500` - Internal Server Error

Error responses include a `detail` field with the error message:

```json
{
  "detail": "Error description"
}
```
