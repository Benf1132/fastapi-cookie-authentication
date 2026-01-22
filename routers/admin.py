from fastapi import APIRouter, Request, Depends
from fastapi.templating import Jinja2Templates
from security import authSecurity

router = APIRouter(
    prefix="/admin",
    tags=["Admin"],
    dependencies=[Depends(authSecurity.get_current_admin)]
)

templates = Jinja2Templates(directory="templates/")

@router.get("/dashboard")
def dashboard(request: Request):
    return templates.TemplateResponse("admin/dashboard.html", {"request": request})
