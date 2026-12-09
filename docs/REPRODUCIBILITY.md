# Reproduction

Install the versions in backend/requirements.lock and frontend/package-lock.json in a local checkout. Save the source revision, including local edits if the working tree is dirty. Match the hardware profile, runtime/compiler versions and treatment flags. Docker image IDs identify the built filesystem; archive images separately if exact replay is required after a registry change.

From backend, run python -m app.cli campaign preview --manifest PATH/manifest.json followed by python -m app.cli campaign run --manifest PATH/manifest.json --new-id. Full or long campaigns require the additional --confirm argument. A new ID preserves the original campaign. The exported seed and factors reproduce the configuration order, fixture identity and work counts. Runtime and energy observations naturally vary.

Run python -m app.cli export --campaign ID --output NEW_DIRECTORY for records, manifest, host, calibrations, schema, digest, license note and these instructions. Use python -m app.cli report --campaign ID to generate Markdown, HTML, figures and tables. Choose --size standard for the reference-cell table if the manifest contains multiple sizes. No license is granted automatically and nothing is published remotely.
