'use client'

import { useEffect } from 'react'
import { useRouter, useSearchParams } from 'next/navigation'
import { useAuth } from '@/contexts/AuthContext'
import { useLanguage } from '@/contexts/LanguageContext'

export default function AuthSuccess() {
  const router = useRouter()
  const searchParams = useSearchParams()
  const { login } = useAuth()
  const { t, isReady } = useLanguage()

  useEffect(() => {
    const token = searchParams.get('token')
    
    if (token) {
      // トークンを保存してログイン状態にする
      login(token)
      
      // メインページにリダイレクト
      setTimeout(() => {
        router.push('/')
      }, 2000)
    } else {
      // トークンがない場合はエラーページにリダイレクト
      router.push('/auth/error?message=No token received')
    }
  }, [searchParams, login, router])

  return (
    <div className="min-h-screen bg-gray-50 flex items-center justify-center">
      <div className="max-w-md w-full bg-white rounded-lg shadow-md p-6">
        <div className="text-center">
          <div className="w-16 h-16 mx-auto mb-4 bg-green-100 rounded-full flex items-center justify-center">
            <svg className="w-8 h-8 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
            </svg>
          </div>
          <h1 className="text-2xl font-bold text-gray-900 mb-2">
            {isReady ? t('loginSuccess') : ''}
          </h1>
          <p className="text-gray-600 mb-4">
            {isReady ? t('authCompleted') : ''}
          </p>
          <div className="flex justify-center">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
          </div>
        </div>
      </div>
    </div>
  )
}
