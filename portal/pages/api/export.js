import { invoices } from '../../lib/api'
import XLSX from 'xlsx'

export default async function handler(req, res) {
  if (req.method !== 'GET') return res.status(405).end()

  const { format = 'csv', status } = req.query

  try {
    const response = await invoices.list({ status, limit: 1000 })
    const data = response.data?.invoices || []

    if (format === 'csv') {
      const rows = [
        ['Doc Number', 'IRN', 'Status', 'TIN', 'Date'].join(','),
        ...data.map(inv => [
          inv.docNumber,
          inv.irn || '',
          inv.status,
          inv.tenant?.tin || '',
          new Date(inv.created_at).toISOString()
        ].join(','))
      ].join('\n')

      res.setHeader('Content-Type', 'text/csv')
      res.setHeader('Content-Disposition', 'attachment; filename=invoices.csv')
      return res.send(rows)
    }

    if (format === 'xlsx') {
      const ws = XLSX.utils.json_to_sheet(
        data.map(inv => ({
          'Doc Number': inv.docNumber,
          'IRN': inv.irn || '',
          'Status': inv.status,
          'TIN': inv.tenant?.tin || '',
          'Date': new Date(inv.created_at).toLocaleDateString()
        }))
      )
      const wb = XLSX.utils.book_new()
      XLSX.utils.book_append_sheet(wb, ws, 'Invoices')
      const buf = XLSX.write(wb, { type: 'buffer', bookType: 'xlsx' })
      res.setHeader('Content-Type', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
      res.setHeader('Content-Disposition', 'attachment; filename=invoices.xlsx')
      return res.send(buf)
    }

    res.status(400).json({ error: 'Unsupported format' })
  } catch (err) {
    res.status(500).json({ error: 'Export failed' })
  }
}
