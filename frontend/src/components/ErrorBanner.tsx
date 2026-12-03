export const SERVER_UNAVAILABLE = 'Server unavailable, try again'

export default function ErrorBanner({ message }: { message: string | null }) {
  if (!message) return null
  return (
    <div className="error-banner" role="alert">
      {message}
    </div>
  )
}

export async function errorMessage(response: Response): Promise<string> {
  if (response.status >= 500) return SERVER_UNAVAILABLE
  try {
    const body = await response.json()
    return typeof body.detail === 'string' ? body.detail : SERVER_UNAVAILABLE
  } catch {
    return SERVER_UNAVAILABLE
  }
}
