import { useDispatch, useSelector } from 'react-redux'
import { logout } from '../store/authSlice'

const COLORS = { patient: 'bg-blue-100 text-blue-700', clinician: 'bg-green-100 text-green-700', radiologist: 'bg-purple-100 text-purple-700', coordinator: 'bg-orange-100 text-orange-700' }

export default function Header() {
  const dispatch = useDispatch()
  const user = useSelector((s) => s.auth.user)
  return (
    <header className="bg-white border-b px-6 py-3 flex items-center justify-between">
      <div className="font-bold text-lg text-slate-800">ClinicalIQ</div>
      <div className="flex items-center gap-3 text-sm">
        <span>{user.full_name}</span>
        <span className={`px-2 py-0.5 rounded-full text-xs ${COLORS[user.role] || 'bg-slate-100'}`}>{user.role}</span>
        <button onClick={() => dispatch(logout())} className="text-slate-500 hover:text-slate-800">Sign out</button>
      </div>
    </header>
  )
}
