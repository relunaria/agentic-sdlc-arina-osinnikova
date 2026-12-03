interface Cell {
  row: number
  col: number
  state: 'hidden' | 'revealed'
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
}

export default function Board({ gameState }: BoardProps) {
  const { board } = gameState

  return (
    <div
      className="board"
      style={{
        display: 'grid',
        gridTemplateColumns: `repeat(${board.cols}, 1fr)`,
        gap: '2px',
      }}
    >
      {board.cells.map((cell) => (
        <button
          className="cell"
          key={`${cell.row}-${cell.col}`}
          onClick={() => {
            // Handler will be implemented in next scenario
          }}
        >
          {cell.state === 'revealed' && cell.adjacent ? cell.adjacent : ''}
        </button>
      ))}
    </div>
  )
}
