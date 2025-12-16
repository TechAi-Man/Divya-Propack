# Flexo Job Tracker - API Documentation

## Authentication

All API endpoints (except `/login` and `/register`) require the user to be authenticated via Flask-Login session.

### Authentication Flow
1. POST `/register` - Create new account
2. POST `/login` - Authenticate user
3. Subsequent requests include session cookie automatically

## Endpoints

### Authentication Routes

#### POST `/register`
Create a new user account

**Request:**
```json
{
  "username": "string",
  "email": "string",
  "full_name": "string",
  "role": "sales|design",
  "password": "string"
}
```

**Response:**
```json
{
  "message": "User registered successfully"
}
```

**Status:** 201 Created, 400 Bad Request

---

#### POST `/login`
Authenticate user and create session

**Request:**
```json
{
  "username": "string",
  "password": "string"
}
```

**Response:**
```json
{
  "message": "Logged in successfully",
  "role": "sales|design"
}
```

**Status:** 200 OK, 401 Unauthorized

---

#### GET `/logout`
Logout current user and destroy session

**Status:** 302 Redirect to login

---

### Sales Team Routes

#### GET `/sales/dashboard`
Display sales team dashboard with job requests

**Status:** 200 OK, 302 Redirect if not authenticated

---

#### POST `/sales/new-request`
Create a new job request

**Form Data:**
```
job_description: string (required)
size: string (required)
job_type: "new"|"revision" (required)
attachment: file (optional, multipart/form-data)
```

**Response:**
```json
{
  "message": "Job request created successfully",
  "job_id": 1
}
```

**Status:** 201 Created, 400 Bad Request

---

#### GET `/sales/requests`
Get all job requests for current sales person

**Response:**
```json
{
  "requests": [
    {
      "id": 1,
      "job_description": "Label design",
      "size": "4x6 inches",
      "job_type": "new",
      "request_timestamp": "2025-12-12T10:30:00",
      "status": "pending|in_progress|completed",
      "has_attachment": true
    }
  ]
}
```

**Status:** 200 OK

---

### Design Team Routes

#### GET `/design/dashboard`
Display design team dashboard with tasks

**Status:** 200 OK, 302 Redirect if not authenticated

---

#### POST `/design/new-task`
Create a new design task

**Form Data:**
```
artwork_number: string (required)
notes: string (optional)
attachment: file (optional, multipart/form-data)
```

**Response:**
```json
{
  "message": "Design task created successfully",
  "task_id": 1
}
```

**Status:** 201 Created, 400 Bad Request

---

#### POST `/design/start-task/<task_id>`
Start time tracking for a design task

**Response:**
```json
{
  "message": "Task started",
  "start_time": "2025-12-12T10:30:00"
}
```

**Status:** 200 OK, 403 Forbidden (not task owner), 404 Not Found

---

#### POST `/design/end-task/<task_id>`
End time tracking for a design task

**Response:**
```json
{
  "message": "Task ended",
  "end_time": "2025-12-12T11:45:00"
}
```

**Status:** 200 OK, 403 Forbidden (not task owner), 404 Not Found

---

#### GET `/design/tasks`
Get all design tasks for current designer

**Response:**
```json
{
  "tasks": [
    {
      "id": 1,
      "artwork_number": "ART-2025-001",
      "start_time": "2025-12-12T10:30:00",
      "end_time": "2025-12-12T11:45:00",
      "duration": "1:15:00",
      "has_attachment": true
    }
  ]
}
```

**Status:** 200 OK

---

### File Management

#### GET `/download/<filename>`
Download an uploaded file

**Parameters:**
- `filename`: Name of the file to download

**Status:** 200 OK (file download), 403 Forbidden (not owner), 404 Not Found

---

## Database Models

### User
```python
{
  id: integer (primary key),
  username: string (unique),
  email: string (unique),
  password: string (hashed),
  full_name: string,
  role: "sales" | "design",
  created_at: datetime
}
```

### SalesJobRequest
```python
{
  id: integer (primary key),
  job_description: string,
  size: string,
  job_type: "new" | "revision",
  sales_person_id: integer (foreign key),
  request_timestamp: datetime,
  attachment_filename: string,
  attachment_path: string,
  status: "pending" | "in_progress" | "completed",
  created_at: datetime
}
```

### DesignJobTracking
```python
{
  id: integer (primary key),
  artwork_number: string,
  designer_id: integer (foreign key),
  sales_request_id: integer (foreign key, optional),
  start_time: datetime,
  end_time: datetime,
  attachment_filename: string,
  attachment_path: string,
  notes: text,
  created_at: datetime
}
```

## Error Responses

### 400 Bad Request
```json
{
  "error": "Description of what went wrong"
}
```

### 401 Unauthorized
```json
{
  "error": "Invalid username or password"
}
```

### 403 Forbidden
```json
{
  "error": "Unauthorized access to this resource"
}
```

### 404 Not Found
```json
{
  "error": "Resource not found"
}
```

### 500 Server Error
```json
{
  "error": "Internal server error description"
}
```

## Rate Limiting

Currently no rate limiting implemented. For production deployment, consider:
- Implementing Flask-Limiter
- Rate limiting per user
- Rate limiting per IP address

## CORS

CORS not enabled. For API access from other domains, implement Flask-CORS:
```bash
pip install flask-cors
```

## Pagination

Dashboards support pagination with `page` parameter:
```
GET /sales/dashboard?page=2
GET /design/dashboard?page=2
```

Default: 10 items per page

## File Upload Limits

- Maximum file size: 50MB
- Accepted formats: PDF, JPEG, PNG, DOC, DOCX, XLS, XLSX
- Storage: `uploads/` directory
- Naming: Automatic timestamp prefix

## Testing the API

### Using cURL

```bash
# Register
curl -X POST http://localhost:5000/register \
  -H "Content-Type: application/json" \
  -d '{"username":"user1","email":"user@example.com","full_name":"John Doe","role":"sales","password":"password123"}'

# Login
curl -X POST http://localhost:5000/login \
  -H "Content-Type: application/json" \
  -c cookies.txt \
  -d '{"username":"user1","password":"password123"}'

# Get sales requests (requires login)
curl -X GET http://localhost:5000/sales/requests \
  -b cookies.txt
```

### Using Python Requests

```python
import requests

session = requests.Session()

# Register
response = session.post('http://localhost:5000/register', json={
    'username': 'user1',
    'email': 'user@example.com',
    'full_name': 'John Doe',
    'role': 'sales',
    'password': 'password123'
})
print(response.status_code, response.json())

# Login
response = session.post('http://localhost:5000/login', json={
    'username': 'user1',
    'password': 'password123'
})
print(response.status_code, response.json())

# Get requests
response = session.get('http://localhost:5000/sales/requests')
print(response.json())
```

## Version History

**v1.0.0** (2025-12-12)
- Initial release
- Sales team request submission
- Design team time tracking
- File upload/download
- User authentication
- Role-based access control

## Future API Enhancements

- Job assignment between teams
- Notification webhooks
- Advanced filtering and sorting
- Bulk operations
- Export to CSV/Excel
- Analytics endpoints
- WebSocket support for real-time updates

---

For more information, see README.md
