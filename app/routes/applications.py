from fastapi import APIRouter, Depends, HTTPException

from app.domain.create_application_command_handler import (
    CreateApplicationCommand,
    CreateApplicationCommandHandler,
)
from app.domain.get_latest_application_query_handler import (
    GetLatestApplicationQueryHandler,
)
from app.routes.schemas import ApplicationRequest, GetApplicantResponse

router = APIRouter(
    prefix="/applications",
    tags=["applications"],
)


@router.post("/", status_code=204)
async def create_application(
    request: ApplicationRequest,
    handler: CreateApplicationCommandHandler = Depends(
        CreateApplicationCommandHandler.get_handler
    ),
) -> None:
    command = CreateApplicationCommand(
        applicant_id=request.applicant_id,
        amount=request.amount,
        term_months=request.term_months,
    )
    await handler.handle(command)
    return None


@router.get("/{applicant_id}", response_model=GetApplicantResponse)
async def get_application(
    applicant_id: str,
    get_latest_application_query: GetLatestApplicationQueryHandler = Depends(
        GetLatestApplicationQueryHandler.get_handler
    ),
):
    application = await get_latest_application_query.handle(applicant_id)
    if not application:
        raise HTTPException(status_code=404)

    return application
