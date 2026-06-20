import { useState } from 'react'
import { invoices } from '../../lib/api'
import { useRouter } from 'next/router'
import { v4 as uuidv4 } from 'uuid'

export default function NewInvoicePage() {
  const router = useRouter()
  const [buyer, setBuyer] = useState({ tin: '', legalName: '', region: '1', wereda: '' })
  const [items, setItems] = useState([{ itemCode: '', description: '', quantity: 1, unitPrice: 0, taxCode: 'VAT15', nature: 'goods' }])
  const [paymentMode, setPaymentMode] = useState('CASH')

  const addItem = () => setItems([...items, { itemCode: '', description: '', quantity: 1, unitPrice: 0, taxCode: 'VAT15', nature: 'goods' }])

  const updateItem = (index, field, value) => {
    const newItems = [...items]
    newItems[index][field] = value
    setItems(newItems)
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    try {
      const idempotencyKey = uuidv4()
      await invoices.create({ buyer, items, paymentMode }, idempotencyKey)
      router.push('/invoices')
    } catch (err) {
      alert('Failed to create invoice: ' + err.message)
    }
  }

  return (
    <div className="p-6 max-w-4xl mx-auto">
      <h1 className="text-2xl font-bold mb-6">New Invoice</h1>
      <form onSubmit={handleSubmit} className="space-y-6">
        <div className="bg-white p-6 rounded-lg shadow">
          <h2 className="text-lg font-semibold mb-4">Buyer Details</h2>
          <div className="grid grid-cols-2 gap-4">
            <input placeholder="TIN" value={buyer.tin} onChange={(e) => setBuyer({...buyer, tin: e.target.value})}
              className="border rounded px-3 py-2" required />
            <input placeholder="Legal Name" value={buyer.legalName} onChange={(e) => setBuyer({...buyer, legalName: e.target.value})}
              className="border rounded px-3 py-2" required />
          </div>
        </div>

        <div className="bg-white p-6 rounded-lg shadow">
          <h2 className="text-lg font-semibold mb-4">Items</h2>
          {items.map((item, i) => (
            <div key={i} className="grid grid-cols-6 gap-2 mb-2">
              <input placeholder="Code" value={item.itemCode} onChange={(e) => updateItem(i, 'itemCode', e.target.value)}
                className="border rounded px-2 py-1" />
              <input placeholder="Description" value={item.description} onChange={(e) => updateItem(i, 'description', e.target.value)}
                className="border rounded px-2 py-1 col-span-2" />
              <input type="number" placeholder="Qty" value={item.quantity} onChange={(e) => updateItem(i, 'quantity', Number(e.target.value))}
                className="border rounded px-2 py-1" />
              <input type="number" placeholder="Price" value={item.unitPrice} onChange={(e) => updateItem(i, 'unitPrice', Number(e.target.value))}
                className="border rounded px-2 py-1" />
              <select value={item.taxCode} onChange={(e) => updateItem(i, 'taxCode', e.target.value)}
                className="border rounded px-2 py-1">
                <option value="VAT15">VAT15</option>
                <option value="ZERO">ZERO</option>
                <option value="EXEMPT">EXEMPT</option>
              </select>
            </div>
          ))}
          <button type="button" onClick={addItem} className="text-indigo-600 text-sm">+ Add Item</button>
        </div>

        <div className="bg-white p-6 rounded-lg shadow">
          <label className="block mb-2">Payment Mode</label>
          <select value={paymentMode} onChange={(e) => setPaymentMode(e.target.value)}
            className="border rounded px-3 py-2">
            <option value="CASH">Cash</option>
            <option value="CREDIT">Credit</option>
            <option value="BANK_TRANSFER">Bank Transfer</option>
          </select>
        </div>

        <button type="submit" className="bg-indigo-600 text-white px-6 py-2 rounded hover:bg-indigo-700">
          Submit Invoice
        </button>
      </form>
    </div>
  )
}
