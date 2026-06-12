# X-Shooter Skills Development Notes

**Version:** 1.0.1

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

When updating version, check these files for version references:
1. **SKILL.md** - Line 4: `version: 1.0.0`
2. **package.json** or **manifest.json** - Version field (if exists)
3. Any other metadata files with version information

### Why This Matters

The `claude plugins update` command only fetches updates when the version number changes. If you make changes but don't update the version:
- Users won't get your updates
- Testing becomes difficult
- Version tracking becomes meaningless

### Example Workflow

```bash
# Make your changes
vim skills/SKILL.md

# Update version in SKILL.md
# Change: version: 1.0.0 → version: 1.0.1

# Commit and push
git add -A
git commit -m "Fix: Correct script paths, bump to 1.0.1"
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
