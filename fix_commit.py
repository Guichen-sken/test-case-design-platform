import subprocess

msg = "实现规则引擎与结构化建模：五类用例生成 + Excel/Markdown 导出"

# 重新暂存（amend 需要暂存区有内容）
subprocess.run([r"D:\Git\cmd\git.exe", "add", "-A"], check=True)
r = subprocess.run(
    [r"D:\Git\cmd\git.exe", "commit", "--amend", "-m", msg],
    capture_output=True,
)
print("RC:", r.returncode)
print(r.stdout.decode("utf-8", errors="replace"))
print(r.stderr.decode("utf-8", errors="replace"))

# 验证实际存储字节
out = subprocess.run(
    [r"D:\Git\cmd\git.exe", "cat-file", "commit", "HEAD"],
    capture_output=True,
).stdout
body = out.split(b"\n\n", 1)[1] if b"\n\n" in out else out
print("STORED:", repr(body))
