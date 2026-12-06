from datetime import datetime, timedelta, timezone

from fastapi import status,Request
# from passlib.context import CryptContext

from app.core.config import settings


from app.service.auth_service.infrastructure.auth_dal import (
    AuthRedisRepository,
    AuthRepository
)

from app.service.auth_service.schemas.auth_schema import (
    LoginRequest,
    RegisterRequest,
    AuthUser,
    AuthResponse,
    UserAuthenticationData,
    RefreshResponse
)
from app.exceptions.base import (
    InvalidError,
    ItemExistsError,
    UnauthorizedError,
    NotFoundError,
    ForbiddenError,
)

from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import uuid4

import jwt


from app.core.config import settings

class AuthService:
    """ Serivce handles the authentication and autherization within the backend application"""
    
    def __init__(self, repo:AuthRepository,redis_repo:AuthRedisRepository,token=settings.access_token_expire_minutes):
        self.__pwd_context = None
        self.__repo = repo
        self.__redis_repo = redis_repo
        self.__token_expire_minutes = token
        
    # --------------------------------------------------------------------------
    # Controller Functions
    # -------------------------------------------------------------------------
    async def login_user(self,request: LoginRequest) -> AuthResponse:
        """
        Service Layer function to check user credentials against the database
        """
        # Query database for email and password
        user  = await self.__repo.grab_user_by_email(email=request.email)

        if user is None:
            raise NotFoundError("User not found!")

        # verify password
        if not self._verify_password(request.password.get_secret_value(), user.hashed_password):
            raise InvalidError("Incorrect email or password")
                
        ## if we have a user and user is a current active user (ex. not deleted account we will issue new access_token upon login)
        access_token_expires = timedelta(minutes=self.__token_expire_minutes) #ex. 15 minutes

        # Signing and Createing access token
        access_token = self.create_access_token(
            subject=user.id,
            role=user.role,
            email_verified=user.email_verified,
            expires_delta=access_token_expires
        )
        # Creating refresh token
        # first version of the
        refresh_token = self.create_refresh_token(subject=user.id,ver=1) # id coming from database, look into the versioning for refresh token

        return AuthResponse(
            status=status.HTTP_200_OK,
            error="",
            data=AuthUser(
                access_token=access_token,
                refresh_token=refresh_token,
                user= UserAuthenticationData(
                    user_id=user.user_id,
                    authenticated=user.is_authenticated
                )
            )
            )
    
    async def create_user(self,request:RegisterRequest) -> AuthResponse:
        """
        Service layer for user registration
        """
        print('Checking if user exists')
        # Step 1: verify if email exists in database
        exisiting_user = await self.__repo.grab_user_by_email(email=request.email)
        if exisiting_user:
            raise ItemExistsError('Email already exists')
        
        # hashed user password if email doesn't exists
        hashed_password = self._get_password(request.password.get_secret_value())

        # create the user within the db,.
        user = await self.__repo.create_user(request.email,hashed_password)

        print('Creating jwt......')
        access_token_expires = timedelta(minutes=settings.access_token_expire_minutes) #ex. 15 minutes

        # Signing and Createing access token
        access_token = self.create_access_token(
            subject=user.user_id,
            role=user.role,
            email_verified=user.email_verified,
            expires_delta=access_token_expires
        )
        # Creating refresh token
        # Create first version of refresh token for new user
        version = 1
        refresh_token = self.create_refresh_token(subject=user.user_id,ver=version) # id coming from database

        print('JWT has been created returning to the client......')
        return AuthResponse(
            status=status.HTTP_200_OK,
            error="",
            data=AuthUser(
                access_token=access_token,
                refresh_token=refresh_token,
                user= UserAuthenticationData(
                    user_id=user.user_id,
                    email=user.email
                )
            )
        )

    async def logout_user(self,request:Request):
        #step 1 grab token from the request cookie
        refresh_token = request.cookies.get('refresh_token')
        if not refresh_token:
            raise UnauthorizedError('refresh token is invalide, unauthorize request.')

        # verify token signature
        token_verified = self.decode_token(refresh_token)
        if not token_verified:
            raise UnauthorizedError('invalid token')

    
        jti = token_verified.get('jti')
    
        # get remaining ttl
        exp = datetime.fromtimestamp(token_verified['exp'], tz=timezone.utc)
        remaining_ttl = exp - datetime.now(tz=timezone.utc)
    
        await self.__redis_repo.save_refresh_token_jti(jti,expires_in=remaining_ttl)

    async def refresh_token_generation(self,request:Request) -> RefreshResponse:
        # extract refresh token from request cookie
        refresh_token_cookie = request.cookies.get("refresh_token")

        # if not refresh token in cookies return 401 error
        if not refresh_token_cookie:
            raise ForbiddenError('Invalid refresh token')

        # verify token signature
        token_verified = self.decode_token(refresh_token_cookie)

        # step 1: extract sub, ver and jti from claim
        sub= token_verified.get('sub')
        ver = int(token_verified.get('ver',0))
        jti = token_verified.get('jti')

        # check jwt claims
        if not all([sub, ver, jti]):
            raise UnauthorizedError("Invalid Token Claims")
        
        # step 2: fetch jti and check if jti exists in redis
        jti_results = await self.__redis_repo.is_jti_revoked(jti)
        
        if jti_results:
            raise ItemExistsError('jti is already in used')
            # await self.__redis_repo.save_refresh_token_version(sub,ver)
        
        # step 3: Get token version from redis
        ver_results = await self.__redis_repo.token_versioned_check(sub)
        # if version doesn't equal the version in redis raise 401 error
        if ver != ver_results:
            raise UnauthorizedError("version missmatch with token")
        
        # get remaining ttl
        exp = datetime.fromtimestamp(token_verified['exp'], tz=timezone.utc)
        remaining_ttl = exp - datetime.now(tz=timezone.utc)
        
        # step 4: Burn old token if the version matches
        await self.__redis_repo.save_refresh_token_jti(jti,expires_in=remaining_ttl)

        # increment version so old tokens with the old ver are invalid
        new_ver = ver + 1
        await self.__redis_repo.save_refresh_token_version(sub, new_ver)
        # create new refresh token with the incremented version
        
        # if token has not been revoked we will issue a new access and refresh token
        access_token_expires = timedelta(minutes=settings.access_token_expire_minutes)
        # generate the access token
        access_token = self.create_access_token(
            subject=sub,  # from verified token, not request body
            roles=token_verified.get('roles'),  # from verified token
            email_verified=token_verified.get('email_verified', ''),
            expires_delta=access_token_expires
        )

        new_refresh_token = self.create_refresh_token(subject=sub,ver=new_ver)

        return RefreshResponse(access_token=access_token,new_refresh_token=new_refresh_token)
             


    # --------------------------------------------------------------------------
    # Helper Functions
    # --------------------------------------------------------------------------
    def _verify_password(self,plain_password:str, hash_password:str) -> bool:
        """ Verifying plain password against hashed password"""
        return self.__pwd_context.verify(plain_password, hash_password)
    

    def _get_password(self,password:str) -> str:  
        return self.__pwd_context.hash(password)

    def create_access_token(self,subject: str,role:str,email_verified:bool,expires_delta: timedelta | None = None) -> str:
        """Creates JWT Access Token."""
        if expires_delta:
            expire = datetime.now(UTC) + expires_delta
        else:
            expire = datetime.now(UTC) + timedelta(minutes=settings.access_token_expire_minutes)

        to_encode = {
            "sub":str(subject),
            "email_verified":email_verified,
            "iss":"https://yourdomain.com", # We will figure out how to add the iss later and aud
            "role":role,
            "iat":datetime.now(UTC),
            "exp":expire,
        }

        ## Creating and Signing access token
        encode_jwt = jwt.encode(
            to_encode,
            settings.secret_key.get_secret_value(), 
            algorithm=settings.algorithm.get_secret_value()
        )

        return encode_jwt

    def create_refresh_token(self,subject:str,ver:int) -> str:
        """ Create JWT refresh token"""

        expire = datetime.now(UTC) + timedelta(days=settings.refresh_token_expire_days)

        to_encode = {
            "sub":str(subject),
            "ver":ver,
            "jti":str(uuid4()),
            "iss":"https://yourdomain.com",
            "iat":datetime.now(UTC),
            "exp":expire,
        }

        encode_jwt = jwt.encode(
            to_encode, 
            settings.secret_key.get_secret_value(), 
            algorithm=settings.algorithm.get_secret_value()
        )

        return encode_jwt
    

    def decode_token(token:str) -> dict[str,Any]:
        """ Decode JWT token to verify it"""
        payload = jwt.decode(token, settings.secret_key, algorithms=settings.algorithm)
        if not payload:
            raise ValueError("Invalid token!")
            
        return payload