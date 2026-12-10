from pydantic import BaseModel, EmailStr, Field, SecretStr


class LoginRequest(BaseModel):
    email: EmailStr
    password: SecretStr = Field(min_length=1, max_length=256)


class RefreshRequest(BaseModel):
    refresh_token: str = Field(min_length=32, max_length=256)


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class MemberLoginRequest(BaseModel):
    mobile: str = Field(min_length=7, max_length=24)
    password: str = Field(min_length=1, max_length=256)


class MemberRegisterRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=160)
    mobile: str = Field(min_length=7, max_length=24)
    password: str = Field(min_length=4, max_length=256)
    confirm_password: str = Field(min_length=4, max_length=256)
    gender: str = Field(default="Bride", max_length=32)
    profile_created_by: str = Field(default="Self", max_length=40)
    religion: str | None = Field(default="Hindu", max_length=80)
    caste: str | None = Field(default=None, max_length=100)
    district: str | None = Field(default=None, max_length=100)
    age: int | None = Field(default=None, ge=18, le=100)
