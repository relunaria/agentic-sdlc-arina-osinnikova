import { useState, type MouseEvent } from 'react'
import MinesCounter from './MinesCounter'
import ErrorBanner, { SERVER_UNAVAILABLE, errorMessage } from './ErrorBanner'

interface Cell {
  row: number
  col: number
  state: 'hidden' | 'revealed' | 'flagged'
  adjacent?: number
  has_mine?: boolean
}

interface GameState {
  id: string
  difficulty: string
  status: string
  board: {
    rows: number
    cols: number
    cells: Cell[]
  }
}

interface BoardProps {
  gameState: GameState
  onPlayAgain?: (difficulty: string) => void
  onChangeDifficulty?: () => void
}

export default function Board({ gameState, onPlayAgain, onChangeDifficulty }: BoardProps) {
  const [currentGameState, setCurrentGameState] = useState<GameState>(gameState)
  const [inFlightCell, setInFlightCell] = useState<string | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [locked, setLocked] = useState(false)
  const { board } = currentGameState
  const apiUrl = import.meta.env.VITE_API_URL || ''

  async function handleCellClick(cell: Cell) {
    // Don't allow click on revealed cells
    if (cell.state === 'revealed' || cell.state === 'flagged') {
      return
    }

    const cellKey = `${cell.row}-${cell.col}`
    setInFlightCell(cellKey)

    try {
      const response = await fetch(`${apiUrl}/games/${currentGameState.id}/reveal`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ row: cell.row, col: cell.col }),
      })

      if (response.ok) {
        const updatedGameState = await response.json()
        setCurrentGameState(updatedGameState)
        setError(null)
      } else {
        setError(await errorMessage(response))
        if (response.status === 409) setLocked(true)
      }
    } catch {
      setError(SERVER_UNAVAILABLE)
    } finally {
      setInFlightCell(null)
    }
  }

  const isOver = currentGameState.status === 'lost' || currentGameState.status === 'won'

  async function handleFlag(event: MouseEvent, cell: Cell) {
    event.preventDefault()
    if (cell.state === 'revealed' || isOver || locked) return
    const previous = currentGameState
    const toggled: Cell['state'] = cell.state === 'flagged' ? 'hidden' : 'flagged'
    setCurrentGameState({
      ...previous,
      board: {
        ...previous.board,
        cells: previous.board.cells.map((c) =>
          c.row === cell.row && c.col === cell.col ? { ...c, state: toggled } : c,
        ),
      },
    })
    try {
      const response = await fetch(`${apiUrl}/games/${previous.id}/flag`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ row: cell.row, col: cell.col }),
      })
      if (response.ok) {
        setCurrentGameState(await response.json())
        setError(null)
      } else {
        setCurrentGameState(previous)
        setError(await errorMessage(response))
        if (response.status === 409) setLocked(true)
      }
    } catch {
      setCurrentGameState(previous)
      setError(SERVER_UNAVAILABLE)
    }
  }

  return (
    <div className="game">
      <MinesCounter
        difficulty={currentGameState.difficulty}
        flaggedCellCount={board.cells.filter((c) => c.state === 'flagged').length}
      />
      <ErrorBanner message={error} />
      {isOver && (
        <div className={`banner banner-${currentGameState.status}`} role="status">
          <span>{currentGameState.status === 'won' ? 'You Win!' : 'Game Over'}</span>
          <span className="banner-difficulty">{currentGameState.difficulty}</span>
          {onPlayAgain && (
            <button className="banner-action" onClick={() => onPlayAgain(currentGameState.difficulty)}>
              Play again
            </button>
          )}
          {onChangeDifficulty && (
            <button className="banner-action" onClick={onChangeDifficulty}>
              Change difficulty
            </button>
          )}
        </div>
      )}
    <div
      className="board"
      style={{
        display: 'grid',
        gridTemplateColumns: `repeat(${board.cols}, 1fr)`,
        gap: '2px',
      }}
    >
      {board.cells.map((cell) => {
        const cellKey = `${cell.row}-${cell.col}`
        const isInFlight = inFlightCell === cellKey
        return (
          <button
            className="cell"
            data-state={cell.state}
            data-exploded={cell.has_mine && cell.state === 'revealed' ? 'true' : undefined}
            key={cellKey}
            disabled={isOver || locked || isInFlight || cell.state === 'revealed'}
            onClick={() => handleCellClick(cell)}
            onContextMenu={(event) => handleFlag(event, cell)}
          >
            {cell.has_mine ? '💣' : cell.state === 'flagged' ? '🚩' : cell.state === 'revealed' && cell.adjacent ? cell.adjacent : ''}
          </button>
        )
      })}
    </div>
    </div>
  )
}
