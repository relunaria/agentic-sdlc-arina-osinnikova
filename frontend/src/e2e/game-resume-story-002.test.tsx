import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, expect, test, vi } from 'vitest'
import App from '../App'

function respond(status: number, body: unknown) {
  return Promise.resolve({ ok: status < 400, status, json: () => Promise.resolve(body) })
}

function savedGame(revealedRows: number) {
  const cells = Array.from({ length: 81 }, (_, i) => {
    const row = Math.floor(i / 9)
    const col = i % 9
    return row < revealedRows ? { row, col, state: 'revealed', adjacent: 0 } : { row, col, state: 'hidden' }
  })
  return { id: 'abc-123', difficulty: 'Beginner', status: 'in_progress', board: { rows: 9, cols: 9, cells } }
}

afterEach(() => {
  vi.unstubAllGlobals()
})

test('GAME-STORY-002-S1: opening /game/{id} restores the board and play continues', async () => {
  // GIVEN
  window.history.pushState({}, '', '/game/abc-123')
  const fetchMock = vi
    .fn()
    .mockImplementationOnce(() => respond(200, savedGame(1)))
    .mockImplementationOnce(() => respond(200, savedGame(2)))
  vi.stubGlobal('fetch', fetchMock)
  const user = userEvent.setup()
  const { container } = render(<App />)

  // WHEN
  await screen.findAllByRole('button', { name: '' })
  const hidden = container.querySelector('[data-state="hidden"]') as HTMLElement
  await user.click(hidden)

  // THEN
  expect(fetchMock.mock.calls[0][0]).toBe('/games/abc-123')
  expect(fetchMock.mock.calls[1][0]).toBe('/games/abc-123/reveal')
  await screen.findAllByRole('button', { name: '' })
  expect(container.querySelectorAll('[data-state="revealed"]')).toHaveLength(18)
})

test('GAME-STORY-002-S2: unknown game shows Game not found and New game leads to selector', async () => {
  // GIVEN
  window.history.pushState({}, '', '/game/nonexistent-id')
  vi.stubGlobal('fetch', vi.fn().mockImplementationOnce(() => respond(404, { detail: 'Game not found' })))
  const user = userEvent.setup()
  render(<App />)

  // WHEN
  await screen.findByText('Game not found')
  await user.click(screen.getByRole('button', { name: /new game/i }))

  // THEN
  expect(window.location.pathname).toBe('/')
  expect(screen.getByText(/select difficulty/i)).toBeInTheDocument()
})
