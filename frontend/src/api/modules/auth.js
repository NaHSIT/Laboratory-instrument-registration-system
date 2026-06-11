import request from '../request.js'
export const login = (data) => request.post('/auth/login', data)
export const logout = () => request.post('/auth/logout')
export const changePassword = (data) => request.post('/auth/change-password', data)
