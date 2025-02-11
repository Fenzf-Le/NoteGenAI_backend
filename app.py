from fastapi import FastAPI
from routes.auth_routes import router as auth_router
from database.database import init_db
import uvicorn

app = FastAPI()

# Initialize database
init_db()

# Include authentication routes
app.include_router(auth_router)

# if __name__ == "__main__":
#     uvicorn.run(app, host="0.0.0.0", port=8000)