'use client'

import { useState, useEffect } from 'react'
import { api } from '@/lib/api'
import { History, BarChart3, TrendingUp, Calendar } from 'lucide-react'
import { LoadingSpinner } from './LoadingSpinner'
import toast from 'react-hot-toast'

interface AnalysisHistoryItem {
  id: number
  created_at: string
  overall_score: number
  strengths_count: number
  weaknesses_count: number
  job_matches_count: number
}

export function AnalysisHistory() {
  const [history, setHistory] = useState<AnalysisHistoryItem[]>([])
  const [loading, setLoading] = useState(true)
  const [deletedItems, setDeletedItems] = useState<Set<number>>(new Set())

  useEffect(() => {
    fetchHistory()
  }, [])

  const fetchHistory = async () => {
    try {
      const response = await api.get('/cv/history')
      setHistory(response.data)
    } catch (error: any) {
      toast.error('Geçmiş analizler yüklenemedi')
      console.error('History fetch error:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleViewDetails = async (analysisId: number) => {
    try {
      const response = await api.get(`/cv/analysis/${analysisId}`)
      // Analiz detaylarını yeni sekmede aç
      const detailsWindow = window.open('', '_blank')
      if (detailsWindow) {
        detailsWindow.document.write(`
          <html>
            <head><title>Analiz Detayları #${analysisId}</title></head>
            <body style="font-family: Arial, sans-serif; padding: 20px;">
              <h1>CV Analiz Detayları #${analysisId}</h1>
              <h2>Güçlü Yönler:</h2>
              <ul>${response.data.strengths.map((s: string) => `<li>${s}</li>`).join('')}</ul>
              <h2>Geliştirilebilir Yönler:</h2>
              <ul>${response.data.weaknesses.map((w: string) => `<li>${w}</li>`).join('')}</ul>
              <h2>Beceriler:</h2>
              <ul>${response.data.skills.map((s: any) => `<li>${s.skill} (${Math.round(s.confidence * 100)}%)</li>`).join('')}</ul>
              <h2>Öneriler:</h2>
              <ul>${response.data.recommendations.map((r: string) => `<li>${r}</li>`).join('')}</ul>
            </body>
          </html>
        `)
      }
    } catch (error: any) {
      toast.error('Analiz detayları yüklenemedi')
      console.error('Details fetch error:', error)
    }
  }

  const handleDeleteAnalysis = async (analysisId: number) => {
    if (window.confirm('Bu analizi silmek istediğinizden emin misiniz?')) {
      try {
        await api.delete(`/cv/analysis/${analysisId}`)
        setDeletedItems(prev => new Set([...prev, analysisId]))
        toast.success('Analiz silindi')
      } catch (error: any) {
        toast.error('Analiz silinemedi')
        console.error('Delete error:', error)
      }
    }
  }

  const handleRestoreAnalysis = (analysisId: number) => {
    setDeletedItems(prev => {
      const newSet = new Set(prev)
      newSet.delete(analysisId)
      return newSet
    })
    toast.success('Analiz geri yüklendi')
  }

  const formatDate = (dateString: string) => {
    const date = new Date(dateString)
    return date.toLocaleDateString('tr-TR', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    })
  }

  const getScoreColor = (score: number) => {
    if (score >= 0.8) return 'text-success-600 bg-success-100'
    if (score >= 0.6) return 'text-warning-600 bg-warning-100'
    return 'text-danger-600 bg-danger-100'
  }

  const getScoreLabel = (score: number) => {
    if (score >= 0.8) return 'Mükemmel'
    if (score >= 0.6) return 'İyi'
    if (score >= 0.4) return 'Orta'
    return 'Geliştirilmeli'
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center py-12">
        <LoadingSpinner size="lg" />
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="card">
        <div className="flex items-center space-x-2">
          <History className="h-6 w-6 text-primary-600" />
          <h3 className="text-lg font-semibold text-gray-900">Analiz Geçmişi</h3>
        </div>
        <p className="text-sm text-gray-600 mt-2">
          Geçmiş CV analizlerinizi görüntüleyin ve karşılaştırın
        </p>
      </div>

      {/* Stats Overview */}
      {history.length > 0 && (
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div className="card text-center">
            <div className="text-2xl font-bold text-primary-600">
              {history.length}
            </div>
            <div className="text-sm text-gray-600">Toplam Analiz</div>
          </div>
          
          <div className="card text-center">
            <div className="text-2xl font-bold text-success-600">
              {Math.round((history.reduce((sum, h) => sum + h.overall_score, 0) / history.length) * 100)}%
            </div>
            <div className="text-sm text-gray-600">Ortalama Skor</div>
          </div>
          
          <div className="card text-center">
            <div className="text-2xl font-bold text-warning-600">
              {history.reduce((sum, h) => sum + h.strengths_count, 0)}
            </div>
            <div className="text-sm text-gray-600">Toplam Güçlü Yön</div>
          </div>
          
          <div className="card text-center">
            <div className="text-2xl font-bold text-primary-600">
              {history.reduce((sum, h) => sum + h.job_matches_count, 0)}
            </div>
            <div className="text-sm text-gray-600">Toplam İş Önerisi</div>
          </div>
        </div>
      )}

      {/* Silinen Öğeler */}
      {deletedItems.size > 0 && (
        <div className="card bg-gray-50">
          <h4 className="font-semibold text-gray-900 mb-3">Silinen Analizler</h4>
          <div className="space-y-2">
            {Array.from(deletedItems).map((deletedId) => {
              const deletedItem = history.find(h => h.id === deletedId)
              return deletedItem ? (
                <div key={deletedId} className="flex items-center justify-between p-2 bg-white rounded border">
                  <span className="text-sm text-gray-600">Analiz #{deletedId} - {formatDate(deletedItem.created_at)}</span>
                  <button 
                    onClick={() => handleRestoreAnalysis(deletedId)}
                    className="btn btn-success text-xs"
                  >
                    Geri Yükle
                  </button>
                </div>
              ) : null
            })}
          </div>
        </div>
      )}

      {/* History List */}
      {history.length > 0 ? (
        <div className="space-y-4">
          {history.filter(item => !deletedItems.has(item.id)).map((item) => (
            <div key={item.id} className="card hover:shadow-md transition-shadow">
              <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between space-y-4 lg:space-y-0">
                {/* Analysis Info */}
                <div className="flex-1 space-y-2">
                  <div className="flex items-center space-x-2">
                    <Calendar className="h-4 w-4 text-gray-500" />
                    <span className="text-sm text-gray-600">
                      {formatDate(item.created_at)}
                    </span>
                  </div>
                  
                  <div className="flex items-center space-x-4">
                    <div className="flex items-center space-x-2">
                      <BarChart3 className="h-4 w-4 text-primary-500" />
                      <span className="text-sm font-medium text-gray-900">
                        Analiz #{item.id}
                      </span>
                    </div>
                    
                    <div className={`px-2 py-1 rounded-full text-xs font-medium ${getScoreColor(item.overall_score)}`}>
                      {getScoreLabel(item.overall_score)} ({Math.round(item.overall_score * 100)}%)
                    </div>
                  </div>
                </div>

                {/* Stats */}
                <div className="flex items-center space-x-6 text-sm">
                  <div className="flex items-center space-x-1">
                    <TrendingUp className="h-4 w-4 text-success-500" />
                    <span className="text-gray-600">
                      {item.strengths_count} güçlü yön
                    </span>
                  </div>
                  
                  <div className="flex items-center space-x-1">
                    <div className="h-4 w-4 rounded-full bg-danger-100 flex items-center justify-center">
                      <div className="h-2 w-2 rounded-full bg-danger-500"></div>
                    </div>
                    <span className="text-gray-600">
                      {item.weaknesses_count} geliştirilebilir yön
                    </span>
                  </div>
                  
                  <div className="flex items-center space-x-1">
                    <div className="h-4 w-4 rounded-full bg-primary-100 flex items-center justify-center">
                      <div className="h-2 w-2 rounded-full bg-primary-500"></div>
                    </div>
                    <span className="text-gray-600">
                      {item.job_matches_count} iş önerisi
                    </span>
                  </div>
                </div>

                {/* Actions */}
                <div className="flex space-x-2">
                  <button 
                    onClick={() => handleViewDetails(item.id)}
                    className="btn btn-secondary text-sm"
                  >
                    Detayları Gör
                  </button>
                  <button 
                    onClick={() => handleDeleteAnalysis(item.id)}
                    className="btn btn-danger text-sm"
                  >
                    Sil
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="card text-center py-12">
          <History className="h-12 w-12 text-gray-400 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-gray-900 mb-2">
            Henüz analiz yapılmamış
          </h3>
          <p className="text-gray-600">
            İlk CV analizinizi yapmak için "CV Yükle" sekmesine gidin.
          </p>
        </div>
      )}

      {/* Progress Chart */}
      {history.length > 1 && (
        <div className="card">
          <h4 className="font-semibold text-gray-900 mb-4">Skor Gelişimi</h4>
          <div className="h-64">
            <div className="flex items-end space-x-2 h-full">
              {history.slice(0, 10).map((item, index) => (
                <div key={item.id} className="flex-1 flex flex-col items-center space-y-2">
                  <div
                    className="w-full bg-primary-200 rounded-t"
                    style={{ height: `${item.overall_score * 200}px` }}
                  ></div>
                  <div className="text-xs text-gray-500">
                    #{item.id}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
