'use client'

import React, { createContext, useContext, useState, useEffect } from 'react'
import { useAuth } from './AuthContext'
import axios from 'axios'

interface PaymentContextType {
  paymentStatus: 'unpaid' | 'pending' | 'paid'
  canChat: boolean
  loading: boolean
  createPaymentSession: () => Promise<void>
  checkPaymentStatus: () => Promise<void>
}

const PaymentContext = createContext<PaymentContextType | undefined>(undefined)

export function PaymentProvider({ children }: { children: React.ReactNode }) {
  const [paymentStatus, setPaymentStatus] = useState<'unpaid' | 'pending' | 'paid'>('unpaid')
  const [canChat, setCanChat] = useState(false)
  const [loading, setLoading] = useState(false)
  const { user, token } = useAuth()

  const checkPaymentStatus = async () => {
    if (!token || !user) return

    try {
      const response = await axios.get('/api/v1/payment/status', {
        headers: {
          Authorization: `Bearer ${token}`
        }
      })
      
      setPaymentStatus(response.data.payment_status)
      setCanChat(response.data.can_chat)
    } catch (error) {
      console.error('Failed to check payment status:', error)
    }
  }

  const createPaymentSession = async () => {
    if (!token) return

    setLoading(true)
    try {
      const response = await axios.post('/api/v1/payment/create-session', {}, {
        headers: {
          Authorization: `Bearer ${token}`
        }
      })
      
      // Stripe Checkoutページにリダイレクト
      window.location.href = response.data.checkout_url
    } catch (error) {
      console.error('Failed to create payment session:', error)
      setLoading(false)
    }
  }

  useEffect(() => {
    if (user && token) {
      checkPaymentStatus()
    }
  }, [user, token])

  return (
    <PaymentContext.Provider value={{
      paymentStatus,
      canChat,
      loading,
      createPaymentSession,
      checkPaymentStatus
    }}>
      {children}
    </PaymentContext.Provider>
  )
}

export function usePayment() {
  const context = useContext(PaymentContext)
  if (context === undefined) {
    throw new Error('usePayment must be used within a PaymentProvider')
  }
  return context
}
