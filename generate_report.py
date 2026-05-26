import datetime
import subprocess
import os

def run_cmd(cmd):
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return result.stdout.strip()

def main():
    now = datetime.datetime.now(datetime.timezone.utc)
    date_str = now.strftime("%Y-%m-%d")
    timestamp_str = now.strftime("%Y-%m-%d %H:%M:%S UTC")

    log_output = run_cmd('git log --since="24 hours ago" --format="%h - %s"')
    commits = run_cmd('git log --since="24 hours ago" --format="- %h %s"')

    if not commits:
        summary = "- No repository changes were detected in the last 24 hours."
        new_files_list = "- None"
        updated_files_list = "- None"
        commits_list = "- None"
    else:
        summary = "- " + log_output.replace('\n', ', ')
        commits_list = commits

        diff_status = run_cmd('git log --since="24 hours ago" --name-status --pretty=format: | grep -v "^$"')
        added = []
        modified = []
        for line in diff_status.split('\n'):
            if not line.strip(): continue
            parts = line.split()
            if len(parts) >= 2:
                status = parts[0]
                file = parts[1]
                if status.startswith('A'):
                    added.append("- " + file)
                elif status.startswith('M'):
                    modified.append("- " + file)

        new_files_list = "\n".join(set(added)) if added else "- None"
        updated_files_list = "\n".join(set(modified)) if modified else "- None"

    content = f"""# Daily Change Log: {date_str}

## 🕒 Report Details
- **Generated:** {timestamp_str}

## 📝 Summary of Changes
{summary}

## 🆕 Newly Added Files & Features
{new_files_list}

## 🔄 Updated & Modified Code
{updated_files_list}

## 💻 Commit History
{commits_list}
"""

    os.makedirs("documentation-report", exist_ok=True)
    with open(f"documentation-report/{date_str}.md", "w") as f:
        f.write(content)

if __name__ == "__main__":
    main()
