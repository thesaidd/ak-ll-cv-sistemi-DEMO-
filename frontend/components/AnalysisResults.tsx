'use client'

import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts'
import { TrendingUp, TrendingDown, Star, Lightbulb } from 'lucide-react'

interface AnalysisResultsProps {
  data: {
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
}

const COLORS = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6']

export function AnalysisResults({ data }: AnalysisResultsProps) {
  // Skill kategorilerine göre grupla
  const skillsByCategory = data.skills.reduce((acc, skill) => {
    if (!acc[skill.category]) {
      acc[skill.category] = []
    }
    acc[skill.category].push(skill)
    return acc
  }, {} as Record<string, typeof data.skills>)

  // Grafik verileri
  const skillChartData = Object.entries(skillsByCategory).map(([category, skills]) => ({
    category: category.charAt(0).toUpperCase() + category.slice(1),
    count: skills.length,
    avgConfidence: skills.reduce((sum, s) => sum + s.confidence, 0) / skills.length
  }))

  const pieData = Object.entries(skillsByCategory).map(([category, skills], index) => ({
    name: category.charAt(0).toUpperCase() + category.slice(1),
    value: skills.length,
    color: COLORS[index % COLORS.length]
  }))

  const getScoreColor = (score: number) => {
    if (score >= 0.8) return 'text-success-600'
    if (score >= 0.6) return 'text-warning-600'
    return 'text-danger-600'
  }

  const getScoreLabel = (score: number) => {
    if (score >= 0.8) return 'Mükemmel'
    if (score >= 0.6) return 'İyi'
    if (score >= 0.4) return 'Orta'
    return 'Geliştirilmeli'
  }

  return (
    <div className="space-y-6">
      {/* Overall Score */}
      <div className="card">
        <div className="text-center">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Genel CV Skoru</h3>
          <div className="flex items-center justify-center space-x-4">
            <div className="relative">
              <div className="w-32 h-32 rounded-full bg-gray-100 flex items-center justify-center">
                <div className="w-28 h-28 rounded-full bg-gradient-to-r from-primary-500 to-primary-600 flex items-center justify-center">
                  <span className="text-2xl font-bold text-white">
                    {Math.round(data.overall_score * 100)}
                  </span>
                </div>
              </div>
            </div>
            <div className="text-left">
              <p className={`text-2xl font-bold ${getScoreColor(data.overall_score)}`}>
                {getScoreLabel(data.overall_score)}
              </p>
              <p className="text-sm text-gray-600">
                {data.skills.length} beceri tespit edildi
              </p>
            </div>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Strengths */}
        <div className="card">
          <div className="card-header">
            <div className="flex items-center space-x-2">
              <TrendingUp className="h-5 w-5 text-success-600" />
              <h3 className="text-lg font-semibold text-gray-900">Güçlü Yönler</h3>
            </div>
          </div>
          <div className="space-y-2">
            {data.strengths.length > 0 ? (
              data.strengths.map((strength, index) => (
                <div key={index} className="flex items-start space-x-2">
                  <Star className="h-4 w-4 text-success-500 mt-0.5 flex-shrink-0" />
                  <p className="text-sm text-gray-700">{strength}</p>
                </div>
              ))
            ) : (
              <p className="text-sm text-gray-500 italic">Güçlü yön bulunamadı</p>
            )}
          </div>
        </div>

        {/* Weaknesses */}
        <div className="card">
          <div className="card-header">
            <div className="flex items-center space-x-2">
              <TrendingDown className="h-5 w-5 text-danger-600" />
              <h3 className="text-lg font-semibold text-gray-900">Geliştirilebilir Yönler</h3>
            </div>
          </div>
          <div className="space-y-2">
            {data.weaknesses.length > 0 ? (
              data.weaknesses.map((weakness, index) => (
                <div key={index} className="flex items-start space-x-2">
                  <div className="h-4 w-4 rounded-full bg-danger-100 flex items-center justify-center mt-0.5 flex-shrink-0">
                    <div className="h-2 w-2 rounded-full bg-danger-500"></div>
                  </div>
                  <p className="text-sm text-gray-700">{weakness}</p>
                </div>
              ))
            ) : (
              <p className="text-sm text-gray-500 italic">Geliştirilebilir yön bulunamadı</p>
            )}
          </div>
        </div>
      </div>

      {/* Skills Chart */}
      <div className="card">
        <div className="card-header">
          <h3 className="text-lg font-semibold text-gray-900">Beceri Dağılımı</h3>
        </div>
        <div className="h-64">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={skillChartData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="category" />
              <YAxis />
              <Tooltip />
              <Bar dataKey="count" fill="#3b82f6" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Skills by Category */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {Object.entries(skillsByCategory).map(([category, skills], index) => (
          <div key={category} className="card">
            <div className="flex items-center justify-between mb-3">
              <h4 className="font-semibold text-gray-900 capitalize">
                {category} Becerileri
              </h4>
              <span className="badge badge-primary">
                {skills.length} beceri
              </span>
            </div>
            
            <div className="space-y-3">
              {skills.map((skill, skillIndex) => (
                <div key={skillIndex} className="space-y-1">
                  <div className="flex items-center justify-between">
                    <span className="text-sm font-medium text-gray-700">{skill.skill}</span>
                    <span className="text-xs text-gray-500">
                      {Math.round(skill.confidence * 100)}%
                    </span>
                  </div>
                  <div className="w-full bg-gray-200 rounded-full h-2">
                    <div
                      className={`h-2 rounded-full ${
                        skill.confidence > 0.8 ? 'bg-success-500' :
                        skill.confidence > 0.6 ? 'bg-warning-500' : 'bg-danger-500'
                      }`}
                      style={{ width: `${skill.confidence * 100}%` }}
                    ></div>
                  </div>
                </div>
              ))}
            </div>
            
            {/* Kategori özeti */}
            <div className="mt-4 pt-3 border-t border-gray-200">
              <div className="flex items-center justify-between text-sm">
                <span className="text-gray-600">Ortalama Güven:</span>
                <span className="font-medium text-gray-900">
                  {Math.round((skills.reduce((sum, s) => sum + s.confidence, 0) / skills.length) * 100)}%
                </span>
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Recommendations */}
      {data.recommendations.length > 0 && (
        <div className="card">
          <div className="card-header">
            <div className="flex items-center space-x-2">
              <Lightbulb className="h-5 w-5 text-warning-600" />
              <h3 className="text-lg font-semibold text-gray-900">Öneriler</h3>
            </div>
          </div>
          <div className="space-y-3">
            {data.recommendations.map((recommendation, index) => (
              <div key={index} className="flex items-start space-x-3">
                <div className="flex-shrink-0 w-6 h-6 bg-warning-100 text-warning-600 rounded-full flex items-center justify-center text-xs font-medium">
                  {index + 1}
                </div>
                <p className="text-sm text-gray-700">{recommendation}</p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
