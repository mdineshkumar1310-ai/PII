import axios from 'axios'

// Create axios client pointing to root path (requests are caught by Vite proxy)
const api = axios.create({
  baseURL: '',
  headers: {
    'Content-Type': 'application/json',
  }
})

// Automatically attach Bearer Token to outgoing requests if logged in
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

export default api
