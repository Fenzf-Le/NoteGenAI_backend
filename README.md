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
  "token_type": "bearer"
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
  "task": "string",
  "text": "string"
}

----------------------------------------
output
"data": {
  "task": "summarize" || "noting"
  "result" : "string"
}
```

## Storage
https://notegenai-backend.onrender.com/storage/save-file
```
input
{
  "folder_id": "string" || null
  "name": "string"
  "content": "string"
  "file_type": "string"= "original"
}
---------------------------------------
output
"data": null

```
https://notegenai-backend.onrender.com/storage/get-files
```
input
---------------------------------------
output
"data": {
  "_id": "string",
  "user_id": "string",
  "folder_id": "string" || null,
  "name": "string",
  "content": "string",
  "type": "original" || "summrize" || "noting",
  "created_at": "dateTime"
}

```
https://notegenai-backend.onrender.com/storage/delete-file
```
input
{
  "item_id" : "string"
}
---------------------------------------
output
"data" = null
```
https://notegenai-backend.onrender.com/storage/delete-file-permanent
```
input
{
  "item_id" : "string"
}

---------------------------------------
output
"data": null

```
https://notegenai-backend.onrender.com/storage/create-folder
```
input
{
  name: "string"
  parent_id: "string" || null
}
---------------------------------------
output
"data": {
  "user_id": "string",
  "name": "string",
  "parent_id": null,
  "created_at": "dateTime",
  "_id": "string"
}
```
https://notegenai-backend.onrender.com/storage/rename-folder
```
input
{
  "item_id": "string"
  "new_name": "string"
}
---------------------------------------
output
"data": null
```
https://notegenai-backend.onrender.com/storage/rename-file
```
input
{
  "item_id": "string"
  "new_name": "string"
}
---------------------------------------
output
"data": null
```
https://notegenai-backend.onrender.com/storage/delete-folder
```
input
{
  "folder_id": "string"
}
---------------------------------------
output
"data": null
```
https://notegenai-backend.onrender.com/storage/delete-folder-permanent
```
input
{
  "folder_id": "string"
}
---------------------------------------
output
"data": null
```
https://notegenai-backend.onrender.com/storage/clean-trash
```
input
null
---------------------------------------
output
"data": "null"
```


