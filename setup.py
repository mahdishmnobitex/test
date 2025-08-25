from setuptools import setup, find_packages

setup(
    name="clicker",
    version="0.5.1",
    author="Nobitex/QA",
    author_email="Support@nobitex.ir",
    description="Nobitex/QA Framework",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    url="https://github.com/nobitex/qa",
    packages=find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3.12",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.12",
)
