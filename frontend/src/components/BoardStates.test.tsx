import { render, screen } from '@testing-library/react'
import { expect, test } from 'vitest'
import Board from './Board'

test('GAME-FE-002.2-S1: board renders revealed, flagged and hidden cells', () => {
  // GIVEN
  const cells = Array.from({ length: 81 }, (_, i) => {
    const row = Math.floor(i / 9)
    const col = i % 9
    if (i < 5) return { row, col, state: 'revealed' as const, adjacent: 1 }
    if (i < 7) return { row, col, state: 'flagged' as const }
    return { row, col, state: 'hidden' as const }
  })

  // WHEN
  render(
    <Board
      gameState={{ id: 'g-1', difficulty: 'Beginner', status: 'in_progress', board: { rows: 9, cols: 9, cells } }}
    />,
  )

  // THEN
  expect(screen.getAllByRole('button', { name: '1' })).toHaveLength(5)
  expect(screen.getAllByRole('button', { name: '🚩' })).toHaveLength(2)
  const hidden = screen.getAllByRole('button', { name: '' })
  expect(hidden).toHaveLength(74)
  for (const cell of hidden) expect(cell).toBeEnabled()
})
