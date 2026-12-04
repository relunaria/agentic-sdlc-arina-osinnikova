import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, expect, test, vi } from 'vitest'
import App from '../App'

type CellDto = { row: number; col: number; state: string; adjacent?: number; has_mine?: boolean }

const SIZES: Record<string, [number, number]> = { Beginner: [9, 9], Expert: [16, 30] }

function game(id: string, difficulty: string, status: string, mineAt?: [number, number]) {
  const [rows, cols] = SIZES[difficulty]
  const cells: CellDto[] = Array.from({ length: rows * cols }, (_, i) => {
    const row = Math.floor(i / cols)
    const col = i % cols
    if (status === 'new') return { row, col, state: 'hidden' }
    const isMine = mineAt !== undefined && row === mineAt[0] && col === mineAt[1]
    return isMine
      ? { row, col, state: status === 'lost' ? 'revealed' : 'hidden', has_mine: true }
      : { row, col, state: 'revealed', adjacent: 0 }
  })
  return { id, difficulty, status, board: { rows, cols, cells } }
}

function respond(status: number, body: unknown) {
  return Promise.resolve({ ok: status < 400, status, json: () => Promise.resolve(body) })
}

async function finishGame(difficulty: string, finished: unknown, next?: unknown) {
  const fetchMock = vi
    .fn()
    .mockImplementationOnce(() => respond(201, game('g-1', difficulty, 'new')))
    .mockImplementationOnce(() => respond(200, finished))
  if (next) fetchMock.mockImplementationOnce(() => respond(201, next))
  vi.stubGlobal('fetch', fetchMock)
  const user = userEvent.setup()
  render(<App />)
  await user.click(screen.getByRole('button', { name: new RegExp(difficulty, 'i') }))
  const cells = await screen.findAllByRole('button', { name: '' })
  await user.click(cells[0])
  await screen.findByRole('status')
  return { user, fetchMock }
}

beforeEach(() => {
  window.history.pushState({}, '', '/')
})

afterEach(() => {
  vi.unstubAllGlobals()
})

test('GAME-STORY-003-S1: after winning, Play again creates a new game with the same difficulty', async () => {
  // GIVEN
  const { user, fetchMock } = await finishGame(
    'Beginner',
    game('g-1', 'Beginner', 'won', [8, 8]),
    game('g-2', 'Beginner', 'new'),
  )

  // WHEN
  await user.click(screen.getByRole('button', { name: /play again/i }))

  // THEN
  const [url, options] = fetchMock.mock.calls[2]
  expect(url).toBe('/games')
  expect(JSON.parse(options.body)).toEqual({ difficulty: 'Beginner' })
  await waitFor(() => expect(window.location.pathname).toBe('/game/g-2'))
  await waitFor(() => expect(screen.getAllByRole('button', { name: '' })).toHaveLength(81))
})

test('GAME-STORY-003-S2: after losing, Play again creates a new game with the same difficulty', async () => {
  // GIVEN
  const { user, fetchMock } = await finishGame(
    'Expert',
    game('g-1', 'Expert', 'lost', [0, 0]),
    game('g-2', 'Expert', 'new'),
  )

  // WHEN
  await user.click(screen.getByRole('button', { name: /play again/i }))

  // THEN
  const [url, options] = fetchMock.mock.calls[2]
  expect(url).toBe('/games')
  expect(JSON.parse(options.body)).toEqual({ difficulty: 'Expert' })
  await waitFor(() => expect(window.location.pathname).toBe('/game/g-2'))
  await waitFor(() => expect(screen.getAllByRole('button', { name: '' })).toHaveLength(480))
})

test('GAME-STORY-003-S3: Change difficulty returns to the difficulty selector', async () => {
  // GIVEN
  const { user } = await finishGame('Beginner', game('g-1', 'Beginner', 'won', [8, 8]))

  // WHEN
  await user.click(screen.getByRole('button', { name: /change difficulty/i }))

  // THEN
  await waitFor(() => expect(window.location.pathname).toBe('/'))
  expect(screen.getByText(/select difficulty/i)).toBeInTheDocument()
})
