# Publish Shubham Kendre’s GitHub profile

This bundle is configured for [Shubham1392003](https://github.com/Shubham1392003). The profile repository and the account picture are separate.

## 1. Set the photo

Open [GitHub profile settings](https://github.com/settings/profile), select **Edit → Upload a photo** under the profile picture and choose the separate JPG. Check the circular crop and save. The README already includes an animated ASCII version of the headshot.

## 2. Publish the README from Windows

Install Git if necessary. Extract the ZIP. In VS Code, open the **Shubham1392003** folder that directly contains README.md, scripts and .github. Open **Terminal → New Terminal**.

### If the repository is new

Create an empty **public** repository named **Shubham1392003** at [github.com/new](https://github.com/new). Leave the starter README, license and gitignore unchecked. From the extracted folder, run these commands in order.

```powershell
git init -b main
git add .
git status --short
```

Check that .github/workflows/update-profile-art.yml appears, and that only profile files are staged. Then run the following commands.

```powershell
git commit -m "Add Shubham Kendre's animated profile"
git remote add origin https://github.com/Shubham1392003/Shubham1392003.git
git push -u origin main
```

### If Shubham1392003/Shubham1392003 already exists

Clone the existing repository into a separate folder. Keep its .git folder and existing history. From the VS Code terminal in the extracted folder, use the following commands if the destination folder does not already exist.

```powershell
git clone https://github.com/Shubham1392003/Shubham1392003.git ../Shubham1392003-existing
git -C ../Shubham1392003-existing switch -c animated-profile
```

Copy the extracted files into that clone, including the hidden .github folder. Review any same-named files before replacing them. Keep unrelated workflows and any custom .gitignore entries. In the clone, review the changes and push the new branch.

```powershell
Set-Location ../Shubham1392003-existing
git add .
git status --short
git diff --cached --stat
git commit -m "Update animated profile"
git push -u origin animated-profile
```

Open a pull request to the default branch, review the diff, and merge when ready. The repository must be public to display the README. If the existing repository is private, review its contents and history before making a visibility change.

## 3. Check the first refresh

Open [Actions](https://github.com/Shubham1392003/Shubham1392003/actions) and select **Update profile art**. The workflow runs after a push to main or master, daily at 06:17 UTC (11:47 am IST), and manually through **Run workflow** on the default branch. If Actions are disabled, enable them for this repository.

The first successful run replaces the activity link with the live cards, skyline, heatmap and snake. The built-in GitHub token reads your contribution calendar and public repositories. The job commits the SVGs and the one-time README change. No personal access token is required. If a push is blocked, review repository Actions permissions and branch rules. The job needs permission to write repository contents.

Visit [your profile](https://github.com/Shubham1392003). If the README is missing, check the repository name, visibility and that README.md is in the root. Images may be cached briefly.

## Updating the profile

- Edit README.md for project descriptions, links, badges and achievements. The résumé supplied two direct project links. Add the other three project URLs in README.md when available. The LeetCode milestone is a snapshot.
- Edit scripts/config.py for animated roles, terminal rows, globe and tech sphere. Push the changes to refresh. The globe routes are illustrative.
- To replace the ASCII portrait, install Pillow and NumPy locally with `py -m pip install pillow numpy`. Run `py scripts/make_ascii_svg.py "C:\path\to\photo.webp"` from the repository root. Commit the new SVG. Keep the source photo outside the public repo.
- The language cards use code size in public, non-fork repositories, up to 30 languages per repository. Streaks cover the displayed GitHub calendar. The profile counter uses Komarev and badges use Shields.io.
- The artwork adapts [Harshal Vidhate’s template](https://github.com/Harshal844600/Harshal844600). The daily renderer uses the Python standard library. Run `py scripts/check.py` to verify local SVGs and navigation.
