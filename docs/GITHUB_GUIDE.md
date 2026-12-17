# Publish the team repository

1. Choose one team member to own the repository. Create a free [GitHub account](https://github.com/signup), verify the email address and install [Git](https://git-scm.com/downloads). Use the visibility required by the instructor. The files include real team names and IDs. Prefer private access until the team agrees to public sharing.
2. On GitHub click **+ → New repository**. Name it `campus-parking-management-system`. Leave the README, license and ignore-file switches off. Click **Create repository** and copy its HTTPS URL.
3. Extract the complete project, including the hidden `.git` folder. In the folder with `run.py`, open a terminal. Verify the history.

```sh
git status
git log --oneline
git remote -v
```

The delivered local repository has no remote. If an extraction tool hid the history, extract again with a tool that preserves dotfiles. Ensure no personal records, credentials, uploads or databases are staged. Replace YOUR-USERNAME below with the actual account name.

```sh
git remote add origin https://github.com/YOUR-USERNAME/campus-parking-management-system.git
git branch -M main
git push -u origin main
```

4. Complete GitHub's browser sign-in. Never paste passwords or tokens into project files. Refresh the repository page and verify the screenshots, source, test suite and documents.
5. Open **Settings → Collaborators → Add people**. Invite each of the five other teammates by GitHub username. Each person accepts the invitation. If the project is private, grant the instructor access as the course requires.
6. Teammates can get independent copies in their own folders.

```sh
git clone https://github.com/YOUR-USERNAME/campus-parking-management-system.git
cd campus-parking-management-system
```

7. Start with the README setup steps. Before submission run the manual guide, add the genuine results and any additional presentation screenshots, commit the changes and push. To mark the final submission once, run `git tag phase-3 && git push --tags` in Bash or Command Prompt. In Windows PowerShell run the two commands on separate lines.
8. Submit the working GitHub repository URL, for example `https://github.com/YOUR-USERNAME/campus-parking-management-system`. Confirm instructor access before the deadline. This package has not been pushed.

