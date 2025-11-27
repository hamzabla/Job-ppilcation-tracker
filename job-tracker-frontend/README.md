# 📊 Job Application Tracker - Frontend

A modern, responsive job application tracking dashboard built with React, TypeScript, and TailwindCSS.

## ✨ Features

- 🎯 Track job applications across multiple companies
- 📈 Visual stats dashboard (total, in progress, interviews, offers)
- 👥 Contact management with LinkedIn integration
- 🔍 Filter and sort applications
- 💾 Real-time sync with FastAPI backend
- 🎨 Beautiful, responsive UI with TailwindCSS
- 🔐 Type-safe with TypeScript

## 🚀 Quick Start

### Prerequisites
- Node.js (v16+)
- npm or yarn

### Installation

```bash
# Install dependencies
npm install

# Start development server
npm run dev
```

Visit `http://localhost:5173` to see the app.

## 📦 Tech Stack

- **React** - UI library
- **TypeScript** - Type safety
- **Vite** - Build tool & dev server
- **Zustand** - State management
- **TailwindCSS** - Styling

## 🎨 Features Showcase

### Dashboard Stats
- Total applications count
- Applications in progress
- Active interviews
- Job offers received

### Application Management
- Add new applications
- Update status (In Progress → Interview → Offer/Rejected)
- Track interview stages (Step 1-4)
- Delete applications

### Contact Tracking
- Add recruiters and contacts
- Link to LinkedIn profiles
- Hover to preview LinkedIn link

### Filtering & Sorting
- Filter by status
- Sort by date (newest/oldest)
- Sort by company name

## 🔧 Configuration

### Backend URL
Update the API endpoint in `JobTrackerDashboard.tsx`:

```typescript
const API_BASE_URL = 'http://localhost:8000/api';
```

## 📝 Available Scripts

```bash
npm run dev        # Start development server
npm run build      # Build for production
npm run preview    # Preview production build
npm run lint       # Run ESLint
```

## 🎨 Status Options

- **In Progress** - Application submitted
- **Interview Step 1-4** - Various interview stages
- **Ghosted** - No response from company
- **Rejected** - Application rejected
- **Offer** - Job offer received

## 🔌 Backend Integration

This frontend connects to a FastAPI backend. Make sure the backend is running on `http://localhost:8000` before using the app.

See the backend README for setup instructions.

## 🤝 Contributing

Contributions are welcome! Feel free to:
- Report bugs
- Suggest features
- Submit pull requests

---

Built with ❤️ using React + TypeScript + Vite