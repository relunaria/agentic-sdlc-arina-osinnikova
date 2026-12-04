const TOTAL_MINES: Record<string, number> = { Beginner: 10, Intermediate: 40, Expert: 99 }

interface MinesCounterProps {
  difficulty: string
  flaggedCellCount: number
}

export default function MinesCounter({ difficulty, flaggedCellCount }: MinesCounterProps) {
  return (
    <div className="mines-counter" data-testid="mines-counter" aria-label="Mines remaining">
      💣 {(TOTAL_MINES[difficulty] ?? 0) - flaggedCellCount}
    </div>
  )
}
