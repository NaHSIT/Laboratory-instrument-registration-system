import request from '../request.js'
export const getTeachers = () => request.get('/teacher/list')
export const getMe = () => request.get('/teacher/me')
export const createTeacher = (data) => request.post('/teacher/create', data)
export const updateTeacher = (id, data) => request.put(`/teacher/update/${id}`, data)
export const deleteTeacher = (id) => request.delete(`/teacher/delete/${id}`)
