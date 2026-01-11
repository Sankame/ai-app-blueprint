'use client'

import { useState, useRef, useEffect } from 'react'
import axios from 'axios'
import { useAuth } from '@/contexts/AuthContext'
import { useLanguage } from '@/contexts/LanguageContext'
import { usePayment } from '@/contexts/PaymentContext'

interface Message {
  id: string
  type: 'user' | 'assistant'
  content: string
  timestamp: Date
}

interface ChatInterfaceProps {
  currentSessionId?: number | null
  onSessionChange?: (sessionId: number) => void
}

export default function ChatInterface({ currentSessionId, onSessionChange }: ChatInterfaceProps = {}) {
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [models, setModels] = useState<string[]>([])
  const [selectedModel, setSelectedModel] = useState('')
  const [messageCount, setMessageCount] = useState(0)
  const trialLimit = parseInt(process.env.TRIAL_MESSAGE_LIMIT!)
  const [trialMessagesRemaining, setTrialMessagesRemaining] = useState(trialLimit)
  const messagesEndRef = useRef<HTMLDivElement>(null)
  const { token, user, login } = useAuth()
  const { t } = useLanguage()
  const { canChat, createPaymentSession, loading: paymentLoading, checkPaymentStatus } = usePayment()

  // Trial状態を初期化（未認証ユーザーのみ）
  useEffect(() => {
    if (!user) {
      loadTrialMessages()
    }
  }, [user])

  // ログイン時のTrial履歴移行処理
  useEffect(() => {
    if (user && token) {
      // ログイン時は常に移行を試行（バックエンドでTrial履歴存在チェック）
      migrateTrialHistory()
    }
  }, [user, token])

  // Trial履歴を認証済みセッションに移行
  const migrateTrialHistory = async () => {
    try {
      const response = await axios.post('/api/v1/trial/migrate', {}, {
        headers: { Authorization: `Bearer ${token}` }
      })
      
      if (response.data.session_id && onSessionChange) {
        // 移行成功時は新しいセッションに切り替え
        onSessionChange(response.data.session_id)
      }
    } catch (error) {
      console.error('Failed to migrate trial history:', error)
      // 移行失敗時はそのまま継続（デグレ防止）
    }
  }

  // Trial履歴とカウントを取得
  const loadTrialMessages = async () => {
    try {
      const response = await axios.get('/api/v1/trial/messages')
      const trialMessages = response.data.messages.map((msg: any, index: number) => ({
        id: `trial-${index}`,
        type: msg.role === 'user' ? 'user' : 'assistant',
        content: msg.content,
        timestamp: new Date()
      }))
      setMessages(trialMessages)
      setTrialMessagesRemaining(response.data.messages_remaining)
    } catch (error) {
      console.error('Failed to load trial messages:', error)
      // エラー時はデフォルト値を使用
      setMessages([])
      setTrialMessagesRemaining(trialLimit)
    }
  }

  // セッション変更時にメッセージを読み込み
  useEffect(() => {
    if (currentSessionId && token) {
      loadSessionMessages(currentSessionId)
    } else if (!currentSessionId && token) {
      // ログイン済みだがセッションがない場合のみクリア
      setMessages([])
    }
    // 未認証時(!token)はTrial履歴を保持
  }, [currentSessionId, token])

  useEffect(() => {
    fetchModels()
  }, [])

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  const loadSessionMessages = async (sessionId: number) => {
    try {
      const response = await axios.get(`/api/v1/sessions/${sessionId}/messages`, {
        headers: { Authorization: `Bearer ${token}` }
      })
      const sessionMessages = response.data.map((msg: any) => ({
        id: msg.id.toString(),
        type: msg.role === 'user' ? 'user' : 'assistant',
        content: msg.content,
        timestamp: new Date(msg.created_at)
      }))
      setMessages(sessionMessages)
      
      // ユーザーメッセージ数をカウントしてmessageCountを更新
      const userMessageCount = sessionMessages.filter((msg: any) => msg.type === 'user').length
      setMessageCount(userMessageCount)
    } catch (error) {
      console.error('Failed to load session messages:', error)
      if (axios.isAxiosError(error) && error.response?.status === 401) {
        localStorage.removeItem('token')
        window.location.reload()
      }
    }
  }

  const fetchModels = async () => {
    try {
      const response = await axios.get('/api/v1/models')
      setModels(response.data.models)
      if (response.data.models.length > 0) {
        // default_modelがあればそれを使用、なければ従来通り最初のモデル
        const defaultModel = response.data.default_model || response.data.models[0]
        setSelectedModel(defaultModel)
      }
    } catch (error) {
      console.error('Failed to fetch models:', error)
    }
  }

  const sendMessage = async () => {
    if (!input.trim() || loading) return

    // ログイン前: Trial制限チェック
    if (!user && trialMessagesRemaining <= 0) {
      login()
      return
    }

    // ログイン後: チャット不可の場合は決済が必要
    if (user && !canChat) {
      await createPaymentSession()
      return
    }

    const userMessage: Message = {
      id: Date.now().toString(),
      type: 'user',
      content: input.trim(),
      timestamp: new Date()
    }

    setMessages(prev => [...prev, userMessage])
    setInput('')
    setLoading(true)

    // 空のアシスタントメッセージを作成
    const assistantMessageId = (Date.now() + 1).toString()
    const assistantMessage: Message = {
      id: assistantMessageId,
      type: 'assistant',
      content: '',
      timestamp: new Date()
    }
    setMessages(prev => [...prev, assistantMessage])

    try {
      const headers: any = {
        'Content-Type': 'application/json'
      }

      if (token) {
        headers.Authorization = `Bearer ${token}`
      }

      const requestBody: any = {
        message: userMessage.content,
        model: selectedModel || undefined
      }

      if (currentSessionId) {
        requestBody.session_id = currentSessionId
      }

      const endpoint = user ? '/api/v1/chat/authenticated/stream' : '/api/v1/chat/stream'
      
      const response = await fetch(endpoint, {
        method: 'POST',
        headers,
        body: JSON.stringify(requestBody)
      })

      if (!response.ok) {
        const errorText = await response.text()
        throw new Error(`HTTP ${response.status}: ${errorText}`)
      }

      const reader = response.body?.getReader()
      const decoder = new TextDecoder()

      if (!reader) {
        throw new Error('No response body')
      }

      let buffer = ''
      
      while (true) {
        const { done, value } = await reader.read()
        
        if (done) {
          console.log('Stream done')
          break
        }
        
        buffer += decoder.decode(value, { stream: true })
        console.log('Received chunk, buffer length:', buffer.length)
        
        // 改行で分割
        const lines = buffer.split('\n')
        buffer = lines.pop() || ''
        
        for (const line of lines) {
          if (!line.trim() || !line.startsWith('data: ')) continue
          
          const jsonStr = line.slice(6)
          
          try {
            const data = JSON.parse(jsonStr)
            
            if (data.error) {
              throw new Error(data.error)
            }
            
            if (data.chunk) {
              console.log('Got chunk:', data.chunk)
              setMessages(prev => 
                prev.map(msg => 
                  msg.id === assistantMessageId
                    ? { ...msg, content: msg.content + data.chunk }
                    : msg
                )
              )
              await new Promise(resolve => setTimeout(resolve, 30))
            }
            
            if (data.done) {
              if (data.trial_messages_remaining !== undefined) {
                setTrialMessagesRemaining(data.trial_messages_remaining)
              }
              
              if (data.session_id && !currentSessionId && onSessionChange) {
                onSessionChange(data.session_id)
              }
            }
          } catch (parseError) {
            console.error('Failed to parse JSON:', jsonStr, parseError)
          }
        }
      }

      // カウンター更新
      if (user) {
        setMessageCount(prev => prev + 1)
      }
      
    } catch (error: any) {
      console.error('Streaming error:', error)
      
      let errorMessage = t('errorOccurred')
      
      if (error.message?.includes('401') || error.message?.includes('HTTP 401')) {
        errorMessage = t('sessionExpired')
        localStorage.removeItem('token')
        window.location.reload()
        return
      }
      
      if (error.message?.includes('timeout')) {
        errorMessage = t('requestTimeout')
      } else if (error.message) {
        errorMessage = `${t('errorPrefix')}${error.message}`
      }
      
      // エラーメッセージで上書き
      setMessages(prev => 
        prev.map(msg => 
          msg.id === assistantMessageId
            ? { ...msg, content: errorMessage }
            : msg
        )
      )
      
      // Trial制限エラーの場合、PaymentContextを更新
      if (error.message?.includes('Trial limit reached') || 
          error.message?.includes('Please subscribe')) {
        checkPaymentStatus()
      }
    } finally {
      setTimeout(() => setLoading(false), 100)
    }
  }

  // 送信ボタンのテキストを決定
  const getButtonText = () => {
    if (paymentLoading) return 'Processing...'
    if (!user && trialMessagesRemaining <= 0) return t('signInRequired')
    if (user && !canChat) return 'Pay to Continue'
    return t('send')
  }

  // 送信ボタンの無効化条件
  const isButtonDisabled = () => {
    return loading || !input.trim() || paymentLoading
  }

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      sendMessage()
    }
  }

  return (
    <div className="bg-white rounded-lg shadow-lg h-full flex flex-col">
      {/* ヘッダー */}
      <div className="p-4 border-b flex justify-between items-center">
        <div className="flex items-center space-x-4">
          <h2 className="text-lg font-semibold">{t('chat')}</h2>
          {models.length > 0 && (
            <select
              value={selectedModel}
              onChange={(e) => setSelectedModel(e.target.value)}
              className="px-3 py-1 border border-gray-300 rounded-md text-sm"
            >
              {models.map((model) => (
                <option key={model} value={model}>
                  {model}
                </option>
              ))}
            </select>
          )}
        </div>
        
        {/* 試用回数表示 */}
        {!user && (
          <div className="text-sm text-gray-500">
            Trial: {trialLimit - trialMessagesRemaining}/{trialLimit}
          </div>
        )}
      </div>

      {/* メッセージエリア */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.length === 0 ? (
          <div className="text-center text-gray-500 mt-8">
            <p>{t('startChatMessage')}</p>
          </div>
        ) : (
          messages.map((message) => (
            <div
              key={message.id}
              className={`flex ${message.type === 'user' ? 'justify-end' : 'justify-start'}`}
            >
              <div
                className={`max-w-[70%] p-3 rounded-lg ${
                  message.type === 'user'
                    ? 'bg-blue-600 text-white'
                    : 'bg-gray-100 text-gray-900'
                }`}
              >
                <div className="whitespace-pre-wrap">{message.content}</div>
                <div
                  className={`text-xs mt-1 ${
                    message.type === 'user' ? 'text-blue-100' : 'text-gray-500'
                  }`}
                >
                  {message.timestamp.toLocaleTimeString()}
                </div>
              </div>
            </div>
          ))
        )}
        {loading && (
          <div className="flex justify-start">
            <div className="bg-gray-100 p-3 rounded-lg">
              <div className="flex items-center space-x-2">
                <div className="flex space-x-1">
                  <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
                  <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }}></div>
                  <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
                </div>
                <span className="text-sm text-gray-500">{t('aiThinking')}</span>
              </div>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* 入力エリア */}
      <div className="p-4 border-t">
        <div className="relative">
          <textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder={t('enterMessage')}
            className="w-full p-3 pr-20 border border-gray-300 rounded-lg resize-none focus:outline-none focus:ring-2 focus:ring-blue-500"
            rows={2}
            disabled={loading}
          />
          <button
            onClick={sendMessage}
            disabled={isButtonDisabled()}
            className="absolute bottom-2 right-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {getButtonText()}
          </button>
        </div>
      </div>
    </div>
  )
}
