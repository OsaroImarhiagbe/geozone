# exceptions.py (Pure Python, zero FastAPI dependencies)
class AppError(ValueError):
    """Base error for your app. Inherits from ValueError for compatibility."""
    pass

class NotFoundError(AppError):
    pass

class InvalidFormatError(AppError):
    pass

class UnauthorizedError(AppError):
    pass

class InvalidError(AppError):
    pass

class ItemExistsError(AppError):
    pass

class ForbiddenError(AppError):
    pass

class AnalysisNotFoundError(AppError):
    pass

class AnalysisValidationError(AppError):
    pass

class UserExistsError(AppError):
    pass