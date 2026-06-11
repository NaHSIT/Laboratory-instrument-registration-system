import request from '../request.js'
export const getInstruments = (params) => request.get('/instrument/list', { params })
export const getAvailableInstruments = () => request.get('/instrument/available')
export const getInstrumentDetail = (id) => request.get(`/instrument/detail/${id}`)
export const createInstrument = (data) => request.post('/instrument/create', data)
export const updateInstrument = (id, data) => request.put(`/instrument/update/${id}`, data)
export const updateInstrumentLocation = (id, data) => request.put(`/instrument/location/${id}`, data)
export const deleteInstrument = (id) => request.delete(`/instrument/delete/${id}`)
