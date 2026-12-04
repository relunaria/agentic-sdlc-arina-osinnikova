import { render, screen } from '@testing-library/react'
import { afterEach, expect, test, vi } from 'vitest'
import Board from './Board'

afterEach(() => {
  vi.unstubAllGlobals()
})

test('FLAG-INFRA-002.2-S1: board shows counter 7 for 3 flags without calling the API', () => {
  // GIVEN
  const fetchMock = vi.fn()
  vi.stubGlobal('fetch', fetchMock)
  const cells = Array.from({ length: 81 }, (_, i) => ({
    row: Math.floor(i / 9),
    col: i % 9,
    state: i < 3 ? ('flagged' as const) : ('hidden' as const),
  }))

  // WHEN
  render(
    <Board
      gameState={{ id: 'g-1', difficulty: 'Beginner', status: 'in_progress', board: { rows: 9, cols: 9, cells } }}
    />,
  )

  // THEN
  expect(screen.getByTestId('mines-counter')).toHaveTextContent('7')
  expect(fetchMock).not.toHaveBeenCalled()
})
