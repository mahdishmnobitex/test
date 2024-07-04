from setuptools import setup, find_packages

setup(
    name="clicker",
    version="0.1.1",
    author="Nobitex/QA",
    author_email="Support@nobitex.ir",
    description="Nobitex/QA Framework",
    long_description=open("README.md").read(),
    long_description_content_type="text/markdown",
    url="https://github.com/nobitex/qa",
    packages=find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.10",
    install_requires=[
        "certifi>=2024.2.2",
        "charset-normalizer>=3.3.2",
        "dnspython>=2.6.1",
        "idna>=3.7",
        "pymongo>=4.7.2",
        "pyotp>=2.9.0",
        "python-dotenv>=1.0.1",
        "requests>=2.31.0",
        "ujson>=5.9.0",
        "urllib3>=2.2.1",
        "setuptools>=70.2.0",
    ],
)
