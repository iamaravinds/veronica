import { useState, useEffect } from 'react'
import { IconContext, IconWrench, IconMessageSquarePlus, IconPencil } from './Icons'
import './Header.css'

interface HeaderProps {
  chatName: string
  chatTopic: string
  modelName: string
  onOpenContext: () => void
  onOpenTools: () => void
  onNewChat: () => void
  onRenameChat?: (newName: string) => void
  contextActive: boolean
  canRename?: boolean
}

export function Header({ chatName, chatTopic, modelName, onOpenContext, onOpenTools, onNewChat, onRenameChat, contextActive, canRename }: HeaderProps) {
  const [editing, setEditing] = useState(false)
  const [editName, setEditName] = useState(chatName)
  const subtitle = [modelName, chatTopic].filter(Boolean).join(' · ') || null

  useEffect(() => {
    if (!editing) setEditName(chatName)
  }, [chatName, editing])

  const saveRename = () => {
    const trimmed = editName.trim()
    if (trimmed && trimmed !== chatName && onRenameChat) {
      onRenameChat(trimmed)
    }
    setEditing(false)
    setEditName(chatName)
  }

  return (
    <div className="header-inner">
      <div className="header-title-wrap">
        {editing && canRename ? (
          <input
            type="text"
            className="header-title-input"
            value={editName}
            onChange={(e) => setEditName(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === 'Enter') saveRename()
              if (e.key === 'Escape') {
                setEditing(false)
                setEditName(chatName)
              }
            }}
            onBlur={saveRename}
            autoFocus
          />
        ) : (
          <h1 className="header-title">
            {chatName}
            {canRename && onRenameChat && (
              <button
                type="button"
                className="header-rename-btn"
                onClick={() => {
                  setEditName(chatName)
                  setEditing(true)
                }}
                title="Rename chat"
              >
                <IconPencil size={14} />
              </button>
            )}
          </h1>
        )}
        {subtitle && !editing && <p className="header-subtitle">{subtitle}</p>}
      </div>
      <div className="header-actions">
        <button
          type="button"
          className={`header-btn header-btn-icon ${contextActive ? 'active' : ''}`}
          onClick={onOpenContext}
          title="Set custom context"
        >
          <IconContext size={18} />
        </button>
        <button
          type="button"
          className="header-btn header-btn-icon"
          onClick={onOpenTools}
          title="View available tools"
        >
          <IconWrench size={18} />
        </button>
        <button
          type="button"
          className="header-btn header-btn-primary header-btn-icon"
          onClick={onNewChat}
          title="New chat"
        >
          <IconMessageSquarePlus size={18} />
        </button>
      </div>
    </div>
  )
}
