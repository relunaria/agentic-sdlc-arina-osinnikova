import { useState } from 'react'
import { useNavigate } from 'react-router-dom'

type Difficulty = 'Beginner' | 'Intermediate' | 'Expert'

export default function DifficultySelector() {
  const [isLoading, setIsLoading] = useState(false)
  const navigate = useNavigate()
  const apiUrl = import.meta.env.VITE_API_URL || ''

  async function handleSelectDifficulty(difficulty: Difficulty) {
    setIsLoading(true)
    try {
      const response = await fetch(`${apiUrl}/games`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ difficulty }),
      })

      if (!response.ok) {
        throw new Error('Failed to create game')
      }

      const game = await response.json()
      navigate(`/game/${game.id}`)
    } catch (error) {
      console.error('Error creating game:', error)
      setIsLoading(false)
    }
  }

  return (
    <div>
      <h1>Select Difficulty</h1>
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
