import { useState } from 'react'
import { useNavigate } from 'react-router-dom'

type Difficulty = 'Beginner' | 'Intermediate' | 'Expert'

export default function DifficultySelector() {
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const navigate = useNavigate()
  const apiUrl = import.meta.env.VITE_API_URL || ''

  async function handleSelectDifficulty(difficulty: Difficulty) {
    setIsLoading(true)
    setError(null)
    try {
      const response = await fetch(`${apiUrl}/games`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ difficulty }),
      })

      if (!response.ok) {
        setError('Failed to create game. Please try again.')
        setIsLoading(false)
        return
      }

      const game = await response.json()
      navigate(`/game/${game.id}`, { state: game })
    } catch (err) {
      console.error('Error creating game:', err)
      setError('An error occurred. Please try again.')
      setIsLoading(false)
    }
  }

  return (
    <div className="difficulty">
      <h1>Select Difficulty</h1>
      {error && <div data-testid="error-message">{error}</div>}
      <button
        onClick={() => handleSelectDifficulty('Beginner')}
        disabled={isLoading}
      >
        Beginner
      </button>
      <button
        onClick={() => handleSelectDifficulty('Intermediate')}
        disabled={isLoading}
      >
        Intermediate
      </button>
      <button
        onClick={() => handleSelectDifficulty('Expert')}
        disabled={isLoading}
      >
        Expert
      </button>
    </div>
  )
}
