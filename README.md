# Strands Blog Writer Agent

A collection of Strands agents that work together to create technical blog articles with custom research sources and a modern web interface.

## Features

- **🤖 Multi-Agent Workflow**: Four specialized agents collaborate to create high-quality technical content
- **📏 Length Control**: Specify exact word count for your blog posts (default: 1000 words)
- **🎨 Tone Selection**: Choose from four distinct writing styles
- **🔗 Custom URL Sources**: Specify URLs to use as research sources for content generation
- **🌐 Modern Web Interface**: Sleek web UI built with Next.js, shadcn/ui components, and Tailwind CSS
- **📊 Comprehensive Logging**: Detailed operation tracking and performance metrics
- **🔧 Tool Integration**: AWS documentation search, web scraping, and research capabilities

## Agents

- **Content Planner**: Develops comprehensive content outlines sized for target word count
- **Content Researcher**: Collects authoritative information from AWS docs, web sources, repositories, and user-provided URLs
- **Content Writer**: Produces captivating blog posts in specified tone and length
- **Content Editor**: Refines content for clarity, coherence, and grammatical accuracy

## Setup

### Prerequisites

- Python 3.10+
- Node.js 18+
- AWS credentials (for Bedrock model access)

### Installation

1. **Clone and setup Python environment:**
   ```bash
   git clone <repository-url>
   cd strands-blog-writer-agent
   uv pip install -e .
   ```

2. **Configure environment variables:**
   ```bash
   cp .env.example .env
   # Edit .env with your AWS credentials and API keys
   ```

   Required environment variables:
   ```bash
   AWS_ACCESS_KEY_ID=your_aws_access_key
   AWS_SECRET_ACCESS_KEY=your_aws_secret_key
   AWS_REGION=us-east-1

   # Optional for enhanced research
   TAVILY_API_KEY=your_tavily_api_key
   SERPER_API_KEY=your_serper_api_key
   GITHUB_TOKEN=your_github_token
   ```

3. **Setup web interface:**
   ```bash
   cd web-ui
   npm install
   ```

## Quick Start

### Web Interface (Recommended)

1. Start the web interface:
   ```bash
   cd web-ui
   npm run dev
   ```

2. Open http://localhost:3000 in your browser

3. Configure your blog post:
   - **Topic**: The main subject of your blog post
   - **Target Audience**: Who you're writing for
   - **Word Count**: Desired length (100-5000 words)
   - **Tone**: Professional, Conversational, Storytelling, or Opinionated
   - **URL Sources**: Optional URLs to use as research sources

4. Click "Generate Blog Post" and watch the AI agents work!

### Command Line Interface

#### Basic Usage
```bash
# Create a blog post with default settings (1000 words, professional tone)
uv run python -m strands_blog_writer "Introduction to AWS Lambda"
```

#### Length Control
```bash
# Create a shorter blog post
uv run python -m strands_blog_writer "Microservices Basics" --words 500

# Create a comprehensive guide
uv run python -m strands_blog_writer "Cloud Architecture Patterns" --words 2500
```

#### Tone Selection
```bash
# Professional tone (default) - formal, authoritative, expert-focused
uv run python -m strands_blog_writer "Kubernetes Best Practices" --tone professional

# Conversational tone - friendly, approachable, relatable
uv run python -m strands_blog_writer "Docker for Beginners" --tone conversational

# Storytelling tone - narrative-driven, compelling stories
uv run python -m strands_blog_writer "The Evolution of Cloud Computing" --tone storytelling

# Opinionated tone - bold, confident, perspective-driven
uv run python -m strands_blog_writer "Serverless vs Containers" --tone opinionated
```

#### Combined Options
```bash
# Long-form conversational tutorial
uv run python -m strands_blog_writer "Building REST APIs with Python" \
  --words 2000 \
  --tone conversational \
  --save

# Short opinionated analysis
uv run python -m strands_blog_writer "The Future of AI in Development" \
  --words 800 \
  --tone opinionated \
  --stream

# Storytelling deep dive with saving
uv run python -m strands_blog_writer "From Monolith to Microservices" \
  --words 1500 \
  --tone storytelling \
  --save \
  --stream
```

#### URL Sources Feature
```bash
# Generate blog post with custom research sources
uv run python -m strands_blog_writer "Cloud Security Best Practices" \
  --words 1200 \
  --tone professional \
  --url-sources "https://docs.aws.amazon.com/security/" \
               "https://owasp.org/www-project-cloud-security/" \
               "https://csrc.nist.gov/publications/detail/sp/800-144/final" \
  --save
```

#### Additional Options
```bash
# Specify target audience
uv run python -m strands_blog_writer "Machine Learning Basics" \
  --audience "non-technical managers" \
  --words 1200 \
  --tone conversational

# Use specific Bedrock model
uv run python -m strands_blog_writer "Advanced AWS Topics" \
  --model "anthropic.claude-3-sonnet-20240229-v1:0" \
  --words 1800 \
  --tone professional

# Save results to files
uv run python -m strands_blog_writer "DevOps Automation" \
  --words 1000 \
  --tone professional \
  --save
```

## CLI Options

```
usage: strands_blog_writer [-h] [--audience AUDIENCE] [--model MODEL] 
                        [--async-mode] [--save] [--stream] 
                        [--words WORDS] 
                        [--tone {professional,conversational,storytelling,opinionated}]
                        [--url-sources [URL_SOURCES ...]]
                        topic

positional arguments:
  topic                 The topic for blog post

options:
  -h, --help            Show help message
  --audience AUDIENCE   Target audience for blog post
  --model MODEL         Bedrock model ID to use (overrides default)
  --async-mode          Run in asynchronous mode
  --save                Save results to files (JSON + Markdown)
  --stream              Stream execution events in real-time
  --words WORDS         Desired length of blog post in words (default: 1000)
  --tone {professional,conversational,storytelling,opinionated}
                        Tone of blog post (default: professional)
  --url-sources [URL_SOURCES ...]
                        List of URLs to use as research sources
```

## Output

When using `--save`, results are saved to `output/` directory:
- `topic_blog_post.json` - Complete workflow results with metadata
- `topic_blog_post.md` - Final blog post in Markdown format

### Example Output Structure
```json
{
  "status": "completed",
  "topic": "Introduction to AWS Lambda",
  "target_audience": "technical professionals",
  "execution_time": 45000,
  "execution_order": ["planner", "researcher", "writer", "editor"],
  "outline": "...",
  "research": "...",
  "blog_post": "...",
  "edited_blog_post": "...",
  "metrics": {
    "total_nodes": 4,
    "completed_nodes": 4,
    "total_tokens": 1250,
    "execution_time_seconds": 45
  }
}
```

## Tone Examples

### Professional
> "AWS Lambda represents a paradigm shift in cloud computing, enabling developers to execute code in response to events without the complexity of infrastructure management. This serverless compute service offers automatic scaling, built-in fault tolerance, and pay-per-use pricing models that significantly optimize operational costs."

### Conversational
> "Ever wondered how you can run code without managing servers? That's exactly what AWS Lambda lets you do! Think of it as having a magic button that runs your functions whenever something happens - like a file upload or database update - and you only pay for the exact milliseconds your code runs."

### Storytelling
> "It was 2014 when AWS engineers faced a challenge: developers were spending more time managing servers than writing code. This frustration sparked an idea that would revolutionize cloud computing. What if code could just... run? No servers, no scaling, no patches - just pure, unadulterated execution. This was the birth of AWS Lambda."

### Opinionated
> "Let's be clear: if you're still provisioning servers for every application, you're living in the past. AWS Lambda isn't just another cloud service - it's the future of computing. The traditional 'pets vs cattle' analogy is dead; we've moved to an era where compute is as ephemeral as a function call."

## Development

### Python Development
```bash
# Install dependencies
uv pip install -e .

# Run tests
uv run pytest

# Lint code
uv run ruff check .

# Format code
uv run ruff format .

# Type check
uv run mypy .
```

### Web Interface Development
```bash
cd web-ui

# Start development server
npm run dev

# Build for production
npm run build

# Run tests
npm test

# Lint
npm run lint
```

## Architecture

### AI Agents

The system uses four specialized agents:

1. **Content Planner**: Creates comprehensive outlines based on topic and requirements
2. **Content Researcher**: Gathers information from various sources including user-provided URLs
3. **Content Writer**: Drafts blog post based on research and outline
4. **Content Editor**: Refines and polishes final content

### Web Interface

Built with modern web technologies:
- **Next.js 15**: React framework with App Router
- **shadcn/ui**: Beautiful, accessible component library
- **Tailwind CSS**: Utility-first CSS framework
- **TypeScript**: Type-safe development

### Workflow

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│  Content        │    │  Content         │    │  Content        │    │  Content        │
│  Planner        │───▶│  Researcher      │───▶│  Writer         │───▶│  Editor         │
│                 │    │                  │    │                 │    │                 │
│ • Outline       │    │ • AWS Docs       │    │ • Draft         │    │ • Refine        │
│ • Structure     │    │ • Web Search     │    │ • Examples      │    │ • Grammar       │
│ • Word Count    │    │ • URL Sources    │    │ • Tone          │    │ • Flow          │
└─────────────────┘    └──────────────────┘    └─────────────────┘    └─────────────────┘
```

### URL Sources Feature

The content researcher agent can now prioritize user-provided URLs during research:
- URLs are passed through the entire pipeline
- Research agent extracts relevant information from provided sources
- Content is enriched with information from your specified sources

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests and linting
5. Submit a pull request

## License

MIT License - see LICENSE file for details.