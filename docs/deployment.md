# Production deployment baseline

## Run with Compose

1. Copy `.env.example` to `.env`.
2. Set `POSTGRES_PASSWORD` and `REDIS_PASSWORD` to unique, long random
   alphanumeric secrets. Keep `.env` out of source control and use your
   deployment secret manager outside local development.
3. Configure `CORS_ORIGINS` and `ALLOWED_HOSTS` for the deployment. Set
   `ENVIRONMENT=production` so session cookies are marked `Secure`.
4. Put the web service behind a TLS-terminating reverse proxy and restrict
   ingress to that proxy. By default, the web port binds to `127.0.0.1`;
   configure `WEB_BIND` and firewall rules explicitly if the proxy is on
   another host or container. PostgreSQL, Redis, and the API are not published.
5. Run `docker compose up --build -d`. The API applies Alembic migrations
   before starting. `/ready` checks database connectivity.

Uploads and reports use a persistent Docker volume. Back it up alongside
PostgreSQL and test restoration before production use. Analysis runs are
queued through Redis/Celery in Compose; the local development API runs analysis
synchronously unless `ASYNC_ANALYSIS=true` is configured.

## Deploy behind Caddy on a VPS

The optional `docker-compose.caddy.yml` layer serves the frontend through
Caddy and obtains HTTPS certificates for the configured domain. Create DNS A
and AAAA records for the VPS first (only create AAAA if IPv6 reaches the VPS),
and allow inbound TCP ports 80 and 443 plus UDP port 443 in the VPS firewall.

Set `SITE_ADDRESS` to the domain, set `CORS_ORIGINS` to its `https://` origin,
and include the domain in `ALLOWED_HOSTS` in `.env`. Keep the default
`WEB_BIND=127.0.0.1`; the Caddy container reaches the frontend over the private
Compose network. Start the services with:

```powershell
docker compose -f docker-compose.yml -f docker-compose.caddy.yml up --build -d
```

Check `https://<your-domain>/health` and `https://<your-domain>/ready` after
startup. The first request to the domain triggers certificate issuance, which
requires correct DNS and reachable ports 80 and 443. Caddy's certificate and
configuration data are stored in persistent Docker volumes.

### No-cost Oracle Cloud option

OCI currently includes up to 1,500 Ampere A1 OCPU-hours and 9,000 GB-hours
monthly, equivalent to 2 OCPUs and 12 GB RAM, plus 200 GB of Always Free block
storage. Those limits fit this Compose stack for a small deployment; keep
`CELERY_CONCURRENCY=1` and monitor memory during large analyses. Free capacity
can be unavailable in a region. Oracle requires payment-card verification to
create an account, so review the account's Always Free limits before launching
anything and keep the VM within them. See Oracle's [Always Free resources](https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm)
and [sign-up requirements](https://docs.oracle.com/en-us/iaas/Content/GSG/Tasks/signingup_topic-Sign_Up_for_Free_Oracle_Cloud_Promotion.htm).

If you do not own a domain, [DuckDNS](https://www.duckdns.org/faqs.jsp)
provides free subdomains. Point one to the VM's public IPv4 address and use
that hostname as `SITE_ADDRESS`; Caddy can then issue HTTPS automatically.

Create an Ubuntu ARM64 VM in the account's home region, install Docker Engine
with the Compose plugin, clone this repository, configure `.env`, and follow
the Caddy steps above. The Docker base images and pinned Python packages
support ARM64. Account setup and VM creation must be completed in the account
owner's console; this repository does not create cloud resources.

## Security boundaries

- Every data API requires an authenticated user.
- Session identifiers are opaque, stored hashed in PostgreSQL, and issued only
  as HttpOnly cookies; sessions expire after 12 hours.
- Dataset and document access is scoped to the owning account. Existing
  ownerless datasets are intentionally inaccessible until explicitly migrated
  to a verified owner.
- The frontend proxy limits login and registration requests. Add equivalent
  controls at the external ingress if bypass paths are exposed.
- Never run without TLS in production; do not expose PostgreSQL or the API
  container directly to the public internet.

Legacy datasets have no safe owner identity and remain inaccessible by design.
An operator can review and explicitly assign them with
`python -m scripts.claim_legacy_datasets --owner-email <account> --confirm`
from the backend directory. This assigns **all** ownerless datasets to that
account, so use it only when that transfer is authorized.

## Not included in this single-node baseline

Before a regulated or multi-region deployment, add the organization’s identity
provider/SSO and email verification, managed object storage with lifecycle and
encryption policies, a highly available queue with dead-letter/recovery
policies, centralized logs/metrics/traces, tested backup/restore and disaster
recovery, and a
compliance review for the target jurisdiction. Document retrieval currently
uses per-query TF-IDF over stored chunks, not a persistent vector index or
cross-encoder. This baseline does not claim SOC 2, HIPAA, or other certification.
