# Contact Manager

V2 adds editing, email search, clickable phone and email links, and a live result count. V3 adds groups, favorites sorted first, and filters that work together with search.

## Local Docker builds

The default build uses v3. Both images use the same source with a different APP_VERSION setting.

```powershell
docker build --build-arg APP_VERSION=2.0 -t contact-manager:2.0 .
docker build --build-arg APP_VERSION=3.0 -t contact-manager:3.0 .
```

Create each container once. Separate volumes keep the two directories independent.

```powershell
docker run -d --name contact-app-v2 -p 127.0.0.1:5002:5000 -v contact-manager-v2-data:/app/data contact-manager:2.0
docker run -d --name contact-app-v3 -p 127.0.0.1:5003:5000 -v contact-manager-v3-data:/app/data contact-manager:3.0
```

Open [v2](http://127.0.0.1:5002) or [v3](http://127.0.0.1:5003). Use `docker stop contact-app-v2 contact-app-v3` to stop both and `docker start contact-app-v2 contact-app-v3` to restart them.

The database lives at /app/data/contacts.db. Back up an existing database before upgrading. V3 automatically adds the group and favorite fields on startup. The app uses Flask's development server and has no authentication. Keep it on localhost.

## Tests

Run the upgrade check from PowerShell with a disposable database.

```powershell
Get-Content tests/upgrade.py -Raw | docker run --rm -i contact-manager:2.0 python -
```

The browser tests use Python Playwright and Google Chrome. Run them against empty temporary containers.

```powershell
docker run --rm -d --name cm-check-v2 -p 127.0.0.1:15002:5000 contact-manager:2.0
docker run --rm -d --name cm-check-v3 -p 127.0.0.1:15003:5000 contact-manager:3.0
py -m pip install playwright
py tests/browser.py
docker stop cm-check-v2 cm-check-v3
```
