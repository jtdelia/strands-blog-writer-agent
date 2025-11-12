'use client'

import { useState } from 'react'
import { BlogConfigForm } from '@/components/blog-config-form'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Loader2, FileText, Download, CheckCircle, XCircle } from 'lucide-react'
import { extractContentFromNodeResult } from '@/lib/content-extraction'

interface BlogConfig {
  topic: string
  audience: string
  wordCount: number
  tone: string
  urlSources: string[]
}

interface GenerationResult {
  success: boolean
  result?: any
  error?: string
  details?: string
  stdout?: string
}

export default function Home() {
  const [isGenerating, setIsGenerating] = useState(false)
  const [result, setResult] = useState<GenerationResult | null>(null)

  const handleGenerate = async (config: BlogConfig) => {
    setIsGenerating(true)
    setResult(null)

    try {
      const response = await fetch('/api/generate', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(config),
      })

      const data = await response.json()
      setResult(data)
    } catch (error) {
      setResult({
        success: false,
        error: 'Failed to communicate with the server',
        details: error instanceof Error ? error.message : 'Unknown error'
      })
    } finally {
      setIsGenerating(false)
    }
  }

  const downloadMarkdown = () => {
    if (!result?.result) return

    const safeTopic = result.result.topic.replace(/[^a-zA-Z0-9\s_-]/g, '').replace(/\s+/g, '_')
    
    // Extract content from NodeResult strings
    const blogContent = extractContentFromNodeResult(
      result.result.edited_blog_post || result.result.blog_post || 'Content not available'
    )
    
    const content = `# ${result.result.topic}\n\n${blogContent}`
    
    const blob = new Blob([content], { type: 'text/markdown' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `${safeTopic}_blog_post.md`
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    URL.revokeObjectURL(url)
  }

  return (
    <div className="min-h-screen bg-background">
      <div className="container mx-auto py-8 px-4">
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold mb-2">Strands Blog Writer</h1>
          <p className="text-muted-foreground text-lg">
            Generate technical blog posts using AI agents with custom research sources
          </p>
        </div>

        <div className="grid gap-8 max-w-4xl mx-auto">
          <BlogConfigForm onSubmit={handleGenerate} isLoading={isGenerating} />

          {isGenerating && (
            <Card>
              <CardContent className="flex items-center justify-center py-12">
                <div className="text-center">
                  <Loader2 className="h-8 w-8 animate-spin mx-auto mb-4" />
                  <h3 className="text-lg font-semibold mb-2">Generating Blog Post</h3>
                  <p className="text-muted-foreground">
                    Our AI agents are researching, writing, and editing your blog post...
                  </p>
                </div>
              </CardContent>
            </Card>
          )}

          {result && (
            <Card>
              <CardHeader>
                <div className="flex items-center gap-2">
                  {result.success ? (
                    <CheckCircle className="h-5 w-5 text-green-500" />
                  ) : (
                    <XCircle className="h-5 w-5 text-red-500" />
                  )}
                  <CardTitle>
                    {result.success ? 'Blog Post Generated Successfully!' : 'Generation Failed'}
                  </CardTitle>
                </div>
                {result.success && (
                  <CardDescription>
                    Your blog post about "{result.result?.topic}" is ready.
                  </CardDescription>
                )}
              </CardHeader>
              <CardContent className="space-y-4">
                {result.success && result.result ? (
                  <>
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
                      <div>
                        <span className="font-medium">Status:</span>
                        <p className="text-muted-foreground">{result.result.status}</p>
                      </div>
                      <div>
                        <span className="font-medium">Audience:</span>
                        <p className="text-muted-foreground">{result.result.target_audience}</p>
                      </div>
                      <div>
                        <span className="font-medium">Tone:</span>
                        <p className="text-muted-foreground">{result.result.tone}</p>
                      </div>
                      <div>
                        <span className="font-medium">Execution Time:</span>
                        <p className="text-muted-foreground">{result.result.execution_time}ms</p>
                      </div>
                    </div>

                    {result.result.url_sources && result.result.url_sources.length > 0 && (
                      <div>
                        <span className="font-medium text-sm">URL Sources Used:</span>
                        <div className="mt-1 space-y-1">
                          {result.result.url_sources.map((url: string, index: number) => (
                            <div key={index} className="text-sm text-muted-foreground truncate">
                              • {url}
                            </div>
                          ))}
                        </div>
                      </div>
                    )}

                    {(result.result.outline || result.result.research) && (
                      <div className="space-y-4">
                        {result.result.outline && (
                          <div>
                            <h4 className="font-medium mb-2 flex items-center gap-2">
                              <FileText className="h-4 w-4" />
                              Outline Preview
                            </h4>
                            <div className="bg-muted p-3 rounded-md text-sm max-h-32 overflow-y-auto">
                              <pre className="whitespace-pre-wrap">{extractContentFromNodeResult(result.result.outline)}</pre>
                            </div>
                          </div>
                        )}

                        {result.result.research && (
                          <div>
                            <h4 className="font-medium mb-2">Research Preview</h4>
                            <div className="bg-muted p-3 rounded-md text-sm max-h-32 overflow-y-auto">
                              <pre className="whitespace-pre-wrap">{extractContentFromNodeResult(result.result.research)}</pre>
                            </div>
                          </div>
                        )}
                      </div>
                    )}

                    {(result.result.blog_post || result.result.edited_blog_post) && (
                      <div>
                        <h4 className="font-medium mb-2">Blog Post Preview</h4>
                        <div className="bg-muted p-3 rounded-md text-sm max-h-64 overflow-y-auto">
                          <pre className="whitespace-pre-wrap">
                            {extractContentFromNodeResult(result.result.edited_blog_post || result.result.blog_post)}
                          </pre>
                        </div>
                      </div>
                    )}

                    <div className="flex gap-2">
                      <Button onClick={downloadMarkdown} className="flex items-center gap-2">
                        <Download className="h-4 w-4" />
                        Download Markdown
                      </Button>
                    </div>
                  </>
                ) : (
                  <div className="text-red-500">
                    <p className="font-medium">{result.error}</p>
                    {result.details && (
                      <p className="text-sm text-muted-foreground mt-2">{result.details}</p>
                    )}
                    {process.env.NODE_ENV === 'development' && result.stdout && (
                      <details className="mt-4">
                        <summary className="cursor-pointer text-sm font-medium">Debug Output</summary>
                        <pre className="mt-2 text-xs bg-muted p-2 rounded overflow-x-auto">
                          {result.stdout}
                        </pre>
                      </details>
                    )}
                  </div>
                )}
              </CardContent>
            </Card>
          )}
        </div>
      </div>
    </div>
  )
}
