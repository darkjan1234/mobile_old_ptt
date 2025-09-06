# PTT System Mobile App Setup Guide

## Overview

The mobile app is built with Flutter and provides native iOS and Android interfaces for the PTT system with audio recording and real-time communication capabilities.

## Prerequisites

- Flutter SDK 3.0+
- Dart SDK 3.0+
- Android Studio / Xcode (for device testing)
- Backend API running on accessible URL

## Installation

1. **Navigate to the mobile app directory:**
   ```bash
   cd mobile-app
   ```

2. **Get Flutter dependencies:**
   ```bash
   flutter pub get
   ```

3. **Generate code (for JSON serialization):**
   ```bash
   flutter packages pub run build_runner build
   ```

## Development

### Android

1. **Connect Android device or start emulator**

2. **Run the app:**
   ```bash
   flutter run
   ```

### iOS

1. **Open iOS Simulator or connect iOS device**

2. **Run the app:**
   ```bash
   flutter run
   ```

## Configuration

### API Endpoint

Update the API endpoint in `lib/services/api_service.dart`:

```dart
class ApiService {
  static const String baseUrl = 'http://your-api-url:8000';
  // For local development with physical device:
  // static const String baseUrl = 'http://192.168.1.100:8000';
}
```

### Permissions

The app requires microphone permissions for audio recording.

**Android** (`android/app/src/main/AndroidManifest.xml`):
```xml
<uses-permission android:name="android.permission.RECORD_AUDIO" />
<uses-permission android:name="android.permission.INTERNET" />
```

**iOS** (`ios/Runner/Info.plist`):
```xml
<key>NSMicrophoneUsageDescription</key>
<string>This app needs microphone access for push-to-talk communication</string>
```

## Build for Production

### Android APK

1. **Build APK:**
   ```bash
   flutter build apk --release
   ```

2. **Install APK:**
   ```bash
   flutter install
   ```

### iOS App

1. **Build iOS app:**
   ```bash
   flutter build ios --release
   ```

2. **Open in Xcode for distribution:**
   ```bash
   open ios/Runner.xcworkspace
   ```

## Features

### Authentication
- Login with Zello Work credentials
- Secure token storage
- Automatic session management
- Biometric authentication (future enhancement)

### Channel Management
- Browse available channels
- Join/leave channels
- Real-time channel status
- User presence indicators

### Push-to-Talk
- Hold-to-speak functionality
- High-quality audio recording
- Real-time audio transmission
- Visual feedback and animations

### User Interface
- Native Material Design (Android)
- Native Cupertino Design (iOS)
- Responsive layouts
- Dark/light theme support
- Accessibility features

## Project Structure

```
mobile-app/
├── lib/
│   ├── main.dart              # App entry point
│   ├── models/                # Data models
│   │   ├── user.dart
│   │   └── channel.dart
│   ├── providers/             # State management
│   │   ├── auth_provider.dart
│   │   ├── channel_provider.dart
│   │   └── audio_provider.dart
│   ├── screens/               # Screen widgets
│   │   ├── login_screen.dart
│   │   └── dashboard_screen.dart
│   ├── widgets/               # Reusable widgets
│   │   ├── ptt_button.dart
│   │   ├── channel_list.dart
│   │   └── user_list.dart
│   ├── services/              # API and external services
│   │   └── api_service.dart
│   └── utils/                 # Utilities and themes
│       └── app_theme.dart
├── android/                   # Android-specific code
├── ios/                       # iOS-specific code
├── assets/                    # Images, fonts, etc.
└── pubspec.yaml              # Dependencies
```

## Key Dependencies

```yaml
dependencies:
  flutter:
    sdk: flutter
  
  # UI and Navigation
  go_router: ^12.1.3
  
  # State Management
  provider: ^6.1.1
  
  # HTTP and WebSocket
  http: ^1.1.2
  web_socket_channel: ^2.4.0
  
  # Audio Recording
  record: ^5.0.4
  audioplayers: ^5.2.1
  permission_handler: ^11.1.0
  
  # Storage
  shared_preferences: ^2.2.2
  
  # JSON Serialization
  json_annotation: ^4.8.1
```

## Audio Configuration

The app uses the `record` package for audio recording with these settings:

```dart
RecordConfig(
  encoder: AudioEncoder.wav,
  sampleRate: 16000,
  bitRate: 128000,
  numChannels: 1,
)
```

## State Management

The app uses Provider pattern for state management:

- **AuthProvider** - Authentication state
- **ChannelProvider** - Channel and user data
- **AudioProvider** - Audio recording state

## Network Configuration

### Local Development

For testing on physical devices with local backend:

1. **Find your computer's IP address:**
   ```bash
   # Windows
   ipconfig
   
   # macOS/Linux
   ifconfig
   ```

2. **Update API endpoint:**
   ```dart
   static const String baseUrl = 'http://192.168.1.100:8000';
   ```

3. **Ensure backend allows connections from your IP**

### Production

Update the base URL to your production API endpoint.

## Testing

### Unit Tests

```bash
flutter test
```

### Integration Tests

```bash
flutter drive --target=test_driver/app.dart
```

## Troubleshooting

### Common Issues

1. **Audio recording not working:**
   - Check microphone permissions
   - Verify device has microphone
   - Test on physical device (not simulator)

2. **Network connection fails:**
   - Check API endpoint URL
   - Verify network connectivity
   - Check firewall settings

3. **Build failures:**
   - Run `flutter clean`
   - Run `flutter pub get`
   - Check Flutter and Dart versions

### Platform-Specific Issues

**Android:**
- Enable USB debugging
- Check minimum SDK version (21+)
- Verify signing configuration

**iOS:**
- Check provisioning profiles
- Verify bundle identifier
- Update iOS deployment target (12.0+)

## Performance Optimization

- Use `const` constructors where possible
- Implement proper widget disposal
- Optimize image assets
- Use lazy loading for large lists
- Profile with Flutter DevTools

## Security Considerations

- Secure token storage with `flutter_secure_storage`
- Certificate pinning for API calls
- Input validation and sanitization
- Obfuscation for release builds

## Future Enhancements

- Push notifications
- Offline mode support
- Background audio processing
- Advanced audio filters
- Group messaging
- File sharing capabilities
