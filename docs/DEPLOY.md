# Private cloud deployment

The six containers can run on a Linux VM with Docker Engine and the Compose plugin. Provision the VM using your own account and budget. Allow SSH only from your IP and keep ports 8000 and 18101–18105 closed to the internet. Use an SSH key and a non-root account with permission to run Docker.

Copy the extracted source to the server, change to the directory containing compose.yaml and run

```sh
docker compose up --build -d
docker compose ps
docker compose logs --tail 30 monitor
curl http://127.0.0.1:8000/state
```

On your laptop, replace USER and HOST and keep this tunnel running.

```sh
ssh -N -L 8000:127.0.0.1:8000 USER@HOST
```

Open http://127.0.0.1:8000. Wait until all five endpoints are healthy. Check the Stock and Payment scenarios in the README. The monitor persists events in the history volume. Each service uses the same image with a distinct role. Startup order alone does not ensure readiness. An initial transient incident can appear while containers start.

Stop with docker compose down. The named volume remains. Stop or delete unused cloud resources separately to avoid ongoing charges. No hosted VM, provider credentials or uptime guarantee are included. The dashboard has no login. Never expose these demonstration controls to public traffic.
