import subprocess

def run(payload):
    try:
        result = subprocess.run(
            ["pip", "check"],
            capture_output=True,
            text=True
        )
        return {"output": result.stdout, "errors": result.stderr}
    except Exception as e:
        return {"error": str(e)}