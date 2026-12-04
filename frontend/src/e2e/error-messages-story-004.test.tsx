import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, expect, test, vi } from 'vitest'
import App from '../App'

function newGame() {
  const cells = Array.from({ length: 81 }, (_, i) => ({ row: Math.floor(i / 9), col: i % 9, state: 'hidden' }))
  return { id: 'g-1', difficulty: 'Beginner', status: 'in_progress', board: { rows: 9, cols: 9, cells } }
}

function respond(status: number, body: unknown) {
  return Promise.resolve({ ok: status < 400, status, json: () => Promise.resolve(body) })
}

async function revealWith(response: () => Promise<unknown>) {
  const fetchMock = vi
    .fn()
    .mockImplementationOnce(() => respond(201, newGame()))
    .mockImplementationOnce(response)
  vi.stubGlobal('fetch', fetchMock)
  const user = userEvent.setup()
  render(<App />)
  await user.click(screen.getByRole('button', { name: /beginner/i }))
  const cells = await screen.findAllByRole('button', { name: '' })
  await user.click(cells[0])
  return cells
}

beforeEach(() => {
  window.history.pushState({}, '', '/')
})

afterEach(() => {
  vi.unstubAllGlobals()
})

test('GAME-STORY-004-S1: 5xx shows Server unavailable and the board stays usable', async () => {
  // GIVEN / WHEN
  const cells = await revealWith(() => respond(503, { detail: 'Service Unavailable' }))

  // THEN
  expect(await screen.findByRole('alert')).toHaveTextContent('Server unavailable, try again')
  expect(screen.getAllByRole('button', { name: '' })).toHaveLength(81)
  expect(cells[1]).toBeEnabled()
})

test('GAME-STORY-004-S2: 404 shows Game not found and the board stays visible', async () => {
  // GIVEN / WHEN
  await revealWith(() => respond(404, { detail: 'Game not found' }))

  // THEN
  expect(await screen.findByRole('alert')).toHaveTextContent('Game not found')
  expect(screen.getAllByRole('button', { name: '' })).toHaveLength(81)
})

test('GAME-STORY-004-S3: 409 shows Game already finished and the board is non-interactive', async () => {
  // GIVEN / WHEN
  await revealWith(() => respond(409, { detail: 'Game already finished' }))

  // THEN
  expect(await screen.findByRole('alert')).toHaveTextContent('Game already finished')
  for (const cell of screen.getAllByRole('button', { name: '' })) expect(cell).toBeDisabled()
})

test('GAME-STORY-004-S4: 422 shows Invalid coordinates and the board stays usable', async () => {
  // GIVEN / WHEN
  const cells = await revealWith(() => respond(422, { detail: 'Invalid coordinates' }))

  // THEN
  expect(await screen.findByRole('alert')).toHaveTextContent('Invalid coordinates')
  expect(cells[1]).toBeEnabled()
})
