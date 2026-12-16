from datetime import datetime

from fastapi import APIRouter

from app.common.contracts import Output
from app.core.config import VERSION, settings
from app.core.database import utcnow

router = APIRouter(prefix="/system", tags=["系统"])
LAUNCH_TIME = utcnow()


class SystemInfo(Output):
    launch_date: datetime
    version: str
    uploads: bool


@router.get("/info", response_model=SystemInfo)
async def get_system_info():
    return SystemInfo(launch_date=LAUNCH_TIME, version=VERSION, uploads=settings.uploads)
