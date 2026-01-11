'use client'

import { useState, useEffect } from 'react'
import { useAuth } from '@/contexts/AuthContext'
import { useLanguage } from '@/contexts/LanguageContext'
import { useRouter } from 'next/navigation'
import Link from 'next/link'

interface APIKey {
  id: number
  name: string
  key_preview: string
  created_at: string
  last_used: string | null
}

export default function SettingsPage() {
  const { user, token, logout } = useAuth()
  const { t } = useLanguage()
  const router = useRouter()
  const [apiKeys, setApiKeys] = useState<APIKey[]>([])
  const [loading, setLoading] = useState(true)
  const [creating, setCreating] = useState(false)
  const [newKeyName, setNewKeyName] = useState('')
  const [createdKey, setCreatedKey] = useState<string | null>(null)
  const [defaultModel, setDefaultModel] = useState('phi3:mini') // フォールバック値
  const [activeTab, setActiveTab] = useState('basic')

  useEffect(() => {
    if (!user) {
      router.push('/')
      return
    }
    fetchApiKeys()
    fetchDefaultModel()
  }, [user, router])

  const fetchDefaultModel = async () => {
    try {
      const response = await fetch('/api/v1/models')
      if (response.ok) {
        const data = await response.json()
        if (data.default_model) {
          setDefaultModel(data.default_model)
        }
      }
    } catch (error) {
      console.error('Failed to fetch default model:', error)
      // エラー時はフォールバック値をそのまま使用
    }
  }

  const fetchApiKeys = async () => {
    try {
      const response = await fetch('/api/v1/api-keys', {
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      })
      if (response.ok) {
        const keys = await response.json()
        setApiKeys(keys)
      } else if (response.status === 401) {
        // 認証エラーの場合はログアウト処理
        logout()
      }
    } catch (error) {
      console.error('Failed to fetch API keys:', error)
    } finally {
      setLoading(false)
    }
  }

  const createApiKey = async () => {
    if (!newKeyName.trim()) return

    setCreating(true)
    try {
      const response = await fetch('/api/v1/api-keys', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`,
        },
        body: JSON.stringify({ name: newKeyName }),
      })

      if (response.ok) {
        const result = await response.json()
        setCreatedKey(result.api_key)
        setNewKeyName('')
        fetchApiKeys()
      } else if (response.status === 401) {
        // 認証エラーの場合はログアウト処理
        logout()
      } else {
        console.error('API Key creation failed:', response.status, response.statusText)
        try {
          const error = await response.json()
          console.error('Error details:', error)
          alert(`${t('failedToCreateApiKey')}: ${error.detail || response.statusText} (${response.status})`)
        } catch (parseError) {
          alert(`${t('failedToCreateApiKey')}: ${response.statusText} (${response.status})`)
        }
      }
    } catch (error) {
      console.error('Failed to create API key:', error)
      alert(`${t('failedToCreateApiKey')}: ${error.message || 'Network error'}`)
    } finally {
      setCreating(false)
    }
  }

  const deleteApiKey = async (keyId: number) => {
    if (!confirm(t('deleteApiKeyConfirm'))) return

    try {
      const response = await fetch(`/api/v1/api-keys/${keyId}`, {
        method: 'DELETE',
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      })

      if (response.ok) {
        fetchApiKeys()
      } else if (response.status === 401) {
        // 認証エラーの場合はログアウト処理
        logout()
      } else {
        alert(t('failedToDeleteApiKey'))
      }
    } catch (error) {
      console.error('Failed to delete API key:', error)
      alert(t('failedToDeleteApiKey'))
    }
  }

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

          <h1 className="text-3xl font-bold text-gray-900 mb-8">{t('settings')}</h1>

          {/* API Keys Section */}
          <div className="bg-white rounded-lg shadow p-6 mb-8">
            <h2 className="text-xl font-semibold text-gray-900 mb-4">{t('apiKeys')}</h2>
            <p className="text-gray-600 mb-6">
              {t('apiKeysDescription')}
            </p>

            {/* API Documentation */}
            <div className="bg-gray-50 rounded-lg p-6 mb-6">
              <h3 className="text-lg font-semibold text-gray-900 mb-4">OpenAI Compatible API</h3>
              
              {/* Tabs */}
              <div className="border-b border-gray-200 mb-4">
                <nav className="-mb-px flex space-x-8">
                  <button 
                    onClick={() => setActiveTab('basic')}
                    className={`py-2 px-1 text-sm font-medium border-b-2 ${
                      activeTab === 'basic' 
                        ? 'border-blue-500 text-blue-600' 
                        : 'border-transparent text-gray-500 hover:text-gray-700'
                    }`}
                  >
                    Basic Usage
                  </button>
                  <button 
                    onClick={() => setActiveTab('streaming')}
                    className={`py-2 px-1 text-sm font-medium border-b-2 ${
                      activeTab === 'streaming' 
                        ? 'border-blue-500 text-blue-600' 
                        : 'border-transparent text-gray-500 hover:text-gray-700'
                    }`}
                  >
                    Streaming
                  </button>
                  <button 
                    onClick={() => setActiveTab('parameters')}
                    className={`py-2 px-1 text-sm font-medium border-b-2 ${
                      activeTab === 'parameters' 
                        ? 'border-blue-500 text-blue-600' 
                        : 'border-transparent text-gray-500 hover:text-gray-700'
                    }`}
                  >
                    Parameters
                  </button>
                  <button 
                    onClick={() => setActiveTab('models')}
                    className={`py-2 px-1 text-sm font-medium border-b-2 ${
                      activeTab === 'models' 
                        ? 'border-blue-500 text-blue-600' 
                        : 'border-transparent text-gray-500 hover:text-gray-700'
                    }`}
                  >
                    Models
                  </button>
                </nav>
              </div>

              {/* Tab Content */}
              {activeTab === 'basic' && (
                <div className="space-y-4">
                  <div>
                    <h4 className="font-medium text-gray-900 mb-2">Endpoint</h4>
                    <code className="text-sm text-gray-700 bg-white px-2 py-1 rounded border">
                      POST {process.env.NEXT_PUBLIC_API_URL}/v1/chat/completions
                    </code>
                  </div>

                  <div>
                    <h4 className="font-medium text-gray-900 mb-2">Request Example</h4>
                    <pre className="text-sm text-gray-700 bg-white p-4 rounded border overflow-x-auto">
{`curl -X POST "${process.env.NEXT_PUBLIC_API_URL}/v1/chat/completions" \\
  -H "Content-Type: application/json" \\
  -H "Authorization: Bearer YOUR_API_KEY" \\
  -d '{
    "model": "${defaultModel}",
    "messages": [
      {
        "role": "system",
        "content": "You are a helpful assistant."
      },
      {
        "role": "user", 
        "content": "Hello! How can you help me?"
      }
    ],
    "temperature": 0.7,
    "max_tokens": 1000
  }'`}
                    </pre>
                    <button
                      onClick={() => {
                        const code = `curl -X POST "${process.env.NEXT_PUBLIC_API_URL}/v1/chat/completions" \\
  -H "Content-Type: application/json" \\
  -H "Authorization: Bearer YOUR_API_KEY" \\
  -d '{
    "model": "${defaultModel}",
    "messages": [
      {
        "role": "system",
        "content": "You are a helpful assistant."
      },
      {
        "role": "user", 
        "content": "Hello! How can you help me?"
      }
    ],
    "temperature": 0.7,
    "max_tokens": 1000
  }'`
                        navigator.clipboard.writeText(code)
                        alert('Copied to clipboard!')
                      }}
                      className="mt-2 text-sm text-blue-600 hover:text-blue-800"
                    >
                      Copy to clipboard
                    </button>
                  </div>

                  <div>
                    <h4 className="font-medium text-gray-900 mb-2">Response Example</h4>
                    <pre className="text-sm text-gray-700 bg-white p-4 rounded border overflow-x-auto">
{`{
  "id": "chatcmpl-abc123",
  "object": "chat.completion",
  "created": 1677652288,
  "model": "${defaultModel}",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "Hello! I'm here to help you with any questions or tasks you might have. Whether you need information, assistance with problem-solving, creative writing, coding help, or just want to have a conversation, I'm ready to assist. What would you like to know or work on today?"
      },
      "finish_reason": "stop"
    }
  ],
  "usage": {
    "prompt_tokens": 28,
    "completion_tokens": 45,
    "total_tokens": 73
  }
}`}
                    </pre>
                  </div>

                  <div>
                    <h4 className="font-medium text-gray-900 mb-2">JavaScript/Node.js Example</h4>
                    <pre className="text-sm text-gray-700 bg-white p-4 rounded border overflow-x-auto">
{`import OpenAI from 'openai';

const client = new OpenAI({
  baseURL: '${process.env.NEXT_PUBLIC_API_URL}/v1',
  apiKey: 'YOUR_API_KEY'
});

const completion = await client.chat.completions.create({
  model: '${defaultModel}',
  messages: [
    {
      role: 'system',
      content: 'You are a helpful assistant.'
    },
    {
      role: 'user',
      content: 'Hello! How can you help me?'
    }
  ],
  temperature: 0.7,
  max_tokens: 1000
});

console.log(completion.choices[0].message.content);`}
                    </pre>
                  </div>

                  <div>
                    <h4 className="font-medium text-gray-900 mb-2">Python Example</h4>
                    <pre className="text-sm text-gray-700 bg-white p-4 rounded border overflow-x-auto">
{`from openai import OpenAI

client = OpenAI(
    base_url="${process.env.NEXT_PUBLIC_API_URL}/v1",
    api_key="YOUR_API_KEY"
)

completion = client.chat.completions.create(
    model="${defaultModel}",
    messages=[
        {
            "role": "system",
            "content": "You are a helpful assistant."
        },
        {
            "role": "user",
            "content": "Hello! How can you help me?"
        }
    ],
    temperature=0.7,
    max_tokens=1000
)

print(completion.choices[0].message.content)`}
                    </pre>
                  </div>
                </div>
              )}

              {activeTab === 'streaming' && (
                <div className="space-y-4">
                  <div>
                    <h4 className="font-medium text-gray-900 mb-2">Streaming Request</h4>
                    <pre className="text-sm text-gray-700 bg-white p-4 rounded border overflow-x-auto">
{`curl -X POST "${process.env.NEXT_PUBLIC_API_URL}/v1/chat/completions" \\
  -H "Content-Type: application/json" \\
  -H "Authorization: Bearer YOUR_API_KEY" \\
  -d '{
    "model": "${defaultModel}",
    "messages": [
      {
        "role": "user",
        "content": "Write a short poem about AI"
      }
    ],
    "stream": true
  }'`}
                    </pre>
                  </div>

                  <div>
                    <h4 className="font-medium text-gray-900 mb-2">Streaming Response (Server-Sent Events)</h4>
                    <pre className="text-sm text-gray-700 bg-white p-4 rounded border overflow-x-auto">
{`data: {"id":"chatcmpl-abc123","object":"chat.completion.chunk","created":1677652288,"model":"${defaultModel}","choices":[{"index":0,"delta":{"content":"In"},"finish_reason":null}]}

data: {"id":"chatcmpl-abc123","object":"chat.completion.chunk","created":1677652288,"model":"${defaultModel}","choices":[{"index":0,"delta":{"content":" circuits"},"finish_reason":null}]}

data: {"id":"chatcmpl-abc123","object":"chat.completion.chunk","created":1677652288,"model":"${defaultModel}","choices":[{"index":0,"delta":{"content":" deep"},"finish_reason":null}]}

data: {"id":"chatcmpl-abc123","object":"chat.completion.chunk","created":1677652288,"model":"${defaultModel}","choices":[{"index":0,"delta":{},"finish_reason":"stop"}]}

data: [DONE]`}
                    </pre>
                  </div>

                  <div>
                    <h4 className="font-medium text-gray-900 mb-2">JavaScript Streaming Example</h4>
                    <pre className="text-sm text-gray-700 bg-white p-4 rounded border overflow-x-auto">
{`import OpenAI from 'openai';

const client = new OpenAI({
  baseURL: '${process.env.NEXT_PUBLIC_API_URL}/v1',
  apiKey: 'YOUR_API_KEY'
});

const stream = await client.chat.completions.create({
  model: '${defaultModel}',
  messages: [
    {
      role: 'user',
      content: 'Write a short poem about AI'
    }
  ],
  stream: true
});

for await (const chunk of stream) {
  const content = chunk.choices[0]?.delta?.content || '';
  process.stdout.write(content);
}`}
                    </pre>
                  </div>

                  <div>
                    <h4 className="font-medium text-gray-900 mb-2">Python Streaming Example</h4>
                    <pre className="text-sm text-gray-700 bg-white p-4 rounded border overflow-x-auto">
{`from openai import OpenAI

client = OpenAI(
    base_url="${process.env.NEXT_PUBLIC_API_URL}/v1",
    api_key="YOUR_API_KEY"
)

stream = client.chat.completions.create(
    model="${defaultModel}",
    messages=[
        {
            "role": "user",
            "content": "Write a short poem about AI"
        }
    ],
    stream=True
)

for chunk in stream:
    content = chunk.choices[0].delta.content or ""
    print(content, end="")`}
                    </pre>
                  </div>
                </div>
              )}

              {activeTab === 'parameters' && (
                <div className="space-y-4">
                  <div>
                    <h4 className="font-medium text-gray-900 mb-2">Supported Parameters</h4>
                    <div className="bg-white p-4 rounded border">
                      <table className="w-full text-sm">
                        <thead>
                          <tr className="border-b">
                            <th className="text-left py-2">Parameter</th>
                            <th className="text-left py-2">Type</th>
                            <th className="text-left py-2">Description</th>
                            <th className="text-left py-2">Default</th>
                          </tr>
                        </thead>
                        <tbody className="text-gray-600">
                          <tr className="border-b">
                            <td className="py-2 font-mono">model</td>
                            <td className="py-2">string</td>
                            <td className="py-2">Model to use for completion</td>
                            <td className="py-2">required</td>
                          </tr>
                          <tr className="border-b">
                            <td className="py-2 font-mono">messages</td>
                            <td className="py-2">array</td>
                            <td className="py-2">List of messages for conversation</td>
                            <td className="py-2">required</td>
                          </tr>
                          <tr className="border-b">
                            <td className="py-2 font-mono">temperature</td>
                            <td className="py-2">number</td>
                            <td className="py-2">Sampling temperature (0-2)</td>
                            <td className="py-2">1</td>
                          </tr>
                          <tr className="border-b">
                            <td className="py-2 font-mono">top_p</td>
                            <td className="py-2">number</td>
                            <td className="py-2">Nucleus sampling (0-1)</td>
                            <td className="py-2">1</td>
                          </tr>
                          <tr className="border-b">
                            <td className="py-2 font-mono">max_tokens</td>
                            <td className="py-2">integer</td>
                            <td className="py-2">Maximum tokens to generate</td>
                            <td className="py-2">null</td>
                          </tr>
                          <tr className="border-b">
                            <td className="py-2 font-mono">stream</td>
                            <td className="py-2">boolean</td>
                            <td className="py-2">Enable streaming response</td>
                            <td className="py-2">false</td>
                          </tr>
                          <tr className="border-b">
                            <td className="py-2 font-mono">stop</td>
                            <td className="py-2">string/array</td>
                            <td className="py-2">Stop sequences</td>
                            <td className="py-2">null</td>
                          </tr>
                          <tr className="border-b">
                            <td className="py-2 font-mono">presence_penalty</td>
                            <td className="py-2">number</td>
                            <td className="py-2">Presence penalty (-2 to 2)</td>
                            <td className="py-2">0</td>
                          </tr>
                          <tr>
                            <td className="py-2 font-mono">frequency_penalty</td>
                            <td className="py-2">number</td>
                            <td className="py-2">Frequency penalty (-2 to 2)</td>
                            <td className="py-2">0</td>
                          </tr>
                        </tbody>
                      </table>
                    </div>
                  </div>

                  <div>
                    <h4 className="font-medium text-gray-900 mb-2">Error Responses</h4>
                    <pre className="text-sm text-gray-700 bg-white p-4 rounded border overflow-x-auto">
{`// Authentication Error (401)
{
  "error": {
    "message": "Invalid API key",
    "type": "invalid_request_error",
    "code": "invalid_api_key"
  }
}

// Bad Request (400)
{
  "error": {
    "message": "Missing required parameter: messages",
    "type": "invalid_request_error", 
    "code": "missing_required_parameter"
  }
}

// Server Error (500)
{
  "error": {
    "message": "Internal server error",
    "type": "server_error",
    "code": "internal_error"
  }
}`}
                    </pre>
                  </div>
                </div>
              )}

              {activeTab === 'models' && (
                <div className="space-y-4">
                  <div>
                    <h4 className="font-medium text-gray-900 mb-2">List Models Endpoint</h4>
                    <code className="text-sm text-gray-700 bg-white px-2 py-1 rounded border">
                      GET {process.env.NEXT_PUBLIC_API_URL}/v1/models
                    </code>
                  </div>

                  <div>
                    <h4 className="font-medium text-gray-900 mb-2">Request Example</h4>
                    <pre className="text-sm text-gray-700 bg-white p-4 rounded border overflow-x-auto">
{`curl -X GET "${process.env.NEXT_PUBLIC_API_URL}/v1/models" \\
  -H "Authorization: Bearer YOUR_API_KEY"`}
                    </pre>
                  </div>

                  <div>
                    <h4 className="font-medium text-gray-900 mb-2">Response Example</h4>
                    <pre className="text-sm text-gray-700 bg-white p-4 rounded border overflow-x-auto">
{`{
  "object": "list",
  "data": [
    {
      "id": "phi3:mini",
      "object": "model",
      "created": 1677652288,
      "owned_by": "ollama"
    },
    {
      "id": "llama3.1:8b", 
      "object": "model",
      "created": 1677652288,
      "owned_by": "ollama"
    }
  ]
}`}
                    </pre>
                  </div>

                  <div>
                    <h4 className="font-medium text-gray-900 mb-2">JavaScript Example</h4>
                    <pre className="text-sm text-gray-700 bg-white p-4 rounded border overflow-x-auto">
{`import OpenAI from 'openai';

const client = new OpenAI({
  baseURL: '${process.env.NEXT_PUBLIC_API_URL}/v1',
  apiKey: 'YOUR_API_KEY'
});

const models = await client.models.list();
console.log(models.data);`}
                    </pre>
                  </div>

                  <div>
                    <h4 className="font-medium text-gray-900 mb-2">Python Example</h4>
                    <pre className="text-sm text-gray-700 bg-white p-4 rounded border overflow-x-auto">
{`from openai import OpenAI

client = OpenAI(
    base_url="${process.env.NEXT_PUBLIC_API_URL}/v1",
    api_key="YOUR_API_KEY"
)

models = client.models.list()
for model in models.data:
    print(model.id)`}
                    </pre>
                  </div>
                </div>
              )}
            </div>

            {/* Create New API Key */}
            <div className="border-t pt-6">
              <h3 className="font-medium text-gray-900 mb-4">{t('createNewApiKey')}</h3>
              <div className="flex gap-4 mb-4">
                <input
                  type="text"
                  placeholder={t('apiKeyName')}
                  value={newKeyName}
                  onChange={(e) => setNewKeyName(e.target.value)}
                  className="flex-1 px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
                <button
                  onClick={createApiKey}
                  disabled={creating || !newKeyName.trim()}
                  className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:opacity-50"
                >
                  {creating ? t('creating') : t('create')}
                </button>
              </div>

              {/* Show created key */}
              {createdKey && (
                <div className="bg-green-50 border border-green-200 rounded-lg p-4 mb-4">
                  <h4 className="font-medium text-green-900 mb-2">{t('apiKeyCreated')}</h4>
                  <p className="text-sm text-green-700 mb-2">
                    {t('copyMessage')}
                  </p>
                  <div className="bg-white p-3 rounded border font-mono text-sm break-all">
                    {createdKey}
                  </div>
                  <button
                    onClick={() => {
                      navigator.clipboard.writeText(createdKey)
                      alert(t('copiedToClipboard'))
                    }}
                    className="mt-2 text-sm text-green-600 hover:text-green-800"
                  >
                    {t('copyToClipboard')}
                  </button>
                </div>
              )}
            </div>

            {/* API Keys List */}
            <div className="border-t pt-6">
              <h3 className="font-medium text-gray-900 mb-4">{t('yourApiKeys')}</h3>
              {loading ? (
                <p className="text-gray-500">{t('loading')}</p>
              ) : apiKeys.length === 0 ? (
                <p className="text-gray-500">{t('noApiKeys')}</p>
              ) : (
                <div className="space-y-3">
                  {apiKeys.map((key) => (
                    <div key={key.id} className="flex items-center justify-between p-4 border border-gray-200 rounded-lg">
                      <div>
                        <h4 className="font-medium text-gray-900">{key.name}</h4>
                        <p className="text-sm text-gray-500">{key.key_preview}</p>
                        <p className="text-xs text-gray-400">
                          {t('created')}: {new Date(key.created_at).toLocaleDateString()}
                          {key.last_used && ` • ${t('lastUsed')}: ${new Date(key.last_used).toLocaleDateString()}`}
                        </p>
                      </div>
                      <button
                        onClick={() => deleteApiKey(key.id)}
                        className="px-3 py-1 text-sm text-red-600 hover:text-red-800 border border-red-300 rounded hover:bg-red-50"
                      >
                        {t('delete')}
                      </button>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
