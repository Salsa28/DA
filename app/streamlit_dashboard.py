"""
TALENT MATCH INTELLIGENCE - STREAMLIT DASHBOARD
AI-powered interactive dashboard untuk talent matching dan job profiling

Features:
- Runtime job vacancy input
- AI-generated job profiles (via LLM)
- Interactive talent rankings
- Visual insights (radar, heatmap, distribution)
- Gap analysis dan recommendations
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
import json
import sys
import os

# Add scripts to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))

from create_dummy_database import generate_all_data
from sql_matching_engine import TalentMatchingEngine

# ============================================================================
# PAGE CONFIGURATION
# ============================================================================

st.set_page_config(
    page_title="Talent Match Intelligence",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main {
        padding: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1.5rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .high-performer {
        color: #2ecc71;
        font-weight: bold;
    }
    .low-performer {
        color: #e74c3c;
        font-weight: bold;
    }
    .mid-performer {
        color: #f39c12;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================================
# SESSION STATE INITIALIZATION
# ============================================================================

@st.cache_resource
def load_data():
    """Load dummy data once"""
    return generate_all_data()

@st.cache_resource
def initialize_engine(data):
    """Initialize matching engine"""
    return TalentMatchingEngine(data)

# Load data
data = load_data()
engine = initialize_engine(data)

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_employee_info(emp_id):
    """Get employee information"""
    emp = data['employees'][data['employees']['employee_id'] == emp_id].iloc[0]
    grade = data['dim_grades'][data['dim_grades']['grade_id'] == emp['grade_id']]['name'].values[0]
    position = data['dim_positions'][data['dim_positions']['position_id'] == emp['position_id']]['name'].values[0]
    directorate = data['dim_directorates'][data['dim_directorates']['directorate_id'] == emp['directorate_id']]['name'].values[0]
    
    return {
        'fullname': emp['fullname'],
        'grade': grade,
        'position': position,
        'directorate': directorate,
        'years_of_service': emp['years_of_service_months']
    }

def generate_job_profile_with_llm(role_name, job_level, role_purpose, benchmark_ids):
    """
    Generate job profile menggunakan LLM
    Untuk demo, menggunakan template-based generation
    """
    profile = {
        'role_name': role_name,
        'job_level': job_level,
        'role_purpose': role_purpose,
        'key_responsibilities': [
            f"Lead {role_name} initiatives aligned with organizational strategy",
            "Develop and implement data-driven solutions",
            "Collaborate with cross-functional teams",
            "Mentor junior team members",
            "Drive continuous improvement and innovation"
        ],
        'required_competencies': [
            'Strategic Thinking & Orientation',
            'Leadership & Influence Excellence',
            'Quality & Data Driven Decision',
            'Innovation & Digital Strategy'
        ],
        'required_skills': [
            'Advanced analytical thinking',
            'SQL and data manipulation',
            'Python/R programming',
            'Business intelligence tools',
            'Communication and presentation'
        ],
        'ideal_profile': {
            'cognitive': 'High IQ (110+), strong problem-solving ability',
            'behavioral': 'Strategic thinker, execution-focused, collaborative',
            'psychometric': 'Leadership-oriented DISC profile, Type 3/8 Enneagram',
            'experience': f'{job_level} level with 5+ years relevant experience'
        }
    }
    return profile

def create_radar_chart(employee_id, benchmark_ids):
    """Create radar chart comparing candidate vs benchmark"""
    # Get TGV scores
    tgv_names = list(engine.tv_definitions.keys())
    candidate_scores = []
    benchmark_scores = []
    
    for tgv_name in tgv_names:
        candidate_scores.append(engine.calculate_tgv_match_rate(employee_id, tgv_name))
        
        # Average benchmark score
        bench_scores = [engine.calculate_tgv_match_rate(bid, tgv_name) for bid in benchmark_ids]
        benchmark_scores.append(np.mean(bench_scores))
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatterpolar(
        r=candidate_scores,
        theta=tgv_names,
        fill='toself',
        name='Candidate',
        line_color='#2ecc71'
    ))
    
    fig.add_trace(go.Scatterpolar(
        r=benchmark_scores,
        theta=tgv_names,
        fill='toself',
        name='Benchmark Average',
        line_color='#3498db'
    ))
    
    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
        showlegend=True,
        height=500,
        title_text="Candidate vs Benchmark Profile"
    )
    
    return fig

def create_match_distribution(rankings):
    """Create distribution chart of match rates"""
    fig = px.histogram(
        rankings,
        x='final_match_rate',
        nbins=20,
        title='Match Rate Distribution',
        labels={'final_match_rate': 'Match Rate (%)', 'count': 'Number of Candidates'},
        color_discrete_sequence=['#3498db']
    )
    
    fig.add_vline(
        x=rankings['final_match_rate'].mean(),
        line_dash="dash",
        line_color="red",
        annotation_text="Mean",
        annotation_position="top right"
    )
    
    return fig

def create_tgv_heatmap(rankings):
    """Create heatmap of TGV scores"""
    tgv_cols = [col for col in rankings.columns if col.startswith('tgv_')]
    heatmap_data = rankings[['employee_id', 'fullname'] + tgv_cols].head(20)
    
    # Rename columns for display
    heatmap_data.columns = ['ID', 'Name'] + [col.replace('tgv_', '').replace('_', ' ').title() for col in tgv_cols]
    
    fig = px.imshow(
        heatmap_data.set_index('Name')[heatmap_data.columns[2:]].T,
        labels=dict(x="Candidate", y="Talent Group Variable", color="Match Rate (%)"),
        color_continuous_scale="RdYlGn",
        title="Top 20 Candidates - TGV Match Rates",
        height=400
    )
    
    return fig

# ============================================================================
# MAIN APP
# ============================================================================

def main():
    # Header
    st.title("🎯 Talent Match Intelligence")
    st.markdown("AI-powered talent matching system for identifying and ranking candidates")
    
    # Sidebar - Job Vacancy Input
    with st.sidebar:
        st.header("Job Vacancy Configuration")
        
        role_name = st.text_input(
            "Role Name",
            value="Data Analyst",
            help="Position title for the vacancy"
        )
        
        job_level = st.selectbox(
            "Job Level",
            ["Junior", "Middle", "Senior", "Lead", "Manager"],
            help="Organizational level"
        )
        
        role_purpose = st.text_area(
            "Role Purpose",
            value="Turn business questions into data-driven answers. Own the analysis cycle end-to-end.",
            help="1-2 sentence summary of the role"
        )
        
        st.subheader("Select Benchmark Employees")
        st.info("Choose 2-5 high performers as benchmarks for this role")
        
        # Get high performers
        perf_2025 = data['performance_yearly'][data['performance_yearly']['year'] == 2025]
        high_performers = perf_2025[perf_2025['rating'] == 5]['employee_id'].tolist()
        
        benchmark_options = {}
        for emp_id in high_performers[:20]:  # Show first 20
            emp_info = get_employee_info(emp_id)
            benchmark_options[f"{emp_id} - {emp_info['fullname']} ({emp_info['position']})"] = emp_id
        
        selected_benchmarks = st.multiselect(
            "Benchmark Employees",
            options=list(benchmark_options.keys()),
            default=list(benchmark_options.keys())[:3],
            help="Select employees with rating 5 as benchmarks"
        )
        
        benchmark_ids = [benchmark_options[b] for b in selected_benchmarks]
        
        # Run matching
        if st.button("🚀 Run Talent Matching", use_container_width=True):
            st.session_state.run_matching = True
            st.session_state.benchmark_ids = benchmark_ids
            st.session_state.role_name = role_name
            st.session_state.job_level = job_level
            st.session_state.role_purpose = role_purpose
    
    # Main content
    if 'run_matching' in st.session_state and st.session_state.run_matching:
        benchmark_ids = st.session_state.benchmark_ids
        role_name = st.session_state.role_name
        job_level = st.session_state.job_level
        role_purpose = st.session_state.role_purpose
        
        # Generate job profile
        job_profile = generate_job_profile_with_llm(role_name, job_level, role_purpose, benchmark_ids)
        
        # Run matching algorithm
        rankings = engine.rank_candidates(benchmark_ids)
        
        # ====================================================================
        # TAB 1: JOB PROFILE
        # ====================================================================
        
        tab1, tab2, tab3, tab4 = st.tabs(["Job Profile", "Rankings", "Insights", "Detailed Analysis"])
        
        with tab1:
            st.header(f"Job Profile: {role_name}")
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Job Level", job_level)
            with col2:
                st.metric("Benchmarks", len(benchmark_ids))
            with col3:
                st.metric("Candidates Evaluated", len(rankings))
            
            st.subheader("Role Purpose")
            st.write(role_profile['role_purpose'])
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("Key Responsibilities")
                for resp in job_profile['key_responsibilities']:
                    st.write(f"• {resp}")
            
            with col2:
                st.subheader("Required Competencies")
                for comp in job_profile['required_competencies']:
                    st.write(f"• {comp}")
            
            st.subheader("Required Skills")
            for skill in job_profile['required_skills']:
                st.write(f"• {skill}")
            
            st.subheader("Ideal Candidate Profile")
            for key, value in job_profile['ideal_profile'].items():
                st.write(f"**{key.title()}**: {value}")
        
        # ====================================================================
        # TAB 2: RANKINGS
        # ====================================================================
        
        with tab2:
            st.header("Talent Rankings")
            
            # Display top candidates
            display_cols = ['rank', 'employee_id', 'fullname', 'final_match_rate', 
                           'tgv_cognitive_ability', 'tgv_behavioral_strengths', 
                           'tgv_competency_mastery']
            
            display_df = rankings[display_cols].head(20).copy()
            display_df.columns = ['Rank', 'ID', 'Name', 'Match %', 'Cognitive', 'Behavioral', 'Competency']
            
            # Format as percentage
            for col in ['Match %', 'Cognitive', 'Behavioral', 'Competency']:
                display_df[col] = display_df[col].apply(lambda x: f"{x:.1f}%")
            
            st.dataframe(display_df, use_container_width=True, hide_index=True)
            
            # Download rankings
            csv = rankings.to_csv(index=False)
            st.download_button(
                label="Download Full Rankings (CSV)",
                data=csv,
                file_name=f"talent_rankings_{role_name.replace(' ', '_')}.csv",
                mime="text/csv"
            )
        
        # ====================================================================
        # TAB 3: INSIGHTS
        # ====================================================================
        
        with tab3:
            st.header("Visual Insights")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.plotly_chart(create_match_distribution(rankings), use_container_width=True)
            
            with col2:
                top_candidate = rankings.iloc[0]['employee_id']
                st.plotly_chart(create_radar_chart(top_candidate, benchmark_ids), use_container_width=True)
            
            st.plotly_chart(create_tgv_heatmap(rankings), use_container_width=True)
            
            # Summary statistics
            st.subheader("Summary Statistics")
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Top Match Rate", f"{rankings['final_match_rate'].max():.1f}%")
            with col2:
                st.metric("Average Match Rate", f"{rankings['final_match_rate'].mean():.1f}%")
            with col3:
                st.metric("Median Match Rate", f"{rankings['final_match_rate'].median():.1f}%")
            with col4:
                st.metric("Std Deviation", f"{rankings['final_match_rate'].std():.1f}%")
        
        # ====================================================================
        # TAB 4: DETAILED ANALYSIS
        # ====================================================================
        
        with tab4:
            st.header("Detailed Candidate Analysis")
            
            # Select candidate
            candidate_options = {f"{row['employee_id']} - {row['fullname']} ({row['final_match_rate']:.1f}%)": row['employee_id'] 
                                for _, row in rankings.head(20).iterrows()}
            
            selected_candidate = st.selectbox(
                "Select Candidate",
                options=list(candidate_options.keys())
            )
            
            candidate_id = candidate_options[selected_candidate]
            candidate_info = get_employee_info(candidate_id)
            detailed_analysis = engine.get_detailed_analysis(candidate_id)
            
            # Candidate info
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Name", candidate_info['fullname'])
            with col2:
                st.metric("Position", candidate_info['position'])
            with col3:
                st.metric("Grade", candidate_info['grade'])
            with col4:
                st.metric("Years of Service", f"{candidate_info['years_of_service']} months")
            
            # TGV Breakdown
            st.subheader("Talent Group Variable Breakdown")
            
            for tgv_name, tgv_data in detailed_analysis['tgv_breakdown'].items():
                with st.expander(f"{tgv_name} - {tgv_data['tgv_match_rate']:.1f}%"):
                    tv_breakdown = tgv_data['tv_breakdown']
                    
                    # Create bar chart
                    tv_df = pd.DataFrame({
                        'Talent Variable': list(tv_breakdown.keys()),
                        'Match Rate': list(tv_breakdown.values())
                    })
                    
                    fig = px.bar(tv_df, x='Talent Variable', y='Match Rate',
                                title=f"{tgv_name} - Talent Variable Scores",
                                color='Match Rate',
                                color_continuous_scale='RdYlGn',
                                range_color=[0, 100])
                    
                    st.plotly_chart(fig, use_container_width=True)
                    
                    # Display scores
                    for tv_name, score in tv_breakdown.items():
                        st.write(f"• {tv_name}: **{score:.1f}%**")
            
            # Recommendations
            st.subheader("Recommendations")
            
            strengths = []
            gaps = []
            
            for tgv_name, tgv_data in detailed_analysis['tgv_breakdown'].items():
                if tgv_data['tgv_match_rate'] >= 80:
                    strengths.append(f"{tgv_name} ({tgv_data['tgv_match_rate']:.1f}%)")
                elif tgv_data['tgv_match_rate'] < 60:
                    gaps.append(f"{tgv_name} ({tgv_data['tgv_match_rate']:.1f}%)")
            
            if strengths:
                st.success(f"**Strengths**: {', '.join(strengths)}")
            
            if gaps:
                st.warning(f"**Development Areas**: {', '.join(gaps)}")
            
            if detailed_analysis['final_match_rate'] >= 80:
                st.info(f"✅ **Recommendation**: Strong candidate with {detailed_analysis['final_match_rate']:.1f}% match rate")
            elif detailed_analysis['final_match_rate'] >= 60:
                st.info(f"⚠️ **Recommendation**: Moderate candidate with {detailed_analysis['final_match_rate']:.1f}% match rate. Consider for development.")
            else:
                st.warning(f"❌ **Recommendation**: Limited match with {detailed_analysis['final_match_rate']:.1f}% match rate")
    
    else:
        # Initial state
        st.info("👈 Configure a job vacancy in the sidebar and click 'Run Talent Matching' to get started")
        
        # Show some statistics
        col1, col2, col3 = st.columns(3)
        
        with col1:
            total_employees = len(data['employees'])
            st.metric("Total Employees", total_employees)
        
        with col2:
            perf_2025 = data['performance_yearly'][data['performance_yearly']['year'] == 2025]
            high_perf_count = len(perf_2025[perf_2025['rating'] == 5])
            st.metric("High Performers (Rating 5)", high_perf_count)
        
        with col3:
            avg_rating = perf_2025['rating'].mean()
            st.metric("Average Rating", f"{avg_rating:.2f}")

if __name__ == '__main__':
    main()
