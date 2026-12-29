# Dependencies

**Never install anything. Ask first, and the user installs it.**

This covers Python packages, system programs, editor extensions and any other tool, including upgrades, uninstalls and temporary installs for testing.

When something is needed:

1. Stop before the step that needs it.
2. Tell the user what it is, why it is needed, the version, and the exact command to run.
3. Wait until the user confirms that it is installed. Approving a plan or a step that mentions a package is not permission to install it.
4. Check the installed version and pin it in `requirements.txt`.
