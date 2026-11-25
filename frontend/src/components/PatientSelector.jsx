import { useDispatch, useSelector } from 'react-redux'
import { selectPatient } from '../store/clinicalSlice'

export default function PatientSelector() {
  const dispatch = useDispatch()
  const { patients, selectedPatientId } = useSelector((s) => s.clinical)
  const role = useSelector((s) => s.auth.user.role)
  const sel = patients.find((p) => p.patient_id === selectedPatientId)

  if (role === 'patient' || patients.length <= 1) {
    return <div className="text-sm"><span className="text-slate-500">Patient: </span>{sel ? `${sel.patient_name} (${sel.patient_id})` : '—'}</div>
  }
  return (
    <label className="text-sm flex items-center gap-2">
      <span className="text-slate-500">Patient:</span>
      <select className="border rounded px-2 py-1" value={selectedPatientId || ''} onChange={(e) => dispatch(selectPatient(e.target.value))}>
        {patients.map((p) => <option key={p.patient_id} value={p.patient_id}>{p.patient_name} ({p.patient_id})</option>)}
      </select>
    </label>
  )
}
