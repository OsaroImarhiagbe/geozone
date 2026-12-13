from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.service.auth_service.schemas.auth_schema import RegisterRequest

from pydantic import EmailStr

class AuthRepository:
    """
    Auth Service Data Acces Layer
    """
    def __init__(self,db:AsyncSession):
        self._db = db
    
    async def grab_user_by_email(self,email:EmailStr) -> str:
        """ 
        Data Layer: function will check auth_credentials table for user by email
        """

        ## Look into what would happened if query based of email( like if email has an index)

        sql = text("""
                    SELECT
                        email
                    FROM users
                    WHERE email = :email
                """)
        params = {"email":email}
        result = await self._db.execute(sql, params)
        user = result.scalar_one_or_none()
        return user
    
    async def create_user(self, request:RegisterRequest, hashed_password: str):
        """
        Data Layer:

        Function used to insert data into user_profiles table upon user creation.
        Raises:
            ValueError: if the email already exists
            RuntimeError: if a database or unexpected error occurs
        """

        sql = text("""
                INSERT INTO users (email, firstName, lastName, hashed_password)
                VALUES (:email, :firstName, :lastName, :hashed_password)
                ON CONFLICT (email) DO NOTHING
                RETURNING id, email,email_verified,role
            """)

        params = {"email":request.email, "firstName":request.firstName, "lastName": request.lastName,"hashed_password":hashed_password}
        new_user = await self._db.execute(sql,params)
        await self._db.commit()               
        return new_user
