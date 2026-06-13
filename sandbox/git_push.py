import subprocess
import os

os.chdir(r"c:\Users\NITRO V\OneDrive\Documents\Quant Agent")

cmds = [
    ["git", "init"],
    ["git", "branch", "-M", "main"],
    ["git", "add", "."],
    ["git", "commit", "-m", "Upload Quant Agent workspace"],
    ["git", "remote", "remove", "origin"],
    ["git", "remote", "add", "origin", "https://github.com/Parzival2311/Quant_2.git"],
    ["git", "push", "-u", "origin", "main"]
]

for cmd in cmds:
    print(f"Running: {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=True, text=True)
    print("STDOUT:", result.stdout)
    if result.stderr:
        print("STDERR:", result.stderr)
    print("-" * 40)
