def test_core_imports_without_optional_dependencies():
    import subprocess
    import sys

    subprocess.run([sys.executable, "-S", "-c", "from knights_tour.solvers import solve; assert solve(1).path"], cwd="src", check=True)
