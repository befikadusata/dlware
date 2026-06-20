import { useQuery } from 'react-query'
import { invoices } from '../../lib/api'

export default function QueuePage() {
  const { data, isLoading, refetch } = useQuery(['queue'], () =>
    invoices.list({ status: 'QUEUED' }).then(r => r.data),
    { refetchInterval: 5000 }
  )

  if (isLoading) return <div className="p-8">Loading...</div>

  return (
    <div className="p-6">
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-2xl font-bold">Queue Monitor</h1>
        <button onClick={() => refetch()} className="bg-indigo-600 text-white px-4 py-2 rounded text-sm">
          Refresh
        </button>
      </div>

      <div className="bg-white shadow rounded-lg overflow-hidden">
        <table className="min-w-full divide-y divide-gray-200">
          <thead className="bg-gray-50">
            <tr>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Doc #</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Tenant</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Created</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Attempts</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Next Retry</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-200">
            {data?.invoices?.map((inv) => (
              <tr key={inv.id}>
                <td className="px-6 py-4">{inv.docNumber}</td>
                <td className="px-6 py-4">{inv.tenantId?.slice(0, 8)}</td>
                <td className="px-6 py-4 text-sm">{new Date(inv.created_at).toLocaleString()}</td>
                <td className="px-6 py-4">{inv.outbox?.attempts || 0}</td>
                <td className="px-6 py-4 text-sm">{inv.outbox?.next_retry_at ? new Date(inv.outbox.next_retry_at).toLocaleString() : '-'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="mt-4 text-sm text-gray-500">
        Total Queued: {data?.total || 0} | Auto-refreshing every 5s
      </div>
    </div>
  )
}
