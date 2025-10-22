"""
Step 1: Success Pattern Discovery
Exploratory Data Analysis untuk mengidentifikasi apa yang membuat top performers berbeda
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.stats import pearsonr, spearmanr
import warnings
warnings.filterwarnings('ignore')

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (14, 8)

class SuccessPatternAnalyzer:
    def __init__(self, data_dict):
        """Initialize dengan dummy data"""
        self.data = data_dict
        self.high_performers = None
        self.low_performers = None
        self.analysis_results = {}
        
    def identify_high_performers(self):
        """Identifikasi high performers (rating 5 di 2025)"""
        perf_2025 = self.data['performance_yearly'][
            self.data['performance_yearly']['year'] == 2025
        ]
        
        self.high_performers = set(perf_2025[perf_2025['rating'] == 5]['employee_id'])
        self.low_performers = set(perf_2025[perf_2025['rating'] <= 2]['employee_id'])
        
        print(f"High Performers (Rating 5): {len(self.high_performers)}")
        print(f"Low Performers (Rating ≤2): {len(self.low_performers)}")
        
        return self.high_performers, self.low_performers
    
    def analyze_cognitive_dimension(self):
        """Analisis dimensi kognitif"""
        print("\n" + "="*60)
        print("COGNITIVE DIMENSION ANALYSIS")
        print("="*60)
        
        psych = self.data['profiles_psych'].copy()
        psych['performer_type'] = psych['employee_id'].apply(
            lambda x: 'High' if x in self.high_performers else ('Low' if x in self.low_performers else 'Mid')
        )
        
        cognitive_vars = ['iq', 'gtq_total', 'pauli', 'faxtor', 'tiki1', 'tiki2', 'tiki3', 'tiki4']
        
        results = {}
        for var in cognitive_vars:
            high_mean = psych[psych['performer_type'] == 'High'][var].mean()
            low_mean = psych[psych['performer_type'] == 'Low'][var].mean()
            diff_pct = ((high_mean - low_mean) / low_mean * 100) if low_mean != 0 else 0
            
            results[var] = {
                'high_mean': high_mean,
                'low_mean': low_mean,
                'diff_pct': diff_pct
            }
            
            print(f"\n{var.upper()}:")
            print(f"  High Performers: {high_mean:.2f}")
            print(f"  Low Performers:  {low_mean:.2f}")
            print(f"  Difference:      {diff_pct:+.1f}%")
        
        self.analysis_results['cognitive'] = results
        return results
    
    def analyze_psychometric_dimension(self):
        """Analisis dimensi psikometrik"""
        print("\n" + "="*60)
        print("PSYCHOMETRIC DIMENSION ANALYSIS")
        print("="*60)
        
        psych = self.data['profiles_psych'].copy()
        psych['performer_type'] = psych['employee_id'].apply(
            lambda x: 'High' if x in self.high_performers else ('Low' if x in self.low_performers else 'Mid')
        )
        
        # MBTI Distribution
        print("\nMBTI Distribution:")
        mbti_dist = psych.groupby(['performer_type', 'mbti']).size().unstack(fill_value=0)
        print(mbti_dist)
        
        # DISC Distribution
        print("\nDISC Distribution:")
        disc_dist = psych.groupby(['performer_type', 'disc']).size().unstack(fill_value=0)
        print(disc_dist)
        
        # Enneagram
        print("\nEnneagram Distribution:")
        enn_dist = psych.groupby(['performer_type', 'enneagram']).size().unstack(fill_value=0)
        print(enn_dist)
        
        self.analysis_results['psychometric'] = {
            'mbti': mbti_dist,
            'disc': disc_dist,
            'enneagram': enn_dist
        }
        
        return self.analysis_results['psychometric']
    
    def analyze_behavioral_dimension(self):
        """Analisis dimensi behavioral (CliftonStrengths)"""
        print("\n" + "="*60)
        print("BEHAVIORAL DIMENSION ANALYSIS (CliftonStrengths)")
        print("="*60)
        
        strengths = self.data['strengths'].copy()
        
        # Top themes untuk high performers
        high_perf_strengths = strengths[strengths['employee_id'].isin(self.high_performers)]
        top_themes_high = high_perf_strengths['theme'].value_counts().head(10)
        
        print("\nTop 10 Themes - High Performers:")
        print(top_themes_high)
        
        # Top themes untuk low performers
        low_perf_strengths = strengths[strengths['employee_id'].isin(self.low_performers)]
        top_themes_low = low_perf_strengths['theme'].value_counts().head(10)
        
        print("\nTop 10 Themes - Low Performers:")
        print(top_themes_low)
        
        self.analysis_results['behavioral'] = {
            'high_performers_themes': top_themes_high,
            'low_performers_themes': top_themes_low
        }
        
        return self.analysis_results['behavioral']
    
    def analyze_contextual_factors(self):
        """Analisis faktor kontekstual"""
        print("\n" + "="*60)
        print("CONTEXTUAL FACTORS ANALYSIS")
        print("="*60)
        
        employees = self.data['employees'].copy()
        employees['performer_type'] = employees['employee_id'].apply(
            lambda x: 'High' if x in self.high_performers else ('Low' if x in self.low_performers else 'Mid')
        )
        
        # Grade distribution
        print("\nGrade Distribution:")
        grade_dist = employees.groupby(['performer_type', 'grade_id']).size().unstack(fill_value=0)
        print(grade_dist)
        
        # Years of service
        print("\nYears of Service (months):")
        yos_stats = employees.groupby('performer_type')['years_of_service_months'].describe()
        print(yos_stats)
        
        # Education
        print("\nEducation Distribution:")
        edu_dist = employees.groupby(['performer_type', 'education_id']).size().unstack(fill_value=0)
        print(edu_dist)
        
        self.analysis_results['contextual'] = {
            'grade': grade_dist,
            'years_of_service': yos_stats,
            'education': edu_dist
        }
        
        return self.analysis_results['contextual']
    
    def analyze_competency_pillars(self):
        """Analisis competency pillars"""
        print("\n" + "="*60)
        print("COMPETENCY PILLARS ANALYSIS")
        print("="*60)
        
        comp = self.data['competencies_yearly'].copy()
        comp_2025 = comp[comp['year'] == 2025]
        
        comp_2025['performer_type'] = comp_2025['employee_id'].apply(
            lambda x: 'High' if x in self.high_performers else ('Low' if x in self.low_performers else 'Mid')
        )
        
        pillar_analysis = comp_2025.groupby(['performer_type', 'pillar_code'])['score'].mean().unstack()
        
        print("\nAverage Competency Scores by Pillar:")
        print(pillar_analysis)
        
        self.analysis_results['competencies'] = pillar_analysis
        
        return pillar_analysis
    
    def generate_success_formula(self):
        """Generate Success Formula berdasarkan analysis"""
        print("\n" + "="*60)
        print("SUCCESS FORMULA DERIVATION")
        print("="*60)
        
        formula = {
            'name': 'Talent Success Index (TSI)',
            'components': {
                'Cognitive Ability (TGV)': {
                    'weight': 0.25,
                    'variables': {
                        'IQ': {'weight': 0.40, 'direction': 'higher_better'},
                        'GTQ Total': {'weight': 0.30, 'direction': 'higher_better'},
                        'Pauli (Mental Stamina)': {'weight': 0.30, 'direction': 'higher_better'}
                    }
                },
                'Psychometric Profile (TGV)': {
                    'weight': 0.20,
                    'variables': {
                        'DISC Alignment': {'weight': 0.50, 'direction': 'categorical'},
                        'Enneagram Type': {'weight': 0.50, 'direction': 'categorical'}
                    }
                },
                'Behavioral Strengths (TGV)': {
                    'weight': 0.25,
                    'variables': {
                        'Strategic Theme': {'weight': 0.40, 'direction': 'categorical'},
                        'Execution Theme': {'weight': 0.35, 'direction': 'categorical'},
                        'Relationship Theme': {'weight': 0.25, 'direction': 'categorical'}
                    }
                },
                'Competency Mastery (TGV)': {
                    'weight': 0.20,
                    'variables': {
                        'Strategic Thinking & Orientation': {'weight': 0.25, 'direction': 'higher_better'},
                        'Leadership & Influence': {'weight': 0.25, 'direction': 'higher_better'},
                        'Quality & Data Driven': {'weight': 0.25, 'direction': 'higher_better'},
                        'Innovation & Digital': {'weight': 0.25, 'direction': 'higher_better'}
                    }
                },
                'Contextual Fit (TGV)': {
                    'weight': 0.10,
                    'variables': {
                        'Grade Level': {'weight': 0.50, 'direction': 'categorical'},
                        'Years of Service': {'weight': 0.50, 'direction': 'higher_better'}
                    }
                }
            }
        }
        
        print("\nTalent Success Index (TSI) Formula:")
        print(json.dumps(formula, indent=2))
        
        self.analysis_results['success_formula'] = formula
        
        return formula

# ============================================================================
# MAIN EXECUTION
# ============================================================================

if __name__ == '__main__':
    # Import dummy data generator
    from scripts.create_dummy_database import generate_all_data
    
    # Generate data
    data = generate_all_data()
    
    # Initialize analyzer
    analyzer = SuccessPatternAnalyzer(data)
    
    # Run analysis
    analyzer.identify_high_performers()
    analyzer.analyze_cognitive_dimension()
    analyzer.analyze_psychometric_dimension()
    analyzer.analyze_behavioral_dimension()
    analyzer.analyze_contextual_factors()
    analyzer.analyze_competency_pillars()
    analyzer.generate_success_formula()
    
    print("\n" + "="*60)
    print("ANALYSIS COMPLETE")
    print("="*60)
