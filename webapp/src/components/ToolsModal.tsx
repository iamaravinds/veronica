import { useState, useEffect } from 'react'
import { getTools, type ToolDef, type ToolCategory } from '../api'
import { IconWrench } from './Icons'
import './ToolsModal.css'

interface ToolsModalProps {
  onClose: () => void
  toolsLoaded: boolean
}

export function ToolsModal({ onClose, toolsLoaded }: ToolsModalProps) {
  const [tools, setTools] = useState<ToolDef[]>([])
  const [categories, setCategories] = useState<ToolCategory | null>(null)

  useEffect(() => {
    if (!toolsLoaded) return
    getTools().then((d) => {
      setTools(d.tools)
      setCategories(d.categories)
    }).catch(() => {})
  }, [toolsLoaded])

  const toolsByName = Object.fromEntries(tools.map((t) => [t.function.name, t]))

  return (
    <div className="tools-modal-backdrop" onClick={onClose}>
      <div className="tools-modal" onClick={(e) => e.stopPropagation()}>
        <div className="tools-modal-header">
          <h2 className="tools-modal-title"><IconWrench size={22} /> Available tools</h2>
          <button type="button" className="tools-modal-close" onClick={onClose}>×</button>
        </div>
        {!categories && (
          <p className="tools-modal-loading">Loading…</p>
        )}
        {categories && (
          <div className="tools-modal-grid">
            {Object.entries(categories).map(([cat, toolNames]) => (
              <div key={cat} className="tools-modal-card">
                <div className="tools-modal-card-header">{cat}</div>
                <div className="tools-modal-card-body">
                  {toolNames.map((name) => {
                    const tool = toolsByName[name]
                    const desc = tool?.function?.description ?? ''
                    return (
                      <div key={name} className="tools-modal-item">
                        <div className="tools-modal-item-name">{name.replace(/_/g, ' ')}</div>
                        {desc && <div className="tools-modal-item-desc">{desc}</div>}
                      </div>
                    )
                  })}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
