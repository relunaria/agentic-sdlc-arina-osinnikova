import { useEffect, useState } from 'react'
import { BrowserRouter, Routes, Route, useParams, useLocation, useNavigate } from 'react-router-dom'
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
  const navigate = useNavigate()
  const apiUrl = import.meta.env.VITE_API_URL || ''
  const stateGame = location.state as GameState | null
  const fromState = stateGame && stateGame.id === id ? stateGame : null
  const [loaded, setLoaded] = useState<GameState | null>(null)
  const [notFound, setNotFound] = useState(false)

  useEffect(() => {
    if (fromState || !id) return
    let cancelled = false
    setNotFound(false)
    fetch(`${apiUrl}/games/${id}`)
      .then(async (response) => {
        if (cancelled) return
        if (response.ok) setLoaded(await response.json())
        else setNotFound(true)
      })
      .catch(() => {
        if (!cancelled) setNotFound(true)
      })
    return () => {
      cancelled = true
    }
  }, [id, fromState, apiUrl])

  async function playAgain(difficulty: string) {
    const response = await fetch(`${apiUrl}/games`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ difficulty }),
    })
    if (!response.ok) return
    const game = await response.json()
    navigate(`/game/${game.id}`, { state: game })
  }

  const gameState = fromState ?? (loaded && loaded.id === id ? loaded : null)

  if (notFound) {
    return (
      <div className="not-found">
        <p>Game not found</p>
        <button onClick={() => navigate('/')}>New game</button>
      </div>
    )
  }

  if (!gameState) {
    return <div>Loading…</div>
  }

  return (
    <Board
      key={gameState.id}
      gameState={gameState}
      onPlayAgain={playAgain}
      onChangeDifficulty={() => navigate('/')}
    />
  )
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
