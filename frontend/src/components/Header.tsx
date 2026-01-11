'use client'

import { useState, useRef, useEffect } from 'react'
import { useAuth } from '@/contexts/AuthContext'
import { useLanguage } from '@/contexts/LanguageContext'
import LanguageSwitch from './LanguageSwitch'
import Link from 'next/link'

export default function Header() {
  const { user, login, logout, loading } = useAuth()
  const { t, language } = useLanguage()
  const [isSettingsOpen, setIsSettingsOpen] = useState(false)
  const [isUseCasesOpen, setIsUseCasesOpen] = useState(false)
  const dropdownRef = useRef<HTMLDivElement>(null)
  const useCasesRef = useRef<HTMLDivElement>(null)

  // クリック外しでメニューを閉じる
  useEffect(() => {
    function handleClickOutside(event: MouseEvent) {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target as Node)) {
        setIsSettingsOpen(false)
      }
      if (useCasesRef.current && !useCasesRef.current.contains(event.target as Node)) {
        setIsUseCasesOpen(false)
      }
    }

    document.addEventListener('mousedown', handleClickOutside)
    return () => {
      document.removeEventListener('mousedown', handleClickOutside)
    }
  }, [])

  const settingsMenuItems = [
    { key: 'api', href: '/settings/api/' },
    { key: 'plan', href: '/settings/plan/' },
    { key: 'terms', href: '/settings/terms/' },
    { key: 'privacy', href: '/settings/privacy/' },
    { key: 'logout', action: 'logout' },
  ]

  return (
    <header className="bg-white shadow-sm border-b">
      <div className="container mx-auto px-4 py-4">
        <div className="flex justify-between items-center">
          <div className="flex items-center space-x-4 flex-shrink-0">
            <img src="/images/logo.png" alt="Logo" className="w-8 h-8" />
            <h1 className="text-xl font-semibold text-gray-900">
              NorthernBat AI
            </h1>
            
            {/* 活用事例ドロップダウン（常に表示） */}
            <div className="relative" ref={useCasesRef}>
              <button
                onClick={() => setIsUseCasesOpen(!isUseCasesOpen)}
                className="px-3 py-2 text-sm text-gray-700 hover:text-gray-900 hover:bg-gray-100 rounded-md flex items-center gap-1"
              >
                {t('useCases')}
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
                </svg>
              </button>
              
              {isUseCasesOpen && (
                <div className="absolute left-0 mt-2 w-56 bg-white rounded-md shadow-lg border border-gray-200 py-1 z-50">
                  <Link
                    href={`/docs/aider/${language}`}
                    className="block px-4 py-2 text-sm text-gray-700 hover:bg-gray-100"
                    onClick={() => setIsUseCasesOpen(false)}
                  >
                    {t('aiderIntegration')}
                  </Link>
                </div>
              )}
            </div>
          </div>
          
          <div className="flex items-center space-x-3 flex-shrink min-w-0">
            <LanguageSwitch />
            {loading ? (
              <div className="animate-pulse bg-gray-200 h-8 w-20 rounded"></div>
            ) : user ? (
              <div className="flex items-center space-x-4">
                <div className="flex items-center space-x-2">
                  {user.avatar_url && (
                    <img
                      src={user.avatar_url}
                      alt={user.name}
                      className="w-8 h-8 rounded-full"
                    />
                  )}
                  <span className="text-sm text-gray-700 truncate max-w-24">{user.name}</span>
                </div>
                <div className="relative" ref={dropdownRef}>
                  <button
                    onClick={() => setIsSettingsOpen(!isSettingsOpen)}
                    className="p-2 text-gray-600 hover:text-gray-900 hover:bg-gray-100 rounded-md"
                    title={t('settings')}
                  >
                    <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z" />
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                    </svg>
                  </button>
                  
                  {isSettingsOpen && (
                    <div className="absolute right-0 mt-2 w-48 bg-white rounded-md shadow-lg border border-gray-200 py-1 z-50">
                      {settingsMenuItems.map((item) => (
                        item.action === 'logout' ? (
                          <button
                            key={item.key}
                            onClick={() => {
                              logout()
                              setIsSettingsOpen(false)
                            }}
                            className="block w-full text-left px-4 py-2 text-sm text-gray-700 hover:bg-gray-100"
                          >
                            {t(item.key)}
                          </button>
                        ) : (
                          <Link
                            key={item.key}
                            href={item.href}
                            className="block px-4 py-2 text-sm text-gray-700 hover:bg-gray-100"
                            onClick={() => setIsSettingsOpen(false)}
                          >
                            {t(item.key)}
                          </Link>
                        )
                      ))}
                    </div>
                  )}
                </div>
              </div>
            ) : (
              <button
                onClick={() => login()}
                className="px-4 py-2 text-sm text-white bg-blue-600 hover:bg-blue-700 rounded-md"
              >
                {t('login')}
              </button>
            )}
          </div>
        </div>
      </div>
    </header>
  )
}
