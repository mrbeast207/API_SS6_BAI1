from fastapi import FastAPI, HTTPException, Query, status
from pydantic import BaseModel, Field
from typing import Optional, List

app = FastAPI()

courses = [
    {"id": 1, "code": "PY101", "name": "Python Basic", "duration": 30, "fee": 3000000},
    {"id": 2, "code": "API101", "name": "FastAPI Basic", "duration": 24, "fee": 2500000},
    {"id": 3, "code": "JV101", "name": "Java Basic", "duration": 40, "fee": 4000000}
]

class CourseCreate(BaseModel):
    code: str = Field(..., min_length=1, description="Mã khóa học không được để trống")
    name: str = Field(..., min_length=1, description="Tên khóa học không được để trống")
    duration: int = Field(..., gt=0, description="Thời lượng phải lớn hơn 0")
    fee: int = Field(..., ge=0, description="Học phí phải lớn hơn hoặc bằng 0")

class CourseUpdate(BaseModel):
    code: str = Field(..., min_length=1)
    name: str = Field(..., min_length=1)
    duration: int = Field(..., gt=0)
    fee: int = Field(..., ge=0)

class CourseResponse(BaseModel):
    id: int
    code: str
    name: str
    duration: int
    fee: int

@app.get("/courses", response_model=List[CourseResponse])
def get_courses(
    keyword: Optional[str] = Query(None, description="Tìm theo name hoặc code"),
    min_fee: Optional[int] = Query(None, ge=0, description="Học phí tối thiểu"),
    max_fee: Optional[int] = Query(None, ge=0, description="Học phí tối đa")
):
    filtered_courses = courses
    
    if keyword:
        keyword_lower = keyword.lower()
        filtered_courses = [
            c for c in filtered_courses 
            if keyword_lower in c["name"].lower() or keyword_lower in c["code"].lower()
        ]
        
    if min_fee is not None:
        filtered_courses = [c for c in filtered_courses if c["fee"] >= min_fee]
        
    if max_fee is not None:
        filtered_courses = [c for c in filtered_courses if c["fee"] <= max_fee]
        
    return filtered_courses


@app.get("/courses/{course_id}", response_model=CourseResponse)
def get_course_detail(course_id: int):
    for course in courses:
        if course["id"] == course_id:
            return course
    raise HTTPException(status_code=404, detail="Course not found")


@app.post("/courses", response_model=CourseResponse, status_code=status.HTTP_201_CREATED)
def create_course(course_data: CourseCreate):
    for course in courses:
        if course["code"] == course_data.code:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, 
                detail=f"Course code '{course_data.code}' already exists"
            )
            
    new_id = max([c["id"] for c in courses]) + 1 if courses else 1
    
    new_course = {
        "id": new_id,
        "code": course_data.code,
        "name": course_data.name,
        "duration": course_data.duration,
        "fee": course_data.fee
    }
    courses.append(new_course)
    return new_course


@app.put("/courses/{course_id}", response_model=CourseResponse)
def update_course(course_id: int, course_data: CourseUpdate):
    target_course = None
    
    for course in courses:
        if course["id"] == course_id:
            target_course = course
            break
            
    if not target_course:
        raise HTTPException(status_code=404, detail="Course not found")
        
    for course in courses:
        if course["code"] == course_data.code and course["id"] != course_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, 
                detail=f"Course code '{course_data.code}' already exists in another course"
            )
            
    target_course["code"] = course_data.code
    target_course["name"] = course_data.name
    target_course["duration"] = course_data.duration
    target_course["fee"] = course_data.fee
    
    return target_course

#xoa
@app.delete("/courses/{course_id}", status_code=status.HTTP_200_OK)
def delete_course(course_id: int):
    for index, course in enumerate(courses):
        if course["id"] == course_id:
            deleted_course = courses.pop(index)
            return {"message": f"Course '{deleted_course['name']}' deleted successfully"}
            
    raise HTTPException(status_code=404, detail="Course not found")