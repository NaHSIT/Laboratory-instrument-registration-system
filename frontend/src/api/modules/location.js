import request from '../request'

export const getLocationList = (params) => {
  return request.get('/location/list', { params })
}

export const getAllLocations = () => {
  return request.get('/location/all')
}

export const getLocationDetail = (id) => {
  return request.get(`/location/detail/${id}`)
}

export const createLocation = (data) => {
  return request.post('/location/create', data)
}

export const updateLocation = (id, data) => {
  return request.put(`/location/update/${id}`, data)
}

export const deleteLocation = (id) => {
  return request.delete(`/location/delete/${id}`)
}

export const batchTransfer = (data) => {
  return request.post('/location/batch_transfer', data)
}
