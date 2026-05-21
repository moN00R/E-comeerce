# Users API - Quick Reference Guide

## All Endpoints Summary

### AUTHENTICATION (No auth required)

| Method | Endpoint | Purpose | Who |
|--------|----------|---------|-----|
| POST | `/signup/` | Create new account (customer/provider) | Public |
| POST | `/phone-number-login/` | Login with phone (OTP) | Public |
| POST | `/send-phone-number-verification-code/` | Send OTP to phone | Public |
| POST | `/verify-phone-number/` | Verify phone with OTP code | Public |
| POST | `/email-login/` | Login with email + password | Public |
| POST | `/refresh/` | Get new access token | Public |

---

### USER PROFILE (Auth required)

| Method | Endpoint | Purpose | Who |
|--------|----------|---------|-----|
| PUT | `/change-password/` | Change user password | Customer/Provider |
| PUT | `/reset-password/` | Reset password (forgot pwd) | Customer/Provider |
| PUT | `/change-phone-number/` | Update phone number | Customer/Provider |
| PUT | `/upload-documents/` | Upload provider documents | Provider only |

---

### USERS MANAGEMENT (Admin only)

| Method | Endpoint | Purpose | Who |
|--------|----------|---------|-----|
| GET | `/users/` | List all users (paginated) | Admin/Superuser |
| GET | `/users/{id}/` | Get user details | Admin/Superuser |
| PUT | `/users/{id}/` | Update user info/perms/groups | Admin/Superuser |
| DELETE | `/users/{id}/` | Soft delete user | Admin/Superuser |

---

### GROUPS MANAGEMENT (Admin only)

| Method | Endpoint | Purpose | Who |
|--------|----------|---------|-----|
| GET | `/groups/` | List all groups | Admin/Superuser |
| POST | `/groups/` | Create new group | Admin/Superuser |
| GET | `/groups/{id}/` | Get group details | Admin/Superuser |
| PUT | `/groups/{id}/` | Update group | Admin/Superuser |
| DELETE | `/groups/{id}/` | Delete group | Admin/Superuser |

---

### PERMISSIONS MANAGEMENT (Admin only, read-only)

| Method | Endpoint | Purpose | Who |
|--------|----------|---------|-----|
| GET | `/permissions/` | List all permissions | Admin/Superuser |
| GET | `/permissions/{id}/` | Get permission details | Admin/Superuser |

---

## Customer vs Provider Differences

### Customer
- Login methods: Email + password, or Phone OTP
- No documents required
- `is_provider = false`
- Can only access own profile

### Provider
- All customer features +
- `is_provider = true`
- Must upload ID + paperwork images
- Status tracking: `status_as_provider` (New/Accepted/Rejected)
- Admin approval/rejection required
- Can be both customer and provider simultaneously

---

## Query Parameters Reference

### List Endpoints (`GET /users/`, `/groups/`, `/permissions/`)

```
?page=1                      # Page number (1-indexed)
?page_size=20               # Results per page (default: 20)
?search=keyword             # Search by name/email
?ordering=field_name        # Sort by field
?ordering=-field_name       # Sort descending

# User-specific filters
?is_customer=true
?is_provider=true
?email_verified=true
?phone_number_verified=true
?is_active=true
```

### Examples
```
GET /users/?is_provider=true&page=1&page_size=10
→ First 10 provider users

GET /permissions/?search=add_user&page_size=50
→ Permissions matching "add_user"
```

---

## Postman Collection Setup

1. **Import the JSON file** into Postman
2. **Set variables**:
   - `base_url`: `http://localhost:8000`
   - `access_token`: Paste token from login response
   - `admin_access_token`: Paste admin token

3. **Auto-capture tokens**:
   Add this script to POST requests that return tokens:
   ```javascript
   if (pm.response.code === 200 || pm.response.code === 201) {
       let response = pm.response.json();
       if (response.results && response.results.access) {
           pm.environment.set("access_token", response.results.access);
       }
   }
   ```

---

## API Response Fields

### Standard Wrapper
```json
{
  "code": null,              // Error code (if any)
  "message": "Success.",     // Status message
  "error_field": null,       // Field with error (if validation failed)
  "results": { ... }         // Actual data
}
```

### User Object Key Fields
```json
{
  "id": "UUID",                    // Primary key
  "email": "user@example.com",     // Email address
  "phone_number": "+201234567890", // Phone number
  "password": "hashed",            // Never returned in responses
  "is_active": true,               // Account status
  "is_admin": false,               // Is staff/admin
  "is_provider": false,            // Provider role
  "is_customer": true,             // Customer role
  "email_verified": false,         // Email verified flag
  "phone_number_verified": false,  // Phone verified flag
  "date_joined": "2026-05-20T...", // Account creation
  "first_login": null,             // First login timestamp
  "last_login": "2026-05-20T...",  // Last login timestamp
  "last_refresh": "2026-05-20T...",// Last token refresh
  "id_image": "url",               // Provider ID image
  "paperwork_image": "url",        // Provider documents
  "status_as_provider": 2,         // Provider status (1-4)
  "groups": [],                    // Group IDs
  "user_permissions": [],          // Permission IDs
  "language_code": "en"            // Language preference
}
```

### Authentication Response Fields
```json
{
  "results": {
    ...user fields...,
    "access": "token_string",   // Access token for requests
    "refresh": "token_string"   // Token to refresh access
  }
}
```

---

## Common Workflows

### New Customer Signup
```
1. POST /signup/
   Input: email, phone_number, is_customer=true, is_provider=false
   Output: User object + SMS sent

2. POST /verify-phone-number/
   Input: phone_number, code (from SMS)
   Output: User object + tokens

3. USE ACCESS TOKEN FOR AUTHENTICATED REQUESTS
```

### New Provider Signup
```
1. POST /signup/
   Input: email, phone_number, is_provider=true
   Output: User object + SMS sent + status_as_provider="New"

2. POST /verify-phone-number/
   Input: phone_number, code (from SMS)
   Output: User object + tokens + provider_status

3. PUT /upload-documents/
   Input: id_image, paperwork_image (form files)
   Output: Updated user + AI verification triggered

4. Admin reviews status:
   GET /users/{id}/
   Output: Provider status + rejection_message (if rejected)
```

### Provider Approval Workflow (Admin)
```
1. GET /users/?is_provider=true&search=pending
   Get list of pending providers

2. GET /users/{provider_id}/
   Review provider details

3. PUT /users/{provider_id}/
   Input: status_as_provider=3 (Accepted) or 4 (Rejected)
           rejection_message="Reason..." (if rejected)
   Output: Updated provider status
```

### Admin Grants Permissions to User
```
1. GET /permissions/
   Find permission IDs

2. GET /groups/
   Or create group: POST /groups/ with permissions

3. PUT /users/{user_id}/
   Input: user_permissions=[1,2,3] OR groups=[1]
   Output: User with new permissions
```

---

## Error Codes & Meanings

| Status | Meaning | Solution |
|--------|---------|----------|
| 400 | Bad Request | Check request format, validation errors |
| 401 | Unauthorized | Missing or invalid token |
| 403 | Forbidden | User lacks permission for action |
| 404 | Not Found | Resource doesn't exist |
| 429 | Too Many Requests | Hit rate limit, wait and retry |

---

## Rate Limits

For authenticated users:
- **2 req/sec**
- **20 req/min**
- **40 req/hour**
- **50 req/day**

Anonymous requests are heavily throttled.

---

## Field Validation Rules

| Field | Type | Rules |
|-------|------|-------|
| email | string | Required, unique (active users), valid email format |
| phone_number | string | Required, unique (active users), valid E.164 format |
| password | string | Min 8 chars, complexity rules apply |
| is_customer | boolean | Must be true for customers |
| is_provider | boolean | If true, documents required later |
| language_code | string | "en", "ar", etc. |
| status_as_provider | integer | 1=Not, 2=New, 3=Accepted, 4=Rejected |

---

## Links & Files

- **Postman Collection**: `Users_API_Postman_Collection.json`
- **Full Documentation**: `USERS_API_DOCUMENTATION.md`
- **This Quick Reference**: `USERS_API_QUICK_REFERENCE.md`
- **Django Models**: `users/models.py`
- **Views**: `users/views/`
- **Serializers**: `users/serializers/`

---

## Tips & Best Practices

1. **Always include required headers** (os-type, app-type, app-version)
2. **Store tokens securely** on client side (not in localStorage if possible)
3. **Handle 401 errors** by refreshing token automatically
4. **Use pagination** for list endpoints (don't fetch all)
5. **Cache permissions** on client to avoid repeated requests
6. **Soft delete aware**: Use `?include_deleted=false` if available
7. **Test with Postman** before integrating in frontend
8. **Use search/filters** to reduce data transfer

