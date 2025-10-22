"""
Talent Match Intelligence - Dummy Database Generator
Generates realistic dummy data sesuai dengan schema yang diberikan
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json

# Set random seed untuk reproducibility
np.random.seed(42)

# ============================================================================
# 1. DIMENSION TABLES
# ============================================================================

def create_dim_companies():
    return pd.DataFrame({
        'company_id': [1, 2],
        'name': ['PT Maju Jaya Indonesia', 'PT Digital Transformasi']
    })

def create_dim_areas():
    return pd.DataFrame({
        'area_id': [1, 2, 3, 4],
        'name': ['Jakarta Pusat', 'Jakarta Selatan', 'Surabaya', 'Bandung']
    })

def create_dim_positions():
    positions = [
        'Data Analyst', 'Senior Data Analyst', 'Data Engineer',
        'Business Analyst', 'Product Manager', 'Marketing Manager',
        'HR Manager', 'Finance Manager', 'IT Manager', 'Operations Manager'
    ]
    return pd.DataFrame({
        'position_id': range(1, len(positions) + 1),
        'name': positions
    })

def create_dim_departments():
    departments = ['IT', 'HR', 'Finance', 'Marketing', 'Operations', 'Product']
    return pd.DataFrame({
        'department_id': range(1, len(departments) + 1),
        'name': departments
    })

def create_dim_divisions():
    divisions = ['Corporate', 'Business Unit A', 'Business Unit B']
    return pd.DataFrame({
        'division_id': range(1, len(divisions) + 1),
        'name': divisions
    })

def create_dim_directorates():
    directorates = [
        'HR & Corporate Affairs',
        'Commercial',
        'Operations & Technology',
        'Finance & Risk'
    ]
    return pd.DataFrame({
        'directorate_id': range(1, len(directorates) + 1),
        'name': directorates
    })

def create_dim_grades():
    grades = ['I', 'II', 'III', 'IV', 'V', 'VI']
    return pd.DataFrame({
        'grade_id': range(1, len(grades) + 1),
        'name': grades
    })

def create_dim_education():
    education = ['SMA', 'D3', 'S1', 'S2', 'S3']
    return pd.DataFrame({
        'education_id': range(1, len(education) + 1),
        'name': education
    })

def create_dim_majors():
    majors = [
        'Information Technology', 'Engineering', 'Business Administration',
        'Psychology', 'Economics', 'Accounting', 'Marketing', 'Statistics'
    ]
    return pd.DataFrame({
        'major_id': range(1, len(majors) + 1),
        'name': majors
    })

def create_dim_competency_pillars():
    pillars = {
        'GDR': 'Global Digital Readiness',
        'CEX': 'Customer Experience Excellence',
        'IDS': 'Innovation & Digital Strategy',
        'QDD': 'Quality & Data Driven Decision',
        'STO': 'Strategic Thinking & Orientation',
        'SEA': 'Self Awareness & Emotional Intelligence',
        'VCU': 'Values & Culture Understanding',
        'LIE': 'Leadership & Influence Excellence',
        'FTC': 'Financial & Technical Competence',
        'CSI': 'Collaboration & Stakeholder Integration'
    }
    return pd.DataFrame({
        'pillar_code': list(pillars.keys()),
        'pillar_label': list(pillars.values())
    })

# ============================================================================
# 2. FACT TABLES
# ============================================================================

def create_employees(n_employees=150):
    """Generate employee master data"""
    employee_ids = [f'EMP{str(i).zfill(5)}' for i in range(1, n_employees + 1)]
    
    first_names = ['Budi', 'Siti', 'Ahmad', 'Dewi', 'Rudi', 'Rina', 'Hendra', 'Lina',
                   'Bambang', 'Sinta', 'Yudi', 'Maya', 'Eko', 'Tina', 'Doni']
    last_names = ['Santoso', 'Wijaya', 'Kusuma', 'Rahmadi', 'Setiawan', 'Handoko',
                  'Suryanto', 'Pratama', 'Hermawan', 'Gunawan']
    
    employees = []
    for emp_id in employee_ids:
        employees.append({
            'employee_id': emp_id,
            'fullname': f"{np.random.choice(first_names)} {np.random.choice(last_names)}",
            'nik_baru': f"{np.random.randint(10000000, 99999999)}",
            'company_id': np.random.choice([1, 2]),
            'area_id': np.random.choice([1, 2, 3, 4]),
            'position_id': np.random.choice(range(1, 11)),
            'department_id': np.random.choice(range(1, 7)),
            'division_id': np.random.choice([1, 2, 3]),
            'directorate_id': np.random.choice([1, 2, 3, 4]),
            'grade_id': np.random.choice([1, 2, 3, 4, 5, 6]),
            'education_id': np.random.choice([3, 4, 5]),  # S1, S2, S3
            'major_id': np.random.choice(range(1, 9)),
            'years_of_service_months': np.random.randint(6, 180)
        })
    
    return pd.DataFrame(employees)

def create_profiles_psych(employees_df):
    """Generate psychometric profiles"""
    profiles = []
    for _, emp in employees_df.iterrows():
        disc_options = ['DI', 'DC', 'DS', 'SC', 'SI', 'CD', 'CS', 'SD']
        disc = np.random.choice(disc_options)
        
        mbti_types = ['ISTJ', 'ISFJ', 'INFJ', 'INTJ', 'ISTP', 'ISFP', 'INFP', 'INTP',
                      'ESTP', 'ESFP', 'ENFP', 'ENTP', 'ESTJ', 'ESFJ', 'ENFJ', 'ENTJ']
        
        profiles.append({
            'employee_id': emp['employee_id'],
            'pauli': np.random.randint(20, 100),
            'faxtor': np.random.randint(20, 100),
            'disc': disc,
            'first_char': disc[0],
            'second_char': disc[1],
            'first_word': {'D': 'Dominance', 'I': 'Influence', 'S': 'Steadiness', 'C': 'Conscientiousness'}[disc[0]],
            'second_word': {'D': 'Dominance', 'I': 'Influence', 'S': 'Steadiness', 'C': 'Conscientiousness'}[disc[1]],
            'disc_word': f"{disc[0]}{disc[1]}",
            'enneagram': np.random.randint(1, 10),
            'mbti': np.random.choice(mbti_types),
            'iq': np.random.randint(85, 135),
            'gtq1': np.random.randint(1, 11),
            'gtq2': np.random.randint(1, 11),
            'gtq3': np.random.randint(1, 11),
            'gtq4': np.random.randint(1, 11),
            'gtq5': np.random.randint(1, 11),
            'gtq_total': 0,  # Will be calculated
            'tiki1': np.random.randint(1, 11),
            'tiki2': np.random.randint(1, 11),
            'tiki3': np.random.randint(1, 11),
            'tiki4': np.random.randint(1, 11),
        })
    
    df = pd.DataFrame(profiles)
    df['gtq_total'] = df[['gtq1', 'gtq2', 'gtq3', 'gtq4', 'gtq5']].sum(axis=1)
    return df

def create_papi_scores(employees_df):
    """Generate PAPI Kostick scores"""
    papi_scales = ['Papi_N', 'Papi_G', 'Papi_A', 'Papi_L', 'Papi_P', 'Papi_I', 
                   'Papi_T', 'Papi_V', 'Papi_X', 'Papi_S', 'Papi_B', 'Papi_O', 
                   'Papi_R', 'Papi_D', 'Papi_C', 'Papi_Z', 'Papi_E', 'Papi_K', 
                   'Papi_F', 'Papi_W']
    
    papi_data = []
    for _, emp in employees_df.iterrows():
        for scale in papi_scales:
            papi_data.append({
                'employee_id': emp['employee_id'],
                'scale_code': scale,
                'score': np.random.randint(1, 10)
            })
    
    return pd.DataFrame(papi_data)

def create_strengths(employees_df):
    """Generate CliftonStrengths themes"""
    themes = [
        'Achiever', 'Activator', 'Adaptability', 'Analytical', 'Arranger',
        'Belief', 'Command', 'Communication', 'Competition', 'Connectedness',
        'Consistency', 'Context', 'Deliberative', 'Developer', 'Discipline',
        'Discoverer', 'Empathy', 'Enabler', 'Engagement', 'Execution',
        'Fairness', 'Focus', 'Futuristic', 'Harmony', 'Ideation',
        'Includer', 'Individualization', 'Input', 'Intellection', 'Learner',
        'Maximizer', 'Positivity', 'Relator', 'Responsibility', 'Restorative',
        'Self-Assurance', 'Significance', 'Strategic', 'Woo'
    ]
    
    strengths_data = []
    for _, emp in employees_df.iterrows():
        selected_themes = np.random.choice(themes, size=14, replace=False)
        for rank, theme in enumerate(selected_themes, 1):
            strengths_data.append({
                'employee_id': emp['employee_id'],
                'rank': rank,
                'theme': theme
            })
    
    return pd.DataFrame(strengths_data)

def create_performance_yearly(employees_df):
    """Generate performance ratings (2021-2025)"""
    performance_data = []
    
    # Create high performers (rating 5) - about 20% of employees
    high_performers = np.random.choice(employees_df['employee_id'], 
                                       size=int(len(employees_df) * 0.2), 
                                       replace=False)
    
    for _, emp in employees_df.iterrows():
        for year in range(2021, 2026):
            if emp['employee_id'] in high_performers:
                # High performers: mostly 4-5, occasionally 3
                rating = np.random.choice([3, 4, 5], p=[0.1, 0.3, 0.6])
            else:
                # Others: distributed 1-4
                rating = np.random.choice([1, 2, 3, 4], p=[0.1, 0.2, 0.4, 0.3])
            
            performance_data.append({
                'employee_id': emp['employee_id'],
                'year': year,
                'rating': rating
            })
    
    return pd.DataFrame(performance_data)

def create_competencies_yearly(employees_df):
    """Generate yearly competency ratings"""
    pillars = ['GDR', 'CEX', 'IDS', 'QDD', 'STO', 'SEA', 'VCU', 'LIE', 'FTC', 'CSI']
    competencies_data = []
    
    for _, emp in employees_df.iterrows():
        for year in range(2021, 2026):
            for pillar in pillars:
                competencies_data.append({
                    'employee_id': emp['employee_id'],
                    'pillar_code': pillar,
                    'year': year,
                    'score': np.random.randint(1, 6)
                })
    
    return pd.DataFrame(competencies_data)

# ============================================================================
# 3. GENERATE ALL DATA
# ============================================================================

def generate_all_data():
    """Generate complete dummy dataset"""
    print("Generating dummy database...")
    
    # Dimensions
    dim_companies = create_dim_companies()
    dim_areas = create_dim_areas()
    dim_positions = create_dim_positions()
    dim_departments = create_dim_departments()
    dim_divisions = create_dim_divisions()
    dim_directorates = create_dim_directorates()
    dim_grades = create_dim_grades()
    dim_education = create_dim_education()
    dim_majors = create_dim_majors()
    dim_competency_pillars = create_dim_competency_pillars()
    
    # Facts
    employees = create_employees(n_employees=150)
    profiles_psych = create_profiles_psych(employees)
    papi_scores = create_papi_scores(employees)
    strengths = create_strengths(employees)
    performance_yearly = create_performance_yearly(employees)
    competencies_yearly = create_competencies_yearly(employees)
    
    print("✓ Dummy data generated successfully")
    
    return {
        'dim_companies': dim_companies,
        'dim_areas': dim_areas,
        'dim_positions': dim_positions,
        'dim_departments': dim_departments,
        'dim_divisions': dim_divisions,
        'dim_directorates': dim_directorates,
        'dim_grades': dim_grades,
        'dim_education': dim_education,
        'dim_majors': dim_majors,
        'dim_competency_pillars': dim_competency_pillars,
        'employees': employees,
        'profiles_psych': profiles_psych,
        'papi_scores': papi_scores,
        'strengths': strengths,
        'performance_yearly': performance_yearly,
        'competencies_yearly': competencies_yearly,
    }

if __name__ == '__main__':
    data = generate_all_data()
    
    # Save to CSV for reference
    for table_name, df in data.items():
        df.to_csv(f'data/{table_name}.csv', index=False)
        print(f"Saved: data/{table_name}.csv")
