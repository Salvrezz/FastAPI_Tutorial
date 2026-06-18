from fastapi import FastAPI
from typing import Optional
from pydantic import BaseModel

app = FastAPI()

@app.get("/")
def read_root():
    return {"Message": "Hello World"}

@app.get("/greet")
def greet():
    return {"Message": "Hello IKE"}

@app.get("/greet/{name}")
def greet_name(name: str, age: Optional[int] = None):
    if age is not None:
        return {"Message": f"Hello {name}, you are {age} years old!"}
    return {"Message": f"Hello {name}, I don't know your age."}

class Student(BaseModel):
    name: str
    age: int
    roll: int

@app.post("/create_student")
def create_student(student: Student):
    return {
        "name": student.name,
        "age": student.age,
        "roll": student.roll
    }