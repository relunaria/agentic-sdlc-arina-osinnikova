import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, expect, test, vi } from 'vitest'
import Board from './Board'

const gameState = {
  id: 'g-1',
  difficulty: 'Beginner',
  status: 'in_progress',
  board: {
    rows: 2,
    cols: 2,
    cells: [[0, 0], [0, 1], [1, 0], [1, 1]].map(([row, col]) => ({ row, col, state: 'hidden' as const })),
  },
}

function respond(status: number, body: unknown) {
  return Promise.resolve({ ok: status < 400, status, json: () => Promise.resolve(body) })
}

async function clickFirstCell(fetchImpl: () => Promise<unknown>) {
  vi.stubGlobal('fetch', vi.fn(fetchImpl))
  const user = userEvent.setup()
  render(<Board gameState={gameState} />)
  const cells = screen.getAllByRole('button')
  await user.click(cells[0])
  return cells
}

afterEach(() => {
  vi.unstubAllGlobals()
})

test('GAME-FE-004.1-S1: network error shows Server unavailable and the board stays usable', async () => {
  // GIVEN / WHEN
  const cells = await clickFirstCell(() => Promise.reject(new TypeError('Failed to fetch')))

  // THEN
  expect(await screen.findByRole('alert')).toHaveTextContent('Server unavailable, try again')
  expect(screen.getAllByRole('button')).toHaveLength(4)
  expect(cells[0]).toBeEnabled()
})

test('GAME-FE-004.1-S2: 404 shows the detail message from the backend', async () => {
  // GIVEN / WHEN
  await clickFirstCell(() => respond(404, { detail: 'Game not found' }))

  // THEN
  expect(await screen.findByRole('alert')).toHaveTextContent('Game not found')
})

test('GAME-FE-004.1-S3: 409 shows the detail message and locks the board', async () => {
  // GIVEN / WHEN
  await clickFirstCell(() => respond(409, { detail: 'Game already finished' }))

  // THEN
  expect(await screen.findByRole('alert')).toHaveTextContent('Game already finished')
  for (const cell of screen.getAllByRole('button')) expect(cell).toBeDisabled()
})

test('GAME-FE-004.1-S4: 422 shows the detail message and the board stays usable', async () => {
  // GIVEN / WHEN
  const cells = await clickFirstCell(() => respond(422, { detail: 'Invalid coordinates' }))

  // THEN
  expect(await screen.findByRole('alert')).toHaveTextContent('Invalid coordinates')
  expect(cells[1]).toBeEnabled()
})
