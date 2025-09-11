from functions.run_python_file import run_python_file

if __name__ == "__main__":
    print('Result for running "main.py" (no args):')
    print(run_python_file("calculator", "main.py"))
    print()

    print('Result for running "main.py" with ["3 + 5"]:')
    print(run_python_file("calculator", "main.py", ["3 + 5"]))
    print()

    print('Result for running "tests.py":')
    print(run_python_file("calculator", "tests.py"))
    print()

    print('Result for running "../main.py" (should error):')
    print(run_python_file("calculator", "../main.py"))
    print()

    print('Result for running "nonexistent.py" (should error):')
    print(run_python_file("calculator", "nonexistent.py"))
    print()



