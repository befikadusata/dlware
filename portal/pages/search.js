import { useState } from 'react'
import { search } from '../../lib/api'

export default function SearchPage() {
  const [query, setQuery] = useState('')
  const [searchBy, setSearchBy] = useState('irn')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)

  const handleSearch = async (e) => {
    e.preventDefault()
    if (!query) return
    setLoading(true)
    try {
      const data = searchBy === 'irn'
        ? await search.byIRN(query)
        : await search.byDocNumber(query)
      setResult(data.data)
    } catch (err) {
      setResult({ error: err.response?.data?.detail || 'Not found' })
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="p-6 max-w-2xl mx-auto">
      <h1 className="text-2xl font-bold mb-6">IRN / Document Search</h1>

      <form onSubmit={handleSearch} className="bg-white p-6 rounded-lg shadow space-y-4">
        <div>
          <label className="block text-sm font-medium mb-2">Search By</label>
          <select value={searchBy} onChange={(e) => setSearchBy(e.target.value)}
            className="border rounded px-3 py-2 w-full">
            <option value="irn">IRN</option>
            <option value="docNumber">Document Number</option>
          </select>
        </div>

        <div>
          <label className="block text-sm font-medium mb-2">
            {searchBy === 'irn' ? 'IRN' : 'Document Number'}
          </label>
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder={searchBy === 'irn' ? 'Enter IRN...' : 'Enter document number...'}
            className="border rounded px-3 py-2 w-full"
            required
          />
        </div>

        <button type="submit" disabled={loading}
          className="bg-indigo-600 text-white px-4 py-2 rounded hover:bg-indigo-700 disabled:opacity-50">
          {loading ? 'Searching...' : 'Search'}
        </button>
      </form>

      {result && (
        <div className="mt-6 bg-white p-6 rounded-lg shadow">
          <h2 className="text-lg font-semibold mb-4">Result</h2>
          {result.error ? (
            <p className="text-red-600">{result.error}</p>
          ) : (
            <dl className="grid grid-cols-2 gap-4">
              <div><dt className="text-sm text-gray-500">IRN</dt><dd className="font-mono text-sm">{result.irn}</dd></div>
              <div><dt className="text-sm text-gray-500">Status</dt><dd>{result.status}</dd></div>
              <div><dt className="text-sm text-gray-500">Document #</dt><dd>{result.docNumber}</dd></div>
              <div><dt className="text-sm text-gray-500">Registered</dt><dd>{result.registered_at ? new Date(result.registered_at).toLocaleString() : '-'}</dd></div>
            </dl>
          )}
        </div>
      )}
    </div>
  )
}
