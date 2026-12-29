# Uploading to GitHub

## Option A — GitHub website

1. Create a new public repository, for example `it-lab-portfolio`.
2. Do not add a README during creation; this folder already has one.
3. Choose **uploading an existing file**, then drag in the contents of this folder.
4. Commit with a message such as `Add five-lab IT portfolio`.

## Option B — Git command line

```bash
cd it-lab-portfolio
git init
git add .
git commit -m "Add five-lab IT portfolio"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/it-lab-portfolio.git
git push -u origin main
```

## After uploading

- Pin the repository on your GitHub profile.
- Add topics such as `active-directory`, `pfsense`, `help-desk`, `zabbix`, `networking`, and `homelab`.
- Link the repository from your resume and LinkedIn only after checking that every status label is accurate.
- Commit evidence lab by lab so the history shows real progress.
