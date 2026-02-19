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
        // Status is managed via specific actions, not this form
        const data = { title, description };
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
                <div className="form-actions">
                    <button type="submit" className="btn-primary">Save</button>
                    <button type="button" onClick={onCancel} className="btn-secondary">Cancel</button>
                </div>
            </form>
        </div>
    );
};

export default TaskForm;
