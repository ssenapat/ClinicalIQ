import { configureStore } from '@reduxjs/toolkit'
import auth from './authSlice'
import clinical from './clinicalSlice'

export default configureStore({ reducer: { auth, clinical } })
