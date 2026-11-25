const STYLE = { critical: 'bg-red-50 border-red-400 text-red-800', warning: 'bg-yellow-50 border-yellow-400 text-yellow-800', info: 'bg-blue-50 border-blue-300 text-blue-800' }

export default function SafetyAlerts({ alerts = [] }) {
  if (!alerts.length) return null
  return (
    <div className="space-y-2">
      {alerts.map((a, i) => (
        <div key={i} className={`border-l-4 rounded p-3 text-sm ${STYLE[a.level] || STYLE.info}`}>
          <div className="font-semibold uppercase text-xs">{a.level}</div>
          <div>{a.message}</div>
          {a.action_required && <div className="mt-1 italic">Action: {a.action_required}</div>}
        </div>
      ))}
    </div>
  )
}
