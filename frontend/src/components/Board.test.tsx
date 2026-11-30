import { render, screen } from '@testing-library/react'
import { vi } from 'vitest'
import Board from './Board'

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
