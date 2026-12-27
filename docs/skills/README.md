# Skill Management

`brilliant skills search video` queries profiles, the pinned registry, and installed packages. `brilliant skills install creator-studio` installs the profile and its workflow. Skills do not install their tools. For a custom folder, use for example:

```sh
brilliant skills create my-guide --description "Check citations" --body "Cross-check every claim against the cited page and record discrepancies."
brilliant skills scan my-guide
brilliant --approve skills install my-guide --sha256 HASH
brilliant skills validate
brilliant workflows run review --project workshop --brief "Check citations" --skill my-guide
brilliant --approve skills remove my-guide
```

Replace `HASH` with the SHA-256 obtained after personally reading the content. Static scanning flags potential executables and suspicious patterns; it does not guarantee safety. To update, re-scan and run `skills update PATH --sha256 HASH` with `--approve` before `skills`. Downgrading is blocked. The manifest `name` determines which installation is modified.

`SKILL.md` accepts a YAML frontmatter block with `name`, `description`, and body, plus `license`, `compatibility`, `metadata.version`, and `metadata.requires`. The latter is a JSON string such as `'{"engineering":">=1"}'`. Install external dependencies first, as they require independent review. There is a 32 MB limit per package. Symlinks are not allowed. Brilliant does not execute included scripts.

The pinned registry includes `brilliant skills scan obsidian-markdown` and `brilliant --approve skills install obsidian-markdown`. Verify the code in [this revision](https://github.com/kepano/obsidian-skills/tree/43d0e1faa2c671b07264cfd5e2406d6f5745eba5/plugins/obsidian/skills/obsidian-markdown) and its terms. For other public GitHub sources, use `github:OWNER/REPO@40_CHAR_SHA/folder` as the path. Only files in that subtree and metadata for the full tree are downloaded. Anonymous GitHub rate limits may block the query. A folder from a locally inspected checkout is also accepted.
