interface StatusBadgeProps {
  status: 'pending' | 'running' | 'completed' | 'error'
}

const config: Record<
  StatusBadgeProps['status'],
  { label: string; bgClass: string; textClass: string }
> = {
  pending: {
    label: 'Pending',
    bgClass: 'bg-bms-gray-light',
    textClass: 'text-bms-gray',
  },
  running: {
    label: 'Running',
    bgClass: 'bg-bms-purple/10',
    textClass: 'text-bms-purple',
  },
  completed: {
    label: 'Done',
    bgClass: 'bg-bms-mint-2/10',
    textClass: 'text-bms-mint-2',
  },
  error: {
    label: 'Error',
    bgClass: 'bg-bms-sienna-1/10',
    textClass: 'text-bms-sienna-1',
  },
}

export function StatusBadge({ status }: StatusBadgeProps) {
  const { label, bgClass, textClass } = config[status]

  return (
    <span
      className={`inline-flex items-center gap-1.5 text-xs font-medium rounded-full px-2.5 py-0.5 font-bms ${bgClass} ${textClass} ${
        status === 'running' ? 'animate-pulse' : ''
      }`}
    >
      {status === 'running' ? (
        <span className="relative flex h-1.5 w-1.5">
          <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-bms-purple opacity-75" />
          <span className="relative inline-flex rounded-full h-1.5 w-1.5 bg-bms-purple" />
        </span>
      ) : status === 'completed' ? (
        <svg className="w-3 h-3" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
          <path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7" />
        </svg>
      ) : status === 'error' ? (
        <svg className="w-3 h-3" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
          <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12" />
        </svg>
      ) : (
        <span className="inline-block w-1.5 h-1.5 rounded-full bg-bms-gray" />
      )}
      {label}
    </span>
  )
}
