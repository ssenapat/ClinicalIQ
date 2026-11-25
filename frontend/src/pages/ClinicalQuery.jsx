import { useEffect, useState } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { fetchPatients, submitQuery, clearError } from '../store/clinicalSlice'
import PatientSelector from '../components/PatientSelector'
import ResponseDisplay from '../components/ResponseDisplay'
import ClinicalNotes from '../components/ClinicalNotes'

const EXAMPLES = {
  patient: [
    'What do my blood test results mean?',
    'Do I have any drug allergies I should know about?',
    'Are any of my lab values outside the normal range?',
    'Explain my latest chest X-ray result in simple terms',
    'Which medicines should I avoid because of my allergies?',
    'What does my haemoglobin level tell me about my health?',
    'Is my cholesterol level a concern?',
    'What follow-up tests might my doctor recommend?',
    'Can you explain my kidney function results?',
    'What should I ask my doctor at my next appointment?',
    'Are there any warning signs in my results I should act on?',
  ],
  clinician: [
    'Interpret CBC with differential and flag abnormalities',
    'Check allergy risks before prescribing NSAIDs',
    'Summarise abnormal lab values and their clinical significance',
    'Are there cross-reactivity risks with this patient\'s documented allergies?',
    'Review renal function and suggest dose adjustments to consider',
    'What differential diagnoses fit the current lab and imaging findings?',
    'Is it safe to prescribe a penicillin-class antibiotic?',
    'Summarise the latest imaging findings and recommended follow-up',
    'Check the current medications for contraindications',
    'Trend the thyroid function results and interpret them',
    'List critical findings that need urgent action',
  ],
  radiologist: [
    'Analyse chest X-ray report findings',
    'Summarise imaging history',
    'Give the impression and differential diagnoses for the latest imaging',
    'Are there contrast allergy risks before ordering a CT with contrast?',
    'What follow-up imaging is recommended for the current findings?',
    'Correlate the imaging findings with the abnormal lab values',
    'Highlight incidental findings that need follow-up',
    'Compare the latest imaging findings with prior studies',
    'Summarise relevant clinical history for the imaging request',
    'Flag any safety concerns before the next imaging procedure',
    'What urgent findings should be communicated to the clinician?',
  ],
  coordinator: [
    'Summarise pending actions for this patient',
    'List allergy alerts for care planning',
    'Which follow-up tests and appointments should be scheduled?',
    'Summarise the care plan priorities for this patient',
    'Which abnormal results still need clinician review?',
    'List medications to avoid based on documented allergies',
    'Give a brief handover summary of this patient\'s condition',
    'What imaging or lab follow-ups are outstanding?',
    'Identify safety alerts that need escalation',
    'Summarise the patient\'s chronic conditions and monitoring needs',
    'What should be documented in the next clinical note?',
  ],
}

export default function ClinicalQuery() {
  const dispatch = useDispatch()
  const role = useSelector((s) => s.auth.user.role)
  const { selectedPatientId, result, history, loading, error } = useSelector((s) => s.clinical)
  const [query, setQuery] = useState('')
  const [showAll, setShowAll] = useState(false)

  useEffect(() => { dispatch(fetchPatients()) }, [dispatch])

  const submit = () => selectedPatientId && dispatch(submitQuery({ query: query.trim(), patient_id: selectedPatientId }))
  const valid = query.trim().length >= 5 && selectedPatientId && !loading

  return (
    <main className="max-w-6xl mx-auto p-6 grid gap-6 lg:grid-cols-3">
      <section className="lg:col-span-2 space-y-4">
        <PatientSelector />
        <textarea className="w-full border rounded p-3 text-sm" rows={4} maxLength={2000} placeholder="Ask a clinical question…" value={query} onChange={(e) => { setQuery(e.target.value); if (error) dispatch(clearError()) }} />
        <div className="flex flex-wrap gap-2">
          {(showAll ? (EXAMPLES[role] || []) : (EXAMPLES[role] || []).slice(0, 4)).map((ex) => <button key={ex} onClick={() => setQuery(ex)} className="text-xs bg-slate-100 hover:bg-slate-200 rounded-full px-3 py-1">{ex}</button>)}
          {(EXAMPLES[role] || []).length > 4 && <button onClick={() => setShowAll(!showAll)} className="text-xs text-blue-600 hover:underline px-2">{showAll ? 'Show fewer' : `Show ${(EXAMPLES[role] || []).length - 4} more`}</button>}
        </div>
        <button disabled={!valid} onClick={submit} className="bg-blue-600 text-white px-4 py-2 rounded disabled:opacity-50">{loading ? 'Analysing…' : 'Submit'}</button>
        {error && <div className="text-sm text-red-600">{error}</div>}
        <ResponseDisplay result={result} />
      </section>
      <aside className="space-y-4">
        <ClinicalNotes />
        {history.length > 0 && (
          <div className="bg-white border rounded p-4">
            <h2 className="font-semibold text-sm mb-2">Recent queries</h2>
            {history.map((h, i) => <div key={i} className="text-xs text-slate-600 truncate border-t py-1">{h.patient_id}: {h.query}</div>)}
          </div>
        )}
      </aside>
    </main>
  )
}
