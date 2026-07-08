export const AUTH_STORAGE_KEY = 'student-results-auth'

export function emptyAuthSession() {
  return {
    user: null,
    accessToken: null,
    refreshToken: null,
  }
}

export function getStoredAuth() {
  const stored = localStorage.getItem(AUTH_STORAGE_KEY)

  if (!stored) {
    return emptyAuthSession()
  }

  try {
    return JSON.parse(stored)
  } catch {
    localStorage.removeItem(AUTH_STORAGE_KEY)
    return emptyAuthSession()
  }
}

export function saveStoredAuth(session) {
  // MVP persistence: localStorage keeps users logged in after refresh.
  // For production, prefer httpOnly cookies, refresh token rotation, CSRF protection,
  // HTTPS, short token lifetimes, and stricter session invalidation.
  localStorage.setItem(AUTH_STORAGE_KEY, JSON.stringify(session))
}

export function clearStoredAuth() {
  localStorage.removeItem(AUTH_STORAGE_KEY)
}
