'use client'

import { AuthProvider } from '@/contexts/AuthContext'
import { LanguageProvider } from '@/contexts/LanguageContext'
import { PaymentProvider } from '@/contexts/PaymentContext'

export default function ClientLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <LanguageProvider>
      <AuthProvider>
        <PaymentProvider>
          {children}
        </PaymentProvider>
      </AuthProvider>
    </LanguageProvider>
  )
}
