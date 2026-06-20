import { useQuery } from 'react-query'
import { invoices, tenants } from '../../lib/api'
import Link from 'next/link'

export default function DashboardPage() {
  const { data: invoiceData } = useQuery(['invoiceStats'], () =>
    invoices.list({ limit: 5 }).then(r => r.data), { refetchInterval: 30000 })

  const { data: tenantData } = useQuery(['tenantCount'], () =>
    tenants.list().then(r => r.data))

  return (
    <div className="p-6">
      <h1 className="text-2xl font-bold mb-6">Dashboard</h1>

      <div className="grid grid-cols-3 gap-6 mb-8">
        <div className="bg-white p-6 rounded-lg shadow">
          <p className="text-sm text-gray-500">Total Tenants</p>
          <p className="text-3xl font-bold">{tenantData?.length || 0}</p>
        </div>
        <div className="bg-white p-6 rounded-lg shadow">
          <p className="text-sm text-gray-500">Registered Invoices</p>
          <p className="text-3xl font-bold text-green-600">
            {invoiceData?.invoices?.filter(i => i.status === 'REGISTERED').length || 0}
          </p>
        </div>
        <div className="bg-white p-6 rounded-lg shadow">
          <p className="text-sm text-gray-500">Queued Invoices</p>
          <p className="text-3xl font-bold text-yellow-600">
            {invoiceData?.invoices?.filter(i => i.status === 'QUEUED').length || 0}
          </p>
        </div>
      </div>

      <div className="bg-white p-6 rounded-lg shadow">
        <div className="flex justify-between items-center mb-4">
          <h2 className="text-lg font-semibold">Recent Invoices</h2>
          <Link href="/invoices">
            <span className="text-indigo-600 text-sm">View All →</span>
          </Link>
        </div>
        <table className="min-w-full">
          <thead>
            <tr className="text-left text-xs text-gray-500 uppercase">
              <th className="pb-2">Doc #</th>
              <th className="pb-2">Status</th>
              <th className="pb-2">Date</th>
            </tr>
          </thead>
          <tbody>
            {invoiceData?.invoices?.slice(0, 5).map((inv) => (
              <tr key={inv.id} className="border-t">
                <td className="py-2">{inv.docNumber}</td>
                <td className="py-2">
                  <span className={`px-2 py-1 text-xs rounded ${
                    inv.status === 'REGISTERED' ? 'bg-green-100' : 'bg-yellow-100'
                  }`}>{inv.status}</span>
                </td>
                <td className="py-2 text-sm">{new Date(inv.created_at).toLocaleDateString()}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
