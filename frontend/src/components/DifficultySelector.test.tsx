import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Routes, Route } from 'react-router-dom'
import { vi } from 'vitest'
import DifficultySelector from './DifficultySelector'

// Mock game page component for routing test
function MockGamePage() {
  return <div data-testid="game-page">Game Page</div>
}

test('GAME-FE-001.1-S1: player selects Beginner and is navigated to the game', async () => {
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
        cells: Array(81).fill({ row: 0, col: 0, state: 'hidden' }),
      },
    }),
  })

  const user = userEvent.setup()

  // WHEN
  render(
    <MemoryRouter initialEntries={['/']}>
      <Routes>
        <Route path="/" element={<DifficultySelector />} />
        <Route path="/game/:id" element={<MockGamePage />} />
      </Routes>
    </MemoryRouter>
  )

  const beginnerButton = screen.getByRole('button', { name: /beginner/i })
  await user.click(beginnerButton)

  // THEN
  await waitFor(() => {
    expect(mockFetch).toHaveBeenCalledWith(
      expect.stringContaining('/games'),
      expect.objectContaining({
        method: 'POST',
        headers: expect.objectContaining({
          'Content-Type': 'application/json',
        }),
        body: JSON.stringify({ difficulty: 'Beginner' }),
      })
    )
  })

  await waitFor(() => {
    expect(screen.getByTestId('game-page')).toBeInTheDocument()
  })

  vi.unstubAllGlobals()
})

test('GAME-FE-001.1-S2: API error during game creation shows an inline error message', async () => {
  // GIVEN
  const mockFetch = vi.fn()
  vi.stubGlobal('fetch', mockFetch)

  mockFetch.mockResolvedValueOnce({
    ok: false,
    status: 422,
    json: async () => ({
      detail: 'Invalid difficulty value',
    }),
  })

  const user = userEvent.setup()

  // WHEN
  render(
    <MemoryRouter initialEntries={['/']}>
      <Routes>
        <Route path="/" element={<DifficultySelector />} />
        <Route path="/game/:id" element={<MockGamePage />} />
      </Routes>
    </MemoryRouter>
  )

  const beginnerButton = screen.getByRole('button', { name: /beginner/i })
  await user.click(beginnerButton)

  // THEN
  await waitFor(() => {
    expect(screen.getByText(/error|failed/i)).toBeInTheDocument()
  })

  expect(window.location.pathname).toBe('/')

  expect(screen.getByRole('button', { name: /beginner/i })).toBeEnabled()
  expect(screen.getByRole('button', { name: /intermediate/i })).toBeEnabled()
  expect(screen.getByRole('button', { name: /expert/i })).toBeEnabled()

  vi.unstubAllGlobals()
})
