import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, expect, test, vi } from 'vitest'
import App from '../App'

type CellDto = { row: number; col: number; state: string; adjacent?: number }

function hiddenCells(rows: number, cols: number): CellDto[] {
  return Array.from({ length: rows * cols }, (_, i) => ({
    row: Math.floor(i / cols),
    col: i % cols,
    state: 'hidden',
  }))
}

function game(status: string, cells: CellDto[]) {
  return { id: 'g-1', difficulty: 'Beginner', status, board: { rows: 9, cols: 9, cells } }
}

function respond(status: number, body: unknown) {
  return Promise.resolve({ ok: status < 400, status, json: () => Promise.resolve(body) })
}

async function startBeginnerGame() {
  const user = userEvent.setup()
  render(<App />)
  await user.click(screen.getByRole('button', { name: /beginner/i }))
  const cells = await screen.findAllByRole('button', { name: '' })
  return { user, cells }
}

beforeEach(() => {
  window.history.pushState({}, '', '/')
})

afterEach(() => {
  vi.unstubAllGlobals()
})

test('REVEAL-STORY-001-S1: first click reveals the cell and shows its count', async () => {
  // GIVEN
  const revealed = hiddenCells(9, 9).map((c) =>
    c.row === 4 && c.col === 4 ? { ...c, state: 'revealed', adjacent: 2 } : c,
  )
  const fetchMock = vi
    .fn()
    .mockImplementationOnce(() => respond(201, game('new', hiddenCells(9, 9))))
    .mockImplementationOnce(() => respond(200, game('in_progress', revealed)))
  vi.stubGlobal('fetch', fetchMock)
  const { user, cells } = await startBeginnerGame()

  // WHEN
  await user.click(cells[4 * 9 + 4])

  // THEN
  const [url, options] = fetchMock.mock.calls[1]
  expect(url).toBe('/games/g-1/reveal')
  expect(JSON.parse(options.body)).toEqual({ row: 4, col: 4 })
  const cell = await screen.findByRole('button', { name: '2' })
  expect(cell).toBeDisabled()
})

test('REVEAL-STORY-001-S2: first click on an empty cell shows the flood-fill area', async () => {
  // GIVEN
  const flooded = hiddenCells(9, 9).map((c) =>
    c.row < 3 && c.col < 5 ? { ...c, state: 'revealed', adjacent: 0 } : c,
  )
  const fetchMock = vi
    .fn()
    .mockImplementationOnce(() => respond(201, game('new', hiddenCells(9, 9))))
    .mockImplementationOnce(() => respond(200, game('in_progress', flooded)))
  vi.stubGlobal('fetch', fetchMock)
  const { user, cells } = await startBeginnerGame()

  // WHEN
  await user.click(cells[0])

  // THEN
  await waitFor(() => {
    const disabled = screen.getAllByRole('button').filter((b) => b.hasAttribute('disabled'))
    expect(disabled).toHaveLength(15)
  })
})

// REVEAL-STORY-001-S3..S5 (409, 422, 404) are covered by backend E2E tests in
// tests/test_e2e_reveal_story_001.py; the UI error messages belong to GAME-STORY-004.
