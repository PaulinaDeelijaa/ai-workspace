import { useState } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { Send, Bot, User } from 'lucide-react'
import { aiApi } from '@/api/client'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Card, CardContent } from '@/components/ui/card'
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
    <div className="flex h-[calc(100vh-8rem)] gap-4">
      <div className="hidden w-64 flex-shrink-0 space-y-2 overflow-y-auto md:block">
        <h3 className="font-semibold">Conversations</h3>
        {(conversations ?? []).map((conv) => (
          <button
            key={conv.id}
            onClick={() => { setConversationId(conv.id); setMessages([]) }}
            className={cn(
              'w-full rounded-md px-3 py-2 text-left text-sm hover:bg-accent',
              conversationId === conv.id && 'bg-accent'
            )}
          >
            {conv.title}
          </button>
        ))}
      </div>

      <div className="flex flex-1 flex-col">
        <div className="mb-4">
          <h1 className="text-2xl font-bold">AI Assistant</h1>
          <p className="text-sm text-muted-foreground">Ask anything about your projects and tasks</p>
        </div>

        <div className="flex-1 space-y-4 overflow-y-auto rounded-lg border p-4">
          {messages.length === 0 && (
            <div className="flex h-full flex-col items-center justify-center text-muted-foreground">
              <Bot className="mb-2 h-12 w-12" />
              <p>Start a conversation with the AI assistant</p>
            </div>
          )}
          {messages.map((msg) => (
            <div key={msg.id} className={cn('flex gap-3', msg.role === 'user' ? 'justify-end' : '')}>
              {msg.role === 'assistant' && (
                <div className="flex h-8 w-8 items-center justify-center rounded-full bg-primary text-primary-foreground">
                  <Bot className="h-4 w-4" />
                </div>
              )}
              <Card className={cn('max-w-[80%]', msg.role === 'user' ? 'bg-primary text-primary-foreground' : '')}>
                <CardContent className="p-3 text-sm">{msg.content}</CardContent>
              </Card>
              {msg.role === 'user' && (
                <div className="flex h-8 w-8 items-center justify-center rounded-full bg-secondary">
                  <User className="h-4 w-4" />
                </div>
              )}
            </div>
          ))}
          {loading && (
            <div className="flex gap-3">
              <div className="flex h-8 w-8 items-center justify-center rounded-full bg-primary text-primary-foreground">
                <Bot className="h-4 w-4" />
              </div>
              <Card><CardContent className="p-3 text-sm text-muted-foreground">Thinking...</CardContent></Card>
            </div>
          )}
        </div>

        <div className="mt-4 flex gap-2">
          <Input
            placeholder="Type your message..."
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && sendMessage()}
            disabled={loading}
          />
          <Button onClick={sendMessage} disabled={loading || !message.trim()}>
            <Send className="h-4 w-4" />
          </Button>
        </div>
      </div>
    </div>
  )
}
