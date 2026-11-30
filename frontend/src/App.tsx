import { BrowserRouter, Routes, Route, useParams, useLocation } from 'react-router-dom'
import DifficultySelector from './components/DifficultySelector'
import Board from './components/Board'
import './App.css'

interface GameState {
  id: string
  difficulty: string
  status: string
  board: {
    rows: number
    cols: number
    cells: Array<{
      row: number
      col: number
      state: string
    }>
  }
}

function GamePage() {
  const { id } = useParams<{ id: string }>()
  const location = useLocation()
  const gameState = (location.state as GameState) || null

  if (!gameState || !id) {
    return <div>Game not found</div>
  }

  return <Board gameState={gameState} />
}

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<DifficultySelector />} />
        <Route path="/game/:id" element={<GamePage />} />
      </Routes>
    </BrowserRouter>
  )
}

export default App
