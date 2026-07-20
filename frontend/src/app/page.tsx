'use client'

import { useState } from 'react'
import axios from 'axios'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1'

export default function Home() {
  const [query, setQuery] = useState('')
  const [result, setResult] = useState<any>(null)
  const [loading, setLoading] = useState(false)

  const analyze = async () => {
    if (!query.trim()) return
    setLoading(true)
    try {
      const res = await axios.post(`${API_URL}/analyze`, {
        query,
        follow_up: false
      }, {
        headers: { Authorization: 'Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiZW1haWwiOiJ0ZXN0QGV4YW1wbGUuY29tIiwicm9sZSI6ImFuYWx5c3QiLCJleHAiOjE3ODQ1NzgyMzUsInR5cGUiOiJhY2Nlc3MifQ.AblLLZPCGmU3jttn6dLKqXznwpKYVSxTqZx1j17C_Nc' }
      })
      setResult(res.data)
    } catch (e: any) {
      setResult({ error: e.response?.data?.detail || e.message })
    }
    setLoading(false)
  }

  return (
    <main className="max-w-3xl mx-auto p-8">
      <h1 className="text-4xl font-bold mb-2">🤖 AI Data Analytics</h1>
      <p className="text-gray-400 mb-8">Ask questions about your data in plain English</p>
      
      <div className="flex gap-2 mb-6">
        <input
          value={query}
          onChange={e => setQuery(e.target.value)}
          placeholder="e.g., Show me monthly revenue trends"
          className="flex-1 px-4 py-3 rounded-lg bg-gray-800 border border-gray-700 focus:border-blue-500 outline-none"
          onKeyDown={e => e.key === 'Enter' && analyze()}
        />
        <button
          onClick={analyze}
          disabled={loading}
          className="px-6 py-3 bg-blue-600 rounded-lg font-medium hover:bg-blue-500 disabled:opacity-50 transition-colors"
        >
          {loading ? 'Analyzing...' : 'Analyze'}
        </button>
      </div>

      {result && (
        <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
          <h2 className="text-lg font-semibold mb-2">Result</h2>
          <pre className="text-sm text-gray-300 whitespace-pre-wrap overflow-x-auto">
            {JSON.stringify(result, null, 2)}
          </pre>
        </div>
      )}
    </main>
  )
}
