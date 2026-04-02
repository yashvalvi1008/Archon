import { useState, useEffect, useCallback } from 'react'

/**
 * Generic async data fetching hook with loading/error states.
 * @param {Function} asyncFn - Async function to execute
 * @param {Array} deps - Dependencies to re-run the effect
 * @param {boolean} immediate - Whether to run on mount
 */
export function useAsync(asyncFn, deps = [], immediate = true) {
  const [state, setState] = useState({ data: null, loading: immediate, error: null })

  const execute = useCallback(async (...args) => {
    setState(s => ({ ...s, loading: true, error: null }))
    try {
      const data = await asyncFn(...args)
      setState({ data, loading: false, error: null })
      return data
    } catch (err) {
      setState(s => ({ ...s, loading: false, error: err.message || 'Something went wrong' }))
      throw err
    }
  }, deps) // eslint-disable-line

  useEffect(() => {
    if (immediate) execute()
  }, [execute]) // eslint-disable-line

  const setData = (updater) => setState(s => ({
    ...s,
    data: typeof updater === 'function' ? updater(s.data) : updater,
  }))
  return { ...state, execute, setData }
}
