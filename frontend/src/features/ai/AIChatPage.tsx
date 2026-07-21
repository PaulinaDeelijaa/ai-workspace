import { useState } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { Send } from 'lucide-react'
import { aiApi } from '@/api/client'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { cn } from '@/utils/cn'
import type { Message } from '@/types'

export function AIChatPage() {
  const [message, setMessage] = useState('')
  const [conversationId, setConversationId] = useState<string | undefined>()
  const [messages, setMessages] = useState<Message[]>([])
  const [loading, setLoading] = useState(false)
  const queryClient = useQueryClient()

  const { data: conversations } = useQuery({
    queryKey: ['conversations'],
    queryFn: () => aiApi.conversations().then((r) => r.data),
  })

  const sendMessage = async () => {
    if (!message.trim() || loading) return
    const userMsg: Message = {
      id: Date.now().toString(),
      content: message,
      role: 'user',
      created_at: new Date().toISOString(),
    }
    setMessages((prev) => [...prev, userMsg])
    setMessage('')
    setLoading(true)
    try {
      const res = await aiApi.chat(userMsg.content, conversationId)
      setConversationId(res.data.conversation_id)
      const assistantMsg: Message = {
        id: (Date.now() + 1).toString(),
        content: res.data.response,
        role: 'assistant',
        created_at: new Date().toISOString(),
      }
      setMessages((prev) => [...prev, assistantMsg])
      queryClient.invalidateQueries({ queryKey: ['conversations'] })
    } catch {
      setMessages((prev) => [...prev, {
        id: Date.now().toString(),
        content: 'Sorry, something went wrong.',
        role: 'assistant',
        created_at: new Date().toISOString(),
      }])
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="flex h-[calc(100vh-7rem)] gap-0 overflow-hidden border border-border md:gap-0">
      <aside className="hidden w-60 shrink-0 flex-col border-r border-border bg-card/70 md:flex">
        <div className="border-b border-border px-4 py-4">
          <p className="font-mono text-[10px] uppercase tracking-[0.2em] text-muted-foreground">
            Threads
          </p>
        </div>
        <div className="flex-1 space-y-0.5 overflow-y-auto p-2">
          {(conversations ?? []).map((conv) => (
            <button
              key={conv.id}
              onClick={() => { setConversationId(conv.id); setMessages([]) }}
              className={cn(
                'w-full border-l-2 border-transparent px-3 py-2.5 text-left text-sm transition-colors hover:bg-secondary',
                conversationId === conv.id && 'border-l-accent bg-secondary font-medium'
              )}
            >
              {conv.title}
            </button>
          ))}
          {!(conversations?.length) && (
            <p className="px-3 py-4 text-xs text-muted-foreground">No conversations yet</p>
          )}
        </div>
      </aside>

      <div className="flex min-w-0 flex-1 flex-col bg-card/40">
        <header className="animate-rise border-b border-border px-5 py-4 md:px-8">
          <p className="font-mono text-[10px] uppercase tracking-[0.25em] text-muted-foreground">
            Assistant
          </p>
          <h1 className="font-display text-3xl font-extrabold tracking-tight">Ask the forge</h1>
          <p className="mt-1 text-sm text-muted-foreground">
            Projects, tasks, and workspace context
          </p>
        </header>

        <div className="flex-1 space-y-4 overflow-y-auto px-5 py-6 md:px-8">
          {messages.length === 0 && (
            <div className="flex h-full flex-col items-start justify-center animate-fade">
              <div className="mb-3 h-1.5 w-10 bg-accent" />
              <p className="font-display text-2xl font-bold">Start a thread</p>
              <p className="mt-2 max-w-sm text-sm text-muted-foreground">
                Ask about status, blockers, or how to structure the next sprint.
              </p>
            </div>
          )}
          {messages.map((msg) => (
            <div
              key={msg.id}
              className={cn(
                'animate-rise flex',
                msg.role === 'user' ? 'justify-end' : 'justify-start'
              )}
            >
              <div
                className={cn(
                  'max-w-[85%] px-4 py-3 text-sm leading-relaxed md:max-w-[70%]',
                  msg.role === 'user'
                    ? 'bg-ink text-white'
                    : 'border border-border bg-background'
                )}
              >
                {msg.role === 'assistant' && (
                  <p className="mb-2 font-mono text-[10px] uppercase tracking-[0.2em] text-primary">
                    AI
                  </p>
                )}
                {msg.content}
              </div>
            </div>
          ))}
          {loading && (
            <div className="animate-fade border border-border bg-background px-4 py-3 text-sm text-muted-foreground">
              Thinking…
            </div>
          )}
        </div>

        <div className="border-t border-border bg-card p-4 md:px-8">
          <div className="flex gap-2">
            <Input
              placeholder="Type a message…"
              value={message}
              onChange={(e) => setMessage(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && sendMessage()}
              disabled={loading}
              className="h-12"
            />
            <Button
              variant="accent"
              size="icon"
              className="h-12 w-12 shrink-0"
              onClick={sendMessage}
              disabled={loading || !message.trim()}
            >
              <Send className="h-4 w-4" />
            </Button>
          </div>
        </div>
      </div>
    </div>
  )
}
