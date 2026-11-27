from sqlalchemy import Integer, Text, REAL, ForeignKey
from sqlalchemy import CheckConstraint, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from database import Base

class User(Base):
    __tablename__ = "users"

    user_id : Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )

    name : Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

class Workout(Base):
    __tablename__ = "workouts"

    __table_args__ = (
        CheckConstraint("typeof(set_number)= 'integer' and set_number >= 1"),
        CheckConstraint("weight_kg > 0 and weight_kg <= 250 "),
        CheckConstraint("typeof(reps)= 'integer' and reps >0 and reps < 100"),
        UniqueConstraint("user_id", "training_date", "exercise", "set_number")
    )

    workout_id : Mapped[int] = mapped_column(
        Integer,
        primary_key= True
    )

    user_id : Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.user_id",ondelete="CASCADE"),
        nullable=False,
    )

    exercise : Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    set_number : Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    weight_kg : Mapped[float] = mapped_column(
        REAL,
        nullable=False,
    )

    reps : Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    training_date : Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    created_at : Mapped[str] =mapped_column(
        Text,
        nullable=False
    )
