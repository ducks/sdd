# Workshop Stock

A standalone Django + SQLite app with private per-user records, search, pagination,
and create/edit/delete forms. `app.toml` records the factory input; it is not read
at runtime. Change the generated source as you would any Django application.

From this directory, with Python 3.12+ and the dependencies in `requirements.txt`
installed (SDD's `nix-shell` already supplies them):

```nu
python3 setup_local.py
python3 manage.py migrate
python3 manage.py createsuperuser
python3 manage.py runserver 127.0.0.1:8000 --noreload
```

Open <http://127.0.0.1:8000>. Account creation prompts for a username and password;
there are no built-in accounts. Create another account with `createsuperuser` to
try isolated workspaces. There is no admin route or self-registration flow.

For a separate Python environment, `python3 -m venv .venv`, then
`.venv/bin/python -m pip install --require-hashes -r requirements.txt`,
and use `.venv/bin/python` instead of `python3` above. No shell activation is needed.

`app.sqlite` holds records and users. `.secret-key` is generated once with mode
0600. Preserve both across restarts; neither belongs in version control. A local
`APP_SECRET_KEY` environment variable can replace the secret file. Use SQLite's
backup API or stop writers before copying the database for a backup.

To evolve the schema, edit `records/models.py` and the explicit field list in
`records/forms.py`, run `python3 manage.py makemigrations records`, review the
migration, then apply with `python3 manage.py migrate`. Test it against a database
copy containing existing records first. Update templates when displaying new
fields. Changing `app.toml` alone does not change an existing app. The factory
refuses to overwrite existing directories, so regeneration cannot erase edits.

This is a local app, not a public deployment configuration. Public hosting needs
a production server, HTTPS and secure cookies, appropriate host settings, login
rate limiting, account recovery, backups, and a reviewed database/deployment plan.
