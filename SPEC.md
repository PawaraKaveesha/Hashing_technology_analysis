# Login System Specification

## Project Overview
- **Project Name**: Cryptography Login
- **Type**: Full-stack web application (React + Node.js)
- **Core Functionality**: User authentication with SHA-256 password hashing
- **Target Users**: Developers learning authentication flow

## Architecture

### Frontend (React)
- Modern, clean login UI with form validation
- Sends credentials to backend API
- Handles authentication response

### Backend (Node.js/Express)
- REST API endpoints for login
- SHA-256 hashing with salt for password verification
- Demo user storage (in-memory)

## UI/UX Specification

### Layout Structure
- Centered login card on gradient background
- Full viewport height, centered content

### Visual Design
- **Color Palette**:
  - Background: Deep navy (#0a0a1a) to dark purple (#1a0a2e) gradient
  - Card: Semi-transparent dark (#12121c) with blur
  - Primary accent: Electric cyan (#00d4ff)
  - Secondary: Soft violet (#8b5cf6)
  - Text: White (#ffffff) and muted (#94a3b8)
  - Error: Coral red (#f87171)
  - Success: Emerald (#34d399)
- **Typography**:
  - Font: "Outfit" (Google Fonts) - modern geometric sans
  - Headings: 600 weight
  - Body: 400 weight
- **Effects**:
  - Glassmorphism card with backdrop blur
  - Subtle glow on focus states
  - Smooth transitions (0.3s ease)
  - Floating particles background animation

### Components
1. **Login Card**
   - Rounded corners (16px)
   - Glass effect background
   - Subtle border glow

2. **Input Fields**
   - Floating label animation
   - Glowing border on focus
   - Icon prefixes (user, lock)

3. **Login Button**
   - Gradient background (cyan to violet)
   - Hover: scale + glow effect
   - Loading spinner state

4. **Status Messages**
   - Animated fade in/out
   - Color-coded (error/success)

## Functionality Specification

### Core Features
1. **Login Form**
   - Username/email input
   - Password input with show/hide toggle
   - Client-side validation
   - Submit button with loading state

2. **Authentication Flow**
   - Client sends credentials to `/api/login`
   - Server validates credentials
   - Server returns success/failure with message

3. **SHA-256 Hashing**
   - Server stores hash + salt for each user
   - On login: combine input password with salt, hash, compare

### API Endpoints
- `POST /api/login` - Authenticate user
- `POST /api/register` - Create demo user

### Demo Credentials
- Username: `admin`
- Password: `password123`

## Acceptance Criteria
1. Login page loads with attractive UI
2. Form validates empty fields
3. Invalid credentials show error message
4. Valid credentials redirect to success
5. All animations are smooth
6. Backend returns proper JSON responses