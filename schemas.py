from pydantic import BaseModel, ConfigDict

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
