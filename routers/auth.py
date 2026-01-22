from fastapi import FastAPI, Response,Request, status, HTTPException, Depends, APIRouter, Form
from sqlalchemy.orm import Session
from fastapi.templating import Jinja2Templates
from database.connection import get_db
from controller import userController
from model.userModel import User
from fastapi.responses import RedirectResponse
from schema.schemas import Token
from security import authSecurity

router = APIRouter(tags=["Auth"])
templates = Jinja2Templates(directory="templates")

@router.get("/signup")
def signup_page(request: Request):
    return templates.TemplateResponse("auth/signup.html", {"request": request})

@router.post("/signup")
def create_new_user(request:Request,db:Session=Depends(get_db),email: str = Form(...),password: str = Form(...),):
    existing_user = userController.get_user_by_username(db, email)
    if existing_user:
        return templates.TemplateResponse("auth/signup.html",{"request": request, "error": "E-mail already exists", "email": email},status_code=200,)    
    
    user = User(
        username=email, 
        password=authSecurity.get_password_hash(password),
    )
    userController.create_user(db, user)
    
    return RedirectResponse(url="/signin",status_code=303,)

@router.get("/signin")
def signin_page(request: Request):
    return templates.TemplateResponse("auth/signin.html", {"request": request})

@router.post("/signin")
def login(request: Request,db: Session = Depends(get_db),email: str = Form(...),password: str = Form(...)):

    user = userController.authenticate_user(db, email, password)
    if not user:
        return templates.TemplateResponse("auth/signin.html",{"request": request, "error": "Incorrect email or password.", "email": email},status_code=200,)

    access_token = authSecurity.create_access_token(data={"sub": user.username, "is_admin": user.is_admin})

    response = RedirectResponse(url="/users/", status_code=status.HTTP_303_SEE_OTHER)
    response.set_cookie(
        key="access_token",
        value=f"Bearer {access_token}",
        httponly=True,
        samesite="lax",
        secure=False,
        path="/",
    )

    return response

@router.get("/logout")
def logout():
    response = RedirectResponse(url="/signin", status_code=303)
    response.delete_cookie("access_token", path="/")
    return response
