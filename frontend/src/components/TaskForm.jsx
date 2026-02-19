import React, { useState, useEffect } from 'react';
import { createTask, updateTask } from '../api';

const TaskForm = ({ task, onSuccess, onCancel }) => {
    const [title, setTitle] = useState('');
    const [description, setDescription] = useState('');
    const [status, setStatus] = useState('draft');

    useEffect(() => {
        if (task) {
            setTitle(task.title);
            setDescription(task.description);
            setStatus(task.status);
        } else {
            setTitle('');
            setDescription('');
            setStatus('draft');
        }
    }, [task]);

    const handleSubmit = async (e) => {
        e.preventDefault();
        const data = { title, description, status };
        try {
            if (task) {
                await updateTask(task.id, data);
            } else {
                await createTask(data);
            }
            onSuccess();
        } catch (error) {
            console.error('Error saving task:', error);
            alert('Failed to save task');
        }
    };

    return (
        <div className="task-form-container">
            <h2>{task ? 'Edit Task' : 'New Task'}</h2>
            <form onSubmit={handleSubmit}>
                <div className="form-group">
                    <label>Title</label>
                    <input
                        type="text"
                        value={title}
                        onChange={(e) => setTitle(e.target.value)}
                        required
                    />
                </div>
                <div className="form-group">
                    <label>Description</label>
                    <textarea
                        value={description}
                        onChange={(e) => setDescription(e.target.value)}
                        required
                    />
                </div>
                {task && (
                    <div className="form-group">
                        <label>Status</label>
                        <select value={status} onChange={(e) => setStatus(e.target.value)}>
                            <option value="draft">Draft</option>
                            <option value="active">Active</option>
                            <option value="completed">Completed</option>
                            <option value="archived">Archived</option>
                        </select>
                    </div>
                )}
                <div className="form-actions">
                    <button type="submit" className="btn-primary">Save</button>
                    <button type="button" onClick={onCancel} className="btn-secondary">Cancel</button>
                </div>
            </form>
        </div>
    );
};

export default TaskForm;
