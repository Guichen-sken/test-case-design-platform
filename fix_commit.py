import subprocess

subprocess.run([r"D:\Git\cmd\git.exe", "add", "-A"], check=True)
r = subprocess.run(
    [r"D:\Git\cmd\git.exe", "commit", "-m", "移除误入仓库的临时文件"],
    capture_output=True,
)
print(r.stdout.decode("utf-8", errors="replace"))
print(r.stderr.decode("utf-8", errors="replace"))

out = subprocess.run(
    [r"D:\Git\cmd\git.exe", "cat-file", "commit", "HEAD"],
    capture_output=True,
).stdout
body = out.split(b"\n\n", 1)[1] if b"\n\n" in out else out
print("STORED:", repr(body))
