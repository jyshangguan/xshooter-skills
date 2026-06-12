# X-Shooter Skills Development Notes

**Version:** 1.0.2

---

## Version Management

**⚠️ CRITICAL: Increase version number with every update**

When making changes to the X-Shooter skills package, **ALWAYS** update the version number:

### Version Number Format

`MAJOR.MINOR.PATCH` (e.g., 1.0.0, 1.0.1, 1.1.0)

### When to Update Each Part

- **PATCH (last digit)**: Increase for **ANY** code change, documentation fix, or consistency update
  - Examples: `1.0.0` → `1.0.1`
  - Bug fixes, typos, consistency checks, small improvements
  
- **MINOR (middle digit)**: Increase for new features or significant additions
  - Examples: `1.0.1` → `1.1.0`
  - New procedures, major workflow changes, new scripts
  
- **MAJOR (first digit)**: Increase for breaking changes or complete rewrites
  - Examples: `1.1.0` → `2.0.0`
  - Incompatible changes, major restructuring

### Files That Need Version Updates

**⚠️ ONLY ONE file needs version updates:**

1. **`.claude-plugin/plugin.json`** - Line 4: `"version": "1.0.1"`
   - This is the **single source of truth** for the package version
   - The `claude plugins update` command reads this file

**Quick update command:**
```bash
# Update version in plugin.json (e.g., 1.0.1 → 1.0.2)
sed -i '' 's/"version": "1.0.1"/"version": "1.0.2"/' .claude-plugin/plugin.json
```

**Note:** `marketplace.json` also has a version field but it's typically kept in sync with `plugin.json` for marketplace functionality.

### Why This Matters

The `claude plugins update` command only fetches updates when the version number changes. If you make changes but don't update the version:
- Users won't get your updates
- Testing becomes difficult
- Version tracking becomes meaningless

### Example Workflow

```bash
# Make your changes
vim skills/SKILL.md

# Update version in plugin.json ONLY
# Change: "version": "1.0.1" → "version": "1.0.2"

# Commit and push
git add -A
git commit -m "Fix: Correct script paths, bump to 1.0.2"
git push

# Users can now update with:
claude plugins update xshooter@xshooter-skills
```

### Recent Changes

- **1.0.0** → **1.0.1** (next): Script path fixes, consistency updates
- **1.0.0**: Initial release with 8-step workflow

---

## Development Workflow

1. Make changes to code/documentation
2. **Update version number** (PATCH version for any change)
3. Test changes locally
4. Commit with descriptive message
5. Push to github
6. Users update via `claude plugins update`

---

## Notes

- This package uses git for version control
- Hosted at: https://github.com/jyshangguan/xshooter-skills
- Installed as: `xshooter@xshooter-skills` plugin

---

## Important Usage Notes

**⚠️ Scripts should be called directly from the skills package, NOT copied:**

Users should call Python scripts directly using their full path or by adding to PATH:
```bash
# Correct - Call directly
python /path/to/xshooter-skills/skills/scripts/make_response_sof.py raw_filelist.txt calib_filelist.txt

# Or add to PATH
export PATH="$PATH:/path/to/xshooter-skills/skills/scripts"
python make_response_sof.py raw_filelist.txt calib_filelist.txt
```

**DO NOT advise users to copy scripts to working directory** - this causes:
- Version confusion (using outdated scripts)
- Path resolution issues
- Difficulty updating
