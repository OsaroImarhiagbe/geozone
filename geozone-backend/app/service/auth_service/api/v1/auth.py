from fastapi import (
    APIRouter, 
    HTTPException, 
    Request, 
    Response, 
    status
)
from app.core.config import settings
from app.service.auth_service.schemas.auth_schema import (
   LoginRequest,
   RegisterRequest,
   AuthResponse,
   RefreshTokenResponse
)
from app.exceptions.base import (
    InvalidError,
    ItemExistsError,
    UnauthorizedError,
    NotFoundError,
    ForbiddenError,
    UserExistsError
)
import structlog
from app.service.auth_service.api.dependencies.dependencies import get_auth_service_dependency


router = APIRouter(tags=["auth"])
logger = structlog.get_logger(__name__)

@router.post('/login',response_model=AuthResponse,tags=['auth'])
async def login(request: LoginRequest,response:Response,auth_service: get_auth_service_dependency) -> AuthResponse:
   """
      Checks and see if a user is already created, if not creates a user upon user sign up.
   
         Calls Analysis  Servivce (function level)
   
         Args:
               request: Register Request.
            
         Returns:
               A analysis for parcel from cache or database
   
         Raises:
               UserExistsErrorr: if a user by `email` already exists.
               AnalysisNotFoundError: If no active analysis for a parcel matches the given `parcel_id`.
   """
   try:
      # step 1: call auth service login endpoint
      result = await auth_service.login_user(request)
      # step 2: set refresh token in cookies
      response.set_cookie(
         key="refresh_token",
          value=f"Bearer {result.data.refresh_token}",
         path="/api/v1/auth",
         httponly=True, # Prevents client-side JS from accessing the cookie , # Set to True in production with HTTPS  # Recommended: Only send cookie over HTTPS
         samesite="lax", # Default browser behavior; restricts cross-site sending
         secure=True,
         max_age=60 * 60 * 24 * settings.refresh_token_expire_days, # in seconds
         expires=1800,
      )
      #step 3: return login result
      return result
   except NotFoundError as e:
       raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=str(e)
      )
   except ItemExistsError as e:
      raise HTTPException(
         status_code=status.HTTP_409_CONFLICT,
         detail=str(e)
        )
   except InvalidError as e:
      raise HTTPException(
         status_code=status.HTTP_400_BAD_REQUEST,
         detail=str(e),
      )
   except PermissionError as e:
      raise HTTPException(
         status_code=status.HTTP_403_FORBIDDEN,
         detail=str(e)
        )
   except UnauthorizedError as e:
      raise HTTPException(
         status_code=status.HTTP_401_UNAUTHORIZED,
         detail=str(e)
      )
   except RuntimeError as e:
      raise HTTPException(
         status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
         detail=str(e)
      )

@router.post("/register",response_model=AuthResponse, tags=["auth"])
async def register(request:RegisterRequest,auth_service:get_auth_service_dependency,response:Response) -> AuthResponse:
   """
      Checks and see if a user is already created, if not creates a user upon user sign up.
   
         Calls Analysis  Servivce (function level)
   
         Args:
               request: Register Request.
         Returns:
               A analysis for parcel from cache or database
         Raises:
               UserExistsErrorr: if a user by `email` already exists.
               AnalysisNotFoundError: If no active analysis for a parcel matches the given `parcel_id`.
         """
   try:
      result = await auth_service.create_user(request)
      response.set_cookie(
         key="refresh_token",
         value=f"Bearer {result.data.refresh_token}",
         path="/api/v1/auth",
         httponly=True,
         samesite="lax",
         secure=True,
         max_age=60 * 60 * 24 * settings.refresh_token_expire_days  # in seconds
      )
      return result
   except UserExistsError as e:
      raise HTTPException(
         status_code=status.HTTP_409_CONFLICT,
         detail=str(e)
      )
   except RuntimeError as e:
      raise HTTPException(
         status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
         detail=str(e)
         )


@router.post('/refresh',response_model=RefreshTokenResponse,tags=['auth'])
async def refresh_token(request:Request,response:Response, auth_service:get_auth_service_dependency) -> RefreshTokenResponse:
   """
      Checks and see if a user is already created, if not creates a user upon user sign up.
   
         Calls Analysis  Servivce (function level)
   
         Args:
               request: Register Request.
               
         Returns:
               A analysis for parcel from cache or database
   
         Raises:
               UserExistsErrorr: if a user by `email` already exists.
               AnalysisNotFoundError: If no active analysis for a parcel matches the given `parcel_id`.
   """
   try:
      
      result = await auth_service.refresh_token_generation(request=request)
      response.set_cookie(
         key="refresh_token",
         value=result.new_refresh_token,
         path="/api/v1/auth",
         httponly=True,
         secure=False, # Set to True in production with HTTPS
         samesite="lax",
         max_age=60 * 60 * 24 * settings.refresh_token_expire_days  # in seconds

      )
      return RefreshTokenResponse(access_token=result.access_token)
   except ForbiddenError as e:
      logger.error("error with refresh token, request is forbidden")
      raise HTTPException(
         status_code=status.HTTP_403_FORBIDDEN,
         detail=str(e),
         headers={"WWW-Authenticate": "Bearer"}
      )
   except ItemExistsError as e:
      raise HTTPException(
         status_code=status.HTTP_409_CONFLICT,
         detail=str(e)
      )
   except InvalidError as e:
      raise HTTPException(
         status_code=status.HTTP_400_BAD_REQUEST,
         detail=str(e)
        )
   except UnauthorizedError as e:
      raise HTTPException(
         status_code=status.HTTP_401_UNAUTHORIZED,
         detail=str(e)
      )
   except RuntimeError as e:
      # True unexpected errors only — Redis down, DB down, etc.
      print(f'Error at refresh endpoint: {e}')  # swap for proper logging later
      raise HTTPException(
         status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
         detail=str(e)
      )

@router.post('/logout', tags=['auth'])
async def logout(request:Request,response: Response,auth_service:get_auth_service_dependency):
   """
      Checks and see if a user is already created, if not creates a user upon user sign up.
   
         Calls Analysis  Servivce (function level)
   
         Args:
               request: Register Request.
         Returns:
               A analysis for parcel from cache or database
         Raises:
               UserExistsErrorr: if a user by `email` already exists.
               AnalysisNotFoundError: If no active analysis for a parcel matches the given `parcel_id`.
   """

   try:
      # pass the request into the service
      await auth_service.logout_user(request=request)
      response.delete_cookie(
         key="refresh_token",
         path="/api/v1/auth",
         httponly=True,
         secure=True,
         samesite="lax"
      )
      return {"message": "Successfully logged out"}
   except  UnauthorizedError as e:
      raise HTTPException(
         status_code=status.HTTP_401_UNAUTHORIZED,
         detail=str(e)
      )
   except RuntimeError as e:
      raise HTTPException(
         status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
         detail=str(e)
         )
   

