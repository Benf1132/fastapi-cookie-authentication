from fastapi import APIRouter, Request, Depends
from fastapi.templating import Jinja2Templates
from security import authSecurity

router = APIRouter(
    prefix="/users",
    tags=["Users"],
    dependencies=[Depends(authSecurity.get_current_user)]
)

templates = Jinja2Templates(directory="templates/")

@router.get("/")
def users_home(request: Request):
    return templates.TemplateResponse("front/home/index.html", {"request": request})

@router.get("/profile")
def profile(request: Request):
    return templates.TemplateResponse("front/event.html", {"request": request})
