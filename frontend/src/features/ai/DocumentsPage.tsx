import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Upload, FileText, Send } from 'lucide-react'
import { aiApi, projectApi } from '@/api/client'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'

export function DocumentsPage() {
  const [selectedProject, setSelectedProject] = useState('')
  const [message, setMessage] = useState('')
  const [response, setResponse] = useState('')
  const [loading, setLoading] = useState(false)

  const { data: projects } = useQuery({
    queryKey: ['projects-all'],
    queryFn: () => projectApi.list().then((r) => r.data),
  })

  const handleUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file || !selectedProject) return
    await aiApi.uploadDocument(selectedProject, file)
    alert('Document uploaded and processed')
  }

  const handleChat = async () => {
    if (!message.trim() || !selectedProject) return
    setLoading(true)
    try {
      const res = await aiApi.documentChat(selectedProject, message)
      setResponse(res.data.response)
    } catch {
      setResponse('Failed to get response')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold">Document AI</h1>
        <p className="text-muted-foreground">Upload documents and chat with RAG-powered AI</p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Select Project</CardTitle>
        </CardHeader>
        <CardContent>
          <select
            className="w-full rounded-md border border-input bg-background px-3 py-2 text-sm"
            value={selectedProject}
            onChange={(e) => setSelectedProject(e.target.value)}
          >
            <option value="">Choose a project...</option>
            {(projects?.data ?? []).map((p) => (
              <option key={p.id} value={p.id}>{p.name}</option>
            ))}
          </select>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Upload className="h-5 w-5" /> Upload Document
          </CardTitle>
        </CardHeader>
        <CardContent>
          <p className="mb-4 text-sm text-muted-foreground">Supported: PDF, DOCX, TXT</p>
          <input
            type="file"
            accept=".pdf,.docx,.txt"
            onChange={handleUpload}
            disabled={!selectedProject}
            className="text-sm"
          />
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <FileText className="h-5 w-5" /> Ask about Documents
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="flex gap-2">
            <Input
              placeholder="Ask a question about your documents..."
              value={message}
              onChange={(e) => setMessage(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && handleChat()}
              disabled={!selectedProject}
            />
            <Button onClick={handleChat} disabled={loading || !selectedProject}>
              <Send className="h-4 w-4" />
            </Button>
          </div>
          {response && (
            <div className="rounded-md bg-secondary p-4 text-sm">{response}</div>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
