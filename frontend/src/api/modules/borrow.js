import request from '../request.js'
export const getBorrows = (params) => request.get('/borrow/list', { params })
export const getBorrowDetail = (id) => request.get(`/borrow/detail/${id}`)
export const createBorrow = (data) => request.post('/borrow/create', data)
export const returnBorrow = (id) => request.post(`/borrow/return/${id}`)
export const exportBorrows = () => request.get('/borrow/export', { responseType: 'blob' })
