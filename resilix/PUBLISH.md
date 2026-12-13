# Publish your first release

1. Sign in at https://github.com/new using achyuthsai321-svg. Choose the repository name resilix, if available. Select Public if you want recruiters to see it. Leave README, license and gitignore initialization off. This folder already contains them. Review the included MIT license and author name before publishing.
2. In PowerShell open the extracted folder containing app.py. Run the commands below after testing. If Git asks for your identity, set your own Git name and verified email locally. If you chose another name or account, change the remote URL.

```powershell
git init -b main
git add .
git status
```

3. Verify the staged files include .github/workflows/test.yml, README.md and source files. Exclude .venv, credentials, .env and SQLite files. Commit and push.

```powershell
git commit -m "Build Resilix HTTP monitoring and recovery lab"
git remote add origin https://github.com/achyuthsai321-svg/resilix.git
git push -u origin main
```

4. Complete Git authentication in the browser when prompted. Refresh the repository, open Actions and check that Resilix tests passes. If origin already exists, inspect git remote -v before making changes. Avoid force pushing.
5. Use Releases → Draft a new release. Create tag v0.1.0 on main. Suggested title is Resilix v0.1.0 — Local reliability lab. Describe the two tested scenarios and link a short screen recording. Publish when ready.
6. Pin the repository on your profile and use the repository URL on your résumé.

Suggested About text

> Local FastAPI reliability lab with live HTTP probes, dependency graph analysis, controlled fault injection and verified recovery.

Topics — python, fastapi, observability, site-reliability-engineering, graph-algorithms, fault-injection, sqlite

GitHub stores the code. The running Python server stays on your computer. GitHub Pages cannot run this backend.
