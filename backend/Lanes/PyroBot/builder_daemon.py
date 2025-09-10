
import os
import json
import shutil
from jinja2 import Environment, FileSystemLoader

TEMPLATE_ROOT = os.path.join(os.path.dirname(__file__), "templates")

def build_project(spec, output_dir):
    try:
        name = spec['project']['name'].replace(" ", "_").lower()
        target_stack = spec['stack']['framework'].lower()
        template_path = os.path.join(TEMPLATE_ROOT, target_stack)

        if not os.path.exists(template_path):
            return { "status": "error", "message": f"Template for stack '{target_stack}' not found." }

        build_path = os.path.join(output_dir, name)
        if os.path.exists(build_path):
            shutil.rmtree(build_path)
        shutil.copytree(template_path, build_path)

        # Render templates (optional step if you add Jinja2 tokens later)
        env = Environment(loader=FileSystemLoader(build_path), keep_trailing_newline=True)
        for root, _, files in os.walk(build_path):
            for file in files:
                if file.endswith((".py", ".js", ".json", ".yml", ".html", ".md", ".sh", ".env")):
                    full_path = os.path.join(root, file)
                    with open(full_path, "r", encoding="utf-8") as f:
                        template = env.from_string(f.read())
                    with open(full_path, "w", encoding="utf-8") as f:
                        f.write(template.render(project=spec["project"], stack=spec["stack"]))

        zip_path = os.path.join(output_dir, f"{name}.zip")
        shutil.make_archive(zip_path.replace(".zip", ""), 'zip', build_path)
        return { "status": "ok", "zip_path": f"/builds/{name}.zip" }

    except Exception as e:
        return { "status": "error", "message": str(e) }
