from fastapi import APIRouter

from app.core.redis import redis_client

router = APIRouter(
    prefix="/redis",
    tags=["Redis"]
)


@router.get("/test")
def test_redis():

    redis_client.set(
        "hello",
        "world"
    )

    value = redis_client.get("hello")

    return {
        "code": 200,
        "msg": "success",
        "data": value
    }
