from models.task_model import Task, TaskStatus, IST
from database.db import db
from datetime import datetime
from sqlalchemy.exc import SQLAlchemyError

class TaskService:
    @staticmethod
    def create_task(data):
        if Task.query.filter_by(title=data.title).first():
             raise ValueError(f'Task with title "{data.title}" already exists')
        
        new_task = Task(
            title=data.title,
            description=data.description,
            status=TaskStatus.draft 
        )
        if data.id:
            new_task.id = data.id # generally auto-increment, but payload allows it
            if db.session.get(Task, data.id):
                raise ValueError(f'Task {data.id} already exists')

        db.session.add(new_task)
        db.session.commit()
        return new_task

    @staticmethod
    def update_task(task_id, data):
        task = db.session.get(Task, task_id)
        if not task:
            return None, "Task not found"
        
        if task.status == TaskStatus.archived:
             raise ValueError('Task cannot be updated in its current status')

        if data.title:
            task.title = data.title
        if data.description:
            task.description = data.description
            
        task.updated_at = datetime.now(IST)
        db.session.commit()
        return task, None

    @staticmethod
    def activate_task(task_id):
        task = db.session.get(Task, task_id)
        if not task:
            return None, "Task not found"
            
        if task.status != TaskStatus.draft:
             raise ValueError(f'Invalid transition: {task.status.value} -> active')
             
        task.status = TaskStatus.active
        task.updated_at = datetime.now(IST)
        db.session.commit()
        return task, None

    @staticmethod
    def complete_task(task_id):
        task = db.session.get(Task, task_id)
        if not task:
            return None, "Task not found"
            
        if task.status != TaskStatus.active:
             raise ValueError(f'Invalid transition: {task.status.value} -> completed')
             
        task.status = TaskStatus.completed
        task.completed_at = datetime.now(IST)
        task.updated_at = datetime.now(IST)
        db.session.commit()
        return task, None

    @staticmethod
    def archive_task(task_id):
        task = db.session.get(Task, task_id)
        if not task:
            return None, "Task not found"
            
        if task.status != TaskStatus.completed:
             raise ValueError(f'Invalid transition: {task.status.value} -> archived')
             
        task.status = TaskStatus.archived
        task.updated_at = datetime.now(IST)
        db.session.commit()
        return task, None

    @staticmethod
    def get_all_tasks():
        return Task.query.all()

    @staticmethod
    def get_task_by_id(task_id):
        return db.session.get(Task, task_id)

    @staticmethod
    def delete_task(task_id):
        task = db.session.get(Task, task_id)
        if not task:
            return "Task not found"
        
        if task.status == TaskStatus.active:
            raise ValueError("Cannot delete active task")

        db.session.delete(task)
        db.session.commit()
        return None
