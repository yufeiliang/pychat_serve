from pydantic import BaseModel


class UserCreateRequest(BaseModel):

    username: str

    password: str


class UserResponse(BaseModel):

    id: int

    username: str
