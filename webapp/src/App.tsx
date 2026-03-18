import { useState, useEffect } from 'react'
import { Layout } from './components/Layout'
import { getHealth, getTools } from './api'

function App() {
  const [apiOk, setApiOk] = useState<boolean | null>(null)
  const [toolsLoaded, setToolsLoaded] = useState(false)

  useEffect(() => {
    getHealth()
      .then(() => setApiOk(true))
      .catch(() => setApiOk(false))
  }, [])

  useEffect(() => {
    getTools()
      .then(() => setToolsLoaded(true))
      .catch(() => setToolsLoaded(false))
  }, [])

  if (apiOk === false) {
    return (
      <div style={{
        height: '100%',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        flexDirection: 'column',
        gap: 16,
        padding: 24,
        background: '#1a1a2e',
        color: '#eee',
      }}>
        <h1>Cannot connect to API</h1>
        <p>Start the backend with: <code style={{ background: '#333', padding: '4px 8px' }}>python api/server.py</code></p>
        <p>Or from project root: <code style={{ background: '#333', padding: '4px 8px' }}>uvicorn api.server:app --reload --port 8765</code></p>
      </div>
    )
  }

  return <Layout apiReady={apiOk === true} toolsLoaded={toolsLoaded} />
}

export default App
