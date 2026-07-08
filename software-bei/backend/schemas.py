import re
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, field_validator


class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=20)
    password: str = Field(..., min_length=6, max_length=20)
    role: str = Field(..., pattern="^(student|teacher|admin)$")
    email: str = ""
    studentId: str = ""
    emailCode: str = ""

    @field_validator("password")
    @classmethod
    def validate_password(cls, v):
        if not re.search(r"[a-zA-Z]", v):
            raise ValueError("密码必须包含英文字母")
        if not re.search(r"\d", v):
            raise ValueError("密码必须包含阿拉伯数字")
        return v


class LoginRequest(BaseModel):
    username: str
    password: str
    role: str = "student"


class UserResponse(BaseModel):
    id: str
    username: str
    role: str
    email: str
    studentId: str = ""
    createdAt: str = ""

    model_config = {"from_attributes": True}


class SubmissionResponse(BaseModel):
    id: int
    fileName: str
    projectId: Optional[int] = None
    studentName: str = ""
    uploadTime: str = ""

    model_config = {"from_attributes": True}


class EvaluateRequest(BaseModel):
    submission_id: int
    criteria: dict


class EvaluateResponse(BaseModel):
    code_quality: int
    doc_standard: int
    func_achieve: int
    logic_design: int = 0
    innovation: int = 0
    total_score: float
    feedback: str
    vulnerabilities: list = []
    ai_score: float = 0
    ai_factors: list = []
    complexity: int = 0
    ai_enabled: bool = False


class TeacherScoreRequest(BaseModel):
    submission_id: int
    innovation: int = 0
    teamwork: int = 0
    completeness: int = 0
    manual: int = 0
    comment: str = ""


class ProjectRequest(BaseModel):
    name: str
    description: str = ""


class ProjectResponse(BaseModel):
    id: int
    name: str
    description: str = ""

    model_config = {"from_attributes": True}


class UpdateUserRequest(BaseModel):
    password: Optional[str] = None
    role: Optional[str] = None
    email: Optional[str] = None
    studentId: Optional[str] = None
    phone: Optional[str] = None
    gender: Optional[str] = None
    bio: Optional[str] = None


class ChangePasswordRequest(BaseModel):
    old_password: str
    new_password: str


class SystemConfigResponse(BaseModel):
    systemName: str = "实训教学评价系统"
    version: str = "1.0.0"
    allowRegister: bool = True
    allowUpload: bool = True
    maxFileSize: int = 50
    announcement: str = ""


class SystemConfigUpdateRequest(BaseModel):
    systemName: Optional[str] = None
    allowRegister: Optional[bool] = None
    allowUpload: Optional[bool] = None
    maxFileSize: Optional[int] = None
    announcement: Optional[str] = None
