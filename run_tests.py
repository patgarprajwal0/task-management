#!/usr/bin/env python
"""
Simple script to run all tests
"""
import sys
import subprocess

def main():
    """Run pytest with verbose output"""
    result = subprocess.run(
        [sys.executable, '-m', 'pytest', 'tests/', '-v', '--tb=short'],
        cwd='.'
    )
    return result.returncode

if __name__ == '__main__':
    sys.exit(main())

