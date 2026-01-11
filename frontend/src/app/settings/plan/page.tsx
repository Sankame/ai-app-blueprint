'use client'

import { useAuth } from '@/contexts/AuthContext'
import { useLanguage } from '@/contexts/LanguageContext'
import { useRouter } from 'next/navigation'
import { useState, useEffect } from 'react'
import Link from 'next/link'
import axios from 'axios'

interface PlanInfo {
  user: {
    id: number
    email: string
    name: string
    avatar_url?: string
  }
  plan: {
    status: string
    trial_count: number
    stripe_customer_id?: string
    cancel_at_period_end: boolean
    current_period_end?: string
    canceled_at?: string
  }
}

export default function PlanPage() {
  const { user, token, logout } = useAuth()
  const { t } = useLanguage()
  const router = useRouter()
  const [planInfo, setPlanInfo] = useState<PlanInfo | null>(null)
  const [loading, setLoading] = useState(true)
  const [cancelling, setCancelling] = useState(false)

  const getSubscriptionLabels = () => {
    if (planInfo?.plan.status === 'active' && planInfo?.plan.cancel_at_period_end) {
      // 期間終了日をそのまま使用（Stripeの値と一致）
      const periodEnd = new Date(planInfo.plan.current_period_end!)
      
      const cancelDateStr = periodEnd.toLocaleDateString('en-US', {
        month: 'short',
        day: 'numeric',
        timeZone: 'UTC'
      })
      
      return {
        primary: 'Active',
        secondary: `Cancels ${cancelDateStr} (UTC)`,
        showSecondary: true
      }
    }
    
    if (planInfo?.plan.status === 'active') {
      return {
        primary: 'Active',
        secondary: null,
        showSecondary: false
      }
    }
    
    return {
      primary: planInfo?.plan.status || 'Unknown',
      secondary: null,
      showSecondary: false
    }
  }

  const getStatusStyle = (status: string) => {
    switch (status) {
      case 'active':
        return 'bg-green-100 text-green-800'
      case 'trialing':
        return 'bg-blue-100 text-blue-800'
      case 'unpaid':
      case 'canceled':
      case 'incomplete':
      case 'past_due':
        return 'bg-gray-100 text-gray-600'
      default:
        return 'bg-gray-100 text-gray-600'
    }
  }

  const showCancelButton = () => {
    return planInfo?.plan.status === 'active' && !planInfo?.plan.cancel_at_period_end
  }

  const showReactivateButton = () => {
    return planInfo?.plan.status === 'active' && planInfo?.plan.cancel_at_period_end
  }

  const fetchPlanInfo = async () => {
    try {
      const response = await axios.get('/auth/plan', {
        headers: { Authorization: `Bearer ${token}` }
      })
      setPlanInfo(response.data)
    } catch (error: any) {
      console.error('Failed to fetch plan info:', error)
      if (error.response?.status === 401) {
        logout()
      }
    }
  }

  const handleCancelSubscription = async () => {
    if (!confirm('サブスクリプションを停止しますか？現在の請求期間終了時に停止されます。')) return
    
    setCancelling(true)
    try {
      await axios.post('/api/v1/payment/cancel-subscription', {}, {
        headers: { Authorization: `Bearer ${token}` }
      })
      alert('サブスクリプションの停止を予約しました。現在の請求期間終了時に停止されます。')
      await fetchPlanInfo()
    } catch (error: any) {
      console.error('Cancel error:', error)
      if (error.response?.status === 400) {
        alert('サブスクリプションが見つからないか、既にキャンセル済みです。')
      } else {
        alert('停止処理でエラーが発生しました。')
      }
    } finally {
      setCancelling(false)
    }
  }

  const handleReactivateSubscription = async () => {
    if (!confirm('サブスクリプションを再開しますか？')) return
    
    setCancelling(true)
    try {
      await axios.post('/api/v1/payment/reactivate-subscription', {}, {
        headers: { Authorization: `Bearer ${token}` }
      })
      alert('サブスクリプションを再開しました。')
      await fetchPlanInfo()
    } catch (error: any) {
      console.error('Reactivate error:', error)
      alert('再開処理でエラーが発生しました。')
    } finally {
      setCancelling(false)
    }
  }

  useEffect(() => {
    if (!user || !token) {
      router.push('/')
      return
    }

    const fetchPlanInfo = async () => {
      try {
        const response = await axios.get('/auth/plan', {
          headers: { Authorization: `Bearer ${token}` }
        })
        setPlanInfo(response.data)
      } catch (error: any) {
        console.error('Failed to fetch plan info:', error)
        if (error.response?.status === 401) {
          // 認証エラーの場合はログアウト処理
          logout()
        }
      } finally {
        setLoading(false)
      }
    }

    fetchPlanInfo()
  }, [user, token, router, logout])

  if (!user) return null

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="container mx-auto px-4 py-8">
        <div className="max-w-4xl mx-auto">
          <div className="mb-6">
            <Link href="/" className="text-blue-600 hover:text-blue-800">
              {t('backToChat')}
            </Link>
          </div>

          <h1 className="text-3xl font-bold text-gray-900 mb-8">{t('plan')}</h1>

          {loading ? (
            <div className="bg-white rounded-lg shadow p-6">
              <div className="animate-pulse">Loading...</div>
            </div>
          ) : planInfo ? (
            <div className="space-y-6">
              <div className="bg-white rounded-lg shadow p-6">
                <h2 className="text-xl font-semibold mb-4">{t('userInfo')}</h2>
                <div className="space-y-2">
                  <p><span className="font-medium">{t('name')}:</span> {planInfo.user.name}</p>
                  <p><span className="font-medium">{t('email')}:</span> {planInfo.user.email}</p>
                </div>
              </div>

              <div className="bg-white rounded-lg shadow p-6">
                <h2 className="text-xl font-semibold mb-4">{t('contractStatus')}</h2>
                <div className="space-y-2">
                  <div className="flex items-center gap-2">
                    <span className="font-medium">{t('status')}:</span>
                    <span className="inline-flex items-center gap-2">
                      <span className={`px-2 py-1 text-sm font-medium rounded ${getStatusStyle(getSubscriptionLabels().primary.toLowerCase())}`}>
                        {getSubscriptionLabels().primary}
                      </span>
                      {getSubscriptionLabels().showSecondary && (
                        <span className="px-2 py-1 bg-gray-100 text-gray-600 text-sm font-medium rounded">
                          {getSubscriptionLabels().secondary}
                        </span>
                      )}
                    </span>
                  </div>
                  {planInfo.plan.stripe_customer_id && (
                    <p><span className="font-medium">{t('stripeId')}:</span> {planInfo.plan.stripe_customer_id}</p>
                  )}
                </div>
                
                {showCancelButton() && (
                  <div className="mt-4 pt-4 border-t">
                    <button
                      onClick={handleCancelSubscription}
                      disabled={cancelling}
                      className="px-4 py-2 bg-red-600 text-white rounded hover:bg-red-700 disabled:opacity-50"
                    >
                      {cancelling ? '処理中...' : 'サブスクリプション停止'}
                    </button>
                    <p className="text-sm text-gray-600 mt-2">
                      ※現在の請求期間終了時に停止されます
                    </p>
                  </div>
                )}
                
                {showReactivateButton() && (
                  <div className="mt-4 pt-4 border-t">
                    <button
                      onClick={handleReactivateSubscription}
                      disabled={cancelling}
                      className="px-4 py-2 bg-green-600 text-white rounded hover:bg-green-700 disabled:opacity-50"
                    >
                      {cancelling ? '処理中...' : '再契約'}
                    </button>
                    <p className="text-sm text-gray-600 mt-2">
                      ※サブスクリプションのキャンセルを取り消します
                    </p>
                  </div>
                )}
              </div>
            </div>
          ) : (
            <div className="bg-white rounded-lg shadow p-6">
              <p className="text-red-600">{t('planInfoError')}</p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
