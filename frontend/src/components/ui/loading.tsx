import { cn } from '@/utils/cn'

export function LoadingSpinner({ className }: { className?: string }) {
  return (
    <div
      className={cn(
        'h-6 w-6 animate-spin border-2 border-border border-t-accent',
        className
      )}
    />
  )
}

export function LoadingPage() {
  return (
    <div className="flex h-full min-h-[400px] flex-col items-center justify-center gap-3">
      <LoadingSpinner className="h-8 w-8" />
      <p className="font-mono text-[10px] uppercase tracking-[0.25em] text-muted-foreground">
        Loading
      </p>
    </div>
  )
}

export function ErrorMessage({ message }: { message: string }) {
  return (
    <div className="border border-destructive/40 bg-destructive/10 p-4 text-sm text-destructive">
      {message}
    </div>
  )
}
