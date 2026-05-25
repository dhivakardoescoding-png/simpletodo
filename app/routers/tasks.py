from fastapi import Depends,HTTPException,APIRouter
from sqlalchemy.orm import Session
from app.schemas.task_schema import TaskResponse , TaskCreate
from app.models.task import Task
from app.models.user import User
from app.db.database import get_db
from app.routers.auth import get_current_user
import time
import asyncio

router = APIRouter()

import time
import asyncio


@router.get("/sync")
def sync_test():

    print("sync start")

    for i in range(5):
        print(f"sync {i}")
        time.sleep(1)

    print("sync end")

    return {"message": "sync done"}


@router.get("/async")
async def async_test():

    print("async start")

    for i in range(10):
        print(f"async {i}")
        await asyncio.sleep(1)

    print("async end")

    return {"message": "async done"}

@router.get("/")
def home():
    return{"message":"fast api running"}

@router.get("/tasks",response_model=list[TaskResponse])
def get_tasks(current_user:User = Depends(get_current_user),db:Session = Depends(get_db)):
    
    tasks = db.query(Task).filter(Task.user_id == current_user.id).all()
    
    return tasks

@router.post("/tasks",response_model= TaskResponse,status_code=201)
def create_task(task:TaskCreate,db:Session = Depends(get_db),current_user: User = Depends(get_current_user)):
    new_task = Task(title = task.title,user_id = current_user.id)
    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    return new_task

@router.patch("/tasks/{task_id}")
def task_done(task_id : int,db:Session = Depends(get_db),current_user: User = Depends(get_current_user)):
    task = db.query(Task).filter(Task.id == task_id,Task.user_id == current_user.id).first()
    if not task:
        raise HTTPException(status_code=404,detail="task not found")
    
    task.done = True
    db.commit()
    db.refresh(task)

    return task

@router.delete("/tasks/{task_id}",status_code=204)
def task_delete(task_id: int,db:Session = Depends(get_db),current_user: User = Depends(get_current_user)):
    task = db.query(Task).filter(Task.id == task_id,Task.user_id == current_user.id).first()
    if not task:
        raise HTTPException(status_code=404,detail="task not found")
    db.delete(task)
    db.commit()
