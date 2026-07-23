import type { Metadata } from 'next'
import './globals.css'

export const metadata: Metadata = {
  title: 'Business Intelligence Agent | Monday.com Analytics',
  description: 'AI-powered Business Intelligence Agent integrating live with Monday.com Deals and Work Orders boards.',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en" className="dark h-full">
      <body className="bg-[#0b0f19] text-gray-100 h-full antialiased overflow-hidden">
        {children}
      </body>
    </html>
  )
}
