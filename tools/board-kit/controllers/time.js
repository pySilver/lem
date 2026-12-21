// How the board says a length of time, as lem_board_model.span and ago say it on the server.
export function span (ms) {
  const s = Math.max(0, Math.round(ms / 1000))
  if (s < 60) return `${s}s`
  const m = Math.floor(s / 60)
  if (m < 10) return `${m}m ${String(s % 60).padStart(2, '0')}s`
  if (m < 60) return `${m}m`
  const hours = Math.floor(m / 60)
  return hours < 48 ? `${hours}h ${String(m % 60).padStart(2, '0')}m` : `${Math.floor(hours / 24)}d ${hours % 24}h`
}
export const ago = ms => (ms < 5000 ? 'just now' : `${span(ms)} ago`)
