'use client'

import { useAuth } from '@/contexts/AuthContext'
import { useLanguage } from '@/contexts/LanguageContext'
import { useRouter } from 'next/navigation'
import Link from 'next/link'

export default function TermsPage() {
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

          <h1 className="text-3xl font-bold text-gray-900 mb-8">{t('termsTitle')}</h1>

          <div className="bg-white rounded-lg shadow p-8">
            <p className="text-sm text-gray-500 mb-8">
              {t('termsLastUpdated')}: 2024年9月8日 / September 8, 2024
            </p>

            <div className="space-y-8">
              <section>
                <h2 className="text-xl font-semibold text-gray-900 mb-4">
                  1. {t('termsAgreement')}
                </h2>
                <p className="text-gray-700 leading-relaxed">
                  {t('termsAgreementText')}
                </p>
              </section>

              <section>
                <h2 className="text-xl font-semibold text-gray-900 mb-4">
                  2. {t('termsChanges')}
                </h2>
                <p className="text-gray-700 leading-relaxed">
                  {t('termsChangesText')}
                </p>
              </section>

              <section>
                <h2 className="text-xl font-semibold text-gray-900 mb-4">
                  3. {t('termsDisclaimer')}
                </h2>
                <p className="text-gray-700 leading-relaxed">
                  {t('termsDisclaimerText')}
                </p>
              </section>

              <section>
                <h2 className="text-xl font-semibold text-gray-900 mb-4">
                  4. {t('termsProhibited')}
                </h2>
                <p className="text-gray-700 leading-relaxed">
                  {t('termsProhibitedText')}
                </p>
              </section>

              <section>
                <h2 className="text-xl font-semibold text-gray-900 mb-4">
                  5. {t('termsBeta')}
                </h2>
                <p className="text-gray-700 leading-relaxed">
                  {t('termsBetaText')}
                </p>
              </section>

              <section>
                <h2 className="text-xl font-semibold text-gray-900 mb-4">
                  6. {t('termsCustomerInput')}
                </h2>
                <p className="text-gray-700 leading-relaxed">
                  {t('termsCustomerInputText')}
                </p>
              </section>

              <section>
                <h2 className="text-xl font-semibold text-gray-900 mb-4">
                  7. {t('termsOriginality')}
                </h2>
                <p className="text-gray-700 leading-relaxed">
                  {t('termsOriginalityText')}
                </p>
              </section>

              <section>
                <h2 className="text-xl font-semibold text-gray-900 mb-4">
                  8. {t('termsAccount')}
                </h2>
                <p className="text-gray-700 leading-relaxed">
                  {t('termsAccountText')}
                </p>
              </section>

              <section>
                <h2 className="text-xl font-semibold text-gray-900 mb-4">
                  9. {t('termsPayment')}
                </h2>
                <p className="text-gray-700 leading-relaxed">
                  {t('termsPaymentText')}
                </p>
              </section>

              <section>
                <h2 className="text-xl font-semibold text-gray-900 mb-4">
                  10. {t('termsSuspension')}
                </h2>
                <p className="text-gray-700 leading-relaxed">
                  {t('termsSuspensionText')}
                </p>
              </section>

              <section>
                <h2 className="text-xl font-semibold text-gray-900 mb-4">
                  11. {t('termsLiability')}
                </h2>
                <p className="text-gray-700 leading-relaxed">
                  {t('termsLiabilityText')}
                </p>
              </section>

              <section>
                <h2 className="text-xl font-semibold text-gray-900 mb-4">
                  12. {t('termsDispute')}
                </h2>
                <p className="text-gray-700 leading-relaxed">
                  {t('termsDisputeText')}
                </p>
              </section>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
