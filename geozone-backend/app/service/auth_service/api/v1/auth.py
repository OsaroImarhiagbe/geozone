from datetime import datetime, timezone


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
   TokenResponse,
   RefreshTokenRespone
)
from app.exceptions.base import (
    InvalidError,
    ItemExistsError,
    UnauthorizedError,
    NotFoundError,
    ForbiddenError
)

from app.service.auth_service.api.dependencies.dependencies import get_auth_service_dependency


router = APIRouter(tags=["auth"])

@router.post('/login',response_model=TokenResponse,tags=['auth'])
async def login(service: get_auth_service_dependency,request: LoginRequest,response:Response) -> TokenResponse:
   """
    OAuth2 compatible token login, returns an access token
    """
   try:
      # setting refresh token in httponly cookies
      results = await service.login_user(request)
      print('Storing refresh token in jwt')
      response.set_cookie(
         key="refresh_token",
         value=results.data.refresh_token,
         path="/api/v1/auth",
         httponly=True, # Prevents client-side JS from accessing the cookie , # Set to True in production with HTTPS  # Recommended: Only send cookie over HTTPS
         samesite="lax", # Default browser behavior; restricts cross-site sending
         secure=False,
         max_age=60 * 60 * 24 * settings.refresh_token_expire_days # in seconds

      )
      print('Refresh token stored in jwt returning to the client')
      print('auth resutls:',results)
      return results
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
   except RuntimeError:
      raise HTTPException(
         status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
         detail="Internal server error"
      )



@router.post("/register",response_model=TokenResponse, tags=["auth"])
async def register(request:RegisterRequest,service:get_auth_service_dependency,response:Response) -> TokenResponse:
   """
   Create a user and generate a jwt token
   """
   try:
      results = await service.create_user(request)
      response.set_cookie(
         key="refresh_token",
         value=results.data.refresh_token,
         path="/api/v1/auth",
         httponly=True, # Set to True in production with HTTPS
         samesite="lax",
         secure=False,
         max_age=60 * 60 * 24 * settings.refresh_token_expire_days  # in seconds

      )
      print('Refresh token stored in jwt returning to the client')
      print('auth resutls:',results)
      return results
   except ItemExistsError as e:
      raise HTTPException(
         status_code=status.HTTP_409_CONFLICT,
         detail=str(e)
      )
   except RuntimeError as e:
      raise HTTPException(
         status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
         detail=str(e)
         )


@router.post('/refresh',response_model=RefreshTokenRespone,tags=['auth'])
async def refresh_token(request:Request,response:Response, service:get_auth_service_dependency) -> RefreshTokenRespone:

   """ Refresh Token Endpoint"""

   try:
      
      result = await service.refresh_token_generation(request=request)

      response.set_cookie(
         key="refresh_token",
         value=result.new_refresh_token,
         path="/api/v1/auth",
         httponly=True,
         secure=False, # Set to True in production with HTTPS
         samesite="lax",
         max_age=60 * 60 * 24 * settings.refresh_token_expire_days  # in seconds

      )

      return RefreshTokenRespone(access_token=result.access_token)
   except ForbiddenError as e:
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
async def logout(request:Request,response: Response,service:get_auth_service_dependency):

   try:
      # pass the request into the service
      result = await service.logout_user(request=request)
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
   

