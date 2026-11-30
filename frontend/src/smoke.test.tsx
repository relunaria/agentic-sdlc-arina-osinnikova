import { render } from '@testing-library/react'
import App from './App'

test('frontend app renders', () => {
  // GIVEN / WHEN
  const { container } = render(<App />)

  // THEN
  expect(container).not.toBeEmptyDOMElement()
})
