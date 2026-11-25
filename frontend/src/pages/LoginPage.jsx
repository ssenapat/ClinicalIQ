import { useState } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { loginThunk } from '../store/authSlice'

const HINTS = [
  ['Patient', 'patient.james', 'Patient@2024'],
  ['Clinician', 'dr.mitchell', 'Doctor@2024'],
  ['Radiologist', 'rad.reed', 'Radiol@2024'],
]

export default function LoginPage() {
  const dispatch = useDispatch()
  const { loading, error } = useSelector((s) => s.auth)
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')

  const submit = (e) => { e.preventDefault(); dispatch(loginThunk({ username, password })) }

  return (
    <div className="min-h-screen flex items-center justify-center p-4">
      <form onSubmit={submit} className="bg-white w-full max-w-md rounded-xl shadow p-8 space-y-4">
        <h1 className="text-2xl font-bold text-slate-800">ClinicalIQ</h1>
        <p className="text-sm text-slate-500">Sign in to continue</p>
        <input className="w-full border rounded px-3 py-2" placeholder="Username" value={username} onChange={(e) => setUsername(e.target.value)} autoFocus />
        <input className="w-full border rounded px-3 py-2" type="password" placeholder="Password" value={password} onChange={(e) => setPassword(e.target.value)} />
        {error && <div className="text-sm text-red-600">{error}</div>}
        <button disabled={loading || !username || !password} className="w-full bg-blue-600 text-white rounded py-2 disabled:opacity-50">
          {loading ? 'Signing in…' : 'Sign in'}
        </button>
        <div className="pt-2 border-t text-xs text-slate-500 space-y-1">
          <div>Quick fill (see TEST_CREDENTIALS.md):</div>
          {HINTS.map(([r, u, p]) => (
            <button type="button" key={u} onClick={() => { setUsername(u); setPassword(p) }} className="block text-blue-600 hover:underline">
              {r}: {u}
            </button>
          ))}
        </div>
      </form>
    </div>
  )
}
