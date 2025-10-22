"""
Setup script untuk Talent Match Intelligence project
"""

from setuptools import setup, find_packages

setup(
    name="talent-match-intelligence",
    version="1.0.0",
    description="AI-powered talent matching system for identifying and ranking candidates",
    author="Data Analyst",
    author_email="analyst@company.com",
    packages=find_packages(),
    install_requires=[
        "pandas>=2.0.0",
        "numpy>=1.24.0",
        "matplotlib>=3.7.0",
        "seaborn>=0.12.0",
        "scipy>=1.11.0",
        "streamlit>=1.28.0",
        "plotly>=5.17.0",
        "requests>=2.31.0",
        "python-dotenv>=1.0.0",
        "psycopg2-binary>=2.9.0",
        "sqlalchemy>=2.0.0",
    ],
    python_requires=">=3.9",
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Business/Enterprise",
        "Topic :: Office/Business :: Human Resources",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
)
