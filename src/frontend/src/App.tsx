import { useEffect } from 'react'
import { BrowserRouter, Routes, Route } from 'react-router-dom'
import Home from './pages/Home'
import AddBirthday from './pages/AddBirthday'
import EditBirthday from './pages/EditBirthday'
import Milestones from './pages/Milestones'
import Settings from './pages/Settings'
import WebApp from '@twa-dev/sdk'

import { useTelegramTheme } from '@/lib/theme'

function App() {
  useTelegramTheme()
  useEffect(() => {
    // Notify Telegram that the app is ready
    WebApp.ready()
    try {
      WebApp.expand()
    } catch (e) {
      console.log("Not in Telegram")
    }
  }, [])

  return (
    <BrowserRouter basename="/birthday-bot">
      <div className="min-h-screen bg-background text-foreground font-sans antialiased text-base">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/add" element={<AddBirthday />} />
          <Route path="/edit/:id" element={<EditBirthday />} />
          <Route path="/milestones" element={<Milestones />} />
          <Route path="/settings" element={<Settings />} />
        </Routes>
      </div>
    </BrowserRouter>
  )
}

export default App
