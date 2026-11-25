import { useEffect, useState } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { fetchNotes, addNote } from '../store/clinicalSlice'

export default function ClinicalNotes() {
  const dispatch = useDispatch()
  const { selectedPatientId, notes } = useSelector((s) => s.clinical)
  const role = useSelector((s) => s.auth.user.role)
  const [content, setContent] = useState('')
  const canWrite = role !== 'patient'

  useEffect(() => { if (selectedPatientId) dispatch(fetchNotes(selectedPatientId)) }, [selectedPatientId, dispatch])

  const save = async () => {
    const r = await dispatch(addNote({ patient_id: selectedPatientId, content, note_type: 'observation' }))
    if (!r.error) setContent('')
  }

  return (
    <div className="bg-white border rounded p-4 space-y-3">
      <h2 className="font-semibold text-sm">Clinical notes</h2>
      {canWrite && (
        <div className="space-y-2">
          <textarea className="w-full border rounded p-2 text-sm" rows={2} placeholder="Add a note (min 5 chars)" value={content} onChange={(e) => setContent(e.target.value)} />
          <button disabled={content.trim().length < 5} onClick={save} className="bg-slate-700 text-white text-sm px-3 py-1 rounded disabled:opacity-50">Add note</button>
        </div>
      )}
      {notes.length === 0 && <div className="text-xs text-slate-400">No notes.</div>}
      {notes.map((n) => (
        <div key={n.note_id} className="border-t pt-2 text-sm">
          <div className="text-xs text-slate-500">{n.author_name} ({n.author_role}) · {n.note_type} · {new Date(n.created_at).toLocaleString()}</div>
          <div>{n.content}</div>
        </div>
      ))}
    </div>
  )
}
