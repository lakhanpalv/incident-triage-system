// TRACE: FR-065, ADR-003, TASK-036
// main.tsx — application entry point

import React from 'react'
import ReactDOM from 'react-dom/client'
import { App } from './App'

// TRACE: TASK-036 — strict mode enabled for development quality checks
ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
)
