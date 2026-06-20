import { useQuery } from 'react-query'
import { invoices } from '../../lib/api'
import Link from 'next/link'
import { useState } from 'react'

export default function InvoicesPage() {
  const [page, setPage] = useState(1)
  const [statusFilter, setStatusFilter] = useState('')
  const { data, isLoading } = useQuery(['invoices', page, statusFilter], () =>
    invoices.list({ page, status: statusFilter }).then(r => r.data)
  )

  if (isLoading) return <div className="p-8">Loading...</div>

  return (
    <div className="p-6">
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-2xl font-bold">Invoices</h1>
        <Link href="/invoices/new">
          <button className="bg-indigo-600 text-white px-4 py-2 rounded hover:bg-indigo-700">
            New Invoice
          </button>
        </Link>
      </div>

      <div className="mb-4">
        <select value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}
          className="border rounded px-3 py-2">
          <option value="">All Status</option>
          <option value="PENDING">Pending</option>
          <option value="REGISTERED">Registered</option>
          <option value="QUEUED">Queued</option>
        </select>
      </div>

      <div className="bg-white shadow rounded-lg overflow-hidden">
        <table className="min-w-full divide-y divide-gray-200">
          <thead className="bg-gray-50">
            <tr>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Doc #</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">IRN</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Date</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-200">
            {data?.invoices?.map((inv) => (
              <tr key={inv.id}>
                <td className="px-6 py-4">{inv.docNumber}</td>
                <td className="px-6 py-4 font-mono text-sm">{inv.irn?.slice(0, 16)}...</td>
                <td className="px-6 py-4">
                  <span className={`px-2 py-1 text-xs rounded ${
                    inv.status === 'REGISTERED' ? 'bg-green-100 text-green-800' :
                    inv.status === 'PENDING' ? 'bg-yellow-100 text-yellow-800' :
                    'bg-gray-100 text-gray-800'
                  }`}>{inv.status}</span>
                </td>
                <td className="px-6 py-4 text-sm">{new Date(inv.created_at).toLocaleDateString()}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
