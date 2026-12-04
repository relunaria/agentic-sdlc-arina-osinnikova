import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, expect, test, vi } from 'vitest'
import App from '../App'

const SIZES: Record<string, [number, number]> = { Beginner: [9, 9], Expert: [16, 30] }

function game(difficulty: string, flags: number) {
  const [rows, cols] = SIZES[difficulty]
  const cells = Array.from({ length: rows * cols }, (_, i) => ({
    row: Math.floor(i / cols),
    col: i % cols,
    state: i < flags ? 'flagged' : 'hidden',
  }))
  return { id: 'g-1', difficulty, status: 'in_progress', board: { rows, cols, cells } }
}

function respond(status: number, body: unknown) {
  return Promise.resolve({ ok: status < 400, status, json: () => Promise.resolve(body) })
}

afterEach(() => {
  vi.unstubAllGlobals()
})

test('FLAG-STORY-002-S1: Beginner counter starts at 10 and shows 7 after 3 flags', async () => {
  // GIVEN
  window.history.pushState({}, '', '/')
  const fetchMock = vi
    .fn()
    .mockImplementationOnce(() => respond(201, game('Beginner', 0)))
    .mockImplementationOnce(() => respond(200, game('Beginner', 1)))
    .mockImplementationOnce(() => respond(200, game('Beginner', 2)))
    .mockImplementationOnce(() => respond(200, game('Beginner', 3)))
  vi.stubGlobal('fetch', fetchMock)
  const user = userEvent.setup()
  render(<App />)
  await user.click(screen.getByRole('button', { name: /beginner/i }))
  const cells = await screen.findAllByRole('button', { name: '' })
  expect(screen.getByTestId('mines-counter')).toHaveTextContent('10')

  // WHEN
  for (const cell of cells.slice(0, 3)) {
    await user.pointer({ keys: '[MouseRight]', target: cell })
  }

  // THEN
  expect(await screen.findByText(/💣 7/)).toBeInTheDocument()
})

test('FLAG-STORY-002-S2: resumed Expert game with 15 flags shows 84', async () => {
  window.history.pushState({}, '', '/game/g-1')
  vi.stubGlobal('fetch', vi.fn().mockImplementationOnce(() => respond(200, game('Expert', 15))))
  render(<App />)

  expect(await screen.findByTestId('mines-counter')).toHaveTextContent('84')
})
