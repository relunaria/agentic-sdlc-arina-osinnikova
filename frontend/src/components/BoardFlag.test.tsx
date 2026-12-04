import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, expect, test, vi } from 'vitest'
import Board from './Board'

function gameState() {
  return {
    id: 'g-1',
    difficulty: 'Beginner',
    status: 'in_progress',
    board: {
      rows: 2,
      cols: 2,
      cells: [
        { row: 0, col: 0, state: 'hidden' as const },
        { row: 0, col: 1, state: 'flagged' as const },
        { row: 1, col: 0, state: 'hidden' as const },
        { row: 1, col: 1, state: 'revealed' as const, adjacent: 1 },
      ],
    },
  }
}

function setup() {
  const fetchMock = vi.fn((..._args: unknown[]) => new Promise(() => {}))
  vi.stubGlobal('fetch', fetchMock)
  const user = userEvent.setup()
  render(<Board gameState={gameState()} />)
  return { user, fetchMock, cells: screen.getAllByRole('button') }
}

afterEach(() => {
  vi.unstubAllGlobals()
})

test('FLAG-FE-001.1-S1: right-click on a hidden cell sends one flag request and shows a flag at once', async () => {
  // GIVEN
  const { user, fetchMock, cells } = setup()

  // WHEN
  await user.pointer({ keys: '[MouseRight]', target: cells[0] })

  // THEN
  expect(fetchMock).toHaveBeenCalledTimes(1)
  const [url, options] = fetchMock.mock.calls[0]
  expect(url).toBe('/games/g-1/flag')
  expect(JSON.parse((options as RequestInit).body as string)).toEqual({ row: 0, col: 0 })
  expect(cells[0]).toHaveTextContent('🚩')
})

test('FLAG-FE-001.1-S2: right-click on a revealed cell does nothing', async () => {
  // GIVEN
  const { user, fetchMock, cells } = setup()

  // WHEN
  await user.pointer({ keys: '[MouseRight]', target: cells[3] })

  // THEN
  expect(fetchMock).not.toHaveBeenCalled()
  expect(cells[3]).toHaveTextContent('1')
})

test('FLAG-FE-001.2-S1: left-click on a flagged cell does not send a reveal request', async () => {
  // GIVEN
  const { user, fetchMock, cells } = setup()

  // WHEN
  await user.click(cells[1])

  // THEN
  expect(fetchMock).not.toHaveBeenCalled()
  expect(cells[1]).toHaveTextContent('🚩')
})
