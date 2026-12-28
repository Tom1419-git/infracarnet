---
nom: Tilleul
zone: Maison
resume: Mini PC du salon, toujours allumé. Fait tourner les services de la maison.
ip: 192.0.2.10
acces: ssh tilleul
services: docker, caddy
liens: tilleul > grenier
sauvegarde: chaque nuit à 2 h, vers grenier
ordre: 10
---

Debian 13. Les services sont des conteneurs Docker, un dossier par service dans `/srv`.

## À savoir
- Mettre à jour un service : `cd /srv/<service>`, puis `docker compose pull` et `docker compose up -d`.
- Le disque système est petit : surveiller les vieilles images Docker.
