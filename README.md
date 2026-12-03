# Suwayomi Server for Fedora

Source packaging for Suwayomi Server 2.4.2373 on Fedora 44, Fedora 45 and Fedora Rawhide (x86_64), based on the [openSUSE package](https://src.opensuse.org/Vertigo.Red/suwayomi-server/commit/43b4c38db75be97e28f830fd739b8a742fb5578dd0253d60cbbd60bea0df6e9f).

## COPR setup

| SCM setting | Value |
|---|---|
| Clone URL | `https://github.com/fedora-rpms/suwayomi-server.git` |
| Committish | `main` |
| Subdirectory | Leave empty |
| Spec File | `suwayomi-server.spec` |
| Source build method | `make_srpm` |
| Build chroots | `fedora-44-x86_64`, `fedora-45-x86_64`, `fedora-rawhide-x86_64` |

COPR uses the network during SRPM preparation to fetch and verify the release inputs and Maven artifacts. The RPM build then uses Gradle offline with Fedora's OpenJDK 25. To prepare the SRPM locally, install `make`, `rpm-build`, `rpmdevtools`, `python3`, `curl`, `tar` and `zstd`, then run the target below.

```sh
make -f .copr/Makefile srpm spec=suwayomi-server.spec outdir="$PWD/srpm"
```

The package uses Fedora's `libarchive` to read RAR and CBR files. The systemd service uses `/var/lib/suwayomi` for its state, and the WebUI is available at `http://127.0.0.1:4567/` by default.
