'use client'

import { useState, useEffect } from 'react'
import axios from 'axios'
import { useAuth } from '@/contexts/AuthContext'
import { useLanguage } from '@/contexts/LanguageContext'

interface Session {
  id: number
  title: string
  created_at: string
  message_count: number
}

interface ChatSidebarProps {
  onSessionSelect: (sessionId: number) => void
  currentSessionId: number | null
}

export default function ChatSidebar({ onSessionSelect, currentSessionId }: ChatSidebarProps) {
  const [sessions, setSessions] = useState<Session[]>([])
  const [loading, setLoading] = useState(false)
  const [loadingMore, setLoadingMore] = useState(false)
  const [isOpen, setIsOpen] = useState(false)
  const [offset, setOffset] = useState(0)
  const [hasMore, setHasMore] = useState(true)
  const [openMenuId, setOpenMenuId] = useState<number | null>(null)
  const { token, user } = useAuth()
  const { t } = useLanguage()

  const LIMIT = 10

  useEffect(() => {
    if (isOpen && token && user && sessions.length === 0) {
      fetchSessions(true)
    }
  }, [isOpen, token, user])

  const fetchSessions = async (reset = false) => {
    const currentOffset = reset ? 0 : offset
    const isInitialLoad = reset || currentOffset === 0
    
    if (isInitialLoad) {
      setLoading(true)
    } else {
      setLoadingMore(true)
    }

    try {
      const response = await axios.get(`/api/v1/sessions?limit=${LIMIT}&offset=${currentOffset}`, {
        headers: { Authorization: `Bearer ${token}` }
      })
      const sessionsData = response.data
      
      if (reset) {
        setSessions(sessionsData)
        setOffset(LIMIT)
      } else {
        setSessions(prev => [...prev, ...sessionsData])
        setOffset(prev => prev + LIMIT)
      }
      
      setHasMore(sessionsData.length === LIMIT)
    } catch (error) {
      console.error('Failed to fetch sessions:', error)
    } finally {
      setLoading(false)
      setLoadingMore(false)
    }
  }

  const loadMore = () => {
    if (!loadingMore && hasMore) {
      fetchSessions(false)
    }
  }

  const createNewSession = async () => {
    if (loading) return
    
    setLoading(true)
    try {
      const response = await axios.post('/api/v1/sessions', 
        { title: t('newChat') },
        { headers: { Authorization: `Bearer ${token}` } }
      )
      setSessions(prev => [response.data, ...prev])
      onSessionSelect(response.data.id)
    } catch (error) {
      console.error('Failed to create session:', error)
    } finally {
      setLoading(false)
    }
  }

  const deleteSession = async (sessionId: number) => {
    if (window.confirm(t('deleteConfirm'))) {
      try {
        await axios.delete(`/api/v1/sessions/${sessionId}`, {
          headers: { Authorization: `Bearer ${token}` }
        })
        setSessions(prev => prev.filter(s => s.id !== sessionId))
        if (currentSessionId === sessionId) {
          onSessionSelect(null)
        }
      } catch (error) {
        console.error('Failed to delete session:', error)
      }
    }
    setOpenMenuId(null)
  }

  const toggleSidebar = () => {
    setIsOpen(!isOpen)
  }

  if (!user) return null

  return (
    <>
      {/* ハンバーガーメニューボタン */}
      <button
        onClick={toggleSidebar}
        className="fixed top-4 left-4 z-50 p-2 bg-gray-800 text-white rounded-md hover:bg-gray-700"
      >
        <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h16" />
        </svg>
      </button>

      {/* オーバーレイ */}
      {isOpen && (
        <div 
          className="fixed inset-0 bg-black bg-opacity-50 z-40"
          onClick={toggleSidebar}
        />
      )}

      {/* サイドバー */}
      <div className={`fixed left-0 top-0 h-full w-64 bg-gray-900 text-white transform transition-transform duration-300 z-50 ${
        isOpen ? 'translate-x-0' : '-translate-x-full'
      }`}>
        <div className="flex flex-col h-full">
          {/* ヘッダー */}
          <div className="p-4 border-b border-gray-700">
            <div className="flex justify-between items-center mb-4">
              <h2 className="text-lg font-semibold">チャット履歴</h2>
              <button
                onClick={toggleSidebar}
                className="p-1 hover:bg-gray-800 rounded"
              >
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>
            <button
              onClick={createNewSession}
              disabled={loading}
              className="w-full px-4 py-2 bg-blue-600 hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed rounded-lg text-sm"
            >
              {loading ? t('creating') : `+ ${t('newChat')}`}
            </button>
          </div>
          
          {/* セッション一覧 */}
          <div className="flex-1 overflow-y-auto">
            {loading && sessions.length === 0 ? (
              <div className="p-4 text-center text-gray-400">読み込み中...</div>
            ) : (
              <>
                {sessions.map((session) => (
                  <div
                    key={session.id}
                    className={`p-3 hover:bg-gray-800 border-b border-gray-700 relative ${
                      currentSessionId === session.id ? 'bg-gray-800' : ''
                    }`}
                  >
                    <div 
                      onClick={() => onSessionSelect(session.id)}
                      className="cursor-pointer flex-1 pr-8"
                    >
                      <div className="text-sm font-medium truncate">{session.title}</div>
                      <div className="text-xs text-gray-400 mt-1">
                        {session.message_count}{t('messagesCount')}
                      </div>
                    </div>
                    
                    {/* オプションボタン */}
                    <button
                      onClick={(e) => {
                        e.stopPropagation()
                        setOpenMenuId(openMenuId === session.id ? null : session.id)
                      }}
                      className="absolute top-2 right-2 p-1 hover:bg-gray-700 rounded"
                    >
                      <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                        <path d="M10 6a2 2 0 110-4 2 2 0 010 4zM10 12a2 2 0 110-4 2 2 0 010 4zM10 18a2 2 0 110-4 2 2 0 010 4z" />
                      </svg>
                    </button>
                    
                    {/* ドロップダウンメニュー */}
                    {openMenuId === session.id && (
                      <div className="absolute top-8 right-2 bg-gray-800 border border-gray-600 rounded shadow-lg z-10">
                        <button
                          onClick={() => deleteSession(session.id)}
                          className="block w-full px-4 py-2 text-left text-red-400 hover:bg-gray-700 text-sm"
                        >
                          {t('delete')}
                        </button>
                      </div>
                    )}
                  </div>
                ))}
                
                {/* もっと表示するボタン */}
                {hasMore && (
                  <div className="p-3">
                    <button
                      onClick={loadMore}
                      disabled={loadingMore}
                      className="w-full px-4 py-2 bg-gray-700 hover:bg-gray-600 disabled:opacity-50 disabled:cursor-not-allowed rounded-lg text-sm"
                    >
                      {loadingMore ? '読み込み中...' : 'もっと表示する'}
                    </button>
                  </div>
                )}
              </>
            )}
          </div>
        </div>
      </div>
    </>
  )
}
