'use client'

import { useLanguage } from '@/contexts/LanguageContext'

export default function LanguageSwitch() {
  const { language, setLanguage } = useLanguage()

  return (
    <div className="flex items-center text-sm text-gray-600">
      <button
        onClick={() => setLanguage('ja')}
        className={`hover:text-gray-900 ${language === 'ja' ? 'font-medium text-gray-900' : ''}`}
      >
        日本語
      </button>
      <span className="mx-1">|</span>
      <button
        onClick={() => setLanguage('en')}
        className={`hover:text-gray-900 ${language === 'en' ? 'font-medium text-gray-900' : ''}`}
      >
        English
      </button>
    </div>
  )
}
