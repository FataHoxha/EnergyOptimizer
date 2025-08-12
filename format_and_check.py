import subprocess

def check_all():
    cmds = [
        ["ruff", "check", ".", "--fix"],
        ["isort", "app/"],
        ["mypy", "app/"]
    ]
    for cmd in cmds:
        subprocess.run(["poetry", "run"] + cmd, check=True)
    print("✅ All done!")
