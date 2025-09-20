'use client'

import { useState, useEffect } from 'react'
import { useAuth } from '@/contexts/AuthContext'
import { Header } from '@/components/Header'
import { CVUpload } from '@/components/CVUpload'
import { AnalysisResults } from '@/components/AnalysisResults'
import { JobMatches } from '@/components/JobMatches'
import { AnalysisHistory } from '@/components/AnalysisHistory'
import { FileText, BarChart3, Briefcase, History } from 'lucide-react'

interface AnalysisData {
  analysis_id: number
  strengths: string[]
  weaknesses: string[]
  skills: Array<{
    skill: string
    confidence: number
    category: string
  }>
  overall_score: number
  recommendations: string[]
}

interface JobMatch {
  id: number
  title: string
  description: string
  required_skills: string[]
  company: string
  location: string
  salary_range: string
  experience_level: string
  match_score: number
}

export default function DashboardPage() {
  const { user } = useAuth()
  const [activeTab, setActiveTab] = useState<'upload' | 'results' | 'jobs' | 'history'>('upload')
  const [analysisData, setAnalysisData] = useState<AnalysisData | null>(null)
  const [jobMatches, setJobMatches] = useState<JobMatch[]>([])
  const [loading, setLoading] = useState(false)

  const handleAnalysisComplete = (data: AnalysisData) => {
    setAnalysisData(data)
    setActiveTab('results')
  }

  const handleJobMatches = (matches: JobMatch[]) => {
    setJobMatches(matches)
    setActiveTab('jobs')
  }

  if (!user) {
    return null
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Header />
      
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Welcome Section */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">
            Hoş geldiniz, {user.email.split('@')[0]}!
          </h1>
          <p className="mt-2 text-gray-600">
            CV'nizi yükleyin ve akıllı analiz ile kariyerinizi geliştirin
          </p>
        </div>

        {/* Navigation Tabs */}
        <div className="mb-8">
          <nav className="flex space-x-8">
            <button
              onClick={() => setActiveTab('upload')}
              className={`flex items-center space-x-2 py-2 px-1 border-b-2 font-medium text-sm ${
                activeTab === 'upload'
                  ? 'border-primary-500 text-primary-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              <FileText className="h-5 w-5" />
              <span>CV Yükle</span>
            </button>
            
            {analysisData && (
              <>
                <button
                  onClick={() => setActiveTab('results')}
                  className={`flex items-center space-x-2 py-2 px-1 border-b-2 font-medium text-sm ${
                    activeTab === 'results'
                      ? 'border-primary-500 text-primary-600'
                      : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                  }`}
                >
                  <BarChart3 className="h-5 w-5" />
                  <span>Analiz Sonuçları</span>
                </button>
                
                <button
                  onClick={() => setActiveTab('jobs')}
                  className={`flex items-center space-x-2 py-2 px-1 border-b-2 font-medium text-sm ${
                    activeTab === 'jobs'
                      ? 'border-primary-500 text-primary-600'
                      : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                  }`}
                >
                  <Briefcase className="h-5 w-5" />
                  <span>İş Önerileri</span>
                </button>
              </>
            )}
            
            <button
              onClick={() => setActiveTab('history')}
              className={`flex items-center space-x-2 py-2 px-1 border-b-2 font-medium text-sm ${
                activeTab === 'history'
                  ? 'border-primary-500 text-primary-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              <History className="h-5 w-5" />
              <span>Geçmiş</span>
            </button>
          </nav>
        </div>

        {/* Tab Content */}
        <div className="fade-in">
          {activeTab === 'upload' && (
            <CVUpload 
              onAnalysisComplete={handleAnalysisComplete}
              onJobMatches={handleJobMatches}
              loading={loading}
              setLoading={setLoading}
            />
          )}
          
          {activeTab === 'results' && analysisData && (
            <AnalysisResults data={analysisData} />
          )}
          
          {activeTab === 'jobs' && jobMatches.length > 0 && (
            <JobMatches matches={jobMatches} />
          )}
          
          {activeTab === 'history' && (
            <AnalysisHistory />
          )}
        </div>
      </div>
    </div>
  )
}
