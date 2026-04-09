import { ReactNode } from 'react'
import Header from './Header'
import Sidebar from './Sidebar'

interface MainLayoutProps {
  children: ReactNode
}

export default function MainLayout({ children }: MainLayoutProps) {
  return (
    <div className="min-h-screen font-bms" style={{ background: 'linear-gradient(180deg, #F7F6F5 0%, #FFFFFF 50%, #F7F6F5 100%)' }}>
      <Header />
      <Sidebar />
      <main className="ml-60 mt-14 p-6 min-h-screen">
        {children}
      </main>
    </div>
  )
}
