'use client'

import { useState, useEffect } from 'react'
import ChatInterface from '@/components/ChatInterface'
import ChatSidebar from '@/components/ChatSidebar'
import Header from '@/components/Header'
import MaintenancePopup from '@/components/MaintenancePopup'
import { useAuth } from '@/contexts/AuthContext'
import { useLanguage } from '@/contexts/LanguageContext'

export default function Home() {
  const [currentSessionId, setCurrentSessionId] = useState<number | null>(null)
  const { user } = useAuth()
  const { t } = useLanguage()

  // ログアウト時にセッション状態をクリア
  useEffect(() => {
    if (!user) {
      setCurrentSessionId(null)
    }
  }, [user])

  return (
    <div className="min-h-screen bg-gray-50">
      <MaintenancePopup />
      <Header />
      <main className="h-[calc(100vh-64px)] relative">
        {user && (
          <ChatSidebar 
            onSessionSelect={setCurrentSessionId}
            currentSessionId={currentSessionId}
          />
        )}
        <div className="h-full flex flex-col">
          {!user && (
            <div className="text-center py-8">
              <h1 className="text-4xl font-bold text-gray-900 mb-4">
                {t('appDescription')}
              </h1>
              <p className="text-lg text-gray-600 mb-8">
                {t('appSubDescription')}
              </p>
            </div>
          )}
          <div className={user ? "flex-1 pl-0" : "max-w-4xl mx-auto w-full px-4"}>
            <ChatInterface 
              currentSessionId={currentSessionId}
              onSessionChange={setCurrentSessionId}
            />
          </div>
        </div>
      </main>
    </div>
  )
}
