from dependencies import RequiredUserDep
from fastapi import APIRouter, Request
from utils.responses import templates

router = APIRouter()

@router.get("/profile")
def profile(request: Request, user: RequiredUserDep):
    return templates.TemplateResponse(request=request, name="profile.html", context={"title": "My Profile"})

