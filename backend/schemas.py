from typing import Literal

from pydantic import BaseModel, Field

class UserLogin(BaseModel):
    email: str
    password: str

class UserCreate(BaseModel):
    email: str
    password: str = Field(min_length=8, max_length=128)
    display_name: str | None = Field(default=None, max_length=100)


class UserProfileUpdate(BaseModel):
    display_name: str = Field(min_length=1, max_length=100)


class PasswordChange(BaseModel):
    current_password: str = Field(min_length=1, max_length=128)
    new_password: str = Field(min_length=8, max_length=128)


class UserResponse(BaseModel):
    id: int
    email: str
    display_name: str | None

    model_config = {"from_attributes": True}


class ReportResponse(BaseModel):
    id: int
    name: str
    type: str
    file_size: str
    records: int
    valid_records: int
    duplicates: int
    quality: float
    details: dict = Field(default_factory=dict)
    status: str
    processed: str
    processed_at: str | None
    uploaded: str


class MissingValuesConfig(BaseModel):
    enabled: bool = False
    columns: list[str] | None = None
    numeric_strategy: Literal[
        "mean", "median", "mode", "forward_fill", "backward_fill", "drop_rows"
    ] = "median"
    categorical_strategy: Literal[
        "mode", "unknown", "forward_fill", "backward_fill", "drop_rows"
    ] = "mode"


class DuplicatesConfig(BaseModel):
    enabled: bool = False
    keep: Literal["first", "last"] = "first"


class OutliersConfig(BaseModel):
    enabled: bool = False
    columns: list[str] | None = None
    method: Literal["iqr"] = "iqr"
    action: Literal["keep", "remove", "cap"] = "keep"
    multiplier: float = Field(default=1.5, gt=0)


class PreprocessingConfig(BaseModel):
    missing_values: MissingValuesConfig = Field(default_factory=MissingValuesConfig)
    duplicates: DuplicatesConfig = Field(default_factory=DuplicatesConfig)
    outliers: OutliersConfig = Field(default_factory=OutliersConfig)
