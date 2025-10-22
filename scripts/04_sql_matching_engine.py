"""
SQL Talent Matching Engine
Implementasi matching algorithm dalam Python (untuk in-memory processing)
Dapat di-translate ke SQL untuk production use

Matching Logic:
1. Baseline Aggregation: Compute median scores dari benchmark employees
2. TV Matching: Compare candidate vs baseline untuk setiap Talent Variable
3. TGV Aggregation: Average TV scores dalam setiap Talent Group Variable
4. Final Scoring: Weighted average across all TGVs
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
import json

class TalentMatchingEngine:
    """Production-ready talent matching engine"""
    
    def __init__(self, data: Dict[str, pd.DataFrame]):
        self.data = data
        self.benchmarks = {}
        self.tv_definitions = self._define_talent_variables()
        
    def _define_talent_variables(self) -> Dict:
        """Define semua Talent Variables dan mapping-nya"""
        return {
            # COGNITIVE ABILITY TGV
            'Cognitive Ability': {
                'weight': 0.25,
                'variables': {
                    'IQ Score': {
                        'source': 'profiles_psych',
                        'column': 'iq',
                        'direction': 'higher_better',
                        'weight': 0.40,
                        'range': [80, 140]
                    },
                    'GTQ Total': {
                        'source': 'profiles_psych',
                        'column': 'gtq_total',
                        'direction': 'higher_better',
                        'weight': 0.30,
                        'range': [5, 50]
                    },
                    'Mental Stamina (Pauli)': {
                        'source': 'profiles_psych',
                        'column': 'pauli',
                        'direction': 'higher_better',
                        'weight': 0.30,
                        'range': [20, 100]
                    }
                }
            },
            # PSYCHOMETRIC PROFILE TGV
            'Psychometric Profile': {
                'weight': 0.15,
                'variables': {
                    'DISC Profile': {
                        'source': 'profiles_psych',
                        'column': 'disc',
                        'direction': 'categorical',
                        'weight': 0.50,
                        'preferred': ['DI', 'DC', 'ID', 'CD']
                    },
                    'Enneagram Type': {
                        'source': 'profiles_psych',
                        'column': 'enneagram',
                        'direction': 'categorical',
                        'weight': 0.50,
                        'preferred': [3, 8, 1, 7]
                    }
                }
            },
            # BEHAVIORAL STRENGTHS TGV
            'Behavioral Strengths': {
                'weight': 0.25,
                'variables': {
                    'Strategic Thinking': {
                        'source': 'strengths',
                        'column': 'theme',
                        'direction': 'categorical',
                        'weight': 0.40,
                        'preferred': ['Strategic', 'Ideation', 'Futuristic', 'Learner']
                    },
                    'Execution': {
                        'source': 'strengths',
                        'column': 'theme',
                        'direction': 'categorical',
                        'weight': 0.35,
                        'preferred': ['Achiever', 'Discipline', 'Responsibility', 'Focus']
                    },
                    'Relationship': {
                        'source': 'strengths',
                        'column': 'theme',
                        'direction': 'categorical',
                        'weight': 0.25,
                        'preferred': ['Relator', 'Empathy', 'Connectedness', 'Woo']
                    }
                }
            },
            # COMPETENCY MASTERY TGV
            'Competency Mastery': {
                'weight': 0.25,
                'variables': {
                    'Strategic Thinking & Orientation': {
                        'source': 'competencies_yearly',
                        'column': 'STO',
                        'direction': 'higher_better',
                        'weight': 0.25,
                        'range': [1, 5]
                    },
                    'Leadership & Influence Excellence': {
                        'source': 'competencies_yearly',
                        'column': 'LIE',
                        'direction': 'higher_better',
                        'weight': 0.25,
                        'range': [1, 5]
                    },
                    'Quality & Data Driven Decision': {
                        'source': 'competencies_yearly',
                        'column': 'QDD',
                        'direction': 'higher_better',
                        'weight': 0.25,
                        'range': [1, 5]
                    },
                    'Innovation & Digital Strategy': {
                        'source': 'competencies_yearly',
                        'column': 'IDS',
                        'direction': 'higher_better',
                        'weight': 0.25,
                        'range': [1, 5]
                    }
                }
            },
            # CONTEXTUAL FIT TGV
            'Contextual Fit': {
                'weight': 0.10,
                'variables': {
                    'Grade Level': {
                        'source': 'employees',
                        'column': 'grade_id',
                        'direction': 'categorical',
                        'weight': 0.50,
                        'preferred': [4, 5, 6]
                    },
                    'Years of Service': {
                        'source': 'employees',
                        'column': 'years_of_service_months',
                        'direction': 'higher_better',
                        'weight': 0.50,
                        'range': [0, 180]
                    }
                }
            }
        }
    
    def compute_baseline(self, benchmark_emp_ids: List[str]) -> Dict:
        """
        STEP 1: Compute baseline scores dari benchmark employees
        Menggunakan median untuk robust aggregation
        """
        baseline = {}
        
        for tgv_name, tgv_config in self.tv_definitions.items():
            baseline[tgv_name] = {}
            
            for tv_name, tv_config in tgv_config['variables'].items():
                source = tv_config['source']
                column = tv_config['column']
                direction = tv_config['direction']
                
                if direction == 'higher_better' or direction == 'lower_better':
                    # Numeric matching
                    if source == 'profiles_psych':
                        values = self.data['profiles_psych'][
                            self.data['profiles_psych']['employee_id'].isin(benchmark_emp_ids)
                        ][column].dropna()
                    elif source == 'competencies_yearly':
                        comp_data = self.data['competencies_yearly'][
                            (self.data['competencies_yearly']['employee_id'].isin(benchmark_emp_ids)) &
                            (self.data['competencies_yearly']['year'] == 2025) &
                            (self.data['competencies_yearly']['pillar_code'] == column)
                        ]
                        values = comp_data['score'].dropna()
                    elif source == 'employees':
                        values = self.data['employees'][
                            self.data['employees']['employee_id'].isin(benchmark_emp_ids)
                        ][column].dropna()
                    
                    baseline_score = values.median() if len(values) > 0 else 0
                    baseline[tgv_name][tv_name] = {
                        'baseline_score': baseline_score,
                        'direction': direction,
                        'count': len(values)
                    }
                
                else:  # categorical
                    # Categorical matching - get mode
                    if source == 'strengths':
                        strengths_data = self.data['strengths'][
                            self.data['strengths']['employee_id'].isin(benchmark_emp_ids)
                        ]
                        # Get top themes
                        top_themes = strengths_data['theme'].value_counts().head(5).index.tolist()
                        baseline[tgv_name][tv_name] = {
                            'preferred_values': top_themes,
                            'direction': direction,
                            'count': len(strengths_data)
                        }
                    else:
                        if source == 'profiles_psych':
                            values = self.data['profiles_psych'][
                                self.data['profiles_psych']['employee_id'].isin(benchmark_emp_ids)
                            ][column].dropna()
                        elif source == 'employees':
                            values = self.data['employees'][
                                self.data['employees']['employee_id'].isin(benchmark_emp_ids)
                            ][column].dropna()
                        
                        mode_value = values.mode()[0] if len(values) > 0 else None
                        baseline[tgv_name][tv_name] = {
                            'preferred_values': [mode_value],
                            'direction': direction,
                            'count': len(values)
                        }
        
        self.benchmarks = baseline
        return baseline
    
    def calculate_tv_match_rate(self, employee_id: str, tgv_name: str, tv_name: str) -> float:
        """
        STEP 2: Calculate TV (Talent Variable) match rate
        Compare candidate score vs baseline
        """
        if tgv_name not in self.benchmarks or tv_name not in self.benchmarks[tgv_name]:
            return 0.0
        
        tv_config = self.tv_definitions[tgv_name]['variables'][tv_name]
        baseline_info = self.benchmarks[tgv_name][tv_name]
        
        if tv_config['direction'] in ['higher_better', 'lower_better']:
            # Numeric matching
            source = tv_config['source']
            column = tv_config['column']
            
            if source == 'profiles_psych':
                candidate_data = self.data['profiles_psych'][
                    self.data['profiles_psych']['employee_id'] == employee_id
                ]
                candidate_score = candidate_data[column].values[0] if len(candidate_data) > 0 else None
            elif source == 'competencies_yearly':
                candidate_data = self.data['competencies_yearly'][
                    (self.data['competencies_yearly']['employee_id'] == employee_id) &
                    (self.data['competencies_yearly']['year'] == 2025) &
                    (self.data['competencies_yearly']['pillar_code'] == column)
                ]
                candidate_score = candidate_data['score'].values[0] if len(candidate_data) > 0 else None
            elif source == 'employees':
                candidate_data = self.data['employees'][
                    self.data['employees']['employee_id'] == employee_id
                ]
                candidate_score = candidate_data[column].values[0] if len(candidate_data) > 0 else None
            
            if candidate_score is None or baseline_info['baseline_score'] == 0:
                return 0.0
            
            if tv_config['direction'] == 'higher_better':
                match_rate = min(100, (candidate_score / baseline_info['baseline_score']) * 100)
            else:  # lower_better
                match_rate = min(100, ((2 * baseline_info['baseline_score'] - candidate_score) / baseline_info['baseline_score']) * 100)
            
            return round(match_rate, 2)
        
        else:  # categorical
            # Categorical matching
            source = tv_config['source']
            column = tv_config['column']
            
            if source == 'strengths':
                candidate_data = self.data['strengths'][
                    self.data['strengths']['employee_id'] == employee_id
                ]
                candidate_values = candidate_data['theme'].tolist()
            else:
                if source == 'profiles_psych':
                    candidate_data = self.data['profiles_psych'][
                        self.data['profiles_psych']['employee_id'] == employee_id
                    ]
                elif source == 'employees':
                    candidate_data = self.data['employees'][
                        self.data['employees']['employee_id'] == employee_id
                    ]
                candidate_values = candidate_data[column].tolist()
            
            if len(candidate_values) == 0:
                return 0.0
            
            preferred = baseline_info['preferred_values']
            matches = sum(1 for v in candidate_values if v in preferred)
            match_rate = (matches / len(preferred)) * 100 if len(preferred) > 0 else 0
            
            return round(match_rate, 2)
    
    def calculate_tgv_match_rate(self, employee_id: str, tgv_name: str) -> float:
        """
        STEP 3: Calculate TGV (Talent Group Variable) match rate
        Weighted average of TV match rates
        """
        tgv_config = self.tv_definitions[tgv_name]
        tv_scores = []
        tv_weights = []
        
        for tv_name, tv_config in tgv_config['variables'].items():
            tv_match = self.calculate_tv_match_rate(employee_id, tgv_name, tv_name)
            tv_scores.append(tv_match)
            tv_weights.append(tv_config['weight'])
        
        if len(tv_scores) == 0:
            return 0.0
        
        # Weighted average
        tgv_match = np.average(tv_scores, weights=tv_weights)
        return round(tgv_match, 2)
    
    def calculate_final_match_rate(self, employee_id: str) -> float:
        """
        STEP 4: Calculate Final Match Rate
        Weighted average across all TGVs
        """
        tgv_scores = []
        tgv_weights = []
        
        for tgv_name, tgv_config in self.tv_definitions.items():
            tgv_match = self.calculate_tgv_match_rate(employee_id, tgv_name)
            tgv_scores.append(tgv_match)
            tgv_weights.append(tgv_config['weight'])
        
        if len(tgv_scores) == 0:
            return 0.0
        
        # Weighted average
        final_match = np.average(tgv_scores, weights=tgv_weights)
        return round(final_match, 2)
    
    def rank_candidates(self, benchmark_emp_ids: List[str], 
                       candidate_emp_ids: List[str] = None) -> pd.DataFrame:
        """
        Rank semua candidates berdasarkan match score
        """
        # Compute baseline dari benchmarks
        self.compute_baseline(benchmark_emp_ids)
        
        # Define candidate pool
        if candidate_emp_ids is None:
            candidate_emp_ids = self.data['employees']['employee_id'].tolist()
        
        # Calculate match rates untuk setiap candidate
        results = []
        
        for emp_id in candidate_emp_ids:
            final_match = self.calculate_final_match_rate(emp_id)
            
            # Get employee info
            emp_info = self.data['employees'][
                self.data['employees']['employee_id'] == emp_id
            ].iloc[0]
            
            # Get TGV scores
            tgv_scores = {}
            for tgv_name in self.tv_definitions.keys():
                tgv_scores[tgv_name] = self.calculate_tgv_match_rate(emp_id, tgv_name)
            
            results.append({
                'employee_id': emp_id,
                'fullname': emp_info['fullname'],
                'grade_id': emp_info['grade_id'],
                'position_id': emp_info['position_id'],
                'directorate_id': emp_info['directorate_id'],
                'final_match_rate': final_match,
                **{f'tgv_{k.lower().replace(" ", "_").replace("&", "and")}': v for k, v in tgv_scores.items()}
            })
        
        # Create DataFrame and sort
        results_df = pd.DataFrame(results)
        results_df = results_df.sort_values('final_match_rate', ascending=False).reset_index(drop=True)
        results_df['rank'] = range(1, len(results_df) + 1)
        
        return results_df
    
    def get_detailed_analysis(self, employee_id: str) -> Dict:
        """Get detailed breakdown untuk satu employee"""
        analysis = {
            'employee_id': employee_id,
            'final_match_rate': self.calculate_final_match_rate(employee_id),
            'tgv_breakdown': {}
        }
        
        for tgv_name, tgv_config in self.tv_definitions.items():
            tgv_match = self.calculate_tgv_match_rate(employee_id, tgv_name)
            tv_breakdown = {}
            
            for tv_name in tgv_config['variables'].keys():
                tv_match = self.calculate_tv_match_rate(employee_id, tgv_name, tv_name)
                tv_breakdown[tv_name] = tv_match
            
            analysis['tgv_breakdown'][tgv_name] = {
                'tgv_match_rate': tgv_match,
                'tv_breakdown': tv_breakdown
            }
        
        return analysis

# ============================================================================
# EXAMPLE USAGE
# ============================================================================

if __name__ == '__main__':
    # Load data
    from scripts.create_dummy_database import generate_all_data
    
    data = generate_all_data()
    
    # Initialize engine
    engine = TalentMatchingEngine(data)
    
    # Example: Find candidates for Data Analyst role
    # Benchmarks: Top 3 data analysts (rating 5)
    perf_2025 = data['performance_yearly'][data['performance_yearly']['year'] == 2025]
    high_performers = perf_2025[perf_2025['rating'] == 5]['employee_id'].tolist()[:3]
    
    print("Benchmark Employees:", high_performers)
    print("\nComputing baseline...")
    baseline = engine.compute_baseline(high_performers)
    
    print("\nRanking candidates...")
    rankings = engine.rank_candidates(high_performers)
    
    print("\nTop 10 Candidates:")
    print(rankings[['rank', 'employee_id', 'fullname', 'final_match_rate', 
                    'tgv_cognitive_ability', 'tgv_behavioral_strengths']].head(10))
    
    # Detailed analysis untuk top candidate
    top_candidate = rankings.iloc[0]['employee_id']
    print(f"\nDetailed Analysis for {top_candidate}:")
    detailed = engine.get_detailed_analysis(top_candidate)
    print(json.dumps(detailed, indent=2))
