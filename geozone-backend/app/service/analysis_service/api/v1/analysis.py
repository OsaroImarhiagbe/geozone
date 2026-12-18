from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from uuid import UUID
from app.service.analysis_service.api.dependencies.dependencies import get_analysis_service_dependency
from app.service.analysis_service.schemas.analysis_schema import AnalysisRequest, StreamEvent
from app.middleware.dependencies import get_authenticated_user_dependency
from app.exceptions.base import (
    InvalidFormatError,
    NotFoundError,
    AnalysisNotFoundError,
)

from app.service.analysis_service.schemas.analysis_schema import AnalysisRequest
import json
from typing import AsyncIterator
from pydantic import BaseModel
import structlog


router = APIRouter(tags=["analysis"])
logger = structlog.get_logger(__name__)










async def to_sse(events: AsyncIterator[StreamEvent]) -> AsyncIterator[str]:
    """Format service events as SSE frames. Formatting is an API concern, not a service one."""
    async for event, data in events:
        payload = data.model_dump_json() if isinstance(data, BaseModel) else json.dumps(data)
        yield f"event: {event}\ndata: {payload}\n\n"

@router.get('/{parcel_id}')
async def get_analysis(
   authenticated_user:get_authenticated_user_dependency,
   parcel_id:UUID,
   analysis_service: get_analysis_service_dependency
   ):
   """
   Calls analysis serive to grab analysis of a parcel by its id.

      Calls Analysis  Servivce (function level)

      Args:
            parcel_id: The unique integer identifier for the parcel.
            analysis service has a dependency function call.

      Returns:
            A analysis for parcel from cache or database

      Raises:
            NotFoundErrorr: If `parcel_id` is not a positive integer.
            AnalysisNotFoundError: If no active analysis for a parcel matches the given `parcel_id`.
   """
   try:
      return await analysis_service.grab_analysis_by_parcel_id(parcel_id=parcel_id)
   except AnalysisNotFoundError as e:
      raise  HTTPException(
         status_code=status.HTTP_404_NOT_FOUND,
         detail=str(e)
      )
   except RuntimeError as e:
      raise HTTPException(
         status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
         detail=str(e)
      )

@router.post('/save-analysis')
async def save_analysis():
   pass

@router.post('/parcels',response_class=StreamingResponse)
async def analyze_parcel(
    request:AnalysisRequest,
    analysis_service: get_analysis_service_dependency,
    ):
    """
       Calls analysis serive to grab analysis of a parcel by its id.
    
          Calls Analysis  Servivce (function level)
    
          Args:
                authenticated_user: authentication depency function to verify if the user is valid to make current request
                analysis_service: Analysis Service.
                requests: request coming from client as AnalysisRequest
    
          Returns:
                A analysis for parcel from cache or database
    
          Raises:
                NotFoundErrorr: If `parcel_id` is not a positive integer.
                AnalysisNotFoundError: If no active analysis for a parcel matches the given `parcel_id`.
   """
    try:
        logger.info("Starting API request to prepare parcel analysis")
        prepared = await analysis_service.prepare_analysis(request)
    except InvalidFormatError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )
    except RuntimeError:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal Server Error",
        )

    events = (
        analysis_service.replay(prepared.envelope)
        if prepared.envelope
        else analysis_service.stream_analysis(prepared.context)
    )
    return StreamingResponse(
        content=to_sse(events),
        status_code=status.HTTP_200_OK,
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        },
    )
