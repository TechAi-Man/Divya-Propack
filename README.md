# Flexo Job Tracker - Web Application

A professional web application for tracking design jobs in flexo manufacturing, with separate interfaces for sales and design teams.

## Features

### Sales Team Interface
- ✅ Submit job descriptions with sizes
- ✅ Specify job type (new or revision)
- ✅ Auto-populated sales person name from login
- ✅ Automatic timestamp capture
- ✅ File attachment for reference materials
- ✅ Job status tracking
- ✅ View all submitted requests

### Design Team Interface
- ✅ Track artwork by artwork number
- ✅ Start timer with one click
- ✅ End timer with one click
- ✅ Automatic duration calculation
- ✅ File attachment for design files
- ✅ Add notes and comments
- ✅ View all design tasks with time tracking

### Common Features
- 🔐 Secure user authentication and login
- 👥 Role-based access (Sales vs Design)
- 📁 File upload and download capability
- 🎨 Professional, responsive UI design
- 📊 Job history and tracking
- 🔒 User data privacy and security

## Project Structure

```
flexo_job_tracker/
├── app.py                          # Main Flask application
├── requirements.txt                # Python dependencies
├── README.md                       # This file
├── uploads/                        # File storage directory
├── app/
│   ├── templates/
│   │   ├── base.html              # Base template with navbar
│   │   ├── login.html             # Login page
│   │   ├── register.html          # User registration page
│   │   ├── sales_dashboard.html   # Sales team dashboard
│   │   ├── new_sales_request.html # Create job request form
│   │   ├── design_dashboard.html  # Design team dashboard
│   │   ├── new_design_task.html   # Create design task form
│   │   ├── 404.html               # Page not found
│   │   └── 500.html               # Server error page
│   ├── static/
│   │   ├── css/                   # CSS stylesheets
│   │   └── js/                    # JavaScript files
│   └── uploads/                   # Uploaded files storage
```

## Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip (Python package installer)

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Run the Application
```bash
python app.py
```

The application will start on `http://localhost:5000`

### Step 3: Create Your Account
1. Navigate to `http://localhost:5000` in your browser
2. Click "Register" to create a new account
3. Select your role (Sales Team or Design Team)
4. Use the application based on your role

## Usage Guide

### For Sales Team

**Creating a Job Request:**
1. Click "New Request" on the dashboard
2. Fill in the job description (e.g., "Label design for coffee packaging")
3. Specify the size/dimensions (e.g., "4x6 inches")
4. Select job type (New or Revision)
5. Optionally attach a reference file
6. Click "Submit Request"

**Tracking Requests:**
- View all your requests on the Sales Dashboard
- See current status of each request (Pending, In Progress, Completed)
- Download attached files by clicking the file icon

### For Design Team

**Creating a Design Task:**
1. Click "New Task" on the dashboard
2. Enter the Artwork Number (e.g., "ART-2025-001")
3. Add optional notes or comments
4. Optionally attach reference files
5. Click "Create Task & Start Tracking"

**Tracking Time:**
1. On the dashboard, find your task
2. Click the "Start" button to begin time tracking
3. Work on the design
4. Click the "End" button when complete
5. System automatically calculates duration

**Features:**
- Real-time timer tracking
- Automatic timestamp capture
- Duration calculation
- File attachment support
- Task status visibility

## Database

The application uses SQLite for data storage:
- User accounts and credentials
- Sales job requests
- Design task tracking with timestamps
- File attachment records

Database file: `flexo_jobs.db` (auto-created on first run)

## File Upload

- **Max file size:** 50MB
- **Accepted formats:** PDF, JPEG, PNG, DOC, DOCX, XLS, XLSX
- **Storage location:** `uploads/` folder
- **File naming:** Automatic timestamp prefix prevents conflicts

## Security Features

- Password hashing using werkzeug
- Session-based authentication
- Role-based access control
- CSRF protection
- File upload validation
- User-specific data isolation

## Configuration

Edit `app.py` to modify:
- `SECRET_KEY`: Change for production deployment
- `SQLALCHEMY_DATABASE_URI`: Database connection string
- `UPLOAD_FOLDER`: File storage location
- `MAX_CONTENT_LENGTH`: Maximum upload file size
- Host and port settings

## Deployment for Production

### Important: Before Production Deployment

1. **Change SECRET_KEY:**
   ```python
   app.config['SECRET_KEY'] = 'your-new-secret-key'  # Use a strong random key
   ```

2. **Use Production Database:**
   - Replace SQLite with PostgreSQL or MySQL
   - Update `SQLALCHEMY_DATABASE_URI`

3. **Enable HTTPS:**
   - Use a reverse proxy (Nginx, Apache)
   - Install SSL certificates

4. **Set Debug Mode:**
   ```python
   app.run(debug=False)  # Disable debug in production
   ```

5. **Use Production WSGI Server:**
   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:5000 app:app
   ```

6. **Set Environment Variables:**
   ```
   FLASK_ENV=production
   FLASK_DEBUG=False
   ```

## Troubleshooting

### Issue: "Module not found" errors
**Solution:** Install dependencies: `pip install -r requirements.txt`

### Issue: Database locked error
**Solution:** Delete `flexo_jobs.db` and restart the application

### Issue: Files not uploading
**Solution:** Check file permissions on `uploads/` folder and file size limits

### Issue: Login fails
**Solution:** Ensure you're using correct username and password. Register new account if needed.

## Support & Maintenance

- Check application logs for errors
- Monitor database size periodically
- Backup database regularly
- Review user accounts and permissions
- Update dependencies: `pip install --upgrade -r requirements.txt`

## Future Enhancements

- Email notifications for job status updates
- Advanced reporting and analytics
- Integration with design software
- Mobile app version
- API endpoints for third-party integration
- Workflow automation
- Advanced search and filtering
- User permission management
- Audit logging

## License

© 2025 Flexo Manufacturing. All rights reserved.

## Contact

For questions or issues, contact your development team.
