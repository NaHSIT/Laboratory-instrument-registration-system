import request from '../request.js'
export const getStatistics = () => request.get('/dashboard/statistics')
