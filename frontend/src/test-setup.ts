// TRACE: NFR-015, TC-193-D, TC-195-D, TC-196-D, TC-197-D, TC-198-D, TASK-036a
// test-setup.ts — Vitest global test setup for component accessibility tests.

import '@testing-library/jest-dom'
import { configureAxe } from 'jest-axe'

// TRACE: NFR-015 — disable 'region' rule globally (panels don't need landmark wrapping in unit tests)
configureAxe({ rules: { region: { enabled: false } } })
