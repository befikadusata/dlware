import Link from 'next/link'
import { useRouter } from 'next/router'

export default function Layout({ children }) {
  const router = useRouter()

  const navItems = [
    { name: 'Dashboard', href: '/', icon: '📊' },
    { name: 'Invoices', href: '/invoices', icon: '📄' },
    { name: 'New Invoice', href: '/invoices/new', icon: '➕' },
    { name: 'Tenants', href: '/tenants', icon: '🏢' },
    { name: 'Queue', href: '/queue', icon: '⏳' },
    { name: 'Search', href: '/search', icon: '🔍' },
  ]

  return (
    <div className="min-h-screen bg-gray-50">
      <nav className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex space-x-8 h-16">
            <div className="flex items-center">
              <span className="text-xl font-bold text-indigo-600">Dlware</span>
            </div>
            <div className="flex space-x-4">
              {navItems.map((item) => (
                <Link key={item.href} href={item.href}>
                  <span className={`inline-flex items-center px-3 py-2 text-sm font-medium ${
                    router.pathname === item.href
                      ? 'text-indigo-600 border-b-2 border-indigo-600'
                      : 'text-gray-500 hover:text-gray-700'
                  }`}>
                    <span className="mr-2">{item.icon}</span>
                    {item.name}
                  </span>
                </Link>
              ))}
            </div>
          </div>
        </div>
      </nav>
      <main className="max-w-7xl mx-auto py-6 sm:px-6 lg:px-8">
        {children}
      </main>
    </div>
  )
}
