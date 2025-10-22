# Deployment Guide

## Local Development

### 1. Install Dependencies
\`\`\`bash
pip install -r requirements.txt
\`\`\`

### 2. Generate Dummy Data
\`\`\`bash
python scripts/01_create_dummy_database.py
\`\`\`

### 3. Run Analysis
\`\`\`bash
python notebooks/01_success_pattern_discovery.py
\`\`\`

### 4. Start Dashboard
\`\`\`bash
streamlit run app/streamlit_dashboard.py
\`\`\`

Dashboard will be available at: http://localhost:8501

## Production Deployment (Vercel)

### 1. Push to GitHub
\`\`\`bash
git add .
git commit -m "Initial commit: Talent Match Intelligence"
git push origin main
\`\`\`

### 2. Deploy to Vercel
\`\`\`bash
vercel deploy
\`\`\`

### 3. Configure Environment Variables
In Vercel dashboard, add:
- `DATABASE_URL`: Supabase connection string
- `OPENROUTER_API_KEY`: For LLM integration (optional)

### 4. Set up Supabase Database
- Create Supabase project
- Run SQL scripts from `scripts/03_talent_matching_algorithm.sql`
- Update `DATABASE_URL` in Vercel

## Docker Deployment

### Dockerfile
\`\`\`dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8501

CMD ["streamlit", "run", "app/streamlit_dashboard.py"]
\`\`\`

### Build & Run
\`\`\`bash
docker build -t talent-match-intelligence .
docker run -p 8501:8501 talent-match-intelligence
\`\`\`

## Monitoring & Maintenance

- Monitor dashboard performance in Vercel Analytics
- Track database query performance
- Validate success formula with hiring outcomes
- Update benchmarks quarterly
