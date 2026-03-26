import os
import subprocess
import requests

from dotenv import load_dotenv

# 🔥 Load .env file
load_dotenv()
# 🔥 CONFIG
REPO_PATH = r"C:\Users\Compro\Projects\work\Sample_Automate_Repo"
BRANCH_NAME = "sonarFix"
BASE_BRANCH = "main"

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
REPO_NAME = "Aditya-Goel-Compro/Sample_Automate_Repo"


# ===============================
# 🔧 Helper to run git commands
# ===============================
def run_cmd(cmd):
    print(f"\n👉 {cmd}")
    result = subprocess.run(cmd, shell=True, cwd=REPO_PATH, text=True)

    if result.returncode != 0:
        print("❌ Command failed")
        exit(1)


def get_current_branch():
    result = subprocess.run(
        "git rev-parse --abbrev-ref HEAD",
        shell=True,
        cwd=REPO_PATH,
        capture_output=True,
        text=True
    )
    return result.stdout.strip()


# ===============================
# 🌿 Branch Handling (SAFE)
# ===============================
def prepare_branch():
    print("\n🌿 Preparing branch...")

    current_branch = get_current_branch()
    print(f"📍 Current branch: {current_branch}")

    # ✅ If already on sonarFix → do nothing
    if current_branch == BRANCH_NAME:
        print("✅ Already on correct branch")
        return

    # Try switching to branch
    result = subprocess.run(
        f"git checkout {BRANCH_NAME}",
        shell=True,
        cwd=REPO_PATH
    )

    if result.returncode != 0:
        print("🌱 Branch not found, creating new...")
        run_cmd(f"git checkout -b {BRANCH_NAME}")


# ===============================
# 💾 Commit ALL changes
# ===============================
def commit_all_changes():
    print("\n💾 Staging ALL changes...")

    run_cmd("git add -A")

    print("\n📝 Creating commit...")

    result = subprocess.run(
        f'git commit -m "🔧 Sonar auto fixes"',
        shell=True,
        cwd=REPO_PATH
    )

    if result.returncode != 0:
        print("⚠ Nothing to commit")


# ===============================
# 🚀 Push
# ===============================
def push_branch():
    print("\n🚀 Pushing branch...")

    result = subprocess.run(
        f"git push -u origin {BRANCH_NAME}",
        shell=True,
        cwd=REPO_PATH
    )

    if result.returncode != 0:
        print("❌ Push failed")
        exit(1)


# ===============================
# 🔍 Check existing PR
# ===============================
def get_existing_pr():
    url = f"https://api.github.com/repos/{REPO_NAME}/pulls"

    headers = {
        "Authorization": f"Bearer {GITHUB_TOKEN}",
        "Accept": "application/vnd.github+json"
    }

    params = {
        "head": f"{REPO_NAME.split('/')[0]}:{BRANCH_NAME}",
        "state": "open"
    }

    response = requests.get(url, headers=headers, params=params)

    if response.status_code == 200 and len(response.json()) > 0:
        return response.json()[0]["html_url"]

    return None


# ===============================
# 🔥 Create PR
# ===============================
def create_pr():
    print("\n🔗 Creating Pull Request...")

    if not GITHUB_TOKEN:
        print("❌ GITHUB_TOKEN not set")
        exit(1)

    existing_pr = get_existing_pr()
    if existing_pr:
        print("\n⚠ PR already exists:", existing_pr)
        return

    url = f"https://api.github.com/repos/{REPO_NAME}/pulls"

    headers = {
        "Authorization": f"Bearer {GITHUB_TOKEN}",
        "Accept": "application/vnd.github+json"
    }

    payload = {
        "title": "🔧 Sonar Auto Fixes",
        "head": BRANCH_NAME,
        "base": BASE_BRANCH,
        "body": "This PR contains automated Sonar fixes."
    }

    response = requests.post(url, headers=headers, json=payload)

    if response.status_code == 201:
        print("\n🎉 PR CREATED:", response.json()["html_url"])
    else:
        print("\n❌ PR creation failed:")
        print("Status:", response.status_code)
        print(response.text)


# ===============================
# 🚀 MAIN
# ===============================
def main():
    print("\n========== LOCAL CHANGES → PR ==========")

    prepare_branch()
    commit_all_changes()
    push_branch()
    create_pr()

    print("\n========== DONE ==========")


if __name__ == "__main__":
    main()