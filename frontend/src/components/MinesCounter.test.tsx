import { render, screen } from '@testing-library/react'
import { expect, test } from 'vitest'
import MinesCounter from './MinesCounter'

test('FLAG-FE-002.1-S1: Beginner with 3 flags shows 7', () => {
  render(<MinesCounter difficulty="Beginner" flaggedCellCount={3} />)

  expect(screen.getByTestId('mines-counter')).toHaveTextContent('7')
})

test('FLAG-FE-002.1-S2: counter updates when flags change', () => {
  const { rerender } = render(<MinesCounter difficulty="Intermediate" flaggedCellCount={2} />)
  expect(screen.getByTestId('mines-counter')).toHaveTextContent('38')

  rerender(<MinesCounter difficulty="Intermediate" flaggedCellCount={4} />)

  expect(screen.getByTestId('mines-counter')).toHaveTextContent('36')
})
