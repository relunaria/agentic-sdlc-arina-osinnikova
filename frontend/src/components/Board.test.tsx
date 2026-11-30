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
