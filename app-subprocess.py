import subprocess

# Run the web UI with specific IP and port
subprocess.run(["python", "webui.py", "--ip", "127.0.0.1", "--port", "7788"], cwd="web-ui/")
