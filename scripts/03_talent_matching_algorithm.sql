-- ============================================================================
-- TALENT MATCH INTELLIGENCE - SQL MATCHING ALGORITHM
-- ============================================================================
-- Purpose: Calculate match scores between candidates and talent benchmarks
-- Logic: TV (Talent Variable) → TGV (Talent Group Variable) → Final Match Rate
-- ============================================================================

-- ============================================================================
-- STEP 1: TALENT BENCHMARKS TABLE (Input)
-- ============================================================================
-- This table stores job vacancies and their selected benchmark employees

CREATE TABLE IF NOT EXISTS talent_benchmarks (
    job_vacancy_id SERIAL PRIMARY KEY,
    role_name VARCHAR(255) NOT NULL,
    job_level VARCHAR(50),
    role_purpose TEXT,
    selected_talent_ids TEXT[], -- Array of benchmark employee IDs
    weights_config JSONB, -- Custom weights per TV/TGV
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- STEP 2: TALENT VARIABLE DEFINITIONS (Reference)
-- ============================================================================
-- Maps Talent Variables (TV) to Talent Group Variables (TGV)

CREATE TABLE IF NOT EXISTS dim_talent_variables (
    tv_id SERIAL PRIMARY KEY,
    tv_name VARCHAR(255) NOT NULL,
    tgv_name VARCHAR(255) NOT NULL,
    data_source VARCHAR(100), -- 'cognitive', 'psychometric', 'behavioral', 'competency', 'contextual'
    column_name VARCHAR(100),
    direction VARCHAR(20), -- 'higher_better', 'lower_better', 'categorical'
    default_weight DECIMAL(3,2) DEFAULT 1.0
);

-- Insert TV definitions
INSERT INTO dim_talent_variables (tv_name, tgv_name, data_source, column_name, direction, default_weight) VALUES
-- Cognitive Ability TGV
('IQ Score', 'Cognitive Ability', 'cognitive', 'iq', 'higher_better', 0.40),
('GTQ Total', 'Cognitive Ability', 'cognitive', 'gtq_total', 'higher_better', 0.30),
('Mental Stamina (Pauli)', 'Cognitive Ability', 'cognitive', 'pauli', 'higher_better', 0.30),

-- Psychometric Profile TGV
('DISC Profile', 'Psychometric Profile', 'psychometric', 'disc', 'categorical', 0.50),
('Enneagram Type', 'Psychometric Profile', 'psychometric', 'enneagram', 'categorical', 0.50),

-- Behavioral Strengths TGV
('Strategic Thinking Theme', 'Behavioral Strengths', 'behavioral', 'strategic_theme', 'categorical', 0.40),
('Execution Theme', 'Behavioral Strengths', 'behavioral', 'execution_theme', 'categorical', 0.35),
('Relationship Theme', 'Behavioral Strengths', 'behavioral', 'relationship_theme', 'categorical', 0.25),

-- Competency Mastery TGV
('Strategic Thinking & Orientation', 'Competency Mastery', 'competency', 'STO', 'higher_better', 0.25),
('Leadership & Influence Excellence', 'Competency Mastery', 'competency', 'LIE', 'higher_better', 0.25),
('Quality & Data Driven Decision', 'Competency Mastery', 'competency', 'QDD', 'higher_better', 0.25),
('Innovation & Digital Strategy', 'Competency Mastery', 'competency', 'IDS', 'higher_better', 0.25),

-- Contextual Fit TGV
('Grade Level', 'Contextual Fit', 'contextual', 'grade_id', 'categorical', 0.50),
('Years of Service', 'Contextual Fit', 'contextual', 'years_of_service_months', 'higher_better', 0.50);

-- ============================================================================
-- STEP 3: MAIN MATCHING ALGORITHM (Parameterized Query)
-- ============================================================================

CREATE OR REPLACE FUNCTION calculate_talent_match(
    p_job_vacancy_id INT,
    p_candidate_ids TEXT[] DEFAULT NULL
)
RETURNS TABLE (
    employee_id TEXT,
    fullname VARCHAR,
    directorate VARCHAR,
    role VARCHAR,
    grade VARCHAR,
    tgv_name VARCHAR,
    tv_name VARCHAR,
    baseline_score DECIMAL,
    user_score DECIMAL,
    tv_match_rate DECIMAL,
    tgv_match_rate DECIMAL,
    final_match_rate DECIMAL
) AS $$
WITH benchmark_selection AS (
    -- Select benchmark employees for this vacancy
    SELECT DISTINCT unnest(selected_talent_ids) as benchmark_emp_id
    FROM talent_benchmarks
    WHERE job_vacancy_id = p_job_vacancy_id
),

candidate_pool AS (
    -- Define candidate pool (all employees if not specified)
    SELECT DISTINCT employee_id
    FROM employees
    WHERE p_candidate_ids IS NULL OR employee_id = ANY(p_candidate_ids)
),

-- ============================================================================
-- COGNITIVE ABILITY BASELINE & MATCHING
-- ============================================================================

cognitive_baseline AS (
    SELECT
        'Cognitive Ability' as tgv_name,
        'IQ Score' as tv_name,
        PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY pp.iq) as baseline_score,
        'iq' as column_name,
        'higher_better' as direction
    FROM profiles_psych pp
    WHERE pp.employee_id IN (SELECT benchmark_emp_id FROM benchmark_selection)
    
    UNION ALL
    
    SELECT
        'Cognitive Ability',
        'GTQ Total',
        PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY pp.gtq_total),
        'gtq_total',
        'higher_better'
    FROM profiles_psych pp
    WHERE pp.employee_id IN (SELECT benchmark_emp_id FROM benchmark_selection)
    
    UNION ALL
    
    SELECT
        'Cognitive Ability',
        'Mental Stamina (Pauli)',
        PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY pp.pauli),
        'pauli',
        'higher_better'
    FROM profiles_psych pp
    WHERE pp.employee_id IN (SELECT benchmark_emp_id FROM benchmark_selection)
),

cognitive_matching AS (
    SELECT
        cp.employee_id,
        cb.tgv_name,
        cb.tv_name,
        cb.baseline_score,
        CASE
            WHEN cb.column_name = 'iq' THEN pp.iq::DECIMAL
            WHEN cb.column_name = 'gtq_total' THEN pp.gtq_total::DECIMAL
            WHEN cb.column_name = 'pauli' THEN pp.pauli::DECIMAL
        END as user_score,
        CASE
            WHEN cb.direction = 'higher_better' THEN
                ROUND((CASE
                    WHEN cb.column_name = 'iq' THEN pp.iq::DECIMAL
                    WHEN cb.column_name = 'gtq_total' THEN pp.gtq_total::DECIMAL
                    WHEN cb.column_name = 'pauli' THEN pp.pauli::DECIMAL
                END / cb.baseline_score * 100), 2)
            ELSE 100
        END as tv_match_rate
    FROM candidate_pool cp
    JOIN profiles_psych pp ON cp.employee_id = pp.employee_id
    CROSS JOIN cognitive_baseline cb
),

-- ============================================================================
-- COMPETENCY MASTERY BASELINE & MATCHING
-- ============================================================================

competency_baseline AS (
    SELECT
        'Competency Mastery' as tgv_name,
        CASE
            WHEN cy.pillar_code = 'STO' THEN 'Strategic Thinking & Orientation'
            WHEN cy.pillar_code = 'LIE' THEN 'Leadership & Influence Excellence'
            WHEN cy.pillar_code = 'QDD' THEN 'Quality & Data Driven Decision'
            WHEN cy.pillar_code = 'IDS' THEN 'Innovation & Digital Strategy'
        END as tv_name,
        cy.pillar_code,
        PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY cy.score) as baseline_score
    FROM competencies_yearly cy
    WHERE cy.employee_id IN (SELECT benchmark_emp_id FROM benchmark_selection)
    AND cy.year = 2025
    AND cy.pillar_code IN ('STO', 'LIE', 'QDD', 'IDS')
    GROUP BY cy.pillar_code
),

competency_matching AS (
    SELECT
        cp.employee_id,
        cb.tgv_name,
        cb.tv_name,
        cb.baseline_score,
        cy.score::DECIMAL as user_score,
        ROUND((cy.score::DECIMAL / cb.baseline_score * 100), 2) as tv_match_rate
    FROM candidate_pool cp
    JOIN competencies_yearly cy ON cp.employee_id = cy.employee_id AND cy.year = 2025
    CROSS JOIN competency_baseline cb
    WHERE cy.pillar_code = cb.pillar_code
),

-- ============================================================================
-- AGGREGATE TO TGV LEVEL
-- ============================================================================

tgv_aggregation AS (
    SELECT
        employee_id,
        tgv_name,
        ROUND(AVG(tv_match_rate), 2) as tgv_match_rate
    FROM (
        SELECT employee_id, tgv_name, tv_match_rate FROM cognitive_matching
        UNION ALL
        SELECT employee_id, tgv_name, tv_match_rate FROM competency_matching
    ) combined
    GROUP BY employee_id, tgv_name
),

-- ============================================================================
-- FINAL MATCH RATE (Weighted Average across TGVs)
-- ============================================================================

final_matching AS (
    SELECT
        ta.employee_id,
        ROUND(AVG(ta.tgv_match_rate), 2) as final_match_rate
    FROM tgv_aggregation ta
    GROUP BY ta.employee_id
)

-- ============================================================================
-- FINAL OUTPUT
-- ============================================================================

SELECT
    e.employee_id,
    e.fullname,
    dd.name as directorate,
    dp.name as role,
    dg.name as grade,
    COALESCE(ta.tgv_name, 'Overall') as tgv_name,
    COALESCE(cm.tv_name, 'N/A') as tv_name,
    COALESCE(cm.baseline_score, fm.final_match_rate) as baseline_score,
    COALESCE(cm.user_score, fm.final_match_rate) as user_score,
    COALESCE(cm.tv_match_rate, ta.tgv_match_rate) as tv_match_rate,
    ta.tgv_match_rate,
    fm.final_match_rate
FROM candidate_pool cp
JOIN employees e ON cp.employee_id = e.employee_id
LEFT JOIN dim_directorates dd ON e.directorate_id = dd.directorate_id
LEFT JOIN dim_positions dp ON e.position_id = dp.position_id
LEFT JOIN dim_grades dg ON e.grade_id = dg.grade_id
LEFT JOIN tgv_aggregation ta ON cp.employee_id = ta.employee_id
LEFT JOIN cognitive_matching cm ON cp.employee_id = cm.employee_id AND ta.tgv_name = cm.tgv_name
LEFT JOIN final_matching fm ON cp.employee_id = fm.employee_id
ORDER BY fm.final_match_rate DESC, e.fullname;

$$ LANGUAGE SQL;
