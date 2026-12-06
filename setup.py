# Author: Love Odarve (Project Lead)
# Purpose: Defines the package configuration and metadata.
# Responsibility:
# - Set the package name and version.
# - Configure package information.
# - Declare required dependencies.
# - Prepare the library for installation.


from pathlib import Path
from setuptools import setup, find_packages

ROOT = Path(__file__).resolve().parent

setup(
    name="surveytsek",
    version="0.1.0",
    description="A Python library for survey data validation and quality auditing",
    long_description=(ROOT / "README.md").read_text(encoding="utf-8"),
    long_description_content_type="text/markdown",
    author="SurveyTsek Contributors",
    url="https://github.com/Ayumi-svg/surveytsek",
    packages=find_packages(),
    install_requires=["pandas>=1.5"],
    python_requires=">=3.10",
    license="MIT",
)

