'use client'

import { useState, useCallback } from 'react'
import { useDropzone } from 'react-dropzone'
import { Upload, FileText, X, CheckCircle } from 'lucide-react'
import { api } from '@/lib/api'
import toast from 'react-hot-toast'

interface CVUploadProps {
  onAnalysisComplete: (data: any) => void
  onJobMatches: (matches: any[]) => void
  loading: boolean
  setLoading: (loading: boolean) => void
}

export function CVUpload({ onAnalysisComplete, onJobMatches, loading, setLoading }: CVUploadProps) {
  const [uploadedFile, setUploadedFile] = useState<File | null>(null)
  const [uploadProgress, setUploadProgress] = useState(0)
  const [analysisId, setAnalysisId] = useState<number | null>(null)

  const onDrop = useCallback((acceptedFiles: File[]) => {
    const file = acceptedFiles[0]
    if (file) {
      setUploadedFile(file)
      setUploadProgress(0)
    }
  }, [])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf']
    },
    maxFiles: 1,
    maxSize: 10 * 1024 * 1024 // 10MB
  })

  const removeFile = () => {
    setUploadedFile(null)
    setUploadProgress(0)
    setAnalysisId(null)
  }

  const uploadAndAnalyze = async () => {
    if (!uploadedFile) return

    setLoading(true)
    setUploadProgress(0)

    try {
      // 1. CV'yi yükle
      const formData = new FormData()
      formData.append('file', uploadedFile)

      setUploadProgress(25)
      const uploadResponse = await api.post('/cv/upload', formData, {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      })

      setUploadProgress(50)
      const { analysis_id } = uploadResponse.data
      setAnalysisId(analysis_id)

      // 2. CV analizi yap
      const analysisResponse = await api.post('/cv/analyze', {
        cv_text: uploadResponse.data.cv_text
      })

      setUploadProgress(75)
      const analysisData = analysisResponse.data
      onAnalysisComplete(analysisData)

      // 3. İş eşleştirmesi yap
      const jobResponse = await api.post('/jobs/match', {
        cv_text: uploadResponse.data.cv_text
      })

      setUploadProgress(100)
      const jobMatches = jobResponse.data.matches
      onJobMatches(jobMatches)

      toast.success('CV analizi tamamlandı!')
    } catch (error: any) {
      console.error('Upload error:', error)
      toast.error(error.response?.data?.detail || 'CV yükleme hatası')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-6">
      {/* Upload Area */}
      <div className="card">
        <div className="card-header">
          <h3 className="text-lg font-semibold text-gray-900">CV Yükle</h3>
          <p className="text-sm text-gray-600">
            PDF formatında CV'nizi yükleyin. Maksimum dosya boyutu 10MB'dır.
          </p>
        </div>

        {!uploadedFile ? (
          <div
            {...getRootProps()}
            className={`border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-colors ${
              isDragActive
                ? 'border-primary-400 bg-primary-50'
                : 'border-gray-300 hover:border-primary-400 hover:bg-gray-50'
            }`}
          >
            <input {...getInputProps()} />
            <Upload className="mx-auto h-12 w-12 text-gray-400" />
            <div className="mt-4">
              <p className="text-lg font-medium text-gray-900">
                {isDragActive ? 'Dosyayı buraya bırakın' : 'CV dosyanızı sürükleyip bırakın'}
              </p>
              <p className="text-sm text-gray-600 mt-2">
                veya tıklayarak seçin
              </p>
            </div>
            <p className="text-xs text-gray-500 mt-4">
              Sadece PDF dosyaları kabul edilir
            </p>
          </div>
        ) : (
          <div className="space-y-4">
            {/* File Info */}
            <div className="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
              <div className="flex items-center space-x-3">
                <FileText className="h-8 w-8 text-primary-600" />
                <div>
                  <p className="text-sm font-medium text-gray-900">
                    {uploadedFile.name}
                  </p>
                  <p className="text-xs text-gray-500">
                    {(uploadedFile.size / 1024 / 1024).toFixed(2)} MB
                  </p>
                </div>
              </div>
              <button
                onClick={removeFile}
                className="text-gray-400 hover:text-gray-600"
              >
                <X className="h-5 w-5" />
              </button>
            </div>

            {/* Progress Bar */}
            {loading && (
              <div className="space-y-2">
                <div className="flex justify-between text-sm text-gray-600">
                  <span>İşleniyor...</span>
                  <span>{uploadProgress}%</span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div
                    className="bg-primary-600 h-2 rounded-full transition-all duration-300"
                    style={{ width: `${uploadProgress}%` }}
                  ></div>
                </div>
              </div>
            )}

            {/* Upload Button */}
            {!loading && (
              <button
                onClick={uploadAndAnalyze}
                className="w-full btn btn-primary flex items-center justify-center space-x-2"
              >
                <Upload className="h-5 w-5" />
                <span>Yükle ve Analiz Et</span>
              </button>
            )}

            {/* Success Message */}
            {analysisId && !loading && (
              <div className="flex items-center space-x-2 text-success-600">
                <CheckCircle className="h-5 w-5" />
                <span className="text-sm font-medium">
                  CV başarıyla yüklendi ve analiz edildi!
                </span>
              </div>
            )}
          </div>
        )}
      </div>

      {/* Instructions */}
      <div className="card">
        <h4 className="text-md font-semibold text-gray-900 mb-3">Nasıl Çalışır?</h4>
        <div className="space-y-2 text-sm text-gray-600">
          <div className="flex items-start space-x-2">
            <span className="flex-shrink-0 w-6 h-6 bg-primary-100 text-primary-600 rounded-full flex items-center justify-center text-xs font-medium">
              1
            </span>
            <p>PDF formatında CV'nizi yükleyin</p>
          </div>
          <div className="flex items-start space-x-2">
            <span className="flex-shrink-0 w-6 h-6 bg-primary-100 text-primary-600 rounded-full flex items-center justify-center text-xs font-medium">
              2
            </span>
            <p>Yapay zeka CV'nizi analiz eder ve becerilerinizi çıkarır</p>
          </div>
          <div className="flex items-start space-x-2">
            <span className="flex-shrink-0 w-6 h-6 bg-primary-100 text-primary-600 rounded-full flex items-center justify-center text-xs font-medium">
              3
            </span>
            <p>Güçlü ve zayıf yönlerinizi görüntüleyin</p>
          </div>
          <div className="flex items-start space-x-2">
            <span className="flex-shrink-0 w-6 h-6 bg-primary-100 text-primary-600 rounded-full flex items-center justify-center text-xs font-medium">
              4
            </span>
            <p>Size uygun iş ilanları önerilerini inceleyin</p>
          </div>
        </div>
      </div>
    </div>
  )
}
