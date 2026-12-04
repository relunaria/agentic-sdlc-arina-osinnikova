import { render, screen } from '@testing-library/react'
import { expect, test } from 'vitest'
import MinesCounter from './MinesCounter'

test('FLAG-FE-002.1-S1: Beginner with 3 flags shows 7', () => {
  render(<MinesCounter difficulty="Beginner" flaggedCellCount={3} />)

  expect(screen.getByTestId('mines-counter')).toHaveTextContent('7')
})
