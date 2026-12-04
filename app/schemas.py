from pydantic import BaseModel, EmailStr, Field, field_validator


class StudentCreate(BaseModel):
    """Schema for creating a new student."""

    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    age: int = Field(..., ge=1, le=120)

    @field_validator("name")
    @classmethod
    def name_must_not_be_blank(cls, value: str) -> str:
        """Normalize whitespace and ensure name is not empty."""
        cleaned = " ".join(value.split())
        if not cleaned:
            raise ValueError("Name cannot be blank")
        return cleaned

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: EmailStr) -> str:
        """Normalize email addresses to lowercase for consistent duplicate checks."""
        return str(value).strip().lower()


class StudentResponse(BaseModel):
    """Schema returned for a student record."""

    id: int
    name: str
    email: str
    age: int
