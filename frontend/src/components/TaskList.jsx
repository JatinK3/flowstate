import React, { useEffect, useState } from 'react';
import { getTasks, deleteTask, updateTask, activateTask, completeTask, archiveTask } from '../api';
import { Trash2, Edit, CheckCircle, Archive, ClipboardList, Play } from 'lucide-react';
import toast from 'react-hot-toast';

const TaskList = ({ onEdit }) => {
    const [tasks, setTasks] = useState([]);

    const fetchTasks = async () => {
        try {
            const data = await getTasks();
            setTasks(data);
        } catch (error) {
            console.error('Error fetching tasks:', error);
        }
    };

    useEffect(() => {
        fetchTasks();
    }, []);

    const handleDelete = async (id) => {
        if (window.confirm('Are you sure you want to delete this task?')) {
            try {
                await deleteTask(id);
                fetchTasks();
            } catch (error) {
                console.error('Error deleting task:', error);
            }
        }
    };

    const handleStatusChange = async (task, newStatus) => {
        try {
            if (newStatus === 'active') {
                await activateTask(task.id);
            } else if (newStatus === 'completed') {
                await completeTask(task.id);
            } else if (newStatus === 'archived') {
                await archiveTask(task.id);
            }
            toast.success(`Task moved to ${newStatus}`);
            fetchTasks();
        } catch (error) {
            console.error(`Error updating task status:`, error);
            toast.error("Failed to update task status");
        }
    };

    const statusIcons = {
        draft: <ClipboardList size={16} />,
        active: <CheckCircle size={16} className="text-blue" />,
        completed: <CheckCircle size={16} className="text-green" />,
        archived: <Archive size={16} className="text-gray" />
    };

    const statusColors = {
        draft: 'bg-gray-100 text-gray-800',
        active: 'bg-blue-100 text-blue-800',
        completed: 'bg-green-100 text-green-800',
        archived: 'bg-yellow-100 text-yellow-800'
    };

    const truncateDescription = (text) => {
        if (!text) return '';
        if (text.length > 150) {
            return text.substring(0, 150) + '...';
        }
        return text;
    };

    return (
        <div className="task-list">
            {tasks.length === 0 ? (
                <p className="no-tasks">No tasks found. Create one above!</p>
            ) : (
                <div className="grid">
                    {tasks.map(task => (
                        <div key={task.id} className="task-card">
                            <div className="task-header">
                                <h3>{task.title}</h3>
                                <span className={`status-badge ${statusColors[task.status] || ''}`}>
                                    {statusIcons[task.status]} {task.status}
                                </span>
                            </div>
                            <p className="task-desc" title={task.description}>{truncateDescription(task.description)}</p>
                            <div className="task-footer">
                                <span className="date">Updated: {new Date(task.updated_at).toLocaleDateString()}</span>
                                <div className="actions">
                                    {task.status === 'draft' && (
                                        <button onClick={() => handleStatusChange(task, 'active')} className="btn-icon active" title="Activate Task">
                                            <Play size={18} />
                                        </button>
                                    )}
                                    {task.status === 'active' && (
                                        <button onClick={() => handleStatusChange(task, 'completed')} className="btn-icon complete" title="Mark as Completed">
                                            <CheckCircle size={18} />
                                        </button>
                                    )}
                                    {task.status === 'completed' && (
                                        <button onClick={() => handleStatusChange(task, 'archived')} className="btn-icon archive" title="Archive Task">
                                            <Archive size={18} />
                                        </button>
                                    )}

                                    {task.status !== 'archived' && task.status !== 'active' &&(
                                        <button onClick={() => onEdit(task)} className="btn-icon" title="Edit Task">
                                            <Edit size={18} />
                                        </button>
                                    )}
                                    {(task.status !== 'archived') && (task.status !== 'active') && (
                                        <button onClick={() => handleDelete(task.id)} className="btn-icon delete">
                                            <Trash2 size={18} />
                                        </button>
                                    )}
                                </div>
                            </div>
                        </div>
                    ))}
                </div>
            )}
        </div>
    );
};

export default TaskList;
