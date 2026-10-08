/**
 * Persistence adapter for filter + threshold state.
 *
 * Uses `window.storage` ONLY. localStorage is never touched anywhere in this app.
 * `window.storage` is not a standard web API, so nothing about its shape is assumed:
 *   - it may be absent entirely
 *   - it may expose getItem/setItem, or get/set, or behave as a plain object
 *   - any of those may be synchronous OR return a Promise
 *   - any of those may throw
 * Every read and write is wrapped in try/catch. If anything at all goes wrong the
 * app falls back to an in-memory Map and keeps rendering normally.
 */

const memory = new Map()

function host() {
  try {
    if (typeof window === 'undefined') return null
    const s = window.storage
    if (!s) return null
    return s
  } catch {
    return null
  }
}

const PROBE_KEY = '__celeste.pnl.probe__'
let probed // cached: probing on every render would hammer the host

/**
 * Reports where state is ACTUALLY going, by attempting a real guarded write and
 * read of a sentinel key.
 *
 * Sniffing for the presence of `getItem` is not enough: a host that exposes the
 * method and then throws on every call reported "saved to window.storage" while
 * the app was silently running on the in-memory fallback, so the UI told the
 * user their filters would survive a reload when they would not. The rule this
 * whole app runs on — never report an assumption as a measurement — applies to
 * its own plumbing too.
 */
export function storageKind() {
  if (probed !== undefined) return probed
  const s = host()
  if (!s) return (probed = 'memory')
  try {
    let w
    if (typeof s.setItem === 'function') w = s.setItem(PROBE_KEY, '1')
    else if (typeof s.set === 'function') w = s.set(PROBE_KEY, '1')
    else s[PROBE_KEY] = '1'
    // An async host cannot be confirmed synchronously; the write not throwing is
    // as much as can be established here, and it is reported as its own state.
    if (w && typeof w.then === 'function') {
      w.catch(() => {})
      return (probed = 'window.storage')
    }
    let r
    if (typeof s.getItem === 'function') r = s.getItem(PROBE_KEY)
    else if (typeof s.get === 'function') r = s.get(PROBE_KEY)
    else r = s[PROBE_KEY]
    if (r && typeof r.then === 'function') {
      r.catch(() => {})
      return (probed = 'window.storage')
    }
    return (probed = r === null || r === undefined ? 'memory' : 'window.storage')
  } catch {
    return (probed = 'memory')
  }
}

function decode(raw) {
  if (raw === null || raw === undefined) return undefined
  if (typeof raw === 'string') {
    try {
      return JSON.parse(raw)
    } catch {
      return undefined
    }
  }
  if (typeof raw === 'object') return raw
  return undefined
}

/** Synchronous read. Returns `fallback` for absent / async / malformed values. */
export function readSync(key, fallback) {
  const s = host()
  if (s) {
    try {
      let raw
      if (typeof s.getItem === 'function') raw = s.getItem(key)
      else if (typeof s.get === 'function') raw = s.get(key)
      else raw = s[key]
      // A thenable means this host is async -> nothing usable synchronously.
      if (raw && typeof raw.then === 'function') return memRead(key, fallback)
      const val = decode(raw)
      if (val !== undefined) return val
    } catch {
      /* fall through to memory */
    }
  }
  return memRead(key, fallback)
}

function memRead(key, fallback) {
  try {
    const v = memory.get(key)
    return v === undefined ? fallback : v
  } catch {
    return fallback
  }
}

/** Async read, for hosts whose storage returns Promises. Resolves undefined if nothing usable. */
export async function readAsync(key) {
  const s = host()
  if (!s) return undefined
  try {
    let raw
    if (typeof s.getItem === 'function') raw = s.getItem(key)
    else if (typeof s.get === 'function') raw = s.get(key)
    else raw = s[key]
    if (raw && typeof raw.then === 'function') raw = await raw
    return decode(raw)
  } catch {
    return undefined
  }
}

/** Write-through: always mirrors to memory so the app survives a failing host. */
export function write(key, value) {
  try {
    memory.set(key, value)
  } catch {
    /* ignore */
  }
  const s = host()
  if (!s) return false
  try {
    const payload = JSON.stringify(value)
    if (typeof s.setItem === 'function') {
      const r = s.setItem(key, payload)
      if (r && typeof r.catch === 'function') r.catch(() => {})
    } else if (typeof s.set === 'function') {
      const r = s.set(key, payload)
      if (r && typeof r.catch === 'function') r.catch(() => {})
    } else {
      s[key] = payload
    }
    return true
  } catch {
    return false
  }
}
