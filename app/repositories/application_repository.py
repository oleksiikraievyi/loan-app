from fastapi import Depends
from sqlmodel import select
from app.domain.models import Application

from sqlmodel.ext.asyncio.session import AsyncSession

from app.infra.db import get_session


class ApplicationRepository:
    def __init__(self, db_session: AsyncSession):
        self.db_session = db_session

    async def save_application(self, application: Application) -> Application:
        self.db_session.add(application)
        await self.db_session.commit()
        return application

    async def get_latest_application(self, applicant_id: str) -> Application | None:
        latest_application_query = (
            select(Application)  # type: ignore[attr-defined]
            .filter(Application.applicant_id == applicant_id)
            .order_by(Application.created_at.desc())  # type: ignore[attr-defined]
            .limit(1)
        )

        results = await self.db_session.exec(latest_application_query)
        return results.first()


def get_application_repository(
    db_session: AsyncSession = Depends(get_session),
) -> ApplicationRepository:
    return ApplicationRepository(db_session)
