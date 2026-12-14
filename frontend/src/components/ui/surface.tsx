import type { HTMLAttributes, ReactNode } from 'react'
import { clsx } from 'clsx'

export function Surface({ className, children, ...props }: HTMLAttributes<HTMLDivElement> & { children: ReactNode }) {
  return <div className={clsx('surface', className)} {...props}>{children}</div>
}
