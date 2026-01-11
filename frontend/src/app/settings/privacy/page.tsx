'use client'

import { useAuth } from '@/contexts/AuthContext'
import { useLanguage } from '@/contexts/LanguageContext'
import { useRouter } from 'next/navigation'
import Link from 'next/link'

export default function PrivacyPage() {
  const { user } = useAuth()
  const { t } = useLanguage()
  const router = useRouter()

  if (!user) {
    router.push('/')
    return null
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="container mx-auto px-4 py-8">
        <div className="max-w-4xl mx-auto">
          <div className="mb-6">
            <Link href="/" className="text-blue-600 hover:text-blue-800">
              {t('backToChat')}
            </Link>
          </div>

          <h1 className="text-3xl font-bold text-gray-900 mb-8">{t('privacyTitle')}</h1>

          <div className="bg-white rounded-lg shadow p-8">
            <p className="text-sm text-gray-500 mb-8">
              {t('privacyLastUpdated')}: 2024年9月8日 / September 8, 2024
            </p>

            <div className="space-y-8">
              <section>
                <h2 className="text-xl font-semibold text-gray-900 mb-4">
                  1. {t('privacyDataHandling')}
                </h2>
                <p className="text-gray-700 leading-relaxed">
                  {t('privacyDataHandlingText')}
                </p>
              </section>

              <section>
                <h2 className="text-xl font-semibold text-gray-900 mb-4">
                  2. {t('privacyContentOwnership')}
                </h2>
                <p className="text-gray-700 leading-relaxed">
                  {t('privacyContentOwnershipText')}
                </p>
              </section>

              <section>
                <h2 className="text-xl font-semibold text-gray-900 mb-4">
                  3. {t('privacyPersonalInfo')}
                </h2>
                <p className="text-gray-700 leading-relaxed">
                  {t('privacyPersonalInfoText')}
                </p>
              </section>

              <section>
                <h2 className="text-xl font-semibold text-gray-900 mb-4">
                  4. {t('privacyThirdParty')}
                </h2>
                <p className="text-gray-700 leading-relaxed">
                  {t('privacyThirdPartyText')}
                </p>
              </section>

              <section>
                <h2 className="text-xl font-semibold text-gray-900 mb-4">
                  5. {t('privacyCookies')}
                </h2>
                <p className="text-gray-700 leading-relaxed">
                  {t('privacyCookiesText')}
                </p>
              </section>

              <section>
                <h2 className="text-xl font-semibold text-gray-900 mb-4">
                  6. {t('privacyChanges')}
                </h2>
                <p className="text-gray-700 leading-relaxed">
                  {t('privacyChangesText')}
                </p>
              </section>

              <section>
                <h2 className="text-xl font-semibold text-gray-900 mb-4">
                  7. {t('privacyContact')}
                </h2>
                <p className="text-gray-700 leading-relaxed mb-4">
                  {t('privacyContactText')}
                </p>
                <p className="text-blue-600">
                  <a href="mailto:m2ad0504@outlook.jp" className="hover:underline">
                    m2ad0504@outlook.jp
                  </a>
                </p>
              </section>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
