import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'
import api, { errMsg } from '../services/api'

export const fetchPatients = createAsyncThunk('clinical/patients', async (_, { rejectWithValue }) => {
  try { return (await api.get('/clinical/patients')).data } catch (e) { return rejectWithValue(errMsg(e)) }
})

export const submitQuery = createAsyncThunk('clinical/query', async ({ query, patient_id }, { rejectWithValue }) => {
  try { return { query, ...(await api.post('/clinical/query', { query, patient_id })).data } } catch (e) { return rejectWithValue(errMsg(e)) }
})

export const fetchNotes = createAsyncThunk('clinical/notes', async (pid, { rejectWithValue }) => {
  try { return (await api.get(`/clinical/notes/${pid}`)).data } catch (e) { return rejectWithValue(errMsg(e)) }
})

export const addNote = createAsyncThunk('clinical/addNote', async (body, { rejectWithValue }) => {
  try { return (await api.post('/clinical/notes', body)).data } catch (e) { return rejectWithValue(errMsg(e)) }
})

const slice = createSlice({
  name: 'clinical',
  initialState: { patients: [], selectedPatientId: null, result: null, history: [], notes: [], loading: false, error: null },
  reducers: {
    selectPatient(s, a) { s.selectedPatientId = a.payload; s.result = null; s.notes = []; s.error = null },
    clearError(s) { s.error = null },
  },
  extraReducers: (b) => {
    b.addCase(fetchPatients.fulfilled, (s, a) => {
      s.patients = a.payload
      if (!s.selectedPatientId && a.payload.length) s.selectedPatientId = a.payload[0].patient_id
    })
     .addCase(fetchPatients.rejected, (s, a) => { s.error = a.payload })
     .addCase(submitQuery.pending, (s) => { s.loading = true; s.error = null })
     .addCase(submitQuery.fulfilled, (s, a) => { s.loading = false; s.result = a.payload; s.history = [a.payload, ...s.history].slice(0, 20) })
     .addCase(submitQuery.rejected, (s, a) => { s.loading = false; s.error = a.payload })
     .addCase(fetchNotes.fulfilled, (s, a) => { s.notes = a.payload })
     .addCase(addNote.fulfilled, (s, a) => { s.notes = [a.payload, ...s.notes] })
     .addCase(addNote.rejected, (s, a) => { s.error = a.payload })
  },
})

export const { selectPatient, clearError } = slice.actions
export default slice.reducer
