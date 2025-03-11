output form:
```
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
"data": {
  "user_id" : "string"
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
"data":{
  "access_token": "string",
  "token_type": "bearer",
  "user_id": "string",
  "is_admin": bool
}
```
https://notegenai-backend.onrender.com/auth/confirm-email
```
input
{
  "email" : "string"
}
output
"data" = null
```
https://notegenai-backend.onrender.com/auth/users
```
output
"data" = [
  {
    "_id": "string",
    "username": "string",
    "email": "string",
    "isAdmin": "boolean",
    "role": "string",
    "profile_picture": "string"
    "created_at": "string",
    "confirmation": "boolean"
  }
]
```
https://notegenai-backend.onrender.com/auth/users-by-id/{user_id}
```
output
"data" = {
  "_id": "string",
  "username": "string",
  "email": "string",
  "isAdmin": "boolean",
  "role": "string",
  "profile_picture": "string"
  "created_at": "string",
  "confirmation": "boolean"
}

```

## AI Gemini
https://notegenai-backend.onrender.com/ai/gemini
```
input
{
  "text": "string"
}

----------------------------------------
output
"data": {
      "_id": "string",
      "user_id": "string",
      "folder_id": "string",
      "name": "string",
      "content": {
        "original": "string",
        "summarize": "string",
        "note": "string"
      }
}
```

## Storage
https://notegenai-backend.onrender.com/storage/create-file
```
input
{
  "folder_id": "string"
  "name": "string"
}
----------------------------------------
output
"data": null
```
https://notegenai-backend.onrender.com/storage/create-folder
```
input
{
  "name": "string"
  "parent_id": "string"
}
----------------------------------------
output
"data": null
```
https://notegenai-backend.onrender.com/storage/update-file-content
```
input
{
  "file_id": "string"
  "content_type": "original" || "summarize" || "note"
}
----------------------------------------
output
"data": null
```
https://notegenai-backend.onrender.com/storage/move-item
```
input
{
  "item_id": "string"
  "folder_id": "string"
  "new_parent_id"
}
----------------------------------------
output
"data": null
```
https://notegenai-backend.onrender.com/storage/retrive
```
input
{
  "in_trash": bool
}
----------------------------------------
output
"data": [
      {
        "_id": "string",
        "user_id": "string",
        "folder_id": "string",
        "name": "string",
        "content": {
          "original": "string",
          "summarize": "string",
          "note": "string"
        },
        "created_at": "datetime",
        "updated_at": "datetime",
        "is_deleted": boolean,
        "type": "file"
      },
      {
        "_id": "string",
        "user_id": "string",
        "name": "string",
        "parent_id": null || "string",
        "created_at": "datetime",
        "updated_at": null || "datetime",
        "is_deleted": boolean,
        "type": "folder"
      },
]
```
https://notegenai-backend.onrender.com/storage/retive-by-id
```
input
{
  "obj_id" : "string",
  "is_file": boolean
}
----------------------------------------
output
"data": {
  {
        "_id": "string",
        "user_id": "string",
        "folder_id": "string",
        "name": "string",
        "content": {
          "original": "string",
          "summarize": "string",
          "note": "string"
        },
        "created_at": "datetime",
        "updated_at": "datetime",
        "is_deleted": boolean,
        "type": "file"
      } 
      or
      {
        "_id": "string",
        "user_id": "string",
        "name": "string",
        "parent_id": null || "string",
        "created_at": "datetime",
        "updated_at": null || "datetime",
        "is_deleted": boolean,
        "type": "folder"
      },
}
```
https://notegenai-backend.onrender.com/storage/move-to-trash
```
input
{
  "item_id": "string",
  "folder_id": "string",
}
----------------------------------------
output
"data": null
```
https://notegenai-backend.onrender.com/storage/empty-trash
```
input
{
  null
}
----------------------------------------
output
"data": null
```
## VietQR Payments
https://notegenai-backend.onrender.com/api/vietqr/generate
```
input
{
  "amount": int,
  "note": "string",
  "bank_account": "string",
  "bank_id": "string"
}
----------------------------------------
output
"data": {
  "qr_code": {
    "qr_text": "string",
    "qr_image": "base64 image"
  }
}
```
https://notegenai-backend.onrender.com/api/vietqr/history
```
input
{
  null
}
----------------------------------------
output
"data": [
      {
        "user_id": "string",
        "amount": int,
        "note": "string",
        "bank_account": "string",
        "bank_id": "string",
        "qr_code": {
          "qr_text": "string",
          "qr_image": "base64 image"
        },
        "status": "pending" || "completed",
        "created_at": "datetime",
        "completed_at": null || "datetime"
      }
    ]
```
https://notegenai-backend.onrender.com/api/vietqr/confirm-payment
```
input
{
  "transaction_id": "string"
}
----------------------------------------
output
"data": {
  null
}
