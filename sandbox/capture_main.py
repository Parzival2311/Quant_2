import subprocess
import sys
import os

os.chdir(r"c:\Users\NITRO V\OneDrive\Documents\Quant Agent")

result = subprocess.run(["python", "main.py", "AAPL"], capture_output=True, text=True)
print("STDOUT:")
print(result.stdout)
print("STDERR:")
print(result.stderr)
