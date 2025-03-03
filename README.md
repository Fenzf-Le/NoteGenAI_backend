## Auth
https://notegenai-backend.onrender.com/auth/register
```
input
{
  "username": "string",
  "email": "user@example.com",
  "password": "string",
  "confirm_password": "string",
  "isAdmin": false,
  "role": "string",
  "profile_picture": "",
  "created_at": "string",
  "confirmation": false
}
---------------------------------------
output
"header": {
            "status_code": status_code,
            "status": status_text,
            "message": message
        },
        "body": {
            "data": data if data is not None else None
        }
```
https://notegenai-backend.onrender.com/auth/login
```
input
{
  "identifier": "string",
  "password": "string"
}

-------------------------------------
"header": {
            "status_code": status_code,
            "status": status_text,
            "message": message
        },
        "body": {
            "data": data if data is not None else None
        }
```
https://notegenai-backend.onrender.com/auth/confirm-email
```
```

## AI Gemini
https://notegenai-backend.onrender.com/ai/gemini
```
input
{
  "task": "string",
  "text": "string"
}

----------------------------------------
output
"header": {
            "status_code": status_code,
            "status": status_text,
            "message": message
        },
        "body": {
            "data": data if data is not None else None
        }
```
