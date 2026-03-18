import { useState, useRef, useCallback, useEffect } from 'react'
import { createPortal } from 'react-dom'
import { IconPanelLeftClose, IconPanelLeftOpen, IconChat, IconMessageSquarePlus, IconPencil, IconTrash } from './Icons'
import type { ChatSession } from '../api'
import { deleteChat, updateChatMeta } from '../api'
import './Sidebar.css'

interface SidebarProps {
  collapsed: boolean
  onToggleCollapse: () => void
  chats: ChatSession[]
  currentChatId: string | null
  onSelectChat: (id: string) => void
  onNewChat: () => void
  onChatsChange: () => void
}

const TOOLTIP_DELAY_MS = 200

export function Sidebar({ collapsed, onToggleCollapse, chats, currentChatId, onSelectChat, onNewChat, onChatsChange }: SidebarProps) {
  const [editingId, setEditingId] = useState<string | null>(null)
  const [editName, setEditName] = useState('')
  const [deletingId, setDeletingId] = useState<string | null>(null)
  const [tooltip, setTooltip] = useState<{ text: string; rect: DOMRect } | null>(null)
  const tooltipTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null)
  const hoverRef = useRef<HTMLElement | null>(null)

  const showTooltip = useCallback((text: string, el: HTMLElement) => {
    hoverRef.current = el
    tooltipTimerRef.current = setTimeout(() => {
      setTooltip({ text, rect: el.getBoundingClientRect() })
    }, TOOLTIP_DELAY_MS)
  }, [])

  const hideTooltip = useCallback(() => {
    hoverRef.current = null
    if (tooltipTimerRef.current) {
      clearTimeout(tooltipTimerRef.current)
      tooltipTimerRef.current = null
    }
    setTooltip(null)
  }, [])

  useEffect(() => {
    if (!tooltip || !hoverRef.current) return
    const el = hoverRef.current
    const update = () => setTooltip((t) => (t ? { ...t, rect: el.getBoundingClientRect() } : null))
    window.addEventListener('scroll', update, true)
    window.addEventListener('resize', update)
    return () => {
      window.removeEventListener('scroll', update, true)
      window.removeEventListener('resize', update)
    }
  }, [tooltip])

  const handleRename = (chat: ChatSession, e: React.MouseEvent) => {
    e.stopPropagation()
    setEditingId(chat.id)
    setEditName(chat.name)
  }

  const saveRename = async (chatId: string) => {
    const trimmed = editName.trim()
    if (!trimmed) {
      setEditingId(null)
      return
    }
    const chat = chats.find((c) => c.id === chatId)
    if (!chat || chat.name === trimmed) {
      setEditingId(null)
      return
    }
    try {
      await updateChatMeta(chat.id, { name: trimmed })
      onChatsChange()
    } catch {
      // ignore
    }
    setEditingId(null)
  }

  const handleDelete = async (chatId: string, e: React.MouseEvent) => {
    e.stopPropagation()
    if (!confirm('Delete this chat? Messages cannot be recovered.')) return
    setDeletingId(chatId)
    try {
      await deleteChat(chatId)
      if (currentChatId === chatId) {
        onNewChat()
      }
      onChatsChange()
    } catch {
      // ignore
    } finally {
      setDeletingId(null)
    }
  }
  return (
    <>
    <nav className={`sidebar-nav ${collapsed ? 'collapsed' : ''}`}>
      <div className="sidebar-header">
        {!collapsed && (
          <div className="sidebar-brand">
            <span className="sidebar-brand-icon">V</span>
            <span className="sidebar-brand-text">Veronica</span>
            <span className="sidebar-brand-ver">V2.0</span>
          </div>
        )}
        <button
          type="button"
          className="sidebar-collapse-btn"
          onClick={onToggleCollapse}
          title={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
        >
          {collapsed ? <IconPanelLeftOpen size={20} /> : <IconPanelLeftClose size={18} />}
        </button>
      </div>
      {!collapsed && (
        <div className="sidebar-chats-wrap">
          <button
            type="button"
            className="sidebar-new-chat"
            onClick={onNewChat}
          >
            <IconMessageSquarePlus size={20} />
            <span>New chat</span>
          </button>
          <ul className="sidebar-chat-list">
            {chats.map((chat) => (
              <li key={chat.id} className="sidebar-chat-li">
                <button
                  type="button"
                  className={`sidebar-chat-item ${currentChatId === chat.id ? 'active' : ''}`}
                  onClick={() => onSelectChat(chat.id)}
                  disabled={deletingId === chat.id}
                >
                  <IconChat size={18} />
                  {editingId === chat.id ? (
                    <input
                      type="text"
                      className="sidebar-chat-rename-input"
                      value={editName}
                      onChange={(e) => setEditName(e.target.value)}
                      onKeyDown={(e) => {
                        e.stopPropagation()
                        if (e.key === 'Enter') saveRename(chat.id)
                        if (e.key === 'Escape') setEditingId(null)
                      }}
                      onBlur={() => saveRename(chat.id)}
                      onClick={(e) => e.stopPropagation()}
                      autoFocus
                    />
                  ) : (
                    <span
                      className="sidebar-chat-name"
                      onMouseEnter={(e) => showTooltip(chat.name, e.currentTarget)}
                      onMouseLeave={hideTooltip}
                    >
                      {chat.name}
                    </span>
                  )}
                </button>
                {editingId !== chat.id && (
                  <div className="sidebar-chat-actions">
                    <button
                      type="button"
                      className="sidebar-chat-action"
                      onClick={(e) => handleRename(chat, e)}
                      title="Rename"
                    >
                      <IconPencil size={12} />
                    </button>
                    <button
                      type="button"
                      className="sidebar-chat-action sidebar-chat-delete"
                      onClick={(e) => handleDelete(chat.id, e)}
                      title="Delete chat"
                      disabled={deletingId === chat.id}
                    >
                      <IconTrash size={12} />
                    </button>
                  </div>
                )}
              </li>
            ))}
          </ul>
        </div>
      )}
    </nav>
    {tooltip &&
      createPortal(
        <span
          className="sidebar-chat-tooltip sidebar-chat-tooltip-portal"
          role="tooltip"
          style={{
            left: tooltip.rect.right + 8,
            top: tooltip.rect.top + tooltip.rect.height / 2,
            transform: 'translateY(-50%)',
          }}
        >
          {tooltip.text}
        </span>,
        document.body
      )}
    </>
  )
}
