# Full online PanicType
Deployment prepared, not live. This runs the exact Flask app: accounts, races, saved results, private history, profile/password updates and all gameplay assets.

1. Connect Render to this repository.
2. Create a Blueprint from render.yaml. Review the paid Starter service and persistent disk cost before approving.
3. Deploy. Render supplies an HTTPS URL. No passwords or secret keys belong in GitHub.
4. At that URL, register a throwaway account, finish a race, sign out/in and find the result. Update the display name/password. Test another account cannot open the first account's result URL.
5. Restart the hosted service and confirm the same saved result remains. Only then replace guest Play links on the research site and portfolio with the verified URL.

The database is stored on /var/data, the persistent disk. The generated session secret stays in Render's environment. One worker with threads fits this single-instance SQLite classroom app. Do not use the free ephemeral filesystem for durable results.

Official sources checked December 8, 2026:
- https://render.com/docs/deploy-flask
- https://render.com/docs/disks

The GitHub Pages guest game remains available while hosting is pending.
