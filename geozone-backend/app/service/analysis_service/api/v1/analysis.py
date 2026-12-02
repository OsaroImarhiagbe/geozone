from fastapi import APIRouter, Depends, HTTPException, status

from typing import Annotated


from app.service.analysis_service.api.dependencies.dependencies import get_analysis_service_dependency

from app.service.analysis_service.schemas.analysis_schema import AnalysisRequest
from app.middleware.dependencies import get_authenticated_user

from functools import lru_cache

from app.exceptions.base import InvalidFormatError,NotFoundError

# from app.ai.config import AIConfig
# from app.ai.llm_client import LLMClient
from app.service.analysis_service.schemas.analysis_schema import AnalysisRequest


router = APIRouter(tags=["analysis"])

get_authenticated_user_dependency = Annotated[dict,Depends(get_authenticated_user)]


# @lru_cache
# def get_ai_config() -> AIConfig:
#     return AIConfig()


# @lru_cache
# def get_llm_client() -> LLMClient:
#     # One client per process: reuses the HTTP connection pool
#     return LLMClient(get_ai_config())


# To Do: Finish out refresh token endpoint and register user endpoint

# filter_query: Annotated[ParcelQuery, Query()]


@router.post('/parcels')
async def generate_analysis(
    authenticated_user:get_authenticated_user_dependency,
    request:AnalysisRequest,
    analysis_service: get_analysis_service_dependency,
    ):
    """
    Analysis Parcels Endpoint, generates an AI analysis for the given parcel.
    """
    try:
      # send parcel_id to analysis service
      data = await analysis_service.generate_analysis_by_parcel_id(parcel=request)
      return
      # return ParcelResponse(
      #    status=status.HTTP_200_OK,
      #    error=None,
      #    data=data
      # )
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

# @router.post("/parcels/{parcel_id}/analysis",response_model=AnalysisResponse,responses={404: {"model": ErrorResponse}, 502: {"model": ErrorResponse}},)
# async def analyze_parcel(
#     parcel_id: int,
#     body: AnalysisRequest | None = None,
#     _user=Depends(get_current_user),  # auth gate; analysis itself is not user-scoped
#     service: AnalysisService = Depends(get_analysis_service),
# ) -> AnalysisResponse:
#     persona = (body or AnalysisRequest()).persona

#     try:
#         result = await service.analyze(parcel_id, persona)
#     except AnalysisGenerationError:
#         raise HTTPException(
#             status_code=502,
#             detail={
#                 "error": "llm_unavailable",
#                 "message": "The analysis service is temporarily unavailable. Try again shortly.",
#                 "retry_after": 30,
#             },
#         )

#     if result is None:
#         raise HTTPException(
#             status_code=404,
#             detail={"error": "parcel_not_found", "message": "Parcel not found."},
#         )
#     return result
