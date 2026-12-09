from fastapi import APIRouter, Depends, HTTPException, status

from typing import Annotated

from uuid import UUID
from app.service.analysis_service.api.dependencies.dependencies import get_analysis_service_dependency

from app.service.analysis_service.schemas.analysis_schema import AnalysisRequest
from app.middleware.dependencies import get_authenticated_user_dependency



from app.exceptions.base import (
    InvalidFormatError,
    NotFoundError,
    AnalysisNotFoundError,
)

from app.service.analysis_service.schemas.analysis_schema import AnalysisRequest
from fastapi.responses import StreamingResponse

router = APIRouter(tags=["analysis"])







@router.get('/{parcel_id}')
async def get_analysis(authenticated_user:get_authenticated_user_dependency,parcel_id:UUID,analysis_service:get_analysis_service_dependency):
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
    authenticated_user:get_authenticated_user_dependency,
    request:AnalysisRequest,
    analysis_service: get_analysis_service_dependency,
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
      # send parcel_id to analysis service
      response = await analysis_service.prepare_analysis(parcel=request)
      return StreamingResponse(
        content=analysis_service.stream_analysis(request.parcel_id, response.prompt),
        status_code=status.HTTP_200_OK,
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        },
    )
    except InvalidFormatError as e:
      raise HTTPException(
       status_code=status.HTTP_400_BAD_REQUEST,
       detail=str(e)
      )
    except NotFoundError as e:
       raise HTTPException(
          status_code=status.HTTP_404_NOT_FOUND,
          detail=str(e)
       )
    except RuntimeError:
       raise HTTPException(
          status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
          detail="Internal Server Error"
       )
