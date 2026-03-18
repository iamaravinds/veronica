import { useState, useEffect } from 'react'
import { getTools, type ToolCategory } from '../api'
import './ToolsPanel.css'

interface ToolsPanelProps {
  onClose: () => void
  toolsLoaded: boolean
}

export function ToolsPanel({ onClose, toolsLoaded }: ToolsPanelProps) {
  const [categories, setCategories] = useState<ToolCategory | null>(null)

  useEffect(() => {
    if (!toolsLoaded) return
    getTools().then((d) => setCategories(d.categories)).catch(() => {})
  }, [toolsLoaded])

  return (
    <div className="tools-panel">
      <div className="tools-panel-header">
        <h2>Available tools</h2>
        <button type="button" className="tools-panel-close" onClick={onClose}>×</button>
      </div>
      {!categories && (
        <p className="tools-panel-loading">Loading…</p>
      )}
      {categories && (
        <ul className="tools-panel-list">
          {Object.entries(categories).map(([cat, tools]) => (
            <li key={cat} className="tools-panel-category">
              <span className="tools-panel-cat-name">{cat}</span>
              <ul className="tools-panel-tools">
                {tools.map((t) => (
                  <li key={t} className="tools-panel-tool">{t}</li>
                ))}
              </ul>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}
