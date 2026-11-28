<!-- start elevator-pitch -->
# furo template
a simple sphinx template with furo theme and github actions.
## quick start
see [tutorial](zz-editing/tutorial/00-quickstart)
<!-- end elevator-pitch -->

## enable github pages

The template's Actions workflow deploys with GitHub Pages, but the repository Pages setting must
also be enabled. With `gh auth login` and repository administration / Pages-write permission:

```bash
bin/enable-gh-pages.sh --repo OWNER/REPO          # inspect and show the planned change
bin/enable-gh-pages.sh --repo OWNER/REPO --apply  # create Pages settings (workflow mode)
```

The script defaults to a read-only dry run, is safe to rerun, and does not commit or push. Existing
legacy Pages settings are left unchanged unless you explicitly add
`--switch-to-workflow --apply`. The first deployment still requires the workflow to run.
