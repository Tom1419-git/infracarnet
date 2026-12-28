---
nom: Tilleul
zone: Maison
resume: Mini PC du salon, toujours allumé. Fait tourner les services de la maison.
icone: serveur
ip: 192.0.2.10
acces: ssh tilleul
services: docker, caddy
liens: tilleul > grenier
sauvegarde: Chaque nuit à 2 h, vers Grenier
ordre: 10
---

Debian 13. Les services sont des conteneurs Docker, un dossier par service dans `/srv`.

## À savoir
- Mettre à jour un service : `cd /srv/<service>`, puis `docker compose pull` et `docker compose up -d`.
- Le disque système est petit : surveiller les vieilles images Docker.
- Le ventilateur souffle fort pendant les sauvegardes, c'est normal.
