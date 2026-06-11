from pydantic import BaseModel
from typing import Any, List, TypeVar, Generic, Optional

T = TypeVar('T')


class APIResponse(BaseModel):
    """统一 API 响应格式"""
    code: int = 200
    message: str = "success"
    data: Any = None

    @classmethod
    def success(cls, data: Any = None, message: str = "success"):
        """构建成功响应"""
        return cls(code=200, message=message, data=data)

    @classmethod
    def error(cls, message: str, code: int = 400):
        """构建错误响应"""
        return cls(code=code, message=message, data=None)


class PaginatedData(BaseModel):
    """分页数据包装"""
    items: List[Any]
    total: int
    page: int
    page_size: int
