from pydantic import BaseModel, Field, field_validator


class UserCreateRequest(BaseModel):

    username: str = Field(min_length=1, max_length=50)

    password: str = Field(min_length=8, max_length=1024)

    @field_validator("username")
    @classmethod
    def normalize_username(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("用户名不能为空")
        return value


class LoginRequest(BaseModel):
    username: str = Field(min_length=1, max_length=50)
    password: str = Field(min_length=1, max_length=1024)

    @field_validator("username")
    @classmethod
    def normalize_username(cls, value: str) -> str:
        return UserCreateRequest.normalize_username(value)


class UserResponse(BaseModel):

    id: int

    username: str
