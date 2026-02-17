from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as f:
    long_description = f.read()

setup(
    name="Topsis-Akash-102317024",
    version="1.0.0",
    author="Akash",
    author_email="102317024@thapar.edu",
    description="A Python package to implement TOPSIS (Technique for Order of Preference by Similarity to Ideal Solution)",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/akash102317024/Topsis-Akash-102317024",
    packages=find_packages(),
    install_requires=[
        "numpy",
        "pandas",
    ],
    entry_points={
        "console_scripts": [
            "topsis=Topsis_Akash_102317024.__main__:main",
        ],
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.6",
    keywords="topsis mcdm decision-making multi-criteria",
)
