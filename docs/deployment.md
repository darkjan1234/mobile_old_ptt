# PTT System Deployment Guide

## Overview

This guide covers deployment options for the complete PTT System including backend, web frontend, and mobile app distribution.

## Architecture Overview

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

## Backend Deployment

### Docker Deployment (Recommended)

1. **Create production environment file:**
   ```bash
   cp backend/.env.example backend/.env
   ```

2. **Configure environment variables:**
   ```bash
   # backend/.env
   ZELLO_API_URL=https://zellowork.io/api
   ZELLO_API_KEY=your_production_api_key
   ZELLO_USERNAME=your_production_username
   ZELLO_PASSWORD=your_production_password
   SECRET_KEY=your_secure_secret_key_here
   DEBUG=False
   CORS_ORIGINS=https://your-frontend-domain.com
   REDIS_URL=redis://redis:6379
   ```

3. **Deploy with Docker Compose:**
   ```bash
   docker-compose up -d
   ```

### Manual Deployment

1. **Install dependencies:**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

2. **Set up Redis:**
   ```bash
   # Ubuntu/Debian
   sudo apt install redis-server
   sudo systemctl start redis
   
   # macOS
   brew install redis
   brew services start redis
   ```

3. **Run with Gunicorn:**
   ```bash
   gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
   ```

### Cloud Deployment Options

#### AWS

1. **Elastic Beanstalk:**
   - Upload Docker configuration
   - Configure environment variables
   - Set up RDS for Redis (ElastiCache)

2. **ECS with Fargate:**
   - Create task definition
   - Configure service with load balancer
   - Set up CloudWatch logging

#### Google Cloud Platform

1. **Cloud Run:**
   ```bash
   gcloud run deploy ptt-backend \
     --image gcr.io/PROJECT_ID/ptt-backend \
     --platform managed \
     --region us-central1 \
     --allow-unauthenticated
   ```

2. **GKE (Kubernetes):**
   - Create deployment manifests
   - Configure ingress
   - Set up persistent volumes

#### Azure

1. **Container Instances:**
   - Deploy Docker container
   - Configure environment variables
   - Set up Azure Redis Cache

## Web Frontend Deployment

### Static Hosting (Recommended)

1. **Build for production:**
   ```bash
   cd web-frontend
   npm run build
   ```

2. **Deploy to hosting service:**

   **Netlify:**
   ```bash
   # Install Netlify CLI
   npm install -g netlify-cli
   
   # Deploy
   netlify deploy --prod --dir=dist
   ```

   **Vercel:**
   ```bash
   # Install Vercel CLI
   npm install -g vercel
   
   # Deploy
   vercel --prod
   ```

   **AWS S3 + CloudFront:**
   ```bash
   # Upload to S3
   aws s3 sync dist/ s3://your-bucket-name
   
   # Invalidate CloudFront
   aws cloudfront create-invalidation --distribution-id YOUR_DISTRIBUTION_ID --paths "/*"
   ```

### Docker Deployment

1. **Build Docker image:**
   ```bash
   cd web-frontend
   docker build -t ptt-web-frontend .
   ```

2. **Run container:**
   ```bash
   docker run -p 3000:3000 ptt-web-frontend
   ```

### Environment Configuration

Update environment variables for production:

```bash
# .env.production
VITE_API_URL=https://your-backend-domain.com
```

## Mobile App Distribution

### Android

1. **Build release APK:**
   ```bash
   cd mobile-app
   flutter build apk --release
   ```

2. **Build App Bundle (for Play Store):**
   ```bash
   flutter build appbundle --release
   ```

3. **Sign the app:**
   - Generate signing key
   - Configure `android/key.properties`
   - Update `android/app/build.gradle`

4. **Upload to Google Play Store:**
   - Create developer account
   - Upload app bundle
   - Configure store listing
   - Submit for review

### iOS

1. **Build for iOS:**
   ```bash
   flutter build ios --release
   ```

2. **Archive in Xcode:**
   - Open `ios/Runner.xcworkspace`
   - Product → Archive
   - Distribute App

3. **Upload to App Store:**
   - Use Xcode Organizer
   - Or use Application Loader
   - Submit for review

### Enterprise Distribution

For internal distribution without app stores:

**Android:**
- Build signed APK
- Distribute via internal channels
- Enable "Unknown Sources" on devices

**iOS:**
- Apple Developer Enterprise Program
- Build with enterprise certificate
- Distribute via MDM or direct download

## Database and Storage

### Redis Configuration

**Production Redis setup:**

```bash
# redis.conf
bind 0.0.0.0
port 6379
requirepass your_secure_password
maxmemory 256mb
maxmemory-policy allkeys-lru
```

**Redis Cluster (for high availability):**
- Set up master-slave replication
- Configure Redis Sentinel
- Use Redis Cluster for sharding

### File Storage

For audio file storage (if needed):

**AWS S3:**
```python
# backend configuration
AWS_ACCESS_KEY_ID=your_access_key
AWS_SECRET_ACCESS_KEY=your_secret_key
AWS_STORAGE_BUCKET_NAME=your_bucket_name
AWS_S3_REGION_NAME=us-east-1
```

**Google Cloud Storage:**
```python
# backend configuration
GOOGLE_CLOUD_PROJECT=your_project_id
GOOGLE_APPLICATION_CREDENTIALS=path/to/credentials.json
```

## Monitoring and Logging

### Backend Monitoring

1. **Application Performance Monitoring:**
   - Sentry for error tracking
   - New Relic for performance
   - DataDog for infrastructure

2. **Logging:**
   ```python
   # Configure structured logging
   import logging
   import json
   
   logging.basicConfig(
       level=logging.INFO,
       format='%(asctime)s %(levelname)s %(message)s'
   )
   ```

3. **Health Checks:**
   - Implement `/health` endpoint
   - Monitor Redis connectivity
   - Check Zello API status

### Frontend Monitoring

1. **Error Tracking:**
   ```javascript
   // Sentry integration
   import * as Sentry from "@sentry/react";
   
   Sentry.init({
     dsn: "YOUR_SENTRY_DSN",
     environment: "production"
   });
   ```

2. **Analytics:**
   - Google Analytics
   - Mixpanel for user events
   - Custom metrics dashboard

## Security Considerations

### SSL/TLS Configuration

1. **Backend HTTPS:**
   - Use Let's Encrypt certificates
   - Configure reverse proxy (Nginx)
   - Enable HSTS headers

2. **Frontend HTTPS:**
   - Required for microphone access
   - Configure CDN with SSL
   - Set up automatic certificate renewal

### API Security

1. **Rate Limiting:**
   ```python
   from slowapi import Limiter
   
   limiter = Limiter(key_func=get_remote_address)
   app.state.limiter = limiter
   ```

2. **CORS Configuration:**
   ```python
   app.add_middleware(
       CORSMiddleware,
       allow_origins=["https://your-frontend-domain.com"],
       allow_credentials=True,
       allow_methods=["*"],
       allow_headers=["*"],
   )
   ```

3. **Input Validation:**
   - Use Pydantic models
   - Sanitize user inputs
   - Validate file uploads

## Scaling Considerations

### Horizontal Scaling

1. **Load Balancing:**
   - Use Nginx or cloud load balancer
   - Configure session affinity for WebSockets
   - Health check endpoints

2. **Database Scaling:**
   - Redis clustering
   - Read replicas
   - Connection pooling

3. **CDN Configuration:**
   - Static asset caching
   - Geographic distribution
   - Cache invalidation strategies

### Performance Optimization

1. **Backend:**
   - Async/await patterns
   - Connection pooling
   - Caching strategies
   - Database indexing

2. **Frontend:**
   - Code splitting
   - Lazy loading
   - Image optimization
   - Service worker caching

## Backup and Recovery

### Data Backup

1. **Redis Backup:**
   ```bash
   # Automated backup script
   redis-cli --rdb /backup/dump.rdb
   ```

2. **Configuration Backup:**
   - Environment variables
   - SSL certificates
   - Application configurations

### Disaster Recovery

1. **Multi-region deployment**
2. **Automated failover**
3. **Data replication**
4. **Recovery procedures documentation**

## Maintenance

### Updates and Patches

1. **Backend Updates:**
   - Security patches
   - Dependency updates
   - Feature releases

2. **Frontend Updates:**
   - Browser compatibility
   - Security updates
   - Performance improvements

3. **Mobile App Updates:**
   - App store submissions
   - Backward compatibility
   - Migration strategies

### Monitoring Checklist

- [ ] API response times
- [ ] Error rates
- [ ] WebSocket connections
- [ ] Audio transmission quality
- [ ] User authentication success
- [ ] Database performance
- [ ] Storage usage
- [ ] SSL certificate expiry
