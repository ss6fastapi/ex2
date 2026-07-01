from fastapi import FastAPI, HTTPException, status, Query
from pydantic import BaseModel
from typing import Optional, List

app = FastAPI()

students = [
    {"id": 1, "code": "SV001", "name": "Nguyen Van A", "email": "a@gmail.com", "age": 20},
    {"id": 2, "code": "SV002", "name": "Tran Thi B", "email": "b@gmail.com", "age": 22},
    {"id": 3, "code": "SV003", "name": "Le Van C", "email": "c@gmail.com", "age": 18}
]


class StudentCreate(BaseModel):
    code: str
    name: str
    email: str
    age: int


class StudentUpdate(BaseModel):
    code: str
    name: str
    email: str
    age: int


@app.post("/students", status_code=status.HTTP_201_CREATED)
def create_student(student: StudentCreate):
    # Validate name not empty
    if not student.name or not student.name.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Name cannot be empty."
        )

    # Validate email not empty
    if not student.email or not student.email.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email cannot be empty."
        )

    # Validate age must be greater than 0
    if student.age <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Age must be greater than 0."
        )

    # Validate student code unique check
    for item in students:
        if item["code"] == student.code:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Student code already exists."
            )

    new_id = max(s["id"] for s in students) + 1 if students else 1
    new_student = {
        "id": new_id,
        "code": student.code.strip(),
        "name": student.name.strip(),
        "email": student.email.strip(),
        "age": student.age
    }

    students.append(new_student)

    return {
        "message": "Create student successfully",
        "data": new_student
    }


@app.get("/students")
def get_students(
    keyword: Optional[str] = Query(None),
    min_age: Optional[int] = Query(None),
    max_age: Optional[int] = Query(None)
):
    filtered_students = students.copy()

    if keyword is not None:
        kw = keyword.strip().lower()
        filtered_students = [
            s for s in filtered_students
            if kw in s["name"].lower() or kw in s["code"].lower() or kw in s["email"].lower()
        ]

    if min_age is not None:
        filtered_students = [s for s in filtered_students if s["age"] >= min_age]

    if max_age is not None:
        filtered_students = [s for s in filtered_students if s["age"] <= max_age]

    return filtered_students


@app.get("/students/{student_id}")
def get_student(student_id: int):
    for item in students:
        if item["id"] == student_id:
            return item

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Student not found"
    )


@app.put("/students/{student_id}")
def update_student(student_id: int, student: StudentUpdate):
    # Find student
    found_student = None
    for item in students:
        if item["id"] == student_id:
            found_student = item
            break

    if not found_student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found"
        )

    # Validate name not empty
    if not student.name or not student.name.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Name cannot be empty."
        )

    # Validate email not empty
    if not student.email or not student.email.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email cannot be empty."
        )

    # Validate age must be greater than 0
    if student.age <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Age must be greater than 0."
        )

    # Validate code must be unique (excluding own ID)
    for item in students:
        if item["code"] == student.code and item["id"] != student_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Student code already exists."
            )

    found_student["code"] = student.code.strip()
    found_student["name"] = student.name.strip()
    found_student["email"] = student.email.strip()
    found_student["age"] = student.age

    return {
        "message": "Update student successfully",
        "data": found_student
    }


@app.delete("/students/{student_id}")
def delete_student(student_id: int):
    for i, item in enumerate(students):
        if item["id"] == student_id:
            removed_student = students.pop(i)
            return {
                "message": "Delete student successfully",
                "data": removed_student
            }

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Student not found"
    )
