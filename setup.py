
# Author: Love Odarve (Project Lead)
# Purpose: Defines the package configuration and metadata.

from pathlib import Path
from setuptools import setup, find_packages

ROOT = Path(__file__).resolve().parent

setup(
    name="surveytsek",
    version="0.1.1",
    description="A Python library for survey data validation and quality auditing",
    long_description=(ROOT / "README.md").read_text(encoding="utf-8"),
    long_description_content_type="text/markdown",
    author="Odarve, Deligero, Vallejos, Cagampang",
    author_email="odarveromelyn@gmail.com",
    url="https://github.com/Ayumi-svg/surveytsek",
    packages=find_packages(),
    install_requires=["pandas>=1.5", "openpyxl>=3.1"],
    python_requires=">=3.10",
    license="MIT",

    keywords=[
        "survey-data",
        "survey-validation",
        "data-quality",
        "data-auditing",
        "data-validation",
        "survey-analysis",
        "research-data",
        "data-science",
        "pandas",
        "csv",
        "excel",
    ],

    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Education",
        "Intended Audience :: Science/Research",
        "Operating System :: OS Independent",
        "Programming Language :: Python",
        "Topic :: Scientific/Engineering :: Information Analysis",
        "Topic :: Software Development :: Libraries :: Python Modules",
    ],
)

