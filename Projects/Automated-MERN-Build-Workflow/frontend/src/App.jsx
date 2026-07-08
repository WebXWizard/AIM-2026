import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Plus, Trash2, CheckCircle2, AlertCircle, Clock, Server, Check } from 'lucide-react';

const API_BASE = '/api';

export default function App() {
  const [tasks, setTasks] = useState([]);
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [status, setStatus] = useState('todo');
  const [apiOnline, setApiOnline] = useState(false);
  const [loading, setLoading] = useState(true);

  // Health check & Fetch initial data
  useEffect(() => {
    const checkApi = async () => {
      try {
        const res = await axios.get(`${API_BASE}/health`);
        if (res.data.status === 'healthy') {
          setApiOnline(true);
        }
      } catch (err) {
        setApiOnline(false);
      }
    };

    const fetchTasks = async () => {
      try {
        const res = await axios.get(`${API_BASE}/tasks`);
        setTasks(res.data);
        setLoading(false);
      } catch (err) {
        console.error('Error fetching tasks:', err);
        setLoading(false);
      }
    };

    checkApi();
    fetchTasks();
    const interval = setInterval(checkApi, 5000); // Check API health every 5s
    return () => clearInterval(interval);
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!title.trim()) return;

    try {
      const res = await axios.post(`${API_BASE}/tasks`, {
        title,
        description,
        status
      });
      setTasks([res.data, ...tasks]);
      setTitle('');
      setDescription('');
      setStatus('todo');
    } catch (err) {
      console.error('Error creating task:', err);
    }
  };

  const handleStatusChange = async (taskId, newStatus) => {
    try {
      const res = await axios.put(`${API_BASE}/tasks/${taskId}`, {
        status: newStatus
      });
      setTasks(tasks.map(t => t._id === taskId ? res.data : t));
    } catch (err) {
      console.error('Error updating task:', err);
    }
  };

  const handleDelete = async (taskId) => {
    try {
      await axios.delete(`${API_BASE}/tasks/${taskId}`);
      setTasks(tasks.filter(t => t._id !== taskId));
    } catch (err) {
      console.error('Error deleting task:', err);
    }
  };

  const columns = [
    { id: 'todo', name: 'To Do', icon: <AlertCircle size={18} className="text-muted" />, color: 'todo' },
    { id: 'in_progress', name: 'In Progress', icon: <Clock size={18} style={{ color: 'var(--color-warning)' }} />, color: 'in_progress' },
    { id: 'completed', name: 'Completed', icon: <CheckCircle2 size={18} style={{ color: 'var(--color-success)' }} />, color: 'completed' }
  ];

  return (
    <div className="container">
      <div className="sys-status">
        <Server size={14} style={{ color: apiOnline ? 'var(--color-success)' : 'var(--color-error)' }} />
        <span>API Status: </span>
        <strong style={{ color: apiOnline ? 'var(--color-success)' : 'var(--color-error)' }}>
          {apiOnline ? 'ONLINE' : 'OFFLINE'}
        </strong>
      </div>

      <header>
        <h1>Control Center</h1>
        <p>Production-Grade Automated Task Management Dashboard</p>
      </header>

      <div className="dashboard-grid">
        {/* Creation Card */}
        <div className="card-glass">
          <h2>
            <Plus size={20} />
            <span>Create Task</span>
          </h2>
          <form onSubmit={handleSubmit}>
            <div className="form-group">
              <label htmlFor="task-title">Task Title</label>
              <input
                id="task-title"
                type="text"
                placeholder="Database replication check..."
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                required
              />
            </div>
            <div className="form-group">
              <label htmlFor="task-desc">Description</label>
              <textarea
                id="task-desc"
                rows="4"
                placeholder="Write automated test scenarios..."
                value={description}
                onChange={(e) => setDescription(e.target.value)}
              />
            </div>
            <div className="form-group">
              <label htmlFor="task-status">Initial Status</label>
              <select
                id="task-status"
                value={status}
                onChange={(e) => setStatus(e.target.value)}
              >
                <option value="todo">To Do</option>
                <option value="in_progress">In Progress</option>
                <option value="completed">Completed</option>
              </select>
            </div>
            <button type="submit" className="btn btn-primary" style={{ width: '100%' }}>
              <Plus size={16} />
              Add Task
            </button>
          </form>
        </div>

        {/* Kanban Board */}
        <div className="kanban-board">
          {columns.map(col => {
            const colTasks = tasks.filter(t => t.status === col.id);
            return (
              <div key={col.id} className="kanban-column">
                <div className="column-header">
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                    {col.icon}
                    <span>{col.name}</span>
                  </div>
                  <span className="column-count">{colTasks.length}</span>
                </div>

                <div className="tasks-list">
                  {loading ? (
                    <div style={{ color: 'var(--color-text-muted)', fontSize: '0.9rem', textAlign: 'center', padding: '2rem 0' }}>
                      Loading data...
                    </div>
                  ) : colTasks.length === 0 ? (
                    <div style={{ color: 'var(--color-text-muted)', fontSize: '0.85rem', textAlign: 'center', border: '1px dashed var(--border-glass)', borderRadius: 'var(--border-radius-md)', padding: '2rem 0' }}>
                      No tasks in this lane
                    </div>
                  ) : (
                    colTasks.map(task => (
                      <div key={task._id} className="task-card">
                        <div className="task-card-header">
                          <span className="task-card-title">{task.title}</span>
                          <button
                            onClick={() => handleDelete(task._id)}
                            className="btn-icon btn-delete"
                            title="Delete Task"
                          >
                            <Trash2 size={15} />
                          </button>
                        </div>
                        {task.description && (
                          <div className="task-card-desc">{task.description}</div>
                        )}
                        <div className="task-card-footer">
                          <div className="status-select-container">
                            <span className={`indicator ${col.color}`}></span>
                            <select
                              value={task.status}
                              onChange={(e) => handleStatusChange(task._id, e.target.value)}
                              className="status-select"
                            >
                              <option value="todo">To Do</option>
                              <option value="in_progress">In Progress</option>
                              <option value="completed">Completed</option>
                            </select>
                          </div>
                        </div>
                      </div>
                    ))
                  )}
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
