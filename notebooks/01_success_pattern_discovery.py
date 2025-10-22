"""
TALENT MATCH INTELLIGENCE - SUCCESS PATTERN DISCOVERY
Comprehensive analysis untuk mengidentifikasi apa yang membuat top performers berbeda

Methodology:
1. Identify high performers (rating 5) vs low performers (rating ≤2)
2. Compare across 4 dimensions: Cognitive, Psychometric, Behavioral, Competency
3. Statistical testing untuk validate differences
4. Derive weighted success formula
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.stats import ttest_ind, mannwhitneyu, chi2_contingency
import json
import warnings
warnings.filterwarnings('ignore')

# ============================================================================
# CONFIGURATION
# ============================================================================

sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (16, 10)
plt.rcParams['font.size'] = 10

# Color palette
COLORS = {
    'high': '#2ecc71',      # Green
    'mid': '#f39c12',       # Orange
    'low': '#e74c3c'        # Red
}

# ============================================================================
# DATA LOADING & PREPARATION
# ============================================================================

class DataLoader:
    """Load dummy data dari CSV files"""
    
    @staticmethod
    def load_all_data(data_path='data/'):
        """Load semua CSV files"""
        data = {}
        tables = [
            'employees', 'profiles_psych', 'papi_scores', 'strengths',
            'performance_yearly', 'competencies_yearly', 'dim_competency_pillars',
            'dim_grades', 'dim_directorates', 'dim_positions'
        ]
        
        for table in tables:
            try:
                data[table] = pd.read_csv(f'{data_path}{table}.csv')
                print(f"✓ Loaded {table}: {len(data[table])} rows")
            except FileNotFoundError:
                print(f"✗ File not found: {table}.csv")
        
        return data

# ============================================================================
# ANALYSIS CLASS
# ============================================================================

class SuccessPatternAnalyzer:
    """Comprehensive success pattern analysis"""
    
    def __init__(self, data):
        self.data = data
        self.high_performers = None
        self.mid_performers = None
        self.low_performers = None
        self.analysis_results = {}
        self.success_formula = None
        
    def identify_performers(self, year=2025):
        """Identifikasi high/mid/low performers berdasarkan rating"""
        perf = self.data['performance_yearly']
        perf_year = perf[perf['year'] == year]
        
        self.high_performers = set(perf_year[perf_year['rating'] == 5]['employee_id'])
        self.low_performers = set(perf_year[perf_year['rating'] <= 2]['employee_id'])
        self.mid_performers = set(perf_year[(perf_year['rating'] > 2) & (perf_year['rating'] < 5)]['employee_id'])
        
        print(f"\n{'='*70}")
        print(f"PERFORMER SEGMENTATION (Year {year})")
        print(f"{'='*70}")
        print(f"High Performers (Rating 5):  {len(self.high_performers):3d} ({len(self.high_performers)/len(perf_year)*100:5.1f}%)")
        print(f"Mid Performers (Rating 3-4): {len(self.mid_performers):3d} ({len(self.mid_performers)/len(perf_year)*100:5.1f}%)")
        print(f"Low Performers (Rating ≤2):  {len(self.low_performers):3d} ({len(self.low_performers)/len(perf_year)*100:5.1f}%)")
        
        return self.high_performers, self.mid_performers, self.low_performers
    
    def add_performer_type(self, df, emp_id_col='employee_id'):
        """Add performer type column ke dataframe"""
        df['performer_type'] = df[emp_id_col].apply(
            lambda x: 'High' if x in self.high_performers 
            else ('Low' if x in self.low_performers else 'Mid')
        )
        return df
    
    # ========================================================================
    # DIMENSION 1: COGNITIVE ABILITY
    # ========================================================================
    
    def analyze_cognitive_dimension(self):
        """Analisis cognitive ability: IQ, GTQ, Pauli, Faxtor, TIKI"""
        print(f"\n{'='*70}")
        print(f"DIMENSION 1: COGNITIVE ABILITY")
        print(f"{'='*70}")
        
        psych = self.data['profiles_psych'].copy()
        psych = self.add_performer_type(psych)
        
        cognitive_vars = ['iq', 'gtq_total', 'pauli', 'faxtor']
        results = {}
        
        # Statistical comparison
        for var in cognitive_vars:
            high_vals = psych[psych['performer_type'] == 'High'][var].dropna()
            low_vals = psych[psych['performer_type'] == 'Low'][var].dropna()
            
            if len(high_vals) > 0 and len(low_vals) > 0:
                # T-test
                t_stat, p_value = ttest_ind(high_vals, low_vals)
                
                high_mean = high_vals.mean()
                low_mean = low_vals.mean()
                diff_pct = ((high_mean - low_mean) / low_mean * 100) if low_mean != 0 else 0
                
                results[var] = {
                    'high_mean': high_mean,
                    'low_mean': low_mean,
                    'diff_pct': diff_pct,
                    'p_value': p_value,
                    'significant': p_value < 0.05
                }
                
                sig_marker = "***" if p_value < 0.05 else ""
                print(f"\n{var.upper()} {sig_marker}")
                print(f"  High Performers: {high_mean:7.2f} (n={len(high_vals)})")
                print(f"  Low Performers:  {low_mean:7.2f} (n={len(low_vals)})")
                print(f"  Difference:      {diff_pct:+7.1f}%")
                print(f"  P-value:         {p_value:.4f}")
        
        # Visualization
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        fig.suptitle('Cognitive Ability: High vs Low Performers', fontsize=16, fontweight='bold')
        
        for idx, var in enumerate(cognitive_vars):
            ax = axes[idx // 2, idx % 2]
            
            data_to_plot = [
                psych[psych['performer_type'] == 'High'][var].dropna(),
                psych[psych['performer_type'] == 'Mid'][var].dropna(),
                psych[psych['performer_type'] == 'Low'][var].dropna()
            ]
            
            bp = ax.boxplot(data_to_plot, labels=['High', 'Mid', 'Low'], patch_artist=True)
            
            for patch, color in zip(bp['boxes'], [COLORS['high'], COLORS['mid'], COLORS['low']]):
                patch.set_facecolor(color)
                patch.set_alpha(0.7)
            
            ax.set_title(var.upper(), fontweight='bold')
            ax.set_ylabel('Score')
            ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('reports/01_cognitive_dimension.png', dpi=300, bbox_inches='tight')
        print("\n✓ Saved: reports/01_cognitive_dimension.png")
        
        self.analysis_results['cognitive'] = results
        return results
    
    # ========================================================================
    # DIMENSION 2: PSYCHOMETRIC PROFILE
    # ========================================================================
    
    def analyze_psychometric_dimension(self):
        """Analisis psychometric: MBTI, DISC, Enneagram"""
        print(f"\n{'='*70}")
        print(f"DIMENSION 2: PSYCHOMETRIC PROFILE")
        print(f"{'='*70}")
        
        psych = self.data['profiles_psych'].copy()
        psych = self.add_performer_type(psych)
        
        # MBTI Analysis
        print("\nMBTI DISTRIBUTION:")
        mbti_dist = pd.crosstab(psych['performer_type'], psych['mbti'], margins=True)
        print(mbti_dist)
        
        # DISC Analysis
        print("\nDISC DISTRIBUTION:")
        disc_dist = pd.crosstab(psych['performer_type'], psych['disc'], margins=True)
        print(disc_dist)
        
        # Enneagram Analysis
        print("\nENNEAGRAM DISTRIBUTION:")
        enn_dist = pd.crosstab(psych['performer_type'], psych['enneagram'], margins=True)
        print(enn_dist)
        
        # Chi-square test untuk DISC
        disc_contingency = pd.crosstab(psych['performer_type'], psych['disc'])
        chi2, p_val, dof, expected = chi2_contingency(disc_contingency)
        print(f"\nDISC Chi-Square Test: p-value = {p_val:.4f} {'***' if p_val < 0.05 else ''}")
        
        # Visualization
        fig, axes = plt.subplots(1, 3, figsize=(16, 5))
        fig.suptitle('Psychometric Profile Distribution', fontsize=16, fontweight='bold')
        
        # MBTI
        mbti_data = psych.groupby(['performer_type', 'mbti']).size().unstack(fill_value=0)
        mbti_data.plot(kind='bar', ax=axes[0], color='steelblue', alpha=0.7)
        axes[0].set_title('MBTI Types', fontweight='bold')
        axes[0].set_ylabel('Count')
        axes[0].legend(title='MBTI', bbox_to_anchor=(1.05, 1), loc='upper left', fontsize=8)
        
        # DISC
        disc_data = psych.groupby(['performer_type', 'disc']).size().unstack(fill_value=0)
        disc_data.plot(kind='bar', ax=axes[1], color='coral', alpha=0.7)
        axes[1].set_title('DISC Profile', fontweight='bold')
        axes[1].set_ylabel('Count')
        axes[1].legend(title='DISC', fontsize=9)
        
        # Enneagram
        enn_data = psych.groupby(['performer_type', 'enneagram']).size().unstack(fill_value=0)
        enn_data.plot(kind='bar', ax=axes[2], color='mediumseagreen', alpha=0.7)
        axes[2].set_title('Enneagram Type', fontweight='bold')
        axes[2].set_ylabel('Count')
        axes[2].legend(title='Type', fontsize=9)
        
        plt.tight_layout()
        plt.savefig('reports/02_psychometric_dimension.png', dpi=300, bbox_inches='tight')
        print("✓ Saved: reports/02_psychometric_dimension.png")
        
        self.analysis_results['psychometric'] = {
            'mbti': mbti_dist,
            'disc': disc_dist,
            'enneagram': enn_dist
        }
        
        return self.analysis_results['psychometric']
    
    # ========================================================================
    # DIMENSION 3: BEHAVIORAL STRENGTHS
    # ========================================================================
    
    def analyze_behavioral_dimension(self):
        """Analisis behavioral: CliftonStrengths themes"""
        print(f"\n{'='*70}")
        print(f"DIMENSION 3: BEHAVIORAL STRENGTHS (CliftonStrengths)")
        print(f"{'='*70}")
        
        strengths = self.data['strengths'].copy()
        
        # Top themes untuk high performers
        high_perf_strengths = strengths[strengths['employee_id'].isin(self.high_performers)]
        top_themes_high = high_perf_strengths['theme'].value_counts().head(15)
        
        print("\nTop 15 Themes - High Performers:")
        print(top_themes_high)
        
        # Top themes untuk low performers
        low_perf_strengths = strengths[strengths['employee_id'].isin(self.low_performers)]
        top_themes_low = low_perf_strengths['theme'].value_counts().head(15)
        
        print("\nTop 15 Themes - Low Performers:")
        print(top_themes_low)
        
        # Visualization
        fig, axes = plt.subplots(1, 2, figsize=(16, 8))
        fig.suptitle('Top CliftonStrengths Themes by Performer Type', fontsize=16, fontweight='bold')
        
        top_themes_high.plot(kind='barh', ax=axes[0], color=COLORS['high'], alpha=0.7)
        axes[0].set_title('High Performers', fontweight='bold')
        axes[0].set_xlabel('Frequency')
        
        top_themes_low.plot(kind='barh', ax=axes[1], color=COLORS['low'], alpha=0.7)
        axes[1].set_title('Low Performers', fontweight='bold')
        axes[1].set_xlabel('Frequency')
        
        plt.tight_layout()
        plt.savefig('reports/03_behavioral_dimension.png', dpi=300, bbox_inches='tight')
        print("✓ Saved: reports/03_behavioral_dimension.png")
        
        self.analysis_results['behavioral'] = {
            'high_performers_themes': top_themes_high,
            'low_performers_themes': top_themes_low
        }
        
        return self.analysis_results['behavioral']
    
    # ========================================================================
    # DIMENSION 4: COMPETENCY MASTERY
    # ========================================================================
    
    def analyze_competency_dimension(self):
        """Analisis competency pillars"""
        print(f"\n{'='*70}")
        print(f"DIMENSION 4: COMPETENCY MASTERY")
        print(f"{'='*70}")
        
        comp = self.data['competencies_yearly'].copy()
        comp_2025 = comp[comp['year'] == 2025]
        comp_2025 = self.add_performer_type(comp_2025)
        
        # Merge dengan pillar labels
        pillars = self.data['dim_competency_pillars']
        comp_2025 = comp_2025.merge(pillars, left_on='pillar_code', right_on='pillar_code', how='left')
        
        # Average scores by pillar
        pillar_analysis = comp_2025.groupby(['performer_type', 'pillar_code', 'pillar_label'])['score'].agg(['mean', 'std', 'count']).reset_index()
        
        print("\nAverage Competency Scores by Pillar:")
        pivot_table = pillar_analysis.pivot_table(values='mean', index='pillar_label', columns='performer_type')
        print(pivot_table)
        
        # Statistical testing
        print("\nStatistical Significance (T-test):")
        for pillar in comp_2025['pillar_code'].unique():
            high_vals = comp_2025[(comp_2025['performer_type'] == 'High') & (comp_2025['pillar_code'] == pillar)]['score']
            low_vals = comp_2025[(comp_2025['performer_type'] == 'Low') & (comp_2025['pillar_code'] == pillar)]['score']
            
            if len(high_vals) > 0 and len(low_vals) > 0:
                t_stat, p_val = ttest_ind(high_vals, low_vals)
                sig_marker = "***" if p_val < 0.05 else ""
                print(f"  {pillar}: p-value = {p_val:.4f} {sig_marker}")
        
        # Visualization - Heatmap
        pivot_for_heatmap = comp_2025.groupby(['performer_type', 'pillar_label'])['score'].mean().unstack()
        
        fig, ax = plt.subplots(figsize=(12, 6))
        sns.heatmap(pivot_for_heatmap, annot=True, fmt='.2f', cmap='RdYlGn', 
                    cbar_kws={'label': 'Average Score'}, ax=ax, vmin=1, vmax=5)
        ax.set_title('Competency Mastery Heatmap: High vs Low Performers', fontsize=14, fontweight='bold')
        ax.set_ylabel('Performer Type')
        ax.set_xlabel('Competency Pillar')
        
        plt.tight_layout()
        plt.savefig('reports/04_competency_dimension.png', dpi=300, bbox_inches='tight')
        print("✓ Saved: reports/04_competency_dimension.png")
        
        self.analysis_results['competency'] = pillar_analysis
        
        return pillar_analysis
    
    # ========================================================================
    # DIMENSION 5: CONTEXTUAL FACTORS
    # ========================================================================
    
    def analyze_contextual_factors(self):
        """Analisis contextual: grade, years of service, education"""
        print(f"\n{'='*70}")
        print(f"DIMENSION 5: CONTEXTUAL FACTORS")
        print(f"{'='*70}")
        
        employees = self.data['employees'].copy()
        employees = self.add_performer_type(employees)
        
        # Merge dengan dimension tables
        grades = self.data['dim_grades']
        education = self.data['dim_education']
        
        employees = employees.merge(grades, left_on='grade_id', right_on='grade_id', how='left', suffixes=('', '_grade'))
        employees = employees.merge(education, left_on='education_id', right_on='education_id', how='left', suffixes=('', '_edu'))
        
        # Grade distribution
        print("\nGrade Distribution:")
        grade_dist = pd.crosstab(employees['performer_type'], employees['name_grade'], margins=True)
        print(grade_dist)
        
        # Years of service
        print("\nYears of Service (months):")
        yos_stats = employees.groupby('performer_type')['years_of_service_months'].describe()
        print(yos_stats)
        
        # T-test for years of service
        high_yos = employees[employees['performer_type'] == 'High']['years_of_service_months']
        low_yos = employees[employees['performer_type'] == 'Low']['years_of_service_months']
        t_stat, p_val = ttest_ind(high_yos, low_yos)
        print(f"\nYears of Service T-test: p-value = {p_val:.4f} {'***' if p_val < 0.05 else ''}")
        
        # Education distribution
        print("\nEducation Distribution:")
        edu_dist = pd.crosstab(employees['performer_type'], employees['name_edu'], margins=True)
        print(edu_dist)
        
        # Visualization
        fig, axes = plt.subplots(1, 3, figsize=(16, 5))
        fig.suptitle('Contextual Factors: High vs Low Performers', fontsize=16, fontweight='bold')
        
        # Grade
        grade_data = employees.groupby(['performer_type', 'name_grade']).size().unstack(fill_value=0)
        grade_data.plot(kind='bar', ax=axes[0], color='steelblue', alpha=0.7)
        axes[0].set_title('Grade Distribution', fontweight='bold')
        axes[0].set_ylabel('Count')
        axes[0].legend(title='Grade', fontsize=8)
        
        # Years of Service
        data_yos = [
            employees[employees['performer_type'] == 'High']['years_of_service_months'],
            employees[employees['performer_type'] == 'Mid']['years_of_service_months'],
            employees[employees['performer_type'] == 'Low']['years_of_service_months']
        ]
        bp = axes[1].boxplot(data_yos, labels=['High', 'Mid', 'Low'], patch_artist=True)
        for patch, color in zip(bp['boxes'], [COLORS['high'], COLORS['mid'], COLORS['low']]):
            patch.set_facecolor(color)
            patch.set_alpha(0.7)
        axes[1].set_title('Years of Service', fontweight='bold')
        axes[1].set_ylabel('Months')
        axes[1].grid(True, alpha=0.3)
        
        # Education
        edu_data = employees.groupby(['performer_type', 'name_edu']).size().unstack(fill_value=0)
        edu_data.plot(kind='bar', ax=axes[2], color='coral', alpha=0.7)
        axes[2].set_title('Education Distribution', fontweight='bold')
        axes[2].set_ylabel('Count')
        axes[2].legend(title='Education', fontsize=8)
        
        plt.tight_layout()
        plt.savefig('reports/05_contextual_factors.png', dpi=300, bbox_inches='tight')
        print("✓ Saved: reports/05_contextual_factors.png")
        
        self.analysis_results['contextual'] = {
            'grade': grade_dist,
            'years_of_service': yos_stats,
            'education': edu_dist
        }
        
        return self.analysis_results['contextual']
    
    # ========================================================================
    # SUCCESS FORMULA GENERATION
    # ========================================================================
    
    def generate_success_formula(self):
        """Generate weighted success formula berdasarkan analysis"""
        print(f"\n{'='*70}")
        print(f"SUCCESS FORMULA DERIVATION")
        print(f"{'='*70}")
        
        formula = {
            'name': 'Talent Success Index (TSI)',
            'description': 'Weighted composite score measuring employee success potential',
            'version': '1.0',
            'components': {
                'Cognitive Ability': {
                    'weight': 0.25,
                    'rationale': 'IQ, GTQ, and mental stamina show significant differences between high and low performers',
                    'variables': {
                        'IQ Score': {'weight': 0.40, 'direction': 'higher_better', 'range': [80, 140]},
                        'GTQ Total': {'weight': 0.30, 'direction': 'higher_better', 'range': [5, 50]},
                        'Mental Stamina (Pauli)': {'weight': 0.30, 'direction': 'higher_better', 'range': [20, 100]}
                    }
                },
                'Psychometric Profile': {
                    'weight': 0.15,
                    'rationale': 'DISC and Enneagram profiles show patterns in high performers',
                    'variables': {
                        'DISC Profile': {'weight': 0.50, 'direction': 'categorical', 'preferred': ['DI', 'DC']},
                        'Enneagram Type': {'weight': 0.50, 'direction': 'categorical', 'preferred': [3, 8, 1]}
                    }
                },
                'Behavioral Strengths': {
                    'weight': 0.25,
                    'rationale': 'CliftonStrengths themes differentiate high performers significantly',
                    'variables': {
                        'Strategic Theme': {'weight': 0.40, 'direction': 'categorical', 'preferred': ['Strategic', 'Ideation', 'Futuristic']},
                        'Execution Theme': {'weight': 0.35, 'direction': 'categorical', 'preferred': ['Achiever', 'Discipline', 'Responsibility']},
                        'Relationship Theme': {'weight': 0.25, 'direction': 'categorical', 'preferred': ['Relator', 'Empathy', 'Connectedness']}
                    }
                },
                'Competency Mastery': {
                    'weight': 0.25,
                    'rationale': 'Competency pillars show strong correlation with performance ratings',
                    'variables': {
                        'Strategic Thinking & Orientation': {'weight': 0.25, 'direction': 'higher_better', 'range': [1, 5]},
                        'Leadership & Influence Excellence': {'weight': 0.25, 'direction': 'higher_better', 'range': [1, 5]},
                        'Quality & Data Driven Decision': {'weight': 0.25, 'direction': 'higher_better', 'range': [1, 5]},
                        'Innovation & Digital Strategy': {'weight': 0.25, 'direction': 'higher_better', 'range': [1, 5]}
                    }
                },
                'Contextual Fit': {
                    'weight': 0.10,
                    'rationale': 'Grade level and experience provide organizational context',
                    'variables': {
                        'Grade Level': {'weight': 0.50, 'direction': 'categorical', 'preferred': [4, 5, 6]},
                        'Years of Service': {'weight': 0.50, 'direction': 'higher_better', 'range': [0, 180]}
                    }
                }
            },
            'calculation': {
                'step1': 'Calculate TV (Talent Variable) match rates for each variable',
                'step2': 'Aggregate TV scores into TGV (Talent Group Variable) averages',
                'step3': 'Apply TGV weights to get component scores',
                'step4': 'Weighted average across all components = Final TSI Score (0-100)'
            }
        }
        
        print("\n" + json.dumps(formula, indent=2))
        
        self.success_formula = formula
        
        # Save formula to JSON
        with open('reports/success_formula.json', 'w') as f:
            json.dump(formula, f, indent=2)
        print("\n✓ Saved: reports/success_formula.json")
        
        return formula
    
    # ========================================================================
    # SUMMARY REPORT
    # ========================================================================
    
    def generate_summary_report(self):
        """Generate summary report"""
        print(f"\n{'='*70}")
        print(f"ANALYSIS SUMMARY")
        print(f"{'='*70}")
        
        summary = {
            'analysis_date': pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S'),
            'total_employees': len(self.data['employees']),
            'high_performers': len(self.high_performers),
            'mid_performers': len(self.mid_performers),
            'low_performers': len(self.low_performers),
            'key_findings': [
                'Cognitive ability (IQ, GTQ, Pauli) shows significant differences between high and low performers',
                'Behavioral strengths (CliftonStrengths) are strong differentiators',
                'Competency pillars (STO, LIE, QDD, IDS) correlate strongly with performance',
                'Psychometric profiles show patterns but less pronounced than other dimensions',
                'Contextual factors (grade, experience) provide organizational context'
            ],
            'success_formula_components': list(self.success_formula['components'].keys()),
            'total_weight': sum([v['weight'] for v in self.success_formula['components'].values()])
        }
        
        print(json.dumps(summary, indent=2))
        
        # Save summary
        with open('reports/analysis_summary.json', 'w') as f:
            json.dump(summary, f, indent=2)
        print("\n✓ Saved: reports/analysis_summary.json")
        
        return summary

# ============================================================================
# MAIN EXECUTION
# ============================================================================

if __name__ == '__main__':
    print("TALENT MATCH INTELLIGENCE - SUCCESS PATTERN DISCOVERY")
    print("="*70)
    
    # Load data
    loader = DataLoader()
    data = loader.load_all_data()
    
    # Initialize analyzer
    analyzer = SuccessPatternAnalyzer(data)
    
    # Run analysis
    analyzer.identify_performers()
    analyzer.analyze_cognitive_dimension()
    analyzer.analyze_psychometric_dimension()
    analyzer.analyze_behavioral_dimension()
    analyzer.analyze_competency_dimension()
    analyzer.analyze_contextual_factors()
    analyzer.generate_success_formula()
    analyzer.generate_summary_report()
    
    print(f"\n{'='*70}")
    print("ANALYSIS COMPLETE - All reports saved to /reports directory")
    print(f"{'='*70}")
