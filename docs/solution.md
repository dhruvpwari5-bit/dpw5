# Go-Karting Tournament & Race Management Platform

## 1) System Architecture

**Top-level components**
- **Web Clients**: Organiser Dashboard, Racer Dashboard, Spectator Full-Screen Leaderboard.
- **API Gateway**: REST APIs with JWT auth + optional GraphQL for dashboards.
- **Core Services**
  - Auth Service
  - User & Role Service
  - Event/Tournament Service
  - Registration & Approval Service
  - Kart Assignment Service
  - AI Timing Ingestion Service
  - Race Logic & Ranking Engine
  - Live Update Service (WebSockets)
  - Audit & Logging Service
- **AI Edge Node**: On-premise inference node for YOLO + OCR with offline buffering.
- **Data Stores**: Postgres (primary), Redis (cache + pub/sub), Object storage for video clips.
- **Observability**: Centralized logs (ELK), metrics (Prometheus), traces (OpenTelemetry).

```
[Clients] -> [API Gateway] -> [Services] -> [Postgres]
                        -> [Redis] <-> [Live Updates WS]
[Camera] -> [Edge AI] -> [AI Timing API] -> [Race Engine]
```

## 2) Authentication, Authorization & Security

### Auth Sequence Diagram (text)
```
Racer -> Auth API: POST /auth/register
Auth API -> User Service: create user (bcrypt hash)
User Service -> Email Service: send verification link
Racer -> Auth API: GET /auth/verify?token=...
Auth API -> User Service: mark verified
Racer -> Auth API: POST /auth/login (email/password)
Auth API -> Auth Service: verify bcrypt
Auth API -> Token Store: issue refresh (jti)
Auth API -> Racer: access+refresh JWT
Racer -> API Gateway: request with access token
API Gateway -> Auth Middleware: validate JWT + role
```

### JWT Lifecycle
- **Access Token**: short-lived (15 min), signed JWT with role and subject.
- **Refresh Token**: long-lived (14 days), stored with JTI in DB.
- **Rotation**: refresh endpoint revokes old JTI, issues new JTI and refresh.
- **Revocation**: logout revokes refresh token; access token expires naturally.
- **Rate limiting**: login/register/refresh are protected per-IP window limits.

### Auth API Endpoints
- `POST /api/auth/register` — Register user.
- `POST /api/auth/login` — Obtain access/refresh tokens.
- `POST /api/auth/refresh` — Rotate tokens.
- `POST /api/auth/logout` — Revoke refresh token.

### Middleware & Guards
- `get_current_user` validates JWT type, expiry, user status.
- `require_role` enforces RBAC for organiser-only routes.
- `rate_limiter` provides brute-force protection.

## 3) API Contract (Representative)

### Auth
**Register**
```json
POST /api/auth/register
{
  "email": "driver@example.com",
  "full_name": "Jordan Lee",
  "password": "securePass123"
}
```
Response: `201` user profile.

**Login**
```json
POST /api/auth/login
username=driver@example.com&password=securePass123
```
Response: access + refresh tokens.

### Events
**Create Event (Organiser)**
```json
POST /api/events
{
  "name": "Night Sprint",
  "location": "Dubai Kartdrome",
  "starts_at": "2024-10-10T20:00:00Z"
}
```
Response: event summary.

### AI Timing
**Ingest Detection (Organiser)**
```json
POST /api/ai/detections
{
  "session_id": 12,
  "kart_number": "22",
  "timestamp": "2024-10-10T20:10:14.220Z",
  "confidence": 0.92,
  "frame_id": 9921
}
```
Response: `recorded` or `suppressed`.

### Penalties
**Apply Penalty (Organiser)**
```json
POST /api/penalties
{
  "session_id": 12,
  "user_id": 54,
  "reason": "Jump start",
  "penalty_ms": 5000
}
```

### Error Codes
- `401` Unauthorized: invalid/expired token.
- `403` Forbidden: role not allowed.
- `409` Conflict: duplicates (registration, kart assignment).
- `422` Validation error.
- `429` Rate limit exceeded.

## 4) AI Video-Based Lap Timing Engine

**Model Choices**
- **YOLOv8** for kart detection + number plate localization.
- **CRNN / TrOCR** for OCR reading of kart numbers.

**Frame-Time Sync**
- Use NTP-synced clocks on edge node.
- Timestamp frames at capture time (not inference time).

**Accuracy Techniques**
- Perspective correction for finish-line ROI.
- Motion-based gating: only run OCR when kart crosses ROI.
- Multi-frame voting to stabilize OCR.

**Failure Handling**
- Low confidence detection routed to organiser validation queue.
- Duplicate suppression within configurable time window.
- Manual correction pipeline with audit logs.

## 5) Race Logic & Real-Time Engine

**Qualifying**
- Use best lap per driver; ignore outliers.

**Race Formats**
- Lap-based: order by laps completed, then total time.
- Time-based: order by laps completed at session end, then last crossing time.

**Live Position Calculation**
- Primary: laps completed.
- Secondary: cumulative race time.
- Tertiary: last lap timestamp.

**Edge Cases**
- Lapped cars: show “+1 lap” gap.
- Penalty applied: add penalty ms to total time and re-rank.
- Disputed laps: pending status until validated.

## 6) Premium UI/UX System

**Design Philosophy**
- Dark-mode, motorsport-inspired with high contrast.
- Large typography for live displays.

**Key Interfaces**
- Organiser dashboard: race control, AI validation, penalties.
- Racer dashboard: personal stats, session schedule, live ranking.
- Spectator view: full-screen leaderboard with animated position changes.

**Component Hierarchy**
- `Layout -> Sidebar -> View Panels -> Cards -> Tables/List Items`

**Palette & Typography**
- Background: #0B0F14, Panels: #151A22
- Primary: #FF3B3B (danger/CTA)
- Accent: #2DD4BF (status)
- Font: Inter / system UI.

**Micro-interactions**
- Position change glow.
- Penalty issuance slide-in toast.
- Live gap pulsing dots.

## 7) Database & Data Modeling

**Core tables**
- Users, Roles, RefreshTokens
- Events, Sessions, Registrations
- Karts, LapRecords, Results
- Penalties, AuditLogs

**Indexing**
- `users.email` unique index.
- `lap_records.session_id` composite index with `kart_number`.
- `results.session_id` index.

**Race-safe Transactions**
- Use serializable transactions for race finish + penalties.
- Eventual consistency for live leaderboard updates.

## 8) Reliability, Overrides & Auditability

- Manual lap correction with append-only audit logs.
- Detection replay via stored clips.
- Dispute resolution workflow with immutable entries.

## 9) Deployment & Scalability

- Containerized services with autoscaling.
- Edge AI nodes at tracks for low latency.
- CDN for spectator view.
- Secrets in cloud KMS.

## 10) Future Roadmap

- RFID/transponder integration.
- Multi-camera fusion + 3D tracking.
- Mobile apps for racers.
- AI performance analytics.
- Cross-track championships.
