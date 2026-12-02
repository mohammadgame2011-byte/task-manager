from pydantic import BaseModel, Field


class UserCreate(BaseModel):
    username: str = Field(
        min_length=3,
        max_length=50,
        pattern=r"^[a-zA-Z0-9_.-]+$"
    )

    password: str = Field(
        min_length=8,
        max_length=128
    )


class UserOut(BaseModel):
    id: int
    username: str


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    done: bool = False


class TaskUpdate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    done: bool


class TaskOut(BaseModel):
    id: int
    title: str
    done: bool
