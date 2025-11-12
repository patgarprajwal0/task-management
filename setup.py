"""
Setup script for Task Management API
"""
from setuptools import setup, find_packages

setup(
    name='task-management-api',
    version='1.0.0',
    description='A simple REST API for managing tasks',
    author='Your Name',
    packages=find_packages(),
    install_requires=[
        'Flask==3.0.0',
        'pytest==7.4.3',
        'pytest-cov==4.1.0',
        'pytest-flask==1.3.0',
    ],
    python_requires='>=3.8',
)

