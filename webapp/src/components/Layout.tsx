import { useState, useEffect, useCallback } from 'react'
import { Sidebar } from './Sidebar'
import { Header } from './Header'
import { Chat } from './Chat'
import { ContextPanel } from './ContextPanel'
import { ToolsModal } from './ToolsModal'
import { getChats, upsertChat, updateChatMeta, type ChatSession } from '../api'
import './Layout.css'

type Tab = 'context' | null

interface LayoutProps {
  apiReady: boolean
  toolsLoaded: boolean
}

export function Layout({ apiReady, toolsLoaded }: LayoutProps) {
  const [rightPanel, setRightPanel] = useState<Tab>(null)
  const [sessionId, setSessionId] = useState<string | null>(null)
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false)
  const [chats, setChats] = useState<ChatSession[]>([])
  const [currentChatId, setCurrentChatId] = useState<string | null>(null)
  const [toolsModalOpen, setToolsModalOpen] = useState(false)
  const [modelName, setModelName] = useState<string>('')

  const refreshChats = useCallback(() => {
    if (apiReady) getChats().then(setChats).catch(() => {})
  }, [apiReady])

  useEffect(() => {
    refreshChats()
  }, [refreshChats, currentChatId])

  const handleNewChat = () => {
    setCurrentChatId(null)
    setSessionId(null)
    setRightPanel(null)
  }

  const handleSelectChat = (id: string) => {
    setCurrentChatId(id)
    setSessionId(id)
    setRightPanel(null)
  }

  const handleSessionFromChat = (id: string | null) => {
    setSessionId(id)
    if (id) setCurrentChatId(id)
  }

  const handleChatUpdate = (session: ChatSession) => {
    refreshChats()
  }

  return (
    <div className={`app-layout ${sidebarCollapsed ? 'sidebar-collapsed' : ''}`}>
      <aside className="app-sidebar">
        <Sidebar
          collapsed={sidebarCollapsed}
          onToggleCollapse={() => setSidebarCollapsed((c) => !c)}
          chats={chats}
          currentChatId={currentChatId}
          onSelectChat={handleSelectChat}
          onNewChat={handleNewChat}
          onChatsChange={refreshChats}
        />
      </aside>
      <div className="app-main-wrap">
        <header className="app-header">
          <Header
            chatName={currentChatId ? (chats.find((c) => c.id === currentChatId)?.name ?? 'Chat') : 'New Chat'}
            chatTopic={currentChatId ? chats.find((c) => c.id === currentChatId)?.topic : ''}
            modelName={modelName}
            onOpenContext={() => setRightPanel((t) => (t === 'context' ? null : 'context'))}
            onOpenTools={() => setToolsModalOpen(true)}
            onNewChat={handleNewChat}
            onRenameChat={
              currentChatId
                ? (newName) => {
                    updateChatMeta(currentChatId, { name: newName }).then(refreshChats)
                  }
                : undefined
            }
            canRename={!!currentChatId}
            contextActive={rightPanel === 'context'}
          />
        </header>
        <main className="app-content">
          <Chat
            apiReady={apiReady}
            sessionId={sessionId}
            onSessionId={handleSessionFromChat}
            currentChatId={currentChatId}
            onChatUpdate={handleChatUpdate}
            onModelName={setModelName}
          />
        </main>
      </div>
      {rightPanel === 'context' && (
        <div className="app-right-panel">
          <ContextPanel onClose={() => setRightPanel(null)} sessionId={sessionId} onSessionId={handleSessionFromChat} />
        </div>
      )}
      {toolsModalOpen && (
        <ToolsModal onClose={() => setToolsModalOpen(false)} toolsLoaded={toolsLoaded} />
      )}
    </div>
  )
}
