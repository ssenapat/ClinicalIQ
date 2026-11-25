import { useSelector } from 'react-redux'
import LoginPage from './pages/LoginPage'
import ClinicalQuery from './pages/ClinicalQuery'
import Header from './components/Header'

export default function App() {
  const ok = useSelector((s) => s.auth.isAuthenticated)
  if (!ok) return <LoginPage />
  return (
    <div className="min-h-screen">
      <Header />
      <ClinicalQuery />
    </div>
  )
}
