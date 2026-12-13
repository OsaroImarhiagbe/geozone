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
    UserExistsError,
    ItemExistsError,
    UnauthorizedError,
    NotFoundError,
    ForbiddenError,
)

import structlog
from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import uuid4

import jwt
from pwdlib import PasswordHash

from app.core.config import settings

logger = structlog.get_logger(__name__)

class AuthService:
    """ Serivce handles the authentication and autherization within the backend application"""
    
    def __init__(self, repo:AuthRepository, cache:AuthRedisRepository,token=settings.access_token_expire_minutes):
        self._password_hash = PasswordHash.recommended()
        self._repo = repo
        self._cache = cache
        self._token_expire_minutes = token
        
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
        # Step 1: verify if user with email already exists in database
        exisiting_user = await self._repo.grab_user_by_email(email=request.email)
        if exisiting_user:
            logger.warning(f"Auth Service: user with email:{request.email} already exits ")
            raise UserExistsError(f"user with email:{request.email} alreay exists")
        # step 2: if user with the email does not exists we will hashed user password.
        hashed_password = self._generate_hashed_password(request.password.get_secret_value())

        # step 3: create the user within the db,.
        new_user = await self._repo.create_user(request,hashed_password)
        logger.info(f"user with id:{new_user.id} has been created")
        #step 4: create the access token expiry in minutes
        access_token_expires = timedelta(minutes=settings.access_token_expire_minutes) #ex. 15 minutes
        # step 5: create the access token for the new user
        access_token = self._create_access_token(
            subject=new_user.id,
            role=new_user.role,
            email_verified=new_user.email_verified,
            expires_delta=access_token_expires
        )
        # step 6: create the refresh token
        version = 1
        refresh_token = self._create_refresh_token(subject=new_user.user_id,ver=version) # id coming from database
        # step 7: return full auth response back to the client
        return AuthResponse(
            status=status.HTTP_200_OK,
            error="",
            data=AuthUser(
                access_token=access_token,
                refresh_token=refresh_token,
                user= UserAuthenticationData(
                    user_id=new_user.user_id,
                    email=new_user.email
                )
            )
        )

    async def logout_user(self,request:Request):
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
        # step 1: extract refresh token from request cookie, if refresh token is none raise forbidden error.
        refresh_token_cookie = request.cookies.get("refresh_token")
        if refresh_token_cookie is  None:
            logger.error("Auth Service: no refresh token in the request cookie")
            raise ForbiddenError('Invalid refresh token')

        # step 2 if we have a refresh token we will verify token signature
        token_verified = self._decode_token(refresh_token_cookie)
        if not token_verified:
            logger.error("Auth Service: Token is not verified, invalid token")
            raise InvalidError("Invalid token verification")
        # step 3: extract sub, ver and jti from claim
        sub = token_verified.get('sub')
        ver = int(token_verified.get('ver',0))
        jti = token_verified.get('jti')
        # step 4: check jwt claims
        if not all([sub, ver, jti]):
            raise UnauthorizedError("Invalid Token Claims")
        # step 3: fetch jti and check if jti exists in redis
        jti_results = await self._cache.is_jti_revoked(jti=jti,user_id=sub)
        if jti_results:
            raise ItemExistsError('jti is revoked')
        # step 4: Get token version from redis
        ver_results = await self._cache.token_versioned_check(user_id=sub)
        # step 5: if version doesn't equal the version in redis raise 401 error
        if ver != ver_results:
            logger.info("Version mismatch for token")
            raise UnauthorizedError("version missmatch with token")
        
        # step 6: get remaining ttl
        exp = datetime.fromtimestamp(token_verified['exp'], tz=timezone.utc)
        remaining_ttl = exp - datetime.now(tz=timezone.utc)
        # step 7: Burn old token if the version matches
        await self._cache.save_refresh_token_jti(jti=jti,expires_in=remaining_ttl)
        # step 8: increment version so old tokens with the old ver are invalid
        new_ver = ver + 1
        await self._cache.save_refresh_token_version(user_id=sub, ver=new_ver, expires_in=remaining_ttl)
        # step 9:create new refresh token with the incremented version
        # if token has not been revoked we will issue a new access and refresh token
        access_token_expires = timedelta(minutes=settings.access_token_expire_minutes)
        # generate the access token
        access_token = self._create_access_token(
            subject=sub,  # from verified token, not request body
            roles=token_verified.get('roles'),  # from verified token
            email_verified=token_verified.get('email_verified', ''),
            expires_delta=access_token_expires
        )

        new_refresh_token = self._create_refresh_token(subject=sub,ver=new_ver)

        return RefreshResponse(
            access_token=access_token,
            new_refresh_token=new_refresh_token
        )
             


    # --------------------------------------------------------------------------
    # Helper Functions
    # --------------------------------------------------------------------------
    def _verify_password(self,plain_password:str, hash_password:str) -> bool:
        """ Verifying plain password against hashed password"""
        return self.__pwd_context.verify(plain_password, hash_password)
    

    def _generate_hashed_password(self,password:str) -> str:
        """
            Creates a hashed password for the user.
        
                Args:
                    password: String type.
                    
                Returns:
                    A string that is hashed password
                Raises:
                    None
        """
        return self._password_hash.hash(password)

    def _create_access_token(self,subject: str,role:str,email_verified:bool,expires_delta: timedelta | None = None) -> str:
        """
                Creates an access token for the user.
                    Args:
                        subject: String type.
                        role: string type
                        email_verified: bool type
                        expires_delta: timedelta
                        
                    Returns:
                        A string that is an access token
                    Raises:
                        None
            """
        # step 1: check to see if we already have an expired time
        if expires_delta:
            expire = datetime.now(UTC) + expires_delta
        else:
            expire = datetime.now(UTC) + timedelta(minutes=settings.access_token_expire_minutes)
        # step 2: create payload that would be encrypted
        to_encode = {
            "sub":str(subject),
            "email_verified":email_verified,
            "iss":"https://yourdomain.com", # We will figure out how to add the iss later and aud
            "role":role,
            "iat":datetime.now(UTC),
            "exp":expire,
        }
        # step 3: Encode the payload, secret value and algorithm
        encode_jwt = jwt.encode(
            to_encode,
            settings.secret_key.get_secret_value(), 
            algorithm=settings.algorithm.get_secret_value()
        )
        # step 4: return encoded jwt
        return encode_jwt

    def _create_refresh_token(self,subject:str,ver:int) -> str:
        """
            Creates a refresh token for the user.
                Args:
                    subject: string type.
                    ver: int
                    
                Returns:
                    A string that is an refresh token
                Raises:
                    None
        """
        # step 1: get the expire time for the refresh token
        expire = datetime.now(UTC) + timedelta(days=settings.refresh_token_expire_days)
        # step 2: create paylod to be encrypted
        to_encode = {
            "sub":str(subject),
            "ver":ver,
            "jti":str(uuid4()),
            "iss":"https://yourdomain.com",
            "iat":datetime.now(UTC),
            "exp":expire,
        }
        # step 3: encode the payload, secret value and algorithm.
        encode_jwt = jwt.encode(
            to_encode, 
            settings.secret_key.get_secret_value(), 
            algorithm=settings.algorithm.get_secret_value()
        )
        # step 4: return encode refresh token
        return encode_jwt
    

    def _decode_token(token:str) -> dict[str,Any]:
        """ Decode JWT token to verify it"""
        payload = jwt.decode(token, settings.secret_key, algorithms=settings.algorithm)  
        return payload