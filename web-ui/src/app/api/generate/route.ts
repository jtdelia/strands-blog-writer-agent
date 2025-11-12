import { NextRequest, NextResponse } from 'next/server'
import { exec } from 'child_process'
import { promisify } from 'util'
import path from 'path'

const execAsync = promisify(exec)

interface BlogRequest {
  topic: string
  audience: string
  wordCount: number
  tone: string
  urlSources: string[]
}

export async function POST(request: NextRequest) {
  try {
    const body: BlogRequest = await request.json()
    
    const { topic, audience, wordCount, tone, urlSources } = body

    if (!topic?.trim()) {
      return NextResponse.json(
        { error: 'Topic is required' },
        { status: 400 }
      )
    }

    // Build command arguments
    const args = [
      'uv', 'run', 'python', '-m', 'strands_blog_writer.main',
      `"${topic}"`,
      '--audience', `"${audience || 'technical professionals'}"`,
      '--words', wordCount.toString(),
      '--tone', tone || 'professional',
      '--save'
    ]

    // Add URL sources if provided
    if (urlSources && urlSources.length > 0) {
      args.push('--url-sources', ...urlSources.map(url => `"${url}"`))
    }

    const command = args.join(' ')
    console.log('Executing command:', command)

    // Execute the Python script
    const { stdout, stderr } = await execAsync(command, {
      cwd: path.resolve(process.cwd(), '..'),
      timeout: 600000, // 10 minutes timeout
      env: {
        ...process.env,
        PYTHONPATH: path.resolve(process.cwd(), '..')
      }
    })

    if (stderr && !stderr.includes('✅') && !stderr.includes('📝')) {
      console.error('Python stderr:', stderr)
      return NextResponse.json(
        { error: 'Failed to generate blog post', details: stderr },
        { status: 500 }
      )
    }

    // Try to parse the output file to get the result
    const safeTopic = topic.replace(/[^a-zA-Z0-9\s_-]/g, '').replace(/\s+/g, '_')
    const outputPath = path.resolve(process.cwd(), '..', 'output', `${safeTopic}_blog_post.json`)
    
    let result = null
    try {
      const fs = await import('fs/promises')
      const resultData = await fs.readFile(outputPath, 'utf-8')
      result = JSON.parse(resultData)
    } catch (fileError) {
      console.log('Could not read result file, using stdout')
      // If we can't read the file, try to extract info from stdout
      result = {
        status: 'COMPLETED',
        topic,
        target_audience: audience,
        word_count: wordCount,
        tone,
        url_sources: urlSources,
        stdout: stdout
      }
    }

    return NextResponse.json({ 
      success: true, 
      result,
      stdout 
    })

  } catch (error: any) {
    console.error('API Error:', error)
    
    return NextResponse.json(
      { 
        error: 'Failed to generate blog post', 
        details: error.message,
        stdout: error.stdout,
        stderr: error.stderr
      },
      { status: 500 }
    )
  }
}