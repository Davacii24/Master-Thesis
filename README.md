# See what changed
git status

# Stage files
git add .                 # everything (respects .gitignore)
git add src/download.py   # or one specific file

# Commit
git commit -m "Describe what you changed"

# Upload to GitHub
git push                  # after the first time
git push -u origin master # the very first push (links your branch to GitHub)

# Download changes (if you work from another computer)
git pull

# History
git log --oneline         # short list of past commits