from pydantic import BaseModel, EmailStr, Field, field_validator


class UserCreate(BaseModel):
    """Validated input for creating a new account."""

    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    name: str = Field(min_length=1, max_length=100)

    @field_validator("password")
    @classmethod
    def password_must_not_be_whitespace(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Password must contain a non-whitespace character.")
        return value

    @field_validator("name")
    @classmethod
    def name_must_not_be_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Name must not be blank.")
        return value


class UserLogin(BaseModel):
    """Validated input for authenticating an existing account."""

    email: EmailStr
    # Keep login compatible with existing passwords while bounding hash work.
    password: str = Field(min_length=1, max_length=128)


class UserResponse(BaseModel):
    """Public account fields; password and password_hash are never exposed."""

    id: int
    email: EmailStr
    name: str

    model_config = {
        "from_attributes": True
    }
