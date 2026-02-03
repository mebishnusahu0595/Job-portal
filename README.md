# Hurry Bloom - Job Portal

A modern, full-featured job portal built with HTML, CSS, JavaScript, and Python Flask backend.

## Features

### 🏠 Homepage
- Beautiful animated background with glassmorphism design
- Hero section with job search functionality
- Features showcase (Resume Upload, Job Types, Freshers/Experienced, Helpdesk, Video Interview, Expert Consultation)
- Job categories by industry
- Experience level cards (Freshers, Mid-Level, Senior)
- Featured job listings
- How it works section
- Call-to-action section

### 🔐 Authentication
- User registration with validation
- Login with remember me option
- Social login options (Google, LinkedIn)
- Session management with JWT tokens

### 📄 Resume Upload
- Drag and drop file upload
- Support for PDF, DOC, DOCX formats
- File size validation (max 5MB)
- Resume preview and delete options

### 🔍 Job Search & Filters
- Search by keyword, location
- Filter by salary range, experience level, job type, category
- Sort options (Most Relevant, Recent, Salary High/Low)
- Responsive job cards with quick info

### 💼 Job Types
- Full-time
- Part-time
- Remote
- Internship
- Contract

### 👨‍🎓 Experience Levels
- Freshers (0-1 years)
- Mid-Level (2-5 years)
- Senior (5+ years)

### 🎧 Helpdesk
- Help categories
- Searchable FAQs with accordion
- Contact support (Email, Phone, Live Chat)
- Contact form

### 🎥 Video Communication
- Built-in video call feature
- Camera and microphone controls
- Screen sharing option
- One-click setup test

### 👔 Expert Consultation
- Browse career experts
- Expert profiles with ratings
- Session booking modal
- Services: Resume Review, Mock Interview, Career Guidance, Salary Negotiation

### 📱 Mobile Responsive
- Fully responsive design
- Mobile navigation menu
- Touch-friendly interface

## Tech Stack

### Frontend
- HTML5
- CSS3 (Custom CSS with CSS Variables)
- JavaScript (Vanilla)
- Font Awesome Icons
- Google Fonts (Inter)

### Backend
- Python 3
- Flask
- SQLite Database
- JWT Authentication
- Flask-CORS

## Project Structure

```
JOB-PORTAL/
├── index.html              # Homepage
├── login.html              # Login page
├── register.html           # Registration page
├── dashboard.html          # User dashboard
├── jobs.html               # Jobs listing page
├── job-detail.html         # Job details page
├── categories.html         # Job categories
├── helpdesk.html           # Help center
├── experts.html            # Expert consultation
├── profile.html            # User profile settings
├── css/
│   ├── style.css           # Main styles
│   ├── components.css      # Component styles
│   └── responsive.css      # Responsive & additional styles
├── js/
│   └── main.js             # Main JavaScript
└── backend/
    ├── app.py              # Flask application
    └── requirements.txt    # Python dependencies
```

## Getting Started

### Prerequisites
- Python 3.8+
- pip (Python package manager)
- Modern web browser

### Installation

1. **Clone/Download the project**

2. **Setup Backend**
   ```bash
   cd backend
   pip install -r requirements.txt
   python app.py
   ```
   The backend will start at `http://localhost:5000`

3. **Open Frontend**
   - Simply open `index.html` in your browser, OR
   - Use a local server:
     ```bash
     # Using Python
     python -m http.server 8000
     
     # Then open http://localhost:8000
     ```

### Demo Mode
The frontend works in demo mode even without the backend running. User data is stored in localStorage for testing purposes.

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user
- `GET /api/auth/profile` - Get user profile
- `PUT /api/auth/profile` - Update profile

### Jobs
- `GET /api/jobs` - Get all jobs (with filters)
- `GET /api/jobs/:id` - Get job details
- `POST /api/jobs/:id/apply` - Apply for job
- `GET /api/jobs/applications` - Get user's applications
- `POST /api/jobs/:id/save` - Save job
- `GET /api/jobs/saved` - Get saved jobs

### Resume
- `POST /api/resume/upload` - Upload resume
- `GET /api/resume` - Get resume info
- `DELETE /api/resume` - Delete resume

### Experts
- `POST /api/experts/book` - Book expert session
- `GET /api/experts/sessions` - Get booked sessions

### Helpdesk
- `POST /api/helpdesk/contact` - Submit contact form

## Design Features

- **Glassmorphism** - Modern glass-like UI elements
- **Gradient Accents** - Beautiful color gradients
- **Animated Background** - Floating blob animations
- **Micro-interactions** - Hover effects and transitions
- **Dark Theme** - Easy on the eyes

## Browser Support

- Chrome (recommended)
- Firefox
- Safari
- Edge

## License

This project is open source and available under the MIT License.

## Contact

For support, email support@jobconnect.com or use the helpdesk.
