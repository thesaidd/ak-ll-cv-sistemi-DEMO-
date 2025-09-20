'use client'

import { useState } from 'react'
import { Briefcase, MapPin, DollarSign, Clock, Star, ExternalLink } from 'lucide-react'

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

interface JobMatchesProps {
  matches: JobMatch[]
}

export function JobMatches({ matches }: JobMatchesProps) {
  const [sortBy, setSortBy] = useState<'score' | 'company' | 'title'>('score')
  const [filterScore, setFilterScore] = useState(0)

  const sortedMatches = [...matches]
    .filter(match => match.match_score >= filterScore)
    .sort((a, b) => {
      switch (sortBy) {
        case 'score':
          return b.match_score - a.match_score
        case 'company':
          return a.company.localeCompare(b.company)
        case 'title':
          return a.title.localeCompare(b.title)
        default:
          return 0
      }
    })

  const getScoreColor = (score: number) => {
    if (score >= 0.8) return 'text-success-600 bg-success-100'
    if (score >= 0.6) return 'text-warning-600 bg-warning-100'
    return 'text-danger-600 bg-danger-100'
  }

  const getScoreLabel = (score: number) => {
    if (score >= 0.8) return 'Mükemmel Eşleşme'
    if (score >= 0.6) return 'İyi Eşleşme'
    if (score >= 0.4) return 'Orta Eşleşme'
    return 'Düşük Eşleşme'
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="card">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between space-y-4 sm:space-y-0">
          <div>
            <h3 className="text-lg font-semibold text-gray-900">İş İlanı Önerileri</h3>
            <p className="text-sm text-gray-600">
              CV'nize uygun {matches.length} iş ilanı bulundu
            </p>
          </div>
          
          {/* Filters */}
          <div className="flex flex-col sm:flex-row space-y-2 sm:space-y-0 sm:space-x-4">
            <select
              value={sortBy}
              onChange={(e) => setSortBy(e.target.value as any)}
              className="input text-sm"
            >
              <option value="score">Skora Göre Sırala</option>
              <option value="company">Şirkete Göre Sırala</option>
              <option value="title">Pozisyona Göre Sırala</option>
            </select>
            
            <select
              value={filterScore}
              onChange={(e) => setFilterScore(Number(e.target.value))}
              className="input text-sm"
            >
              <option value={0}>Tüm Eşleşmeler</option>
              <option value={0.6}>60%+ Eşleşme</option>
              <option value={0.8}>80%+ Eşleşme</option>
            </select>
          </div>
        </div>
      </div>

      {/* Job List */}
      <div className="space-y-4">
        {sortedMatches.length > 0 ? (
          sortedMatches.map((job) => (
            <div key={job.id} className="card hover:shadow-md transition-shadow">
              <div className="flex flex-col lg:flex-row lg:items-start lg:justify-between space-y-4 lg:space-y-0">
                {/* Job Info */}
                <div className="flex-1 space-y-3">
                  <div className="flex items-start justify-between">
                    <div>
                      <h4 className="text-lg font-semibold text-gray-900">{job.title}</h4>
                      <p className="text-sm text-gray-600">{job.company}</p>
                    </div>
                    
                    {/* Match Score */}
                    <div className={`px-3 py-1 rounded-full text-xs font-medium ${getScoreColor(job.match_score)}`}>
                      {Math.round(job.match_score * 100)}% Eşleşme
                    </div>
                  </div>

                  <p className="text-sm text-gray-700 line-clamp-2">
                    {job.description}
                  </p>

                  {/* Job Details */}
                  <div className="flex flex-wrap items-center gap-4 text-sm text-gray-600">
                    {job.location && (
                      <div className="flex items-center space-x-1">
                        <MapPin className="h-4 w-4" />
                        <span>{job.location}</span>
                      </div>
                    )}
                    
                    {job.salary_range && (
                      <div className="flex items-center space-x-1">
                        <DollarSign className="h-4 w-4" />
                        <span>{job.salary_range}</span>
                      </div>
                    )}
                    
                    {job.experience_level && (
                      <div className="flex items-center space-x-1">
                        <Clock className="h-4 w-4" />
                        <span>{job.experience_level}</span>
                      </div>
                    )}
                  </div>

                  {/* Required Skills */}
                  <div>
                    <p className="text-sm font-medium text-gray-700 mb-2">Gerekli Beceriler:</p>
                    <div className="flex flex-wrap gap-2">
                      {job.required_skills.slice(0, 8).map((skill, index) => (
                        <span
                          key={index}
                          className="badge badge-primary text-xs"
                        >
                          {skill}
                        </span>
                      ))}
                      {job.required_skills.length > 8 && (
                        <span className="text-xs text-gray-500">
                          +{job.required_skills.length - 8} daha
                        </span>
                      )}
                    </div>
                  </div>
                </div>

                {/* Actions */}
                <div className="flex flex-col space-y-2 lg:ml-6">
                  <button className="btn btn-primary text-sm flex items-center justify-center space-x-2">
                    <ExternalLink className="h-4 w-4" />
                    <span>Detayları Gör</span>
                  </button>
                  
                  <button className="btn btn-secondary text-sm">
                    Başvur
                  </button>
                </div>
              </div>
            </div>
          ))
        ) : (
          <div className="card text-center py-12">
            <Briefcase className="h-12 w-12 text-gray-400 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">
              Uygun iş ilanı bulunamadı
            </h3>
            <p className="text-gray-600">
              Filtreleri değiştirerek daha fazla sonuç görebilirsiniz.
            </p>
          </div>
        )}
      </div>

      {/* Summary Stats */}
      {matches.length > 0 && (
        <div className="card">
          <h4 className="font-semibold text-gray-900 mb-4">Özet İstatistikler</h4>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="text-center">
              <div className="text-2xl font-bold text-primary-600">
                {matches.length}
              </div>
              <div className="text-sm text-gray-600">Toplam İlan</div>
            </div>
            
            <div className="text-center">
              <div className="text-2xl font-bold text-success-600">
                {matches.filter(m => m.match_score >= 0.8).length}
              </div>
              <div className="text-sm text-gray-600">Yüksek Eşleşme</div>
            </div>
            
            <div className="text-center">
              <div className="text-2xl font-bold text-warning-600">
                {Math.round((matches.reduce((sum, m) => sum + m.match_score, 0) / matches.length) * 100)}%
              </div>
              <div className="text-sm text-gray-600">Ortalama Eşleşme</div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
