import { useQuery } from 'react-query'
import { tenants } from '../../lib/api'
import Link from 'next/link'

export default function TenantsPage() {
  const { data, isLoading } = useQuery(['tenants'], () => tenants.list().then(r => r.data))

  if (isLoading) return <div className="p-8">Loading...</div>

  return (
    <div className="p-6">
      <h1 className="text-2xl font-bold mb-6">Tenants</h1>
      <div className="bg-white shadow rounded-lg overflow-hidden">
        <table className="min-w-full divide-y divide-gray-200">
          <thead className="bg-gray-50">
            <tr>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">TIN</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Legal Name</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-200">
            {data?.map((t) => (
              <tr key={t.id}>
                <td className="px-6 py-4">{t.tin}</td>
                <td className="px-6 py-4">{t.legalName}</td>
                <td className="px-6 py-4">
                  <span className={`px-2 py-1 text-xs rounded ${t.active ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'}`}>
                    {t.active ? 'Active' : 'Inactive'}
                  </span>
                </td>
                <td className="px-6 py-4">
                  <Link href={`/tenants/${t.id}`}>
                    <span className="text-indigo-600 hover:text-indigo-900">View</span>
                  </Link>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
