import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Upload, Send } from 'lucide-react'
import { aiApi, projectApi } from '@/api/client'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'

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
    <div className="mx-auto max-w-3xl space-y-8">
      <header className="animate-rise">
        <p className="mb-2 font-mono text-[11px] uppercase tracking-[0.25em] text-muted-foreground">
          RAG
        </p>
        <h1 className="font-display text-4xl font-extrabold tracking-tight">Documents</h1>
        <p className="mt-2 text-muted-foreground">
          Upload files and ask questions against project context.
        </p>
      </header>

      <section className="animate-rise stagger-1 space-y-3 border border-border bg-card p-5">
        <label className="font-mono text-[10px] uppercase tracking-[0.2em] text-muted-foreground">
          Project
        </label>
        <select
          className="h-11 w-full rounded-sm border border-input bg-background px-3 text-sm focus:border-primary focus:outline-none"
          value={selectedProject}
          onChange={(e) => setSelectedProject(e.target.value)}
        >
          <option value="">Choose a project…</option>
          {(projects?.data ?? []).map((p) => (
            <option key={p.id} value={p.id}>{p.name}</option>
          ))}
        </select>
      </section>

      <section className="animate-rise stagger-2 border border-border bg-card p-5">
        <div className="mb-3 flex items-center gap-2">
          <Upload className="h-4 w-4 text-primary" />
          <h2 className="font-display text-xl font-bold">Upload</h2>
        </div>
        <p className="mb-4 text-sm text-muted-foreground">PDF, DOCX, or TXT</p>
        <input
          type="file"
          accept=".pdf,.docx,.txt"
          onChange={handleUpload}
          disabled={!selectedProject}
          className="text-sm file:mr-3 file:border-0 file:bg-accent file:px-3 file:py-2 file:text-sm file:font-semibold"
        />
      </section>

      <section className="animate-rise stagger-3 space-y-4 border border-border bg-card p-5">
        <h2 className="font-display text-xl font-bold">Ask the corpus</h2>
        <div className="flex gap-2">
          <Input
            placeholder="Ask about your documents…"
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && handleChat()}
            disabled={!selectedProject}
          />
          <Button variant="accent" onClick={handleChat} disabled={loading || !selectedProject}>
            <Send className="h-4 w-4" />
          </Button>
        </div>
        {response && (
          <div className="border border-border bg-background p-4 text-sm leading-relaxed">
            {response}
          </div>
        )}
      </section>
    </div>
  )
}
