from __future__ import annotations
from dataclasses import dataclass

from app.domain.models import Application, ApplicationStatus
from app.repositories.application_cache import ApplicationCache
from app.repositories.application_repository import ApplicationRepository
from app.settings import settings


@dataclass
class SaveApplicationCommand:
    application_id: str
    applicant_id: str
    amount: int
    term_months: int


class SaveApplicationCommandHandler:
    def __init__(
        self,
        application_repository: ApplicationRepository,
        application_cache: ApplicationCache,
    ):
        self.application_repository = application_repository
        self.application_cache = application_cache

    async def handle(self, command: SaveApplicationCommand) -> None:
        application = Application(
            application_id=command.application_id,
            applicant_id=command.applicant_id,
            amount=command.amount,
            term_months=command.term_months,
            status=self._get_status(command),
        )

        await self.application_repository.save_application(application)

        # storing in cache latest item, since we partition by applicant_id
        # we can be sure that we will have no race condition with subsequent update
        # by same applicant_id
        await self.application_cache.set_application(application)

    def _get_status(self, command: SaveApplicationCommand) -> ApplicationStatus:
        return (
            ApplicationStatus.APPROVED
            if command.amount <= settings.application_amount_threshold
            else ApplicationStatus.REJECTED
        )

    @staticmethod
    def get_handler(
        application_repository: ApplicationRepository,
        application_cache: ApplicationCache,
    ) -> SaveApplicationCommandHandler:
        return SaveApplicationCommandHandler(application_repository, application_cache)
