from fastapi import APIRouter, HTTPException

from app.core.security import create_access_token

router = APIRouter(prefix="/auth", tags=["认证"])


@router.post("/login")
def login(username: str, password: str):

    # ⚠️ 这里先写死，后面接MySQL
    if username != "admin" or password != "123456":
        raise HTTPException(status_code=401, detail="账号或密码错误")

    token = create_access_token(
        data={"sub": username}
    )

    return {
        "code": 200,
        "msg": "success",
        "data": {
            "access_token": token,
            "token_type": "bearer"
        }
    }