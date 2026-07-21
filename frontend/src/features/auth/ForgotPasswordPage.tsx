import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { authApi } from '@/api/client'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { AuthShell } from '@/components/AuthShell'

const schema = z.object({ email: z.string().email() })

export function ForgotPasswordPage() {
  const [sent, setSent] = useState(false)
  const [loading, setLoading] = useState(false)
  const { register, handleSubmit } = useForm<z.infer<typeof schema>>({ resolver: zodResolver(schema) })

  const onSubmit = async (data: z.infer<typeof schema>) => {
    setLoading(true)
    try { await authApi.forgotPassword(data.email) } catch { /* ignore */ }
    setSent(true)
    setLoading(false)
  }

  return (
    <AuthShell
      eyebrow="Recovery"
      title="Reset access."
      subtitle="We’ll email a link if that address is on an account."
    >
      {sent ? (
        <p className="text-sm text-muted-foreground">
          If an account exists with that email, a reset link has been sent.
        </p>
      ) : (
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
          <div className="space-y-2">
            <Label>Email</Label>
            <Input type="email" {...register('email')} />
          </div>
          <Button type="submit" variant="accent" className="w-full" disabled={loading}>
            {loading ? 'Sending...' : 'Send reset link'}
          </Button>
        </form>
      )}
      <Link to="/login" className="mt-5 block text-sm font-semibold hover:underline">
        Back to sign in
      </Link>
    </AuthShell>
  )
}
