"""
Quick Start Guide - 0/1 Knapsack Benchmarking System

This script checks your environment and provides guidance.
"""

import sys
import subprocess

def check_python_version():
    """Check if Python version is adequate."""
    version = sys.version_info
    if version.major >= 3 and version.minor >= 7:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro} detected")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor} detected")
        print("   Required: Python 3.7 or higher")
        return False

def check_dependencies():
    """Check if required packages are installed."""
    required = ['pandas', 'numpy', 'matplotlib', 'seaborn']
    missing = []
    
    for package in required:
        try:
            __import__(package)
            print(f"✅ {package} installed")
        except ImportError:
            print(f"❌ {package} NOT installed")
            missing.append(package)
    
    return missing

def main():
    print("="*80)
    print("0/1 KNAPSACK BENCHMARKING SYSTEM - SETUP CHECK")
    print("="*80)
    print()
    
    # Check Python version
    print("Checking Python version...")
    if not check_python_version():
        print("\n⚠️  Please upgrade Python to 3.7 or higher")
        sys.exit(1)
    
    print()
    
    # Check dependencies
    print("Checking dependencies...")
    missing = check_dependencies()
    
    print()
    
    if missing:
        print("="*80)
        print("⚠️  MISSING DEPENDENCIES DETECTED")
        print("="*80)
        print("\nTo install missing packages, run:")
        print(f"\n  pip install {' '.join(missing)}")
        print("\nOr install all requirements:")
        print("\n  pip install -r requirements.txt")
        print()
        
        response = input("Would you like to install them now? (y/n): ").lower()
        if response == 'y':
            print("\nInstalling dependencies...")
            try:
                subprocess.check_call([sys.executable, "-m", "pip", "install"] + missing)
                print("\n✅ Dependencies installed successfully!")
            except subprocess.CalledProcessError:
                print("\n❌ Installation failed. Please install manually.")
                sys.exit(1)
    else:
        print("\n✅ All dependencies installed!")
    
    print()
    print("="*80)
    print("READY TO RUN!")
    print("="*80)
    print("\nYour system is ready for benchmarking.")
    print("\nNext steps:")
    print("\n1. Run complete benchmark (recommended):")
    print("   python run_full_benchmark.py")
    print("\n2. Or run individual stages:")
    print("   python data_generator.py      # Stage 1: Generate data")
    print("   python algorithms.py          # Stage 2: Test algorithms")
    print("   python benchmark_runner.py    # Stage 3: Run benchmarks")
    print("   python visualizer.py          # Stage 4: Create plots")
    print("   python analyzer.py            # Stage 5: Generate report")
    print("\n3. Or open the web visualization:")
    print("   Open index.html in your browser")
    print()
    print("="*80)
    
    response = input("\nWould you like to run the complete benchmark now? (y/n): ").lower()
    if response == 'y':
        print("\nLaunching full benchmark...")
        print("="*80)
        import run_full_benchmark
        run_full_benchmark.main()

if __name__ == "__main__":
    main()
