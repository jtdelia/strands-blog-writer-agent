'use client'

import { useState } from 'react'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Textarea } from '@/components/ui/textarea'
import { Select } from '@/components/ui/select'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Plus, X } from 'lucide-react'

interface BlogConfig {
  topic: string
  audience: string
  wordCount: number
  tone: string
  urlSources: string[]
}

interface BlogConfigFormProps {
  onSubmit: (config: BlogConfig) => void
  isLoading?: boolean
}

export function BlogConfigForm({ onSubmit, isLoading = false }: BlogConfigFormProps) {
  const [config, setConfig] = useState<BlogConfig>({
    topic: '',
    audience: 'technical professionals',
    wordCount: 1000,
    tone: 'professional',
    urlSources: []
  })

  const [newUrl, setNewUrl] = useState('')

  const addUrlSource = () => {
    if (newUrl.trim() && !config.urlSources.includes(newUrl.trim())) {
      setConfig(prev => ({
        ...prev,
        urlSources: [...prev.urlSources, newUrl.trim()]
      }))
      setNewUrl('')
    }
  }

  const removeUrlSource = (index: number) => {
    setConfig(prev => ({
      ...prev,
      urlSources: prev.urlSources.filter((_, i) => i !== index)
    }))
  }

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    onSubmit(config)
  }

  return (
    <Card className="w-full max-w-2xl mx-auto">
      <CardHeader>
        <CardTitle>Blog Post Configuration</CardTitle>
        <CardDescription>
          Configure the parameters for your AI-generated blog post
        </CardDescription>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit} className="space-y-6">
          <div className="space-y-2">
            <Label htmlFor="topic">Topic</Label>
            <Input
              id="topic"
              placeholder="Enter your blog post topic..."
              value={config.topic}
              onChange={(e) => setConfig(prev => ({ ...prev, topic: e.target.value }))}
              required
            />
          </div>

          <div className="space-y-2">
            <Label htmlFor="audience">Target Audience</Label>
            <Input
              id="audience"
              placeholder="e.g., technical professionals, developers, beginners"
              value={config.audience}
              onChange={(e) => setConfig(prev => ({ ...prev, audience: e.target.value }))}
            />
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div className="space-y-2">
              <Label htmlFor="wordCount">Word Count</Label>
              <Input
                id="wordCount"
                type="number"
                min="100"
                max="5000"
                value={config.wordCount}
                onChange={(e) => setConfig(prev => ({ ...prev, wordCount: parseInt(e.target.value) || 1000 }))}
              />
            </div>

            <div className="space-y-2">
              <Label htmlFor="tone">Tone</Label>
              <Select
                id="tone"
                value={config.tone}
                onChange={(e) => setConfig(prev => ({ ...prev, tone: e.target.value }))}
              >
                <option value="professional">Professional</option>
                <option value="conversational">Conversational</option>
                <option value="storytelling">Storytelling</option>
                <option value="opinionated">Opinionated</option>
              </Select>
            </div>
          </div>

          <div className="space-y-2">
            <Label>URL Sources</Label>
            <div className="flex gap-2">
              <Input
                placeholder="Add a URL to use as research source..."
                value={newUrl}
                onChange={(e) => setNewUrl(e.target.value)}
                onKeyPress={(e) => e.key === 'Enter' && (e.preventDefault(), addUrlSource())}
              />
              <Button type="button" onClick={addUrlSource} size="icon" variant="outline">
                <Plus className="h-4 w-4" />
              </Button>
            </div>
            
            {config.urlSources.length > 0 && (
              <div className="space-y-2 mt-2">
                {config.urlSources.map((url, index) => (
                  <div key={index} className="flex items-center gap-2 p-2 bg-muted rounded-md">
                    <span className="text-sm flex-1 truncate">{url}</span>
                    <Button
                      type="button"
                      onClick={() => removeUrlSource(index)}
                      size="icon"
                      variant="ghost"
                      className="h-6 w-6"
                    >
                      <X className="h-3 w-3" />
                    </Button>
                  </div>
                ))}
              </div>
            )}
          </div>

          <Button type="submit" className="w-full" disabled={isLoading || !config.topic.trim()}>
            {isLoading ? 'Generating Blog Post...' : 'Generate Blog Post'}
          </Button>
        </form>
      </CardContent>
    </Card>
  )
}