import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, vi } from 'vitest'
import App from '../App'

beforeEach(() => {
  window.history.pushState({}, '', '/')
})

afterEach(() => {
  vi.unstubAllGlobals()
})

test('GAME-STORY-001-S1: select Beginner, navigate to game, and display 9x9 grid', async () => {
  // GIVEN
  const mockFetch = vi.fn()
  vi.stubGlobal('fetch', mockFetch)

  const gameId = 'game-123'
  mockFetch.mockResolvedValueOnce({
    ok: true,
    status: 201,
    json: async () => ({
      id: gameId,
      difficulty: 'Beginner',
      status: 'new',
      board: {
        rows: 9,
        cols: 9,
        cells: Array.from({ length: 81 }, (_, idx) => ({
          row: Math.floor(idx / 9),
          col: idx % 9,
          state: 'hidden',
        })),
      },
    }),
  })

  const user = userEvent.setup()

  // beforeEach handles URL reset

  // WHEN
  render(<App />)

  // The app should initially show the difficulty selector
  const beginnerButton = screen.getByRole('button', { name: /beginner/i })
  await user.click(beginnerButton)

  // THEN
  // Verify the URL changed to /game/{id}
  await waitFor(() => {
    expect(window.location.pathname).toBe(`/game/${gameId}`)
  })

  // Verify the board is displayed with exactly 81 cells
  const cells = await screen.findAllByRole('button', { name: '' })
  expect(cells).toHaveLength(81)

  // Verify all cells are unrevealed (no numbers shown)
  cells.forEach((cell) => {
    expect(cell.textContent).toBe('')
  })

  vi.unstubAllGlobals()
})

test('GAME-STORY-001-S2: select Intermediate, navigate to game, and display 16x16 grid', async () => {
  // GIVEN
  const gameId = 'game-456'
  const mockFetch = vi.fn().mockImplementationOnce(() =>
    Promise.resolve({
      ok: true,
      status: 201,
      json: () =>
        Promise.resolve({
          id: gameId,
          difficulty: 'Intermediate',
          status: 'new',
          board: {
            rows: 16,
            cols: 16,
            cells: Array.from({ length: 256 }, (_, idx) => ({
              row: Math.floor(idx / 16),
              col: idx % 16,
              state: 'hidden',
            })),
          },
        }),
    })
  )
  vi.stubGlobal('fetch', mockFetch)

  const user = userEvent.setup()

  // WHEN
  render(<App />)

  const intermediateButton = screen.getByRole('button', {
    name: /intermediate/i,
  })
  await user.click(intermediateButton)

  // THEN
  await waitFor(() => {
    expect(window.location.pathname).toBe(`/game/${gameId}`)
  })

  const cells = await screen.findAllByRole('button', { name: '' })
  expect(cells).toHaveLength(256)

  vi.unstubAllGlobals()
})

test('GAME-STORY-001-S3: select Expert, navigate to game, and display 16x30 grid', async () => {
  // GIVEN
  const mockFetch = vi.fn()
  vi.stubGlobal('fetch', mockFetch)

  const gameId = 'game-789'
  mockFetch.mockResolvedValueOnce({
    ok: true,
    status: 201,
    json: async () => ({
      id: gameId,
      difficulty: 'Expert',
      status: 'new',
      board: {
        rows: 16,
        cols: 30,
        cells: Array.from({ length: 480 }, (_, idx) => ({
          row: Math.floor(idx / 30),
          col: idx % 30,
          state: 'hidden',
        })),
      },
    }),
  })

  const user = userEvent.setup()

  // WHEN
  render(<App />)

  const expertButton = screen.getByRole('button', { name: /expert/i })
  await user.click(expertButton)

  // THEN
  await waitFor(() => {
    expect(window.location.pathname).toBe(`/game/${gameId}`)
  })

  const cells = await screen.findAllByRole('button', { name: '' })
  expect(cells).toHaveLength(480)

  vi.unstubAllGlobals()
})

// NOTE: GAME-STORY-001-S4 (invalid difficulty) is covered by the backend E2E tests only as it has no UI path.
