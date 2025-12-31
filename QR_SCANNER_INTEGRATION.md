# QR Code Scanner Integration Guide

## Overview

The attendance marking system works by scanning the QR code from the ID card. The QR code contains registration information that is used to identify and mark attendance.

## QR Code Format

The QR code on the ID card contains the following format:
```
Registration ID: REG-000001
Name: John Doe
Email: john.doe@example.com
Phone: +1234567890
Place: New York
College: ABC University
Department: Computer Science
```

## API Endpoint

**POST** `/api/mark-attendance/`

## Request Methods

### Method 1: Send Full QR Data (Recommended)

When the QR scanner reads the code, it will get the full text. Send it directly:

```json
{
    "qr_data": "Registration ID: REG-000001\nName: John Doe\nEmail: john.doe@example.com\nPhone: +1234567890",
    "location": "Main Hall",
    "notes": "Morning session"
}
```

### Method 2: Extract Registration ID

If your scanner can parse the QR code, extract the Registration ID:

```json
{
    "registration_id": "REG-000001",
    "location": "Main Hall",
    "notes": "Morning session"
}
```

### Method 3: Use Token

If you have the registration token:

```json
{
    "token": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "location": "Main Hall"
}
```

## Response

### Success (New Attendance):
```json
{
    "message": "Attendance marked successfully",
    "attendance": {
        "id": 1,
        "registration": 1,
        "registration_name": "John Doe",
        "registration_id": "REG-000001",
        "registration_email": "john.doe@example.com",
        "marked_at": "2025-12-07T14:30:00Z",
        "date": "2025-12-07",
        "location": "Main Hall",
        "notes": "Morning session"
    },
    "already_marked": false
}
```

### Already Marked Today:
```json
{
    "message": "Attendance already marked for today",
    "attendance": {
        ...
    },
    "already_marked": true
}
```

## Integration Examples

### JavaScript (Web App)

```javascript
// When QR code is scanned
function onQRCodeScanned(qrData) {
    fetch('http://localhost:8000/api/mark-attendance/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            qr_data: qrData,
            location: 'Main Hall',
            notes: 'Morning session'
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.already_marked) {
            alert('Attendance already marked for today');
        } else {
            alert('Attendance marked successfully!');
        }
        console.log(data);
    })
    .catch(error => {
        console.error('Error:', error);
        alert('Failed to mark attendance');
    });
}
```

### Python (Backend/Desktop App)

```python
import requests

def mark_attendance_from_qr(qr_data, location=None, notes=None):
    url = 'http://localhost:8000/api/mark-attendance/'
    data = {
        'qr_data': qr_data,
    }
    if location:
        data['location'] = location
    if notes:
        data['notes'] = notes
    
    response = requests.post(url, json=data)
    return response.json()

# Usage
qr_data = "Registration ID: REG-000001\nName: John Doe\nEmail: john.doe@example.com\nPhone: +1234567890"
result = mark_attendance_from_qr(qr_data, location="Main Hall")
print(result['message'])
```

### Android (Kotlin/Java)

```kotlin
// After scanning QR code
fun markAttendance(qrData: String) {
    val client = OkHttpClient()
    val json = JSONObject()
    json.put("qr_data", qrData)
    json.put("location", "Main Hall")
    json.put("notes", "Morning session")
    
    val requestBody = json.toString().toRequestBody("application/json".toMediaType())
    val request = Request.Builder()
        .url("http://your-server.com/api/mark-attendance/")
        .post(requestBody)
        .build()
    
    client.newCall(request).enqueue(object : Callback {
        override fun onResponse(call: Call, response: Response) {
            val result = JSONObject(response.body?.string() ?: "")
            if (result.getBoolean("already_marked")) {
                // Show: Already marked
            } else {
                // Show: Success
            }
        }
        
        override fun onFailure(call: Call, e: IOException) {
            // Handle error
        }
    })
}
```

### iOS (Swift)

```swift
func markAttendance(qrData: String) {
    let url = URL(string: "http://your-server.com/api/mark-attendance/")!
    var request = URLRequest(url: url)
    request.httpMethod = "POST"
    request.setValue("application/json", forHTTPHeaderField: "Content-Type")
    
    let body: [String: Any] = [
        "qr_data": qrData,
        "location": "Main Hall",
        "notes": "Morning session"
    ]
    request.httpBody = try? JSONSerialization.data(withJSONObject: body)
    
    URLSession.shared.dataTask(with: request) { data, response, error in
        if let data = data {
            if let json = try? JSONSerialization.jsonObject(with: data) as? [String: Any] {
                if let alreadyMarked = json["already_marked"] as? Bool {
                    if alreadyMarked {
                        print("Already marked")
                    } else {
                        print("Marked successfully")
                    }
                }
            }
        }
    }.resume()
}
```

## Important Features

1. **Duplicate Prevention**: Only one attendance per day per registration
2. **Automatic Timestamping**: Date and time are automatically recorded
3. **Optional Fields**: Location and notes are optional
4. **Multiple Input Methods**: Accepts QR data, registration ID, or token
5. **Status Check**: Registration must be completed to mark attendance

## Error Handling

### Registration Not Found
```json
{
    "error": "Registration not found. Please check the QR code data."
}
```

### Registration Not Completed
```json
{
    "error": "Registration is not completed. Cannot mark attendance."
}
```

### Invalid Request
```json
{
    "error": "At least one of 'registration_id', 'token', or 'qr_data' must be provided."
}
```

## Testing

### Using cURL

```bash
curl -X POST http://localhost:8000/api/mark-attendance/ \
     -H "Content-Type: application/json" \
     -d '{
         "qr_data": "Registration ID: REG-000001\nName: John Doe\nEmail: john.doe@example.com\nPhone: +1234567890",
         "location": "Main Hall"
     }'
```

### Using Postman

1. Method: POST
2. URL: `http://localhost:8000/api/mark-attendance/`
3. Headers: `Content-Type: application/json`
4. Body (raw JSON):
```json
{
    "qr_data": "Registration ID: REG-000001\nName: John Doe\nEmail: john.doe@example.com\nPhone: +1234567890",
    "location": "Main Hall",
    "notes": "Morning session"
}
```

## Best Practices

1. **Always send full QR data** if possible (most reliable)
2. **Handle already_marked response** - show appropriate message to user
3. **Include location** for better tracking
4. **Error handling** - check for registration not found errors
5. **Network timeouts** - set appropriate timeout for mobile apps

## Viewing Attendance

### Get All Attendances
```
GET /api/attendance/
```

### Get Attendances for Specific Registration
```
GET /api/attendance/REG-000001/
```

## Admin Interface

View all attendances in Django admin:
- Go to: http://localhost:8000/admin/
- Navigate to "Attendances" section
- Filter by date, registration, location
- Search by name, registration ID, email

