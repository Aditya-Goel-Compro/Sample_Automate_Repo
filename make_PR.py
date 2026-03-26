import os
import subprocess
import requests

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


# ===============================
# 🌿 Git Flow
# ===============================
def prepare_branch():
    print("\n🌿 Preparing branch...")

    # Go to base branch
    run_cmd(f"git checkout {BASE_BRANCH}")

    # Pull latest (important for clean PR)
    run_cmd("git pull")

    # Try creating new branch
    result = subprocess.run(
        f"git checkout -b {BRANCH_NAME}",
        shell=True,
        cwd=REPO_PATH
    )

    if result.returncode != 0:
        print("⚠ Branch exists, switching...")
        run_cmd(f"git checkout {BRANCH_NAME}")


def commit_all_changes():
    print("\n💾 Staging ALL changes (tracked + untracked + deleted)...")

    # 🔥 MOST IMPORTANT LINE
    run_cmd("git add -A")

    print("\n📝 Creating commit...")

    result = subprocess.run(
        f'git commit -m "🔧 Sonar local fixes (auto commit)"',
        shell=True,
        cwd=REPO_PATH
    )

    if result.returncode != 0:
        print("⚠ Nothing to commit (working tree clean)")


def push_branch():
    print("\n🚀 Pushing branch...")

    # Set upstream if first push
    result = subprocess.run(
        f"git push -u origin {BRANCH_NAME}",
        shell=True,
        cwd=REPO_PATH
    )

    if result.returncode != 0:
        print("❌ Push failed")
        exit(1)


# ===============================
# 🔥 Create PR
# ===============================
def create_pr():
    print("\n🔗 Creating Pull Request...")

    url = f"https://api.github.com/repos/{REPO_NAME}/pulls"

    headers = {
        "Authorization": f"Bearer {GITHUB_TOKEN}",
        "Accept": "application/vnd.github+json"
    }

    payload = {
        "title": "🔧 Sonar Local Fixes",
        "head": BRANCH_NAME,
        "base": BASE_BRANCH,
        "body": "This PR contains locally generated Sonar fixes."
    }

    response = requests.post(url, headers=headers, json=payload)

    if response.status_code == 201:
        pr_url = response.json()["html_url"]
        print("\n🎉 PR CREATED:", pr_url)
    else:
        print("\n❌ PR creation failed:")
        print(response.text)


# ===============================
# 🚀 MAIN FLOW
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