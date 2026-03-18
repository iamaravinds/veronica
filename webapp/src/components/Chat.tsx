import { useState, useRef, useEffect, useCallback } from 'react'
import { createPortal } from 'react-dom'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import remarkBreaks from 'remark-breaks'
import { chat, getContext, getModel, summarizeChat, executeTool, type ChatResponse } from '../api'
import { TaskCards, type Task } from './TaskCards'
import { FormatToolbar, type FormatAction } from './FormatToolbar'
import { IconMic, IconSend } from './Icons'
import { applyFormat } from '../utils/formatInput'
import { preprocessSlackStyle } from '../utils/slackMarkdown'
import { getChatMessages, saveChatMessages, upsertChat, type ChatSession, type ChatMessage } from '../api'
import './Chat.css'

interface ChatProps {
  apiReady: boolean
  sessionId: string | null
  onSessionId: (id: string | null) => void
  currentChatId: string | null
  onChatUpdate: (session: ChatSession) => void
  onModelName: (name: string) => void
}

function getTasksFromToolResults(toolResults?: { tool: string; result: unknown }[]): Task[] | null {
  const listResult = toolResults?.find((r) => r.tool === 'list_tasks')
  if (!listResult) return null
  const res = listResult.result as { success?: boolean; tasks?: Task[] }
  if (!res?.success || !Array.isArray(res.tasks)) return null
  return res.tasks
}

function getSearchSourcesFromToolResults(
  toolResults?: { tool: string; result: unknown }[]
): { title: string; url: string }[] | null {
  const searchResult = toolResults?.find((r) => r.tool === 'search_web')
  if (!searchResult) return null
  const res = searchResult.result as { success?: boolean; results?: { title: string; url: string; snippet?: string }[] }
  if (!res?.success || !Array.isArray(res.results) || res.results.length === 0) return null
  return res.results.map((r) => ({ title: r.title || 'Source', url: r.url || '#' })).filter((r) => r.url !== '#')
}

export function Chat({ apiReady, sessionId, onSessionId, currentChatId, onChatUpdate, onModelName }: ChatProps) {
  const [messages, setMessages] = useState<ChatMessage[]>([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [contextInfo, setContextInfo] = useState<{ current_date: string } | null>(null)
  const [listening, setListening] = useState(false)
  const [taskListByMessage, setTaskListByMessage] = useState<Record<string, Task[]>>({})
  const bottomRef = useRef<HTMLDivElement>(null)
  const inputRef = useRef<HTMLTextAreaElement>(null)
  const messagesRef = useRef<HTMLDivElement>(null)
  const [quotePopup, setQuotePopup] = useState<{ text: string; rect: DOMRect } | null>(null)
  const [quotedText, setQuotedText] = useState<string | null>(null)
  const [resourcesModal, setResourcesModal] = useState<{ title: string; url: string }[] | null>(null)

  useEffect(() => {
    if (!apiReady) return
    getModel().then((d) => onModelName(d.model)).catch(() => {})
  }, [apiReady, onModelName])

  useEffect(() => {
    if (!apiReady) return
    getContext(sessionId).then(setContextInfo).catch(() => {})
  }, [apiReady, sessionId])

  useEffect(() => {
    if (currentChatId && apiReady) {
      getChatMessages(currentChatId).then(setMessages).catch(() => setMessages([]))
    } else {
      setMessages([])
    }
    setTaskListByMessage({})
  }, [currentChatId, apiReady])

  // Restore/fix task cards: fetch when toolResults missing, or when tool returned empty (model may have over-filtered)
  useEffect(() => {
    if (!apiReady) return
    const toFetch: { msgId: string }[] = []
    for (const msg of messages) {
      if (msg.role !== 'assistant') continue
      const hasListTasks = msg.toolCalls?.includes('list_tasks')
      if (!hasListTasks) continue
      const fromResults = getTasksFromToolResults(msg.toolResults)
      if (fromResults !== null && fromResults.length > 0) continue
      toFetch.push({ msgId: msg.id })
    }
    if (toFetch.length === 0) return
    const run = async () => {
      for (const { msgId } of toFetch) {
        try {
          const res = await executeTool('list_tasks', {}) as { success: boolean; tasks?: Task[] }
          if (res.success && Array.isArray(res.tasks)) {
            setTaskListByMessage((prev) => ({ ...prev, [msgId]: res.tasks! }))
          }
        } catch {
          // ignore
        }
      }
    }
    run()
  }, [apiReady, messages])


  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  useEffect(() => {
    const el = inputRef.current
    if (!el) return
    el.style.height = 'auto'
    el.style.height = `${Math.min(el.scrollHeight, 160)}px`
  }, [input])

  const handleQuoteFollowUp = useCallback((text: string) => {
    setQuotedText(text)
    setQuotePopup(null)
    window.getSelection()?.removeAllRanges()
    inputRef.current?.focus()
  }, [])

  const handleMessagesMouseUp = useCallback(() => {
    const sel = window.getSelection()
    const text = sel?.toString().trim()
    if (!text) {
      setQuotePopup(null)
      return
    }
    const anchor = sel?.anchorNode
    if (!anchor) return
    const inMessage = messagesRef.current?.contains(anchor)
    if (!inMessage) return
    const range = sel?.getRangeAt(0)
    const rect = range?.getBoundingClientRect()
    if (!rect || rect.width === 0 || rect.height === 0) return
    setQuotePopup({ text, rect })
  }, [])

  useEffect(() => {
    const hide = () => setQuotePopup(null)
    const onMouseDown = (e: MouseEvent) => {
      if (quotePopup && !(e.target as Element)?.closest('.chat-quote-popup')) {
        hide()
      }
    }
    document.addEventListener('mousedown', onMouseDown)
    return () => document.removeEventListener('mousedown', onMouseDown)
  }, [quotePopup])

  const handleFormat = useCallback(
    (action: FormatAction) => {
      const el = inputRef.current
      if (!el) return
      const { selectionStart, selectionEnd } = el
      const { newText, newCursor } = applyFormat(input, selectionStart, selectionEnd, action)
      setInput(newText)
      requestAnimationFrame(() => {
        el.focus()
        el.setSelectionRange(newCursor, newCursor)
      })
    },
    [input]
  )

  const handleInputKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      sendMessage()
      return
    }
    if (e.ctrlKey || e.metaKey) {
      const actionMap: Record<string, FormatAction> = {
        b: 'bold',
        i: 'italic',
        k: 'code',
        l: 'link',
      }
      const action = actionMap[e.key.toLowerCase()]
      if (action) {
        e.preventDefault()
        handleFormat(action)
      }
    }
    if (e.ctrlKey && e.shiftKey && e.key === '8') {
      e.preventDefault()
      handleFormat('bullet')
    }
  }

  const buildMessageContent = useCallback(() => {
    const userText = input.trim()
    if (!quotedText) return userText
    const blockquote = quotedText
      .split('\n')
      .map((line) => `> ${line}`)
      .join('\n')
    return userText ? `${blockquote}\n\n${userText}` : blockquote
  }, [input, quotedText])

  const sendMessage = async () => {
    const text = buildMessageContent()
    if (!text.trim() || !apiReady || loading) return

    const userMsg: ChatMessage = { id: crypto.randomUUID(), role: 'user', content: text }
    const isNewChat = !sessionId || messages.length === 0
    const historyForApi = messages
      .filter((m) => m.role === 'user' || m.role === 'assistant')
      .map((m) => ({ role: m.role, content: m.content }))
    setMessages((m) => [...m, userMsg])
    setInput('')
    setQuotedText(null)
    setLoading(true)

    try {
      const res: ChatResponse = await chat(text, sessionId, undefined, historyForApi.length > 0 ? historyForApi : undefined)
      const newSessionId = res.session_id

      const assistantMsg: ChatMessage = {
        id: crypto.randomUUID(),
        role: 'assistant',
        content: res.response,
        toolCalls: res.tool_calls ?? undefined,
        toolResults: res.tool_results ?? undefined,
      }
      const fullMessages: ChatMessage[] = [...messages, userMsg, assistantMsg]

      if (isNewChat) {
        const { model } = await getModel().catch(() => ({ model: '' }))
        const { title, topic } = await summarizeChat(text, res.response).catch(() => ({
          title: text.slice(0, 40) || 'New Chat',
          topic: '',
        }))
        const session: ChatSession = {
          id: newSessionId,
          name: title,
          topic,
          model,
          updatedAt: new Date().toISOString(),
        }
        await upsertChat(session)
        await saveChatMessages(newSessionId, fullMessages)
        onChatUpdate(session)
      } else if (currentChatId) {
        await saveChatMessages(currentChatId, fullMessages)
        onChatUpdate({ id: currentChatId, name: '', topic: '', model: '', updatedAt: '' })
      }

      onSessionId(newSessionId)
      setMessages((m) => [...m, assistantMsg])
    } catch (e) {
      const errMsg: ChatMessage = {
        id: crypto.randomUUID(),
        role: 'assistant',
        content: `Error: ${e instanceof Error ? e.message : 'Request failed'}`,
      }
      setMessages((m) => [...m, errMsg])
    } finally {
      setLoading(false)
    }
  }

  const startVoice = () => {
    if (!('webkitSpeechRecognition' in window) && !('SpeechRecognition' in window)) {
      setInput((s) => s + ' [Voice not supported in this browser]')
      return
    }
    const SpeechRecognition = (window as unknown as { SpeechRecognition?: new () => SpeechRecognition }).SpeechRecognition
      || (window as unknown as { webkitSpeechRecognition?: new () => SpeechRecognition }).webkitSpeechRecognition
    if (!SpeechRecognition) return

    const rec = new SpeechRecognition()
    rec.continuous = false
    rec.interimResults = false
    rec.lang = 'en-US'
    setListening(true)
    rec.onresult = (e: SpeechRecognitionEvent) => {
      const t = e.results[0][0].transcript
      setInput((s) => (s ? `${s} ${t}` : t))
    }
    rec.onend = () => setListening(false)
    rec.onerror = () => setListening(false)
    rec.start()
  }

  return (
    <div className="chat-container">
      <div
        ref={messagesRef}
        className="chat-messages"
        onMouseUp={handleMessagesMouseUp}
      >
        {contextInfo && (
          <div className="chat-system-info">
            Today: {contextInfo.current_date}
          </div>
        )}
        {messages.length === 0 && (
          <div className="chat-welcome">
            <p>Send a message or use the microphone to speak.</p>
            <p className="chat-welcome-hint">Try: &quot;What&apos;s the factorial of 20?&quot; or &quot;List my tasks&quot;</p>
          </div>
        )}
        {messages.map((msg) => {
          const tasksFromResults = getTasksFromToolResults(msg.toolResults)
          const tasksFromStore = taskListByMessage[msg.id]
          const tasks = tasksFromStore ?? tasksFromResults ?? []
          const calledListTasks = msg.toolCalls?.includes('list_tasks')
          const hasTaskResults = tasksFromResults !== null || (calledListTasks && msg.role === 'assistant')
          const searchSources = getSearchSourcesFromToolResults(msg.toolResults)

          return (
            <div key={msg.id} className={`chat-msg chat-msg-${msg.role}`}>
              <div className="chat-msg-role">{msg.role === 'user' ? 'You' : 'Veronica'}</div>
              {msg.toolCalls && msg.toolCalls.length > 0 && (() => {
                const filtered = hasTaskResults ? msg.toolCalls!.filter((t) => t !== 'list_tasks') : msg.toolCalls!
                if (filtered.length === 0) return null
                return (
                  <div className="chat-msg-tools">
                    Tools used: {filtered.join(', ')}
                  </div>
                )
              })()}
              {hasTaskResults && msg.role === 'assistant' && (
                <TaskCards
                  messageId={msg.id}
                  tasks={tasks}
                  onTasksChange={(mid, newTasks) =>
                    setTaskListByMessage((prev) => ({ ...prev, [mid]: newTasks }))
                  }
                />
              )}
              {!(hasTaskResults && msg.role === 'assistant') && (
                <div className="chat-msg-content markdown-body">
                  <ReactMarkdown
                    remarkPlugins={[remarkGfm, remarkBreaks]}
                    components={{
                      a: ({ href, children, ...props }) => (
                        <a href={href} target="_blank" rel="noopener noreferrer" {...props}>{children}</a>
                      ),
                    }}
                  >
                    {preprocessSlackStyle(msg.content || '')}
                  </ReactMarkdown>
                </div>
              )}
              {searchSources && searchSources.length > 0 && msg.role === 'assistant' && (
                <button
                  type="button"
                  className="chat-msg-resources-btn"
                  onClick={() => setResourcesModal(searchSources)}
                >
                  Resources ({searchSources.length})
                </button>
              )}
            </div>
          )
        })}
        {loading && (
          <div className="chat-msg chat-msg-assistant">
            <div className="chat-msg-role">Veronica</div>
            <div className="chat-msg-content chat-loading">Thinking…</div>
          </div>
        )}
        <div ref={bottomRef} />
      </div>
      <div className="chat-input-wrap">
        <FormatToolbar
          onFormat={handleFormat}
          disabled={!apiReady || loading}
        />
        <div className="chat-input-inner">
          <button
            type="button"
            className={`chat-voice-btn ${listening ? 'listening' : ''}`}
            onClick={startVoice}
            title="Voice input"
          >
            <IconMic size={20} />
          </button>
          <div className="chat-input-area">
            {quotedText && (
              <div className="chat-quote-block">
                <div className="chat-quote-content">{quotedText}</div>
                <button
                  type="button"
                  className="chat-quote-remove"
                  onClick={() => setQuotedText(null)}
                  title="Remove quote"
                  aria-label="Remove quote"
                >
                  ×
                </button>
              </div>
            )}
            <textarea
              ref={inputRef}
              className="chat-input chat-input-multiline"
              placeholder="Type a message (Shift+Enter for new line)..."
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleInputKeyDown}
              disabled={!apiReady || loading}
              rows={1}
            />
          </div>
          <button
            type="button"
            className="chat-send-btn"
            title="Send"
            onClick={sendMessage}
            disabled={(!input.trim() && !quotedText) || !apiReady || loading}
          >
            <IconSend size={20} />
          </button>
        </div>
      </div>
      {quotePopup &&
        createPortal(
          <div
            className="chat-quote-popup"
            style={{
              left: quotePopup.rect.left,
              top: quotePopup.rect.bottom + 6,
            }}
          >
            <button
              type="button"
              className="chat-quote-btn"
              onClick={() => handleQuoteFollowUp(quotePopup.text)}
            >
              Quote and ask follow-up
            </button>
          </div>,
          document.body
        )}
      {resourcesModal &&
        createPortal(
          <div
            className="chat-resources-modal-overlay"
            onClick={() => setResourcesModal(null)}
          >
            <div
              className="chat-resources-modal"
              onClick={(e) => e.stopPropagation()}
            >
              <div className="chat-resources-modal-header">
                <h3>Resources</h3>
                <button
                  type="button"
                  className="chat-resources-modal-close"
                  onClick={() => setResourcesModal(null)}
                  aria-label="Close"
                >
                  ×
                </button>
              </div>
              <ul className="chat-resources-modal-list">
                {resourcesModal.map((s, i) => (
                  <li key={i}>
                    <a
                      href={s.url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="chat-resources-modal-link"
                    >
                      {s.title}
                    </a>
                  </li>
                ))}
              </ul>
            </div>
          </div>,
          document.body
        )}
    </div>
  )
}
