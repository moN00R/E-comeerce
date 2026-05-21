# Django E-Commerce Users API Documentation

## Overview
This API handles complete user management including authentication, profile management, and admin features for both **Customers** and **Providers**.

---

## API Base URL
```
http://localhost:8000/api/users/
```

---

## Authentication & Headers

### Required Headers (for all requests):
```json
{
  "os-type": "Web|Android|iOS|Windows|Linux|Mac",
  "app-type": "User|Admin",
  "app-version": "1.0.0"
}
```

### Protected Endpoints
Use Bearer token in Authorization header:
```
Authorization: Bearer {access_token}
```

---

## Response Format
All API responses follow this standard format:
```json
{
  "code": null,
  "message": "Success.",
  "error_field": null,
  "results": {
    // actual response data
  }
}
```

---

## CUSTOMER FLOW

### 1. Signup (Customer)
**POST** `/signup/`

**Request:**
```json
{
  "email": "customer@example.com",
  "phone_number": "+201001234567",
  "is_customer": true,
  "is_provider": false,
  "language_code": "en"
}
```

**Response:**
- Returns User object with basic info
- No tokens yet (email/phone not verified)
- Phone verification code sent via SMS

**Use Case:** Customer registration

---

### 2. Phone Number Login
**POST** `/phone-number-login/`

**Request:**
```json
{
  "phone_number": "+201001234567"
}
```

**Response (If phone not verified):**
- Returns User object
- SMS with verification code sent
- No tokens yet

**Response (If phone verified):**
- Returns User object + access/refresh tokens
- Can make authenticated requests

**Use Case:** OTP-based login (no password required)

---

### 3. Verify Phone Number
**POST** `/verify-phone-number/`

**Request:**
```json
{
  "phone_number": "+201001234567",
  "code": "123456"  // from SMS
}
```

**Response:**
- User object + access/refresh tokens
- `phone_number_verified` = true

**Use Case:** Complete OTP verification, get tokens

---

### 4. Email Login
**POST** `/email-login/`

**Request:**
```json
{
  "email": "customer@example.com",
  "password": "your_secure_password_123"
}
```

**Response (If email not verified):**
- Returns User object
- Email with verification code sent
- No tokens yet

**Response (If email verified):**
- Returns User object + access/refresh tokens

**Use Case:** Email + password authentication

---

### 5. Change Phone Number
**PUT** `/change-phone-number/` *(Authenticated)*

**Request:**
```json
{
  "phone_number": "+201009876543"
}
```

**Response:**
- User object with new phone
- `phone_number_verified` = false
- Verification code sent to new phone

**Use Case:** Update phone number

---

### 6. Change Password
**PUT** `/change-password/` *(Authenticated)*

**Request:**
```json
{
  "old_password": "current_password_123",
  "password": "new_password_456"
}
```

**Response:**
- Updated User object
- Password successfully changed

**Use Case:** User changes their password

---

### 7. Reset Password (Forgot Password)
**PUT** `/reset-password/` *(Authenticated)*

**Request:**
```json
{
  "reset_password_code": "987654",  // from email
  "password": "new_password_789"
}
```

**Response:**
- Updated User object
- Password successfully reset

**Use Case:** User forgot password and used reset code

---

### 8. Refresh Token
**POST** `/refresh/` *(Unauthenticated)*

**Request:**
```json
{
  "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Response:**
- New access token
- `last_refresh` timestamp updated

**Use Case:** Get new access token when expired

---

## PROVIDER FLOW

### 1. Signup (Provider)
**POST** `/signup/`

**Request:**
```json
{
  "email": "provider@example.com",
  "phone_number": "+201007654321",
  "is_customer": true,      // Can be both customer and provider
  "is_provider": true,
  "language_code": "en"
}
```

**Response:**
- User object with `is_provider` = true
- `status_as_provider` = "New" (pending verification)

**Use Case:** Provider registration

---

### 2. Phone Number Login (Provider)
**POST** `/phone-number-login/`

**Request:**
```json
{
  "phone_number": "+201007654321"
}
```

**Response:**
- Includes `provider_status` object:
  ```json
  {
    "provider_status": {
      "status": 2,  // New
      "status_display": "New",
      "checked_by": 1,  // By No One
      "checked_by_display": "By No One",
      "rejection_message": null
    }
  }
  ```

**Use Case:** Check provider verification status on login

---

### 3. Upload Provider Documents
**PUT** `/upload-documents/` *(Authenticated, Provider Only)*

**Request:** (multipart/form-data)
```
id_image: [file]              // ID/Passport image
paperwork_image: [file]       // Business license/authorization
language_code: "en"
```

**Response:**
- User object + updated provider status
- AI verification triggered automatically

**Provider Status Values:**
- `1` = Not Provider
- `2` = New (pending verification)
- `3` = Accepted (verified, can operate)
- `4` = Rejected

**Checked By Values:**
- `1` = By No One
- `2` = By AI (automatic)
- `3` = By Admin (manual review)

**Use Case:** Provider submits documents for verification

---

### 4. Check Provider Status
**GET** `/users/{user_id}/` *(Authenticated, Admin)*

**Response includes:**
- `status_as_provider` - Current status
- `stats_as_provider_checked_by` - Who verified
- `rejection_message` - If rejected, why

**Use Case:** Admin/Provider checks verification status

---

## ADMIN OPERATIONS

### User Management

#### List Users (with filters)
**GET** `/users/?page=1&page_size=20`

**Query Parameters:**
- `page` - Page number
- `page_size` - Results per page
- `search` - Search by email/phone
- `is_customer` - Filter customers only
- `is_provider` - Filter providers only
- `email_verified` - Filter by email verification
- `phone_number_verified` - Filter by phone verification
- `is_active` - Filter active/inactive

**Example:**
```
GET /users/?is_provider=true&page=1&page_size=20
```
Returns: Page of provider users

---

#### Get User Details
**GET** `/users/{user_id}/`

**Response includes:**
- All user fields
- User permissions (list of permission IDs)
- Groups (list of group IDs)
- Audit fields (created_at, updated_at, deleted)

---

#### Update User
**PUT** `/users/{user_id}/`

**Request:**
```json
{
  "email": "newemail@example.com",
  "phone_number": "+201001111111",
  "is_active": true,
  "is_admin": false,
  "email_verified": true,
  "phone_number_verified": true,
  "first_name": "John",
  "last_name": "Doe",
  "language_code": "en",
  "user_permissions": [1, 2, 3],  // Permission IDs
  "groups": [1, 2]                 // Group IDs
}
```

**Use Case:** Admin updates user info, permissions, groups

---

#### Delete User (Soft Delete)
**DELETE** `/users/{user_id}/`

**Response:**
- User soft deleted (not permanently removed)
- Can be recovered by admins

---

### Group Management

#### List Groups
**GET** `/groups/?page=1&page_size=20`

---

#### Create Group
**POST** `/groups/`

**Request:**
```json
{
  "name": "Vendors",
  "permissions": [1, 2, 3]
}
```

---

#### Update Group
**PUT** `/groups/{group_id}/`

**Request:**
```json
{
  "name": "Premium Vendors",
  "permissions": [1, 2, 3, 4, 5]
}
```

---

#### Delete Group
**DELETE** `/groups/{group_id}/`

---

### Permission Management

#### List All Permissions
**GET** `/permissions/?page=1&page_size=50`

**Query Parameters:**
- `page` - Page number
- `page_size` - Results per page
- `search` - Search permission by name/codename

**Response includes:**
- `id` - Permission ID
- `name` - Display name
- `codename` - Django codename
- `full_name` - "app_label.codename"
- `content_type` - Which model it applies to

---

#### Get Permission Details
**GET** `/permissions/{permission_id}/`

---

## USER OBJECT STRUCTURE

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",  // UUID
  
  // Status flags
  "is_active": true,
  "is_superuser": false,
  "is_admin": false,
  "is_provider": false,
  "is_customer": true,
  
  // Login tracking
  "date_joined": "2026-05-20T10:30:00Z",
  "first_login": null,
  "last_login": "2026-05-20T11:00:00Z",
  "last_refresh": "2026-05-20T11:05:00Z",
  
  // Email
  "email": "customer@example.com",
  "email_verified": false,
  
  // Phone
  "phone_number": "+201001234567",
  "phone_number_verified": false,
  
  // Provider documents
  "id_image": "https://...",        // URL to ID image
  "paperwork_image": "https://...", // URL to business document
  
  // Profile
  "language_code": "en",
  
  // Relations
  "groups": [],
  "all_permissions_full_names": []
}
```

---

## PERMISSION NAMING CONVENTION

Permissions follow Django naming: `{app_label}.{permission_codename}`

**Common Permission Codenames:**
- `add_{model}` - Can create
- `change_{model}` - Can update
- `delete_{model}` - Can delete
- `view_{model}` - Can view

**Example:**
- `users.add_user` - Can create users
- `users.change_user` - Can update users
- `feedback.view_feedback` - Can view feedback

---

## HTTP STATUS CODES

| Code | Meaning |
|------|---------|
| 200 | Success (GET, PUT, PATCH) |
| 201 | Created (POST) |
| 204 | No Content (DELETE) |
| 400 | Bad Request (validation error) |
| 401 | Unauthorized (no token) |
| 403 | Forbidden (insufficient permissions) |
| 404 | Not Found |
| 429 | Too Many Requests (throttled) |

---

## THROTTLE LIMITS

Authenticated users are throttled by:
- **2 requests/second**
- **20 requests/minute**
- **40 requests/hour**
- **50 requests/day**

---

## COMMON ERROR RESPONSES

### Validation Error
```json
{
  "code": null,
  "message": "Validation failed.",
  "error_field": "email",
  "results": {
    "email": ["User with this email already exists."]
  }
}
```

### Authentication Error
```json
{
  "code": null,
  "message": "Invalid credentials.",
  "error_field": null,
  "results": {
    "detail": "Invalid email or password."
  }
}
```

### Permission Denied
```json
{
  "code": null,
  "message": "Permission denied.",
  "error_field": null,
  "results": {
    "detail": "Only admins can perform this action."
  }
}
```

---

## USAGE EXAMPLES

### Customer Registration Flow
```
1. POST /signup/ → Create account
   └─ SMS sent to phone_number

2. POST /send-phone-number-verification-code/ → (if needed)
   └─ SMS with code sent

3. POST /verify-phone-number/ → Verify phone
   └─ Receive access_token + refresh_token

4. Use access_token in Authorization header for authenticated requests
```

### Provider Registration & Verification Flow
```
1. POST /signup/ (is_provider=true) → Create provider account
   └─ status_as_provider = "New"

2. PUT /upload-documents/ → Submit ID + paperwork images
   └─ AI verification triggered
   └─ status_as_provider updated (may be "Accepted" or "Rejected")

3. Admin can review via GET /users/{user_id}/
   └─ Update status_as_provider if needed
```

### Login Refresh Flow
```
1. User logs in → Get access_token + refresh_token

2. When access_token expires (usually 15-60 minutes)

3. POST /refresh/ with refresh_token
   └─ Get new access_token
   └─ last_refresh timestamp updated

4. Continue using new access_token
```

---

## NOTES

- **Email & Phone are Unique**: Only one active user per email/phone (soft deleted users don't count)
- **Soft Delete**: Deleted users are not permanently removed, admins can recover
- **Audit Fields**: `created_at`, `updated_at`, `deleted` timestamps tracked automatically
- **Language Support**: Set `language_code` for multi-language support
- **Provider Dual Role**: Users can be both customer and provider (`is_customer=true, is_provider=true`)
- **Token Expiry**: Access tokens typically expire after 15 minutes, refresh tokens after 24 hours
