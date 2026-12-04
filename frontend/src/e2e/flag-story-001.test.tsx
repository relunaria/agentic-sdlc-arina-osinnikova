import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, beforeEach, expect, test, vi } from 'vitest'
import App from '../App'

function newGame(flagged = false) {
  const cells = Array.from({ length: 81 }, (_, i) => ({
    row: Math.floor(i / 9),
    col: i % 9,
    state: flagged && i === 0 ? 'flagged' : 'hidden',
  }))
  return { id: 'g-1', difficulty: 'Beginner', status: 'in_progress', board: { rows: 9, cols: 9, cells } }
}

function respond(status: number, body: unknown) {
  return Promise.resolve({ ok: status < 400, status, json: () => Promise.resolve(body) })
}

async function rightClickFirstCell(flagResponse: () => Promise<unknown>) {
  const fetchMock = vi
    .fn()
    .mockImplementationOnce(() => respond(201, newGame()))
    .mockImplementationOnce(flagResponse)
  vi.stubGlobal('fetch', fetchMock)
  const user = userEvent.setup()
  render(<App />)
  await user.click(screen.getByRole('button', { name: /beginner/i }))
  const cells = await screen.findAllByRole('button', { name: '' })
  await user.pointer({ keys: '[MouseRight]', target: cells[0] })
  return { user, fetchMock, cells }
}

beforeEach(() => {
  window.history.pushState({}, '', '/')
})

afterEach(() => {
  vi.unstubAllGlobals()
})

test('FLAG-STORY-001-S1: right-click flags a hidden cell and the flag blocks reveal', async () => {
  // GIVEN / WHEN
  const { user, fetchMock, cells } = await rightClickFirstCell(() => respond(200, newGame(true)))

  // THEN
  const [url, options] = fetchMock.mock.calls[1]
  expect(url).toBe('/games/g-1/flag')
  expect(JSON.parse(options.body)).toEqual({ row: 0, col: 0 })
  expect(cells[0]).toHaveTextContent('🚩')

  await user.click(cells[0])
  expect(fetchMock).toHaveBeenCalledTimes(2)
})

test('FLAG-STORY-001-S2: 422 from backend shows the message and removes the flag', async () => {
  // GIVEN / WHEN
  const { cells } = await rightClickFirstCell(() => respond(422, { detail: 'Cannot flag a revealed cell' }))

  // THEN
  expect(await screen.findByRole('alert')).toHaveTextContent('Cannot flag a revealed cell')
  expect(cells[0].textContent).toBe('')
})

test('FLAG-STORY-001-S3: 409 from backend shows the message and locks the board', async () => {
  // GIVEN / WHEN
  await rightClickFirstCell(() => respond(409, { detail: 'Game already finished' }))

  // THEN
  expect(await screen.findByRole('alert')).toHaveTextContent('Game already finished')
  for (const cell of screen.getAllByRole('button', { name: '' })) expect(cell).toBeDisabled()
})
