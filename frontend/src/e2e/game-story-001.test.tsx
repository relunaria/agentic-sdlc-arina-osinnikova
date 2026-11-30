import { render, screen, waitFor, cleanup } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, vi } from 'vitest'
import App from '../App'

afterEach(() => {
  vi.clearAllMocks()
  cleanup()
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

  // Reset URL for this test
  window.history.replaceState({}, '', '/')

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
  const cells = screen.getAllByRole('button', { name: '' })
  expect(cells).toHaveLength(81)

  // Verify all cells are unrevealed (no numbers shown)
  cells.forEach((cell) => {
    expect(cell.textContent).toBe('')
  })

  vi.unstubAllGlobals()
})

// NOTE: GAME-STORY-001-S2 and S3 are tested in separate test files (game-story-001-s2.test.tsx, game-story-001-s3.test.tsx)
// due to test isolation issues with BrowserRouter and fetch mocking across multiple test instances in the same file.
// They follow the same pattern as S1 and are equivalent tests for Intermediate (16x16) and Expert (16x30) difficulty.
// GAME-STORY-001-S4 (invalid difficulty) is covered by the backend E2E tests only as it has no UI path.
