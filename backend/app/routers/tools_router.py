from fastapi import APIRouter, Depends

from app.auth import get_current_user
from app import models
from app.tools.registry import list_tools

router = APIRouter(prefix="/api/tools", tags=["tools"])


@router.get("")
def get_tools(user: models.User = Depends(get_current_user)):
    return list_tools()
