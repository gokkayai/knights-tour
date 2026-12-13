def test_core_imports_without_optional_dependencies():
    import subprocess
    import sys

    subprocess.run([sys.executable, "-S", "-c", "import knights_tour"], cwd="src", check=True)
