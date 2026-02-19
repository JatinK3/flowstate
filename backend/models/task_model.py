from database.db import db
from datetime import datetime, timezone, timedelta
import enum

# Define IST timezone as it's used in default values
IST = timezone(timedelta(hours=5, minutes=30))

class TaskStatus(enum.Enum):
    draft = 'draft'
    active = 'active'
    completed = 'completed'
    archived = 'archived'

class Task(db.Model):
    __tablename__ = "tasks"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    title = db.Column(db.String(255), nullable=False, unique=True)
    description = db.Column(db.Text, nullable=False)
    status = db.Column(db.Enum(TaskStatus), nullable=False, default=TaskStatus.draft)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(IST), nullable=False)
    updated_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(IST), onupdate=lambda: datetime.now(IST), nullable=False)
    completed_at = db.Column(db.DateTime(timezone=True), nullable=True)

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'status': self.status.value,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
        }
