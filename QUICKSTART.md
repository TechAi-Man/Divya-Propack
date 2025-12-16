# Flexo Job Tracker - Quick Start Guide

## Prerequisites
Ensure you have Python 3.8+ installed on your system.

```bash
python --version
```

## Setup Instructions

### 1. Navigate to Project Directory
```bash
cd e:\Production\flexo_job_tracker
```

### 2. Create Virtual Environment (Recommended)
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the Application
```bash
python app.py
```

You should see output like:
```
* Serving Flask app 'app'
* Debug mode: on
* Running on http://0.0.0.0:5000
```

### 5. Access the Application
Open your web browser and go to:
```
http://localhost:5000
```

## First Time Setup

1. **Register an Account**
   - Click "Register" link
   - Fill in your details:
     - Full Name: Your name
     - Username: Choose a username
     - Email: Your email address
     - Role: Select either "Sales Team" or "Design Team"
     - Password: Create a secure password
   - Click "Register"

2. **Login**
   - Use your username and password
   - You'll be directed to your role-specific dashboard

## For Sales Team

### Creating a Job Request
1. Click "New Request" button
2. Enter job details:
   - **Job Description**: What needs to be designed
   - **Size**: Dimensions of the job (e.g., 4x6")
   - **Job Type**: Select "New Job" or "Revision"
3. Your name and timestamp are auto-filled
4. Optionally upload a reference file
5. Click "Submit Request"

### Viewing Requests
- See all your requests on the Sales Dashboard
- Track the status of each request
- Download attached files

## For Design Team

### Creating a Design Task
1. Click "New Task" button
2. Enter artwork number (e.g., ART-2025-001)
3. Add notes if needed
4. Optionally upload reference files
5. Click "Create Task & Start Tracking"

### Tracking Work Time
1. Go to Design Dashboard
2. When starting work: Click "Start" button for the task
3. System captures start timestamp
4. Work on the design
5. When done: Click "End" button
6. System calculates total duration

## Database

- **Location**: `flexo_jobs.db` (created automatically)
- **Contains**: Users, job requests, design tasks, timestamps
- **No manual setup required**

## File Uploads

- **Upload location**: `uploads/` folder
- **Max size**: 50MB per file
- **Formats**: PDF, JPG, PNG, DOC, DOCX, XLS, XLSX
- **Tip**: Files are automatically timestamped to prevent overwrites

## Stopping the Application

Press `Ctrl + C` in the terminal where the app is running.

## Troubleshooting

### Port 5000 Already in Use
```bash
# Change port in app.py (last line):
app.run(debug=True, host='0.0.0.0', port=5001)
```

### Python Module Errors
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### Database Issues
```bash
# Delete the database and start fresh
del flexo_jobs.db
python app.py
```

## Development Mode

The app runs in debug mode by default, which means:
- ✅ Auto-reload on code changes
- ✅ Detailed error messages
- ✅ Debug console available
- ⚠️ Don't use in production

## Next Steps

1. Read the full README.md for detailed documentation
2. Create test accounts for sales and design teams
3. Test the workflow:
   - Sales: Submit a job request
   - Design: Create a task and track time
4. Explore the application features
5. Customize as needed for your workflow

## Support

If you encounter issues:
1. Check the terminal output for error messages
2. Review the README.md troubleshooting section
3. Ensure all dependencies are installed
4. Verify Python version compatibility

---

**Enjoy using Flexo Job Tracker!** 🎨
