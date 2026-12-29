# DeviceFarm proxy importer

Saves a list of proxies to DeviceFarm in one go. The owner runs it; the logins go from
the list file straight to DeviceFarm and are never printed.

```powershell
powershell -ExecutionPolicy Bypass -File import-proxies.ps1
```

It opens a file picker, then a window to paste the DeviceFarm API key into, the first time
only. The key is visible there so you can check it. Once DeviceFarm accepts it, it is stored in `~\.devicefarm\apikey.dpapi`, encrypted for this Windows user.

**Keep the proxy list outside this repo.** `.gitignore` here also refuses `*.txt` and `*.csv`.

One proxy per line, in any of these forms (`#` starts a comment):

```
host:port:user:pass
user:pass@host:port
user:pass:host:port
socks5://user:pass@host:port
```

| Option | Use |
|---|---|
| `-Count 10` | A list with one line becomes 10 consecutive ports. A longer list: the first 10 |
| `-Type http` | Type for lines without a scheme (default `socks5`) |
| `-DryRun` | Show what was found, send nothing |
| `-ResetKey` | Enter a different API key |

Already-saved addresses are skipped, matched by host and port (DeviceFarm never returns
usernames), so a changed password needs the old proxy deleted first.

Tests: `python test_import.py` (fake local server, fake logins).
