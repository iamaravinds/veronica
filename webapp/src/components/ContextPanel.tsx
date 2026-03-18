import { useState, useEffect } from 'react'
import { getContext, setContext } from '../api'
import './ContextPanel.css'

interface ContextPanelProps {
  onClose: () => void
  sessionId: string | null
  onSessionId: (id: string | null) => void
}

export function ContextPanel({ onClose, sessionId, onSessionId }: ContextPanelProps) {
  const [customContext, setCustomContext] = useState('')
  const [contextInfo, setContextInfo] = useState<{ current_date: string; current_year: number; custom_context: string | null } | null>(null)
  const [saved, setSaved] = useState(false)

  useEffect(() => {
    getContext(sessionId).then((c) => {
      setContextInfo(c)
      setCustomContext(c.custom_context || '')
    }).catch(() => {})
  }, [sessionId])

  const saveContext = () => {
    const id = sessionId || crypto.randomUUID()
    if (!sessionId) onSessionId(id)
    setContext(id, customContext).then(() => setSaved(true)).catch(() => {})
    setTimeout(() => setSaved(false), 2000)
  }

  return (
    <div className="context-panel">
      <div className="context-panel-header">
        <h2>Context &amp; guardrails</h2>
        <button type="button" className="context-panel-close" onClick={onClose}>×</button>
      </div>
      {contextInfo && (
        <div className="context-panel-info">
          <p><strong>Current date:</strong> {contextInfo.current_date}</p>
          <p><strong>Year:</strong> {contextInfo.current_year}</p>
        </div>
      )}
      <label className="context-panel-label">Custom context (role, preferences, project)</label>
      <textarea
        className="context-panel-textarea"
        rows={6}
        placeholder="e.g. I am a Python developer. I prefer concise answers with code examples."
        value={customContext}
        onChange={(e) => setCustomContext(e.target.value)}
      />
      <button type="button" className="context-panel-save" onClick={saveContext}>
        {saved ? 'Saved' : 'Save context'}
      </button>
    </div>
  )
}
