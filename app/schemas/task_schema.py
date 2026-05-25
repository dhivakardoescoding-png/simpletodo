from pydantic import BaseModel,Field,validator

class TaskResponse(BaseModel):
    id: int
    title : str
    done : bool

    class Config :
        orm_mode = True

class TaskCreate(BaseModel):
    title : str = Field(min_length=1,max_length=100)

    @validator("title")
    def validate_title(cls,v):
        v = v.strip()
        if not v :
            raise ValueError("title cannot be empty")
        return v 
