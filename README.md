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
{
  "message": "string"
}
hoặc
{
  "detail": "string"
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
output
{
  "message": "string"
}
hoặc
{
  "detail": "string"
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
{
  "task": "string",
  "result": "string"
}
```
