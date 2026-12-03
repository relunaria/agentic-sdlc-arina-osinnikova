export const SERVER_UNAVAILABLE = 'Server unavailable, try again'

export default function ErrorBanner({ message }: { message: string | null }) {
  if (!message) return null
  return (
    <div className="error-banner" role="alert">
      {message}
    </div>
  )
}
