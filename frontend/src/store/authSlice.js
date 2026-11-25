import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'
import api, { errMsg } from '../services/api'

const stored = (() => {
  try { return JSON.parse(localStorage.getItem('clinicaliq_user')) } catch { return null }
})()
const token = localStorage.getItem('clinicaliq_token')

export const loginThunk = createAsyncThunk('auth/login', async ({ username, password }, { rejectWithValue }) => {
  try {
    const { data } = await api.post('/auth/login', { username, password })
    localStorage.setItem('clinicaliq_token', data.access_token)
    localStorage.setItem('clinicaliq_user', JSON.stringify(data.user))
    return data
  } catch (e) {
    return rejectWithValue(errMsg(e))
  }
})

const authSlice = createSlice({
  name: 'auth',
  initialState: { user: token ? stored : null, token: token || null, isAuthenticated: !!(token && stored), loading: false, error: null },
  reducers: {
    logout(state) {
      localStorage.removeItem('clinicaliq_token')
      localStorage.removeItem('clinicaliq_user')
      state.user = null; state.token = null; state.isAuthenticated = false
    },
  },
  extraReducers: (b) => {
    b.addCase(loginThunk.pending, (s) => { s.loading = true; s.error = null })
     .addCase(loginThunk.fulfilled, (s, a) => { s.loading = false; s.user = a.payload.user; s.token = a.payload.access_token; s.isAuthenticated = true })
     .addCase(loginThunk.rejected, (s, a) => { s.loading = false; s.error = a.payload })
  },
})

export const { logout } = authSlice.actions
export default authSlice.reducer
