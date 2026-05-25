#services\task_service.py

from models.task import Task

def get_next_id(tasks):
    if not tasks :
        return 1
    return max(t.id for t in tasks) + 1

def add_task(tasks,title):
    task = Task(get_next_id(tasks),title)
    tasks.append(task)

def complete_tasks(tasks,task_id):
    for task in tasks:
        if task.id == task_id:
            task.mark_done()
            return True
    return False
    

def delete_task(tasks,task_id):
    initial_len =  len(tasks)
    tasks[:] = [t for t in tasks if t.id != task_id]
    return len(tasks) < initial_len