import { render, screen } from '@testing-library/react'
import { vi } from 'vitest'
import userEvent from '@testing-library/user-event'
import Board from './Board'

test('REVEAL-FE-001.1-S1: Clicking a hidden cell sends the correct reveal request', async () => {
  // GIVEN
  let resolveResponse: ((value: any) => void) | null = null
  const responsePromise = new Promise((resolve) => {
    resolveResponse = resolve
  })

  const mockFetch = vi.fn().mockReturnValue(responsePromise)
  vi.stubGlobal('fetch', mockFetch)

  const gameState = {
    id: 'game-123',
    difficulty: 'Beginner',
    status: 'new',
    board: {
      rows: 9,
      cols: 9,
      cells: Array.from({ length: 81 }, (_, idx) => ({
        row: Math.floor(idx / 9),
        col: idx % 9,
        state: 'hidden' as const,
      })),
    },
  }

  // WHEN
  const user = userEvent.setup()
  render(<Board gameState={gameState} />)

  // Click cell at row 2, col 3 (index = 2*9 + 3 = 21)
  const cells = screen.getAllByRole('button', { name: '' })
  await user.click(cells[21])

  // THEN
  // Exactly one POST request is sent
  expect(mockFetch).toHaveBeenCalledTimes(1)

  // Request is to the correct endpoint with correct body
  expect(mockFetch).toHaveBeenCalledWith(
    '/games/game-123/reveal',
    expect.objectContaining({
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ row: 2, col: 3 }),
    })
  )

  // The clicked cell is disabled while request is in-flight
  expect(cells[21]).toBeDisabled()

  // Resolve the response
  resolveResponse!({
    ok: true,
    json: async () => ({
      id: 'game-123',
      difficulty: 'Beginner',
      status: 'in_progress',
      board: {
        rows: 9,
        cols: 9,
        cells: Array.from({ length: 81 }, (_, idx) => ({
          row: Math.floor(idx / 9),
          col: idx % 9,
          state: 'hidden' as const,
        })),
      },
    }),
  })

  // After response resolves, cell should be enabled again
  await vi.waitFor(() => {
    expect(cells[21]).not.toBeDisabled()
  })

  vi.unstubAllGlobals()
})

test('REVEAL-FE-001.1-S2: Clicking an already-revealed cell sends no request', async () => {
  // GIVEN
  const mockFetch = vi.fn()
  vi.stubGlobal('fetch', mockFetch)

  const cells = Array.from({ length: 9 }, (_, idx) => ({
    row: 0,
    col: idx,
    state: idx === 0 ? ('revealed' as const) : ('hidden' as const),
    adjacent: idx === 0 ? 1 : undefined,
  }))

  const gameState = {
    id: 'game-123',
    difficulty: 'Beginner',
    status: 'in_progress',
    board: {
      rows: 1,
      cols: 9,
      cells,
    },
  }

  // WHEN
  render(<Board gameState={gameState} />)

  const buttons = screen.getAllByRole('button')

  // THEN
  // Cell at index 0 should be disabled since it's revealed
  expect(buttons[0]).toBeDisabled()

  // No request is sent when clicking the disabled button
  const user = userEvent.setup()
  await user.click(buttons[0])
  expect(mockFetch).not.toHaveBeenCalled()

  vi.unstubAllGlobals()
})

test('REVEAL-FE-001.2-S1: Revealed numbered cell displays its adjacent count', async () => {
  // GIVEN
  let resolveResponse: ((value: any) => void) | null = null
  const responsePromise = new Promise((resolve) => {
    resolveResponse = resolve
  })

  const mockFetch = vi.fn().mockReturnValue(responsePromise)
  vi.stubGlobal('fetch', mockFetch)

  const gameState = {
    id: 'game-123',
    difficulty: 'Beginner',
    status: 'new',
    board: {
      rows: 9,
      cols: 9,
      cells: Array.from({ length: 81 }, (_, idx) => ({
        row: Math.floor(idx / 9),
        col: idx % 9,
        state: 'hidden' as const,
      })),
    },
  }

  // WHEN
  const user = userEvent.setup()
  const { rerender } = render(<Board gameState={gameState} />)

  // Click cell at (1, 1)
  const cells = screen.getAllByRole('button')
  await user.click(cells[10])

  // Resolve with updated game state where (1, 1) is revealed with adjacent = 3
  resolveResponse!({
    ok: true,
    json: async () => ({
      id: 'game-123',
      difficulty: 'Beginner',
      status: 'in_progress',
      board: {
        rows: 9,
        cols: 9,
        cells: Array.from({ length: 81 }, (_, idx) => {
          if (idx === 10) { // (1, 1)
            return {
              row: 1,
              col: 1,
              state: 'revealed' as const,
              adjacent: 3,
            }
          }
          return {
            row: Math.floor(idx / 9),
            col: idx % 9,
            state: 'hidden' as const,
          }
        }),
      },
    }),
  })

  // Wait for the Board to update
  await vi.waitFor(() => {
    expect(cells[10]).toHaveTextContent('3')
  })

  // THEN
  // The cell displays the adjacent count
  expect(cells[10]).toHaveTextContent('3')

  // The cell is no longer interactive
  expect(cells[10]).toBeDisabled()

  vi.unstubAllGlobals()
})

test('REVEAL-FE-001.2-S2: Flood-fill result reveals multiple cells simultaneously', async () => {
  // GIVEN
  let resolveResponse: ((value: any) => void) | null = null
  const responsePromise = new Promise((resolve) => {
    resolveResponse = resolve
  })

  const mockFetch = vi.fn().mockReturnValue(responsePromise)
  vi.stubGlobal('fetch', mockFetch)

  const gameState = {
    id: 'game-123',
    difficulty: 'Beginner',
    status: 'new',
    board: {
      rows: 9,
      cols: 9,
      cells: Array.from({ length: 81 }, (_, idx) => ({
        row: Math.floor(idx / 9),
        col: idx % 9,
        state: 'hidden' as const,
      })),
    },
  }

  // WHEN
  const user = userEvent.setup()
  render(<Board gameState={gameState} />)

  let cells = screen.getAllByRole('button')
  // Click cell at (0, 0)
  await user.click(cells[0])

  // Resolve with updated game state where multiple cells are revealed (flood-fill result)
  resolveResponse!({
    ok: true,
    json: async () => ({
      id: 'game-123',
      difficulty: 'Beginner',
      status: 'in_progress',
      board: {
        rows: 9,
        cols: 9,
        cells: Array.from({ length: 81 }, (_, idx) => {
          if (idx < 15) { // First 15 cells are revealed
            return {
              row: Math.floor(idx / 9),
              col: idx % 9,
              state: 'revealed' as const,
              adjacent: (idx % 9) === 0 ? 0 : (idx % 9),
            }
          }
          return {
            row: Math.floor(idx / 9),
            col: idx % 9,
            state: 'hidden' as const,
          }
        }),
      },
    }),
  })

  // Wait for update - check text content first
  await vi.waitFor(() => {
    cells = screen.getAllByRole('button')
    // Cell 0 should have no text (adjacent = 0)
    expect(cells[0]).toHaveTextContent('')
    // Cell 1 should have text "1" (adjacent = 1)
    expect(cells[1]).toHaveTextContent('1')
  }, { timeout: 2000 })

  // THEN
  // Re-query cells to get fresh references
  cells = screen.getAllByRole('button')

  // Cells 0-14 should be disabled (revealed)
  for (let i = 0; i < 15; i++) {
    expect(cells[i]).toBeDisabled()
  }

  vi.unstubAllGlobals()
})

test('GAME-FE-001.2-S1: 9×9 grid renders with all cells unrevealed', () => {
  // GIVEN
  const mockFetch = vi.fn()
  vi.stubGlobal('fetch', mockFetch)

  const gameState = {
    id: 'game-123',
    difficulty: 'Beginner',
    status: 'new',
    board: {
      rows: 9,
      cols: 9,
      cells: Array.from({ length: 81 }, (_, idx) => ({
        row: Math.floor(idx / 9),
        col: idx % 9,
        state: 'hidden' as const,
      })),
    },
  }

  // WHEN
  render(<Board gameState={gameState} />)

  // THEN
  // Check that exactly 81 cells are rendered
  const cells = screen.getAllByRole('button', { name: '' })
  expect(cells).toHaveLength(81)

  // Verify no cell displays a number
  cells.forEach((cell) => {
    expect(cell.textContent).toBe('')
  })

  // Verify all cells are interactive (clickable)
  cells.forEach((cell) => {
    expect(cell).not.toHaveAttribute('disabled')
  })

  // Verify no mine icons are displayed
  expect(screen.queryByTestId(/mine-icon/i)).not.toBeInTheDocument()

  vi.unstubAllGlobals()
})

test('GAME-FE-001.2-S2: 16×30 Expert grid renders with correct cell count', () => {
  // GIVEN
  const mockFetch = vi.fn()
  vi.stubGlobal('fetch', mockFetch)

  const gameState = {
    id: 'game-456',
    difficulty: 'Expert',
    status: 'new',
    board: {
      rows: 16,
      cols: 30,
      cells: Array.from({ length: 480 }, (_, idx) => ({
        row: Math.floor(idx / 30),
        col: idx % 30,
        state: 'hidden' as const,
      })),
    },
  }

  // WHEN
  render(<Board gameState={gameState} />)

  // THEN
  // Check that exactly 480 cells are rendered (16 rows × 30 cols)
  const cells = screen.getAllByRole('button', { name: '' })
  expect(cells).toHaveLength(480)

  // Verify grid layout: 30 cells per row
  const container = cells[0].parentElement
  expect(container).toHaveStyle({
    display: 'grid',
    gridTemplateColumns: 'repeat(30, 1fr)',
  })

  vi.unstubAllGlobals()
})
