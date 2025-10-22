# Talent Match Intelligence - Case Study

Sistem AI-powered untuk mengidentifikasi pola kesuksesan karyawan dan menemukan talent yang sesuai untuk posisi tertentu.

## Project Structure

\`\`\`
talent-match-intelligence/
├── scripts/
│   ├── 01_create_dummy_database.py    # Generate dummy data
│   ├── 02_data_exploration.py         # Success pattern discovery
│   ├── 03_talent_matching_algorithm.sql # SQL matching logic
│   └── 04_streamlit_app.py            # Dashboard & AI app
├── data/
│   └── *.csv                          # Generated dummy datasets
├── notebooks/
│   └── analysis.ipynb                 # Jupyter notebook for analysis
├── reports/
│   └── case_study_report.pdf          # Final report
├── requirements.txt
└── README.md
\`\`\`

## Setup Instructions

### 1. Install Dependencies
\`\`\`bash
pip install -r requirements.txt
\`\`\`

### 2. Generate Dummy Data
\`\`\`bash
python scripts/01_create_dummy_database.py
\`\`\`

### 3. Run Data Exploration
\`\`\`bash
python scripts/02_data_exploration.py
\`\`\`

### 4. Run Streamlit Dashboard
\`\`\`bash
streamlit run scripts/04_streamlit_app.py
\`\`\`

## Key Components

### Step 1: Success Pattern Discovery
- Exploratory data analysis across 4 dimensions
- Identification of high performers (rating 5)
- Success formula derivation

### Step 2: SQL Talent Matching
- Parameterized matching algorithm
- TV (Talent Variable) level matching
- TGV (Talent Group Variable) aggregation
- Final match rate calculation

### Step 3: AI-Powered Dashboard
- Runtime job vacancy input
- AI-generated job profiles
- Interactive visualizations
- Ranked talent recommendations

## Methodology

### Success Formula Components

1. **Cognitive Ability (25%)**
   - IQ Score (40%)
   - GTQ Total (30%)
   - Mental Stamina/Pauli (30%)

2. **Psychometric Profile (20%)**
   - DISC Profile (50%)
   - Enneagram Type (50%)

3. **Behavioral Strengths (25%)**
   - Strategic Thinking Theme (40%)
   - Execution Theme (35%)
   - Relationship Theme (25%)

4. **Competency Mastery (20%)**
   - Strategic Thinking & Orientation (25%)
   - Leadership & Influence Excellence (25%)
   - Quality & Data Driven Decision (25%)
   - Innovation & Digital Strategy (25%)

5. **Contextual Fit (10%)**
   - Grade Level (50%)
   - Years of Service (50%)

## Data Sources

- **Cognitive**: profiles_psych (IQ, GTQ, TIKI, Pauli, Faxtor)
- **Psychometric**: profiles_psych (MBTI, DISC, Enneagram)
- **Behavioral**: strengths (CliftonStrengths themes)
- **Competency**: competencies_yearly (10-pillar model)
- **Contextual**: employees (grade, years of service, education)

## Author
Data Analyst - Talent Match Intelligence Project

## License
Confidential
