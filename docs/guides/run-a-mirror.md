---
title: Run a mirror
description: Keep a copy of the Lean downloads on your own server, for a class, a lab or a closed network.
---
When thirty students run `zan sync` in the same room, each of them downloads the same Lean and the same Mathlib. With a mirror, the first download goes to the internet, and everybody after that gets the files from your server. It is also a way to use Lean on a network that can reach only one computer.

This guide sets up a mirror with [nginx](https://nginx.org) on Linux. It needs no list of files: nginx fetches a file when somebody asks for it the first time, and keeps it.

## Set up nginx

Install nginx 1.18 or later, download the settings and put them in place:

```sh
sudo mkdir -p /var/cache/nginx
curl -fsSLO https://raw.githubusercontent.com/tamnd/zan/main/.github/mirror/nginx.conf
sudo cp nginx.conf /etc/nginx/conf.d/lean-mirror.conf
```

Then change three lines in `/etc/nginx/conf.d/lean-mirror.conf`:

- `listen 127.0.0.1:8080;` answers this computer only. For other computers, write `listen 443 ssl;` and add your `server_name`, `ssl_certificate` and `ssl_certificate_key`. zan accepts only `https://` addresses from another computer.
- `resolver 127.0.0.53;` is the DNS server of Ubuntu. Use the one of your network.
- `max_size=500g` is the most disk space that the mirror uses. One version of Lean is about 0.6 GB for each system, and the build of one Mathlib about 0.5 GB.

Check the file and start nginx:

```sh
sudo nginx -t
sudo systemctl restart nginx
```

## Tell zan about it

On each computer, set `ZAN_MIRROR`. All four addresses are on the same server:

```sh
mirror=https://lean.example.edu
export ZAN_MIRROR="toolchains=$mirror/toolchains;reservoir=$mirror/reservoir;mathlib-cache=$mirror/mathlib;https://github.com=$mirror/github"
```

Now check it:

```sh
zan doctor --network
```

[Use a mirror](/docs/guides/mirror) explains the setting, and what to tell the people who use it.

## Before a class

Fill the mirror on the evening before. Run the first project once on any computer that uses the mirror:

```sh
zan new first --mathlib
```

Do it once on each system that your students have, because Windows, macOS and Linux need different files of Lean.

## Good to know

- With this mirror, `zan self update` works too. If you set up the mirror before zan 0.6.0 came out, download the settings again: the old ones didn't tell zan about its new versions.
- The mirror keeps files of Lean and Mathlib for a year after somebody last used them. The names of these files never get new content, so an old file is never a wrong one.
- Git asks GitHub each time through the mirror, so new commits show up at once. Without the internet, the mirror can't answer these questions.
- For computers with no network at all, take a [bundle](/docs/guides/offline) instead.
