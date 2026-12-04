import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, expect, test, vi } from 'vitest'
import App from './App'

function respond(status: number, body: unknown) {
  return Promise.resolve({ ok: status < 400, status, json: () => Promise.resolve(body) })
}

function savedGame(id: string) {
  const cells = Array.from({ length: 81 }, (_, i) => {
    const row = Math.floor(i / 9)
    const col = i % 9
    return row === 0 ? { row, col, state: 'revealed', adjacent: 0 } : { row, col, state: 'hidden' }
  })
  return { id, difficulty: 'Beginner', status: 'in_progress', board: { rows: 9, cols: 9, cells } }
}

function openUrl(path: string, response: () => Promise<unknown>) {
  window.history.pushState({}, '', path)
  const fetchMock = vi.fn().mockImplementationOnce(response)
  vi.stubGlobal('fetch', fetchMock)
  const view = render(<App />)
  return { fetchMock, ...view }
}

afterEach(() => {
  vi.unstubAllGlobals()
})

test('GAME-FE-002.1-S1: valid URL loads the game and renders the board', async () => {
  // GIVEN
  const { fetchMock, container } = openUrl('/game/game-123', () => respond(200, savedGame('game-123')))

  // WHEN / THEN
  expect(await screen.findAllByRole('button', { name: '' })).toHaveLength(81)
  expect(fetchMock.mock.calls[0][0]).toBe('/games/game-123')
  expect(container.querySelectorAll('[data-state="revealed"]')).toHaveLength(9)
  expect(container.querySelectorAll('[data-state="hidden"]')).toHaveLength(72)
  expect(screen.queryByText(/select difficulty/i)).toBeNull()
})

test('GAME-FE-002.1-S2: unknown URL shows Game not found and a New game button', async () => {
  // GIVEN
  openUrl('/game/unknown-id', () => respond(404, { detail: 'Game not found' }))
  const user = userEvent.setup()

  // WHEN / THEN
  expect(await screen.findByText('Game not found')).toBeInTheDocument()
  await user.click(screen.getByRole('button', { name: /new game/i }))

  expect(window.location.pathname).toBe('/')
  expect(screen.getByText(/select difficulty/i)).toBeInTheDocument()
})
