from pydantic import BaseModel, ConfigDict, Field

from typing import Annotated #Annotated[資料型別, 額外資訊]

class WorkoutCreate(BaseModel):
    model_config=ConfigDict(strict= True)

    exercise: str
    set_number: int
    weight_kg: int | float
    reps: int
    training_date: str

class WorkoutResponse(BaseModel):
    model_config=ConfigDict(strict= True)

    workout_id: int
    user_id: int
    exercise: str
    set_number: int
    weight_kg: float
    reps: int
    training_date: str
    created_at: str

class WorkoutUpdate(BaseModel):
    model_config=ConfigDict(strict= True, extra= "forbid")

    weight_kg: int | float
    reps: int

class CoachRequest(BaseModel):
    model_config=ConfigDict(
        strict=True,
        extra="forbid",
        str_strip_whitespace=True #先移除前後空白，再透過 min_length=1 拒絕空字串
    )
    question: str = Field(min_length=1, max_length=500)
    exercise: str = Field(min_length=1, max_length=50)
    training_date: str = Field(min_length=1)
    compare_date:str | None = Field(default= None, min_length=1)

class CoachResponse(BaseModel):
    model_config=ConfigDict(
        strict=True,    
        extra="forbid",
        str_strip_whitespace=True
    )
    answer: str= Field(min_length=1)

    data_sufficient: bool

    change_percent:float | None

    source_workout_ids:list[int]
