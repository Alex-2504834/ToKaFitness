from sqlmodel import Field, SQLModel


class AccessibilitySettings(SQLModel, table=True):
    user_id: int = Field(primary_key=True, foreign_key="users.id")
    text_size: str = "normal"
    high_contrast: bool = False
    reduced_motion: bool = False
