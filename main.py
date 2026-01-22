from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from starlette.middleware.base import BaseHTTPMiddleware
from jose import jwt, JWTError

from config import settings
from database.connection import SessionLocal
from controller import userController

from routers import auth, users, front, admin

app = FastAPI()

app.mount("/static/", StaticFiles(directory="static", html=True))

class AttachUserToRequestMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        request.state.current_user = None

        auth_cookie = request.cookies.get("access_token")
        if auth_cookie and auth_cookie.lower().startswith("bearer "):
            token = auth_cookie.split(" ", 1)[1].strip()
            try:
                payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
                username = payload.get("sub")
                if username:
                    db = SessionLocal()
                    try:
                        request.state.current_user = userController.get_user_by_username(db, username)
                    finally:
                        db.close()
            except JWTError:
                request.state.current_user = None

        return await call_next(request)

app.add_middleware(AttachUserToRequestMiddleware)

app.include_router(front.router)
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(admin.router)
