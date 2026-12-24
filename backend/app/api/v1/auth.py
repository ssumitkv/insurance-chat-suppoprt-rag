from fastapi import APIRouter, status

from app.api.dependencies import CurrentUser, DBSession
from app.schemas import AuthTokenResponse, LoginRequest, RegisterRequest, UserResponse
from app.services.auth_service import authenticate_user, register_customer

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=AuthTokenResponse)
async def login(payload: LoginRequest, session: DBSession) -> AuthTokenResponse:
    user, token = await authenticate_user(session, payload.email, payload.password)
    return AuthTokenResponse(access_token=token, user=UserResponse.model_validate(user))


@router.post("/register", response_model=AuthTokenResponse, status_code=status.HTTP_201_CREATED)
async def register(payload: RegisterRequest, session: DBSession) -> AuthTokenResponse:
    user, token = await register_customer(
        session, payload.email, payload.password, payload.full_name
    )
    return AuthTokenResponse(access_token=token, user=UserResponse.model_validate(user))


@router.get("/me", response_model=UserResponse)
async def me(user: CurrentUser) -> UserResponse:
    return UserResponse.model_validate(user)
