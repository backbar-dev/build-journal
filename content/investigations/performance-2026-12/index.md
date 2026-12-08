---
title: "Where the time goes on a one-processor server"
description: "A measured waterfall of one request through Caddy, Interlock and a Circuit app on the smallest production server type, and the decisions that followed from it."
date: 2026-12-08
weight: 1
---

On 8 December 2026 the platform's maintainers measured the cost of one request at each layer of the stack, from a bare Go server to a durable SQLite write behind Caddy, Interlock and a Circuit app. This entry records what was measured, what was corrected along the way, and what was decided. Machine is the name of the server layer that runs Caddy, Interlock is the gateway that signs each person's identity, and Circuit is the framework the apps are built with.

## What was measured

The server under test was a Hetzner `cpx12`, which has one shared AMD EPYC-Genoa vCPU and 1,914 MB of memory, and it ran Ubuntu with kernel 6.8.0-155 and Docker 29.1.3. A separate `cpx22` in the same location generated the load, and it used between 2 and 5 seconds of CPU in each 20-second run, so it never limited the result. The server carried the production configuration wherever it could: the production Caddyfile preamble, the production Docker daemon settings, and the real Interlock image. Caddy was version 2.11.9.

Each stage was run flat out on 32 persistent connections for the maximum, then searched downwards in steps of 10% of that maximum for the highest rate at which p99 latency stayed under 50 ms. CPU per request was read at 300 requests a second. The headline stages were run at least three times, and the variants were run in three interleaved rounds, because the host's speed drifted by 15% to 20% over the session.

The run cost US$0.22: US$0.08 for the `cpx12` and US$0.14 for the `cpx22`, each billed for four hours. Both servers were deleted afterwards, and a full run takes about three and a half hours.

## The waterfall

The maximum is the median of every run, with the range beside it. CPU per request is user plus system time summed over every process on the server, flat out, and includes kernel network work charged to no process.

| Stage | Maximum requests a second | Requests a second at p99 under 50 ms | CPU per request (µs) |
|---|---:|---:|---:|
| Go `net/http`, directly on the host | 24,770 | 19,820 | 40 |
| In Docker, bridge network, published port | 19,899 | 15,920 | 50 |
| Behind Caddy, plain HTTP | 4,003 | 1,800 | 285 |
| With TLS | 3,555 | 1,410 | 278 |
| With security headers | 3,285 | 1,350 | 312 |
| With compression | 3,067 | 1,360 | 366 |
| With the JSON access log | 2,181 | 1,040 | 503 |
| Interlock `forward_auth`, unsigned | 1,321 | 540 | 713 |
| Ed25519 signed identity | 1,131 | 690 | 899 |
| Ed25519 and ML-DSA-87 | 950 | 560 | 1,037 |
| Circuit app, signature not checked | 938 | 550 | 1,043 |
| Circuit app verifies the signature | 747 | 540 | 1,313 |
| Indexed SQLite read, HTML page | 419 | 270 | 2,313 |
| Durable SQLite write | 295 | 130 | 2,922 |

The search for the highest rate under 50 ms was a single pass for each stage, so each figure in that column is accurate to within one step of 10%. The maximum for the first Caddy stage ranged from 3,509 to 4,497 across its two runs, so the small differences between the TLS, headers and compression stages are within the spread.

Four findings follow from the table.

- At the `forward_auth` stage, Caddy used 489 of 713 microseconds of CPU a request (69%), Interlock used 119 (17%) and the app used 82 (11%).
- The `forward_auth` hop costs about 210 microseconds of CPU a request. The cost was almost the same when a trivial Go handler replaced Interlock (1,315 requests a second against 1,321), so it lies in a second proxied request through Caddy and not in Interlock's work.
- A client that opens a new TLS connection for every request cut throughput from 2,510 to 864 requests a second, and added about 760 microseconds of CPU a request. No other change in the run came close to that.
- Rendering an indexed read as an HTML page cost 1,000 microseconds more than the stage before it, and a durable write cost a further 609. That is application work and not platform work.

Steal time was 0.0% at every stage. At the `forward_auth` stage, 17.1% of CPU was system time and 14.5% was soft interrupts. Caddy, Interlock and the app opened no new connections in steady state, and the conntrack table held about 140 entries.

## The measurement correction

The first pass read Caddy's CPU from its init process. Docker's `init: true` makes `docker-init` the first process in the container, so Caddy's per-process CPU read near zero from the third stage onwards, and its system-call counts were invalid. Throughput, latency and whole-host CPU were not affected.

The maintainers fixed the sampler and ran every Caddy stage again. Every CPU figure in this entry comes from the second pass, and throughput is the median of all passes.

## What made no difference

Every variant tried at the `forward_auth` stage moved throughput by 13% or less. The baseline alone ranged from 1,179 to 1,351 requests a second across three rounds, a spread of 14%.

| Configuration | Mean requests a second | Against the baseline |
|---|---:|---:|
| Baseline | 1,267 | |
| Docker userland proxy on | 1,211 | -4% |
| Caddy on the host network | 1,335 | +5% |
| Upstream keep-alive of 512 idle connections | 1,267 | 0% |
| Compression off | 1,278 | +1% |
| Access log off | 1,430 | +13% |
| Log fields reduced | 1,313 | +4% |

Only the access log result is larger than the spread, and the security model does not allow the log to be switched off. The userland proxy is already off on the servers, so switching it on was a regression test. Caddy 2.11.7 and 2.11.9 differed by 2%, and a Caddy-to-Interlock hop over h2c differed by 2%, so neither is a reason to change.

One variant was a clear loss: with the upstream pool limited to 8 idle connections, 38% of requests opened a new connection and throughput fell 27%. The default pool of 32 is enough for 32 requests in flight, and a pool of 512 measured the same.

## Figures that should not be quoted

Three earlier figures do not describe a one-processor server. These figures should not be quoted as server throughput.

- The container benchmark of 125,246 and 92,623 verifications a second, and 50,147 with the gateway limited to one CPU, was taken on a laptop with an eight-CPU virtual machine, with no TLS, no Caddy and no app. It measures Interlock's handler alone on a fast core. The same handler measured 12,213 verifications a second on the shared vCPU, with the load generator on the same core.
- The figure of 38,000 signed identities a second was calculated from a 26-microsecond benchmark inside a single process, and no request crossed a network. It is not a throughput.
- The first pass's Caddy CPU figures are superseded by the correction above.

The end-to-end benchmark of 7 December used two separate Hetzner servers, TLS and keep-alive, and found 1,072 requests a second flat out. This run found 1,131 at the signed-identity stage, so the two agree.

## What was not measured

HAProxy was not run. ML-DSA-87 verification in Circuit was not measured, because the Circuit stages verified the Ed25519 assertion only. Real browsers were not reproduced, so the two extremes of all-persistent and all-fresh connections are bounds and not predictions. Cost per configuration was allocated by load-seconds and not billed.

## What was decided

The maintainers decided to keep each of the following.

- **Caddy as the only public listener.** Caddy provides the certificate automation, the route renderer, the guards and the audit tooling that the rest of the platform depends on.
- **Docker bridge networking.** Host networking gained between 5% and 13%, which is inside the spread, and it removes the per-app network isolation that the audits rely on.
- **The audit log.** Switching it off gained 13%, and reducing its fields gained 4%. Both remove audit evidence.
- **The auth architecture.** Interlock stays a separate process, each decision is checked on every request, and apps trust only the gateway's headers. Caching Interlock's decision in Caddy would remove the hop, but a cached allow would outlive a removal, and that would end immediate revocation.

The maintainers considered two changes and declined both for now.

- **nginx in place of Caddy.** With the same dummy gateway and echo app, nginx served 1.5 to 2.1 times as many requests as Caddy and used about a third of the proxy CPU (2,032 requests a second with a JSON log, and 2,818 without, against Caddy's 1,315). Replacing Caddy would be a migration of the certificates, the renderer, the guards and the audit tooling, and the result is a figure from a stripped-down arrangement and not from a measured workload. The maintainers will reconsider it if a measured estate workload shows that the proxy, and not the apps, limits how quickly people are served. HAProxy would be measured first.
- **Unix sockets between Caddy and Interlock.** The change gained about 10% (1,479 requests a second against 1,343) in two rounds, which is inside a spread of about 14%. It would replace network isolation on that hop with filesystem permissions, and it would need a new rule in the compose audit and a socket listener in Interlock. The maintainers will reconsider it if a measured gain well beyond the spread appears on a realistic workload. It would not extend to the apps.

## What comes next

The next three pieces of work are user-perceived responsiveness, app memory and realistic estate workloads. This run measured throughput and CPU on a synthetic load, and it does not say how many people a server can serve at once. This entry draws no conclusion about numbers of users, because the report it summarises draws none.
