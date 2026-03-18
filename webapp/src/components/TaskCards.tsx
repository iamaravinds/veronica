import { useState } from 'react'
import { executeTool } from '../api'
import { IconList, IconPlus, IconCalendar, IconPencil, IconTrash, IconCircle } from './Icons'
import './TaskCards.css'

export interface Task {
  id: number
  title: string
  description?: string | null
  status: string
  priority: string
  due_date?: string | null
  created_at?: string
}

interface TaskCardsProps {
  messageId: string
  tasks: Task[]
  onTasksChange: (messageId: string, tasks: Task[]) => void
}

const PRIORITY_COLORS: Record<string, string> = {
  high: '#ef4444',
  medium: '#eab308',
  low: '#22c55e',
}

export function TaskCards({ messageId, tasks, onTasksChange }: TaskCardsProps) {
  const [editing, setEditing] = useState<Task | null>(null)
  const [adding, setAdding] = useState(false)
  const [loading, setLoading] = useState<string | null>(null)

  const refreshTasks = async () => {
    const res = await executeTool('list_tasks', {}) as { success: boolean; tasks?: Task[] }
    if (res.success && res.tasks) {
      onTasksChange(messageId, res.tasks)
    }
  }

  const handleDelete = async (taskId: number) => {
    if (!confirm('Delete this task?')) return
    setLoading(`delete-${taskId}`)
    try {
      const res = await executeTool('delete_task', { task_id: taskId }) as { success: boolean }
      if (res.success) {
        onTasksChange(messageId, tasks.filter((t) => t.id !== taskId))
      }
    } finally {
      setLoading(null)
    }
  }

  const handleUpdate = async (taskId: number, data: { title?: string; status?: string; priority?: string; description?: string }) => {
    setLoading(`edit-${taskId}`)
    try {
      const res = await executeTool('update_task', { task_id: taskId, ...data }) as { success: boolean }
      if (res.success) {
        const updated = tasks.map((t) =>
          t.id === taskId ? { ...t, ...data } : t
        )
        onTasksChange(messageId, updated)
        setEditing(null)
      }
    } finally {
      setLoading(null)
    }
  }

  const handleCreate = async (data: { title: string; description?: string; priority?: string; due_date?: string }) => {
    setLoading('add')
    try {
      const res = await executeTool('create_task', {
        title: data.title,
        description: data.description || '',
        priority: data.priority || 'medium',
        due_date: data.due_date || undefined,
      }) as { success: boolean; task_id?: number }
      if (res.success) {
        await refreshTasks()
        setAdding(false)
      }
    } finally {
      setLoading(null)
    }
  }

  return (
    <div className="task-cards-wrap">
      <div className="task-cards-header">
        <span className="task-cards-title"><IconList size={16} /> Your tasks</span>
        <button
          type="button"
          className="task-cards-add-btn"
          onClick={() => setAdding(true)}
        >
          <IconPlus size={14} /> Add
        </button>
      </div>
      <div className="task-cards-grid">
        {tasks.map((task) => (
          <div
            key={task.id}
            className={`task-card task-card-priority-${task.priority} ${task.status === 'completed' ? 'task-card-completed' : ''}`}
          >
            {editing?.id === task.id ? (
              <TaskEditForm
                task={task}
                onSave={(data) => handleUpdate(task.id, data)}
                onCancel={() => setEditing(null)}
                loading={loading === `edit-${task.id}`}
              />
            ) : (
              <div className="task-card-row">
                <span className="task-card-dot" style={{ color: PRIORITY_COLORS[task.priority] || '#eab308' }}>
                  <IconCircle size={8} color={PRIORITY_COLORS[task.priority] || '#eab308'} />
                </span>
                <span className="task-card-title">{task.title}</span>
                <span className="task-card-meta">
                  {task.due_date && (
                    <span className="task-card-due"><IconCalendar size={12} /> {task.due_date}</span>
                  )}
                  <select
                    className="task-card-status-select"
                    value={task.status}
                    onChange={(e) => handleUpdate(task.id, { status: e.target.value })}
                    disabled={!!loading}
                    onClick={(e) => e.stopPropagation()}
                  >
                    <option value="pending">Pending</option>
                    <option value="in_progress">In progress</option>
                    <option value="completed">Done</option>
                  </select>
                </span>
                <div className="task-card-actions">
                  <button
                    type="button"
                    className="task-card-btn task-card-edit"
                    onClick={() => setEditing(task)}
                    disabled={!!loading}
                    title="Edit"
                  >
                    <IconPencil size={12} />
                  </button>
                  <button
                    type="button"
                    className="task-card-btn task-card-delete"
                    onClick={() => handleDelete(task.id)}
                    disabled={!!loading}
                    title="Delete"
                  >
                    <IconTrash size={12} />
                  </button>
                </div>
              </div>
            )}
          </div>
        ))}
      </div>
      {adding && (
        <TaskAddForm
          onSave={handleCreate}
          onCancel={() => setAdding(false)}
          loading={loading === 'add'}
        />
      )}
    </div>
  )
}

function TaskEditForm({
  task,
  onSave,
  onCancel,
  loading,
}: {
  task: Task
  onSave: (data: { title?: string; status?: string; priority?: string; description?: string }) => void
  onCancel: () => void
  loading: boolean
}) {
  const [title, setTitle] = useState(task.title)
  const [status, setStatus] = useState(task.status)
  const [priority, setPriority] = useState(task.priority)
  const [description, setDescription] = useState(task.description || '')

  return (
    <form
      className="task-form"
      onSubmit={(e) => {
        e.preventDefault()
        onSave({ title, status, priority, description: description || undefined })
      }}
    >
      <input
        type="text"
        className="task-form-input"
        value={title}
        onChange={(e) => setTitle(e.target.value)}
        placeholder="Title"
        required
      />
      <textarea
        className="task-form-input task-form-textarea"
        value={description}
        onChange={(e) => setDescription(e.target.value)}
        placeholder="Description"
        rows={2}
      />
      <div className="task-form-row">
        <select
          value={status}
          onChange={(e) => setStatus(e.target.value)}
          className="task-form-select"
        >
          <option value="pending">To Do</option>
          <option value="in_progress">In Progress</option>
          <option value="completed">Done</option>
        </select>
        <select
          value={priority}
          onChange={(e) => setPriority(e.target.value)}
          className="task-form-select"
        >
          <option value="low">Low</option>
          <option value="medium">Medium</option>
          <option value="high">High</option>
        </select>
      </div>
      <div className="task-form-actions">
        <button type="button" className="task-card-btn" onClick={onCancel} disabled={loading}>
          Cancel
        </button>
        <button type="submit" className="task-card-btn task-card-edit" disabled={loading || !title.trim()}>
          {loading ? 'Saving…' : 'Save'}
        </button>
      </div>
    </form>
  )
}

function TaskAddForm({
  onSave,
  onCancel,
  loading,
}: {
  onSave: (data: { title: string; description?: string; priority?: string; due_date?: string }) => void
  onCancel: () => void
  loading: boolean
}) {
  const [title, setTitle] = useState('')
  const [description, setDescription] = useState('')
  const [priority, setPriority] = useState('medium')
  const [dueDate, setDueDate] = useState('')

  return (
    <div className="task-modal-backdrop" onClick={onCancel}>
      <div className="task-modal" onClick={(e) => e.stopPropagation()}>
        <h3 className="task-modal-title">Add task</h3>
        <form
          className="task-form"
          onSubmit={(e) => {
            e.preventDefault()
            if (title.trim()) onSave({ title: title.trim(), description: description.trim() || undefined, priority, due_date: dueDate || undefined })
          }}
        >
          <input
            type="text"
            className="task-form-input"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="Task title *"
            required
          />
          <textarea
            className="task-form-input task-form-textarea"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            placeholder="Description"
            rows={2}
          />
          <div className="task-form-row">
            <select
              value={priority}
              onChange={(e) => setPriority(e.target.value)}
              className="task-form-select"
            >
              <option value="low">Low</option>
              <option value="medium">Medium</option>
              <option value="high">High</option>
            </select>
            <input
              type="date"
              className="task-form-input"
              value={dueDate}
              onChange={(e) => setDueDate(e.target.value)}
              placeholder="Due date"
            />
          </div>
          <div className="task-form-actions">
            <button type="button" className="task-card-btn" onClick={onCancel} disabled={loading}>
              Cancel
            </button>
            <button type="submit" className="task-card-btn task-card-save" disabled={loading || !title.trim()}>
              <IconPlus size={12} /> {loading ? 'Adding…' : 'Add'}
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}
