import React, { useState, useEffect } from 'react';
import TaskList from './components/TaskList';
import TaskForm from './components/TaskForm';
import { PlusCircle } from 'lucide-react';
import { Toaster } from 'react-hot-toast';
import './index.css';

function App() {
  const [editingTask, setEditingTask] = useState(null);
  const [isFormOpen, setIsFormOpen] = useState(false);
  const [refreshKey, setRefreshKey] = useState(0);

  const handleEdit = (task) => {
    setEditingTask(task);
    setIsFormOpen(true);
  };

  const handleCreate = () => {
    setEditingTask(null);
    setIsFormOpen(true);
  };

  const handleSuccess = () => {
    setIsFormOpen(false);
    setEditingTask(null);
    setRefreshKey(old => old + 1);
  };

  const handleCancel = () => {
    setIsFormOpen(false);
    setEditingTask(null);
  };

  return (
    <div className="app-container">
      <Toaster position="bottom-right" />
      <header className="app-header">
        <h1>FlowState</h1>
        <button className="btn-primary" onClick={handleCreate}>
          <PlusCircle size={20} /> New Task
        </button>
      </header>

      <main className="app-content">
        {isFormOpen ? (
          <TaskForm
            task={editingTask}
            onSuccess={handleSuccess}
            onCancel={handleCancel}
          />
        ) : (
          <TaskList key={refreshKey} onEdit={handleEdit} />
        )}
      </main>
    </div>
  );
}

export default App;
