# Browser tests

These drive a built site in Chrome through Playwright, against
`server.py`, a stand-in for Caddy and the gateway that adds `X-Reader` to
`/staff/` pages and can answer them with a redirect to sign-in. CI does not
run them; run them by hand after changing `handbook.js` or the service
worker.

    hugo --quiet -b http://127.0.0.1:8799/ -d /tmp/hb-site
    python3 testdata/browser/server.py /tmp/hb-site 8799 &
    python3 testdata/browser/test.py http://127.0.0.1:8799
    python3 testdata/browser/test_signout.py http://127.0.0.1:8799 /staff/after-hours-contacts/

They need Python with `playwright` and a local Chrome.
