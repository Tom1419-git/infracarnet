---
name: Linden
zone: Home
summary: Mini PC in the living room, always on. Runs the services of the house.
icon: server
ip: 192.0.2.10
access: ssh linden
services: docker, caddy
links: linden > attic
backup: Every night at 2 am, to Attic
order: 10
---

Debian 13. The services are Docker containers, one folder per service in `/srv`.

## Good to know
- To update a service: `cd /srv/<service>`, then `docker compose pull` and `docker compose up -d`.
- The system disk is small: keep an eye on old Docker images.
- The fan is loud during backups, that is normal.
