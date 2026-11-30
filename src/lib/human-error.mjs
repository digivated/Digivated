// What people see when something fails: the server's own plain-English message, or a calm
// fallback. Browser and code errors ("Failed to fetch", "Cannot read properties of undefined")
// are never shown to visitors.
export function humanError(error, fallback = 'Something went wrong. Please try again.') {
  if (!error || typeof error.message !== 'string' || !error.message.trim()) return fallback;
  if (error instanceof TypeError || error instanceof SyntaxError || error instanceof ReferenceError || error instanceof RangeError) return fallback;
  if (error.name === 'AbortError' || error.name === 'TimeoutError') return 'That took too long. Please try again.';
  return error.message;
}
