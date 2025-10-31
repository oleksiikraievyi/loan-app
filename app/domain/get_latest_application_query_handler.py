from __future__ import annotations

from fastapi import Depends

from app.domain.models import Application

from app.repositories.application_cache import ApplicationCache, get_application_cache
from app.repositories.application_repository import (
    ApplicationRepository,
    get_application_repository,
)


class GetLatestApplicationQueryHandler:
    def __init__(
        self, cache: ApplicationCache, application_repository: ApplicationRepository
    ):
        self.cache = cache
        self.application_repository = application_repository

    async def handle(self, applicant_id: str) -> Application | None:
        cache_item = await self.cache.get_application(applicant_id)
        if cache_item:
            return cache_item

        application = await self.application_repository.get_latest_application(
            applicant_id
        )
        if application:
            await self.cache.set_application(application)

        return application

    @staticmethod
    def get_handler(
        application_repository: ApplicationRepository = Depends(
            get_application_repository
        ),
        application_cache: ApplicationCache = Depends(get_application_cache),
    ) -> GetLatestApplicationQueryHandler:
        return GetLatestApplicationQueryHandler(
            application_cache, application_repository
        )
