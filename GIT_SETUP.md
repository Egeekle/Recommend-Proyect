# Git Setup Guide 📝

This guide will help you set up Git for the Music Recommendation System project.

## Repository Status

✅ Git repository has been initialized!

## Initial Commit

To make your first commit:

```bash
# Add all files
git add .

# Create initial commit
git commit -m "Initial commit: Music Recommendation System with FastAPI and LLM dataset generation"
```

## Git Commands Reference

### Basic Workflow

```bash
# Check status
git status

# Add files
git add .                    # Add all files
git add filename.py          # Add specific file

# Commit changes
git commit -m "Your commit message"

# View commit history
git log

# View differences
git diff                     # Unstaged changes
git diff --staged            # Staged changes
```

### Branch Management

```bash
# Create new branch
git branch feature-name

# Switch to branch
git checkout feature-name

# Create and switch to branch
git checkout -b feature-name

# List branches
git branch

# Merge branch
git checkout main
git merge feature-name
```

### Remote Repository

```bash
# Add remote repository (GitHub, GitLab, etc.)
git remote add origin https://github.com/yourusername/your-repo.git

# Push to remote
git push -u origin main

# Pull from remote
git pull origin main

# View remotes
git remote -v
```

## What's Already Ignored

The `.gitignore` file is configured to ignore:

- Python cache files (`__pycache__/`, `*.pyc`)
- Virtual environments (`venv/`, `.venv`)
- Environment variables (`.env`)
- Data files (`data/`, `*.csv`, `*.pkl`)
- Model files (`models/`)
- IDE files (`.vscode/`, `.idea/`)
- Log files (`*.log`)

## Recommended Workflow

1. **Make changes** to your code
2. **Review changes**: `git status` and `git diff`
3. **Stage changes**: `git add .` or `git add specific-file`
4. **Commit**: `git commit -m "Descriptive message"`
5. **Push**: `git push` (if remote is configured)

## Commit Message Best Practices

Write clear, descriptive commit messages:

```
✅ Good:
- "Add collaborative filtering algorithm"
- "Fix dataset generation rate limiting"
- "Update API documentation"

❌ Bad:
- "fix"
- "updates"
- "asdf"
```

## Setting Up Remote (GitHub/GitLab)

1. **Create repository** on GitHub/GitLab (empty repository)

2. **Add remote**:
   ```bash
   git remote add origin https://github.com/yourusername/music-recommendation-system.git
   ```

3. **Push code**:
   ```bash
   git branch -M main  # Rename branch to main if needed
   git push -u origin main
   ```

## Troubleshooting

### Undo last commit (keep changes)
```bash
git reset --soft HEAD~1
```

### Undo last commit (discard changes)
```bash
git reset --hard HEAD~1
```

### Undo staged files
```bash
git reset HEAD filename.py
```

### Check Git configuration
```bash
git config --list
git config user.name
git config user.email
```

### Set Git user info
```bash
git config user.name "Your Name"
git config user.email "your.email@example.com"
```

## Current Repository Status

All project files are ready to be committed:
- ✅ Core application files
- ✅ Documentation (Markdown files)
- ✅ Configuration files
- ✅ .gitignore configured

## Next Steps

1. **Make your first commit**:
   ```bash
   git add .
   git commit -m "Initial commit: Music Recommendation System"
   ```

2. **Optional: Set up remote repository** on GitHub/GitLab

3. **Optional: Create branches** for features

---

**Happy coding! 🚀**

