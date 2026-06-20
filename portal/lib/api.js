import axios from 'axios'

const api = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL || '/api',
  headers: {
    'Authorization': `Bearer ${typeof window !== 'undefined' ? localStorage.getItem('token') : ''}`,
  },
})

export const invoices = {
  list: (params) => api.get('/v1/invoices', { params }),
  create: (data, idempotencyKey) => api.post('/v1/invoices', data, {
    headers: { 'Idempotency-Key': idempotencyKey }
  }),
  get: (id) => api.get(`/v1/invoices/${id}`),
}

export const tenants = {
  list: () => api.get('/v1/tenants'),
  onboard: (data) => api.post('/v1/tenants/onboard', data),
  get: (id) => api.get(`/v1/tenants/${id}`),
}

export const search = {
  byIRN: (irn) => api.get(`/v1/invoices/search?irn=${irn}`),
  byDocNumber: (docNumber) => api.get(`/v1/invoices/search?docNumber=${docNumber}`),
}

export default api
