'use client'

import { useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { usePayment } from '@/contexts/PaymentContext'

export default function PaymentSuccess() {
  const router = useRouter()
  const { checkPaymentStatus } = usePayment()

  useEffect(() => {
    // 決済状況を更新
    checkPaymentStatus()
    
    // 3秒後にメインページにリダイレクト
    setTimeout(() => {
      router.push('/')
    }, 3000)
  }, [checkPaymentStatus, router])

  return (
    <div className="min-h-screen bg-gray-50 flex items-center justify-center">
      <div className="max-w-md w-full bg-white rounded-lg shadow-md p-6">
        <div className="text-center">
          <div className="w-16 h-16 mx-auto mb-4 bg-green-100 rounded-full flex items-center justify-center">
            <svg className="w-8 h-8 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
            </svg>
          </div>
          <h1 className="text-2xl font-bold text-gray-900 mb-2">Payment Successful!</h1>
          <p className="text-gray-600 mb-4">
            Thank you for your payment. You now have unlimited access to the chat functionality.
          </p>
          <p className="text-sm text-gray-500">
            Redirecting to main page in 3 seconds...
          </p>
        </div>
      </div>
    </div>
  )
}
