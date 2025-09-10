
// StopButton.js — React component for stopping a running CAT CHAT task
import { useState } from 'react'

export default function StopButton({ taskId }) {
  const [status, setStatus] = useState('idle')

  const stopTask = async () => {
    if (!taskId) return
    setStatus('stopping')
    const res = await fetch(`/task/cancel/${taskId}`, { method: 'POST' })
    const data = await res.json()
    if (data.ok) setStatus('stopped')
    else setStatus('error')
  }

  return (
    <button onClick={stopTask} className="stop-button">
      {status === 'idle' && '⏹ Stop'}
      {status === 'stopping' && 'Stopping...'}
      {status === 'stopped' && '✅ Stopped'}
      {status === 'error' && '❌ Failed'}
    </button>
  )
}
