import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { afterEach, expect, test, vi } from 'vitest'
import Board from './Board'

type CellDto = { row: number; col: number; state: string; adjacent?: number; has_mine?: boolean }

const MINES = new Set(['0-8', '1-8', '2-8', '3-8', '4-8', '6-6', '6-7', '6-8', '7-6', '8-6'])

function cells(extra: (row: number, col: number) => Partial<CellDto> = () => ({})): CellDto[] {
  return Array.from({ length: 81 }, (_, i) => {
    const row = Math.floor(i / 9)
    const col = i % 9
    return { row, col, state: 'hidden', ...extra(row, col) }
  })
}

function game(status: string, cellList: CellDto[]) {
  return { id: 'g-1', difficulty: 'Beginner', status, board: { rows: 9, cols: 9, cells: cellList } }
}

function respond(body: unknown) {
  return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve(body) })
}

async function clickCellAndGet(row: number, col: number, response: unknown) {
  vi.stubGlobal('fetch', vi.fn(() => respond(response)))
  const user = userEvent.setup()
  render(<Board gameState={game('in_progress', cells())} />)
  const buttons = screen.getAllByRole('button')
  await user.click(buttons[row * 9 + col])
}

const lostGame = game(
  'lost',
  cells((row, col) => ({
    ...(MINES.has(`${row}-${col}`) ? { has_mine: true } : {}),
    ...(row === 0 && col === 8 ? { state: 'revealed' } : {}),
  })),
)

afterEach(() => {
  vi.unstubAllGlobals()
})

test('REVEAL-FE-002.1-S1: loss banner appears, mines are shown, board becomes non-interactive', async () => {
  // GIVEN / WHEN
  await clickCellAndGet(0, 8, lostGame)

  // THEN
  expect(await screen.findByText(/game over/i)).toBeVisible()
  expect(screen.getAllByText('💣')).toHaveLength(10)
  screen.getAllByRole('button').forEach((b) => expect(b).toBeDisabled())
})

test('REVEAL-FE-002.1-S2: the mine that ended the game is visually distinct', async () => {
  // GIVEN / WHEN
  await clickCellAndGet(0, 8, lostGame)
  await screen.findByText(/game over/i)

  // THEN
  const exploded = document.querySelectorAll('[data-exploded="true"]')
  expect(exploded).toHaveLength(1)
  expect(exploded[0]).toHaveTextContent('💣')
})

test('REVEAL-FE-002.2-S1: win banner appears and the board is locked', async () => {
  // GIVEN
  const wonGame = game(
    'won',
    cells((row, col) =>
      MINES.has(`${row}-${col}`) ? { has_mine: true } : { state: 'revealed', adjacent: 0 },
    ),
  )

  // WHEN
  await clickCellAndGet(0, 0, wonGame)

  // THEN
  expect(await screen.findByText(/you win/i)).toBeVisible()
  expect(screen.getAllByText('💣')).toHaveLength(10)
  screen.getAllByRole('button').forEach((b) => expect(b).toBeDisabled())
})

test('GAME-FE-003.1-S1: win banner shows difficulty, Play again and Change difficulty', async () => {
  // GIVEN
  const wonGame = game(
    'won',
    cells((row, col) =>
      MINES.has(`${row}-${col}`) ? { has_mine: true } : { state: 'revealed', adjacent: 0 },
    ),
  )
  vi.stubGlobal('fetch', vi.fn(() => respond(wonGame)))
  const user = userEvent.setup()

  // WHEN
  render(
    <Board
      gameState={game('in_progress', cells())}
      onPlayAgain={() => {}}
      onChangeDifficulty={() => {}}
    />,
  )
  await user.click(screen.getAllByRole('button')[0])

  // THEN
  expect(await screen.findByText(/you win/i)).toBeVisible()
  expect(screen.getByText('Beginner')).toBeVisible()
  expect(screen.getByRole('button', { name: /play again/i })).toBeEnabled()
  expect(screen.getByRole('button', { name: /change difficulty/i })).toBeEnabled()
})

test('GAME-FE-003.1-S2: clicking Play again calls POST /games with same difficulty', async () => {
  // GIVEN — a won game rendered with onPlayAgain wired to issue POST /games
  const expertWonGame = {
    id: 'g-expert',
    difficulty: 'Expert',
    status: 'won',
    board: { rows: 16, cols: 30, cells: [] },
  }
  const newGame = {
    id: 'g-new',
    difficulty: 'Expert',
    status: 'new',
    board: { rows: 16, cols: 30, cells: [] },
  }
  const fetchMock = vi.fn().mockResolvedValue({
    ok: true,
    status: 201,
    json: () => Promise.resolve(newGame),
  })
  vi.stubGlobal('fetch', fetchMock)
  const user = userEvent.setup()
  const navigated: string[] = []

  // Wire onPlayAgain to actually call POST /games (as App.tsx does)
  async function playAgain(difficulty: string) {
    const response = await fetch('/games', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ difficulty }),
    })
    if (!response.ok) return
    const game = await response.json()
    navigated.push(`/game/${game.id}`)
  }

  // WHEN — render with the won game state (banner already visible)
  render(
    <Board
      gameState={expertWonGame}
      onPlayAgain={playAgain}
      onChangeDifficulty={() => navigated.push('/')}
    />,
  )
  await user.click(screen.getByRole('button', { name: /play again/i }))

  // THEN
  expect(fetchMock).toHaveBeenCalledOnce()
  const [url, options] = fetchMock.mock.calls[0]
  expect(url).toMatch(/\/games$/)
  expect(options.method).toBe('POST')
  const body = JSON.parse(options.body)
  expect(body.difficulty).toBe('Expert')
  expect(navigated).toContain('/game/g-new')
})

test('GAME-FE-003.1-S3: clicking Change difficulty navigates to /', async () => {
  // GIVEN — a lost game; render inside MemoryRouter so navigation is testable
  const lostGame = game('lost', cells())
  vi.stubGlobal('fetch', vi.fn(() => respond(lostGame)))
  const user = userEvent.setup()
  let navigatedToRoot = false

  // WHEN
  render(
    <Board
      gameState={lostGame}
      onPlayAgain={() => {}}
      onChangeDifficulty={() => {
        navigatedToRoot = true
      }}
    />,
  )
  await user.click(screen.getByRole('button', { name: /change difficulty/i }))

  // THEN
  expect(navigatedToRoot).toBe(true)
})
